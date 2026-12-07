"""Persistent request-count budgets for model transport calls.

The budget is deliberately enforced at network send boundaries, not at the
agent or capability layer. Reservations use SQLite ``BEGIN IMMEDIATE`` so a
concurrent request cannot observe the same free slot twice. The event table
lives beside the existing LLM usage ledger and stores identifiers and numeric
measurements only.
"""

from __future__ import annotations

from contextlib import asynccontextmanager, contextmanager, suppress
from contextvars import ContextVar
from dataclasses import dataclass, field, replace
import os
from pathlib import Path
import sqlite3
import time
from typing import Any, Iterator
import uuid

import httpx

from .exceptions import LLMError

_ACTIVE_STATUSES = frozenset({"reserved", "sent", "streaming"})
_COUNTED_STATUSES = frozenset(
    {
        "sent",
        "success",
        "completed",
        "failed",
        "cancelled_after_send",
        "usage_unknown",
        "streaming",
        "reserved",
    }
)


class ModelBudgetExceeded(LLMError):
    """A model request was rejected before it reached the network."""

    error_code = "model_budget_exhausted"
    retryable = False

    def __init__(
        self,
        message: str,
        *,
        reason: str,
        limit: int,
        used: int,
        service_type: str,
    ) -> None:
        super().__init__(message)
        self.reason = reason
        self.limit = limit
        self.used = used
        self.service_type = service_type


def budget_exceeded_from(exc: BaseException) -> ModelBudgetExceeded | None:
    """Recover a budget rejection even after an SDK wraps transport errors."""
    current: BaseException | None = exc
    seen: set[int] = set()
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        if isinstance(current, ModelBudgetExceeded):
            return current
        current = current.__cause__ or current.__context__
    return None


@dataclass(frozen=True, slots=True)
class BudgetConfig:
    enabled: bool = False
    llm_max_calls: int | None = None
    embedding_max_calls: int | None = None
    task_max_calls: int | None = None
    session_max_calls: int | None = None
    global_max_calls: int | None = 10_000
    test_run_max_calls: int | None = None
    live_max_calls: int | None = 0
    live_enabled: bool = False
    test_mode: bool = False
    reservation_ttl_seconds: int = 300


@dataclass(frozen=True, slots=True)
class ModelCallContext:
    request_id: str
    owner_id: str = "admin"
    user_id: str = ""
    session_id: str = ""
    turn_id: str = ""
    task_id: str = ""
    parent_request_id: str = ""
    provider_id: str = ""
    model_id: str = ""
    service_type: str = "llm"
    source: str = ""
    background: bool = False
    retry: bool = False
    fallback: bool = False
    test_mode: bool = False


@dataclass(slots=True)
class RequestSpan:
    context: ModelCallContext
    attempt_ids: list[str] = field(default_factory=list)
    last_request_id: str = ""


@dataclass(frozen=True, slots=True)
class Reservation:
    request_id: str
    context: ModelCallContext
    reserved_at: float


_current_context: ContextVar[ModelCallContext | None] = ContextVar(
    "model_budget_context", default=None
)
_current_span: ContextVar[RequestSpan | None] = ContextVar(
    "model_budget_span", default=None
)


def budget_path() -> Path:
    """The existing account usage database, extended with request events."""
    from .usage_ledger import ledger_path

    return ledger_path()


def load_budget_config() -> BudgetConfig:
    from deeptutor.services.config.runtime_settings import (
        get_runtime_settings_service,
        load_model_budget_settings,
    )

    raw = load_model_budget_settings()
    return BudgetConfig(
        enabled=bool(raw["enabled"]),
        llm_max_calls=raw.get("llm_max_calls"),
        embedding_max_calls=raw.get("embedding_max_calls"),
        task_max_calls=raw.get("task_max_calls"),
        session_max_calls=raw.get("session_max_calls"),
        global_max_calls=raw.get("global_max_calls"),
        test_run_max_calls=raw.get("test_run_max_calls"),
        live_max_calls=raw.get("live_max_calls"),
        live_enabled=bool(raw.get("live_enabled")),
        test_mode=bool(raw.get("test_mode")),
        reservation_ttl_seconds=int(raw.get("reservation_ttl_seconds") or 300),
    )


def _current_owner() -> tuple[str, str]:
    try:
        from deeptutor.multi_user.context import get_current_user_or_none

        user = get_current_user_or_none()
        if user is not None:
            return str(user.id or "anonymous"), str(user.id or "")
    except Exception:
        pass
    return "admin", ""


def build_model_call_context(
    *,
    provider_id: str = "",
    model_id: str = "",
    service_type: str = "llm",
    source: str = "",
    retry: bool = False,
    fallback: bool = False,
    test_mode: bool | None = None,
    parent_request_id: str = "",
) -> ModelCallContext:
    """Create a server-owned context from the current turn scope."""
    owner_id, user_id = _current_owner()
    session_id = turn_id = task_id = ""
    background = True
    try:
        from .metrics import current_usage

        usage = current_usage.get()
        if usage is not None:
            session_id = str(usage.session_id or "")
            turn_id = str(usage.turn_id or "")
            task_id = str(getattr(usage, "task_id", "") or turn_id)
            source = source or str(usage.source or "")
            owner_id = str(getattr(usage, "owner_id", "") or owner_id)
            user_id = str(getattr(usage, "user_id", "") or user_id)
            background = bool(getattr(usage, "background", False))
    except Exception:
        pass
    configured = load_budget_config()
    effective_test_mode = (
        configured.test_mode
        if test_mode is None
        else bool(test_mode)
    ) or os.getenv("DEEPTUTOR_MODEL_BUDGET_TEST_MODE", "").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    return ModelCallContext(
        request_id=f"mreq_{uuid.uuid4().hex}",
        owner_id=owner_id or "anonymous",
        user_id=user_id,
        session_id=session_id,
        turn_id=turn_id,
        task_id=task_id or turn_id,
        parent_request_id=parent_request_id,
        provider_id=provider_id,
        model_id=model_id,
        service_type=(service_type or "llm").strip().lower(),
        source=source,
        background=background,
        retry=retry,
        fallback=fallback,
        test_mode=effective_test_mode,
    )


def current_model_call_context() -> ModelCallContext | None:
    return _current_context.get()


def current_request_span() -> RequestSpan | None:
    return _current_span.get()


@contextmanager
def model_call_scope(
    *,
    provider_id: str = "",
    model_id: str = "",
    service_type: str = "llm",
    source: str = "",
    retry: bool = False,
    fallback: bool = False,
    test_mode: bool | None = None,
) -> Iterator[RequestSpan]:
    """Bind one logical model call; nested wrappers reuse the same span."""
    existing = _current_span.get()
    if existing is not None:
        if fallback and not existing.context.fallback:
            existing.context = replace(existing.context, fallback=True)
        if retry and not existing.context.retry:
            existing.context = replace(existing.context, retry=True)
        yield existing
        return

    context = build_model_call_context(
        provider_id=provider_id,
        model_id=model_id,
        service_type=service_type,
        source=source,
        retry=retry,
        fallback=fallback,
        test_mode=test_mode,
    )
    span = RequestSpan(context=context)
    context_token = _current_context.set(context)
    span_token = _current_span.set(span)
    try:
        yield span
    finally:
        _current_span.reset(span_token)
        _current_context.reset(context_token)


def mark_span_retry(*, fallback: bool = False) -> None:
    span = _current_span.get()
    if span is None:
        return
    span.context = replace(
        span.context,
        retry=True,
        fallback=span.context.fallback or fallback,
    )
    _current_context.set(span.context)


def _ensure_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """CREATE TABLE IF NOT EXISTS model_request_events (
            request_id TEXT PRIMARY KEY,
            logical_request_id TEXT NOT NULL,
            parent_request_id TEXT NOT NULL,
            reserved_at REAL NOT NULL,
            sent_at REAL,
            finished_at REAL,
            owner_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            session_id TEXT NOT NULL,
            turn_id TEXT NOT NULL,
            task_id TEXT NOT NULL,
            provider_id TEXT NOT NULL,
            model_id TEXT NOT NULL,
            service_type TEXT NOT NULL,
            source TEXT NOT NULL,
            background INTEGER NOT NULL,
            retry INTEGER NOT NULL,
            fallback INTEGER NOT NULL,
            test_mode INTEGER NOT NULL,
            status TEXT NOT NULL,
            http_status INTEGER,
            rejection_reason TEXT,
            error_code TEXT,
            prompt_tokens INTEGER,
            completion_tokens INTEGER,
            total_tokens INTEGER,
            cache_read_input_tokens INTEGER,
            cache_creation_input_tokens INTEGER,
            reasoning_tokens INTEGER,
            duration_seconds REAL,
            usage_source TEXT,
            estimated INTEGER
        )"""
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_model_requests_time "
        "ON model_request_events(reserved_at)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_model_requests_scope "
        "ON model_request_events(owner_id, session_id, task_id, service_type, status)"
    )


def _connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=30, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=30000")
    return conn


def _limit_for(
    config: BudgetConfig,
    context: ModelCallContext,
) -> tuple[str, int | None]:
    service_limit = (
        config.embedding_max_calls
        if context.service_type == "embedding"
        else config.llm_max_calls
    )
    checks: list[tuple[str, int | None]] = [
        ("service", service_limit),
        ("task", config.task_max_calls),
        ("session", config.session_max_calls),
        ("global", config.global_max_calls),
        (
            "test_run",
            config.test_run_max_calls if context.test_mode else None,
        ),
        (
            "live",
            config.live_max_calls if not context.test_mode else None,
        ),
    ]
    # The returned limit is used only to explain the first exhausted scope.
    for name, value in checks:
        if value is not None:
            return name, value
    return "global", None


def _count_sql(scope: str, context: ModelCallContext) -> tuple[str, tuple[Any, ...]]:
    placeholders = ",".join("?" for _ in _COUNTED_STATUSES)
    base = (
        "SELECT COUNT(*) FROM model_request_events "
        f"WHERE status IN ({placeholders})"
    )
    args: list[Any] = list(_COUNTED_STATUSES)
    clauses: list[str] = []
    if scope != "global":
        clauses.append("owner_id = ?")
        args.append(context.owner_id)
    if scope == "service":
        clauses.append("service_type = ?")
        args.append(context.service_type)
    elif scope == "task":
        if not context.task_id:
            return base + " AND 0", tuple(args)
        clauses.append("task_id = ?")
        args.append(context.task_id)
    elif scope == "session":
        if not context.session_id:
            return base + " AND 0", tuple(args)
        clauses.append("session_id = ?")
        args.append(context.session_id)
    elif scope == "test_run":
        clauses.append("test_mode = 1")
    elif scope == "global":
        pass
    elif scope == "live":
        clauses.append("test_mode = 0")
    return base + (" AND " + " AND ".join(clauses) if clauses else ""), tuple(args)


def _count_requested_scope(
    conn: sqlite3.Connection,
    scope: str,
    context: ModelCallContext,
) -> int:
    sql, args = _count_sql(scope, context)
    return int(conn.execute(sql, args).fetchone()[0])


def _record_rejection(
    conn: sqlite3.Connection,
    context: ModelCallContext,
    *,
    reason: str,
    now: float,
) -> None:
    row = _event_values(context, now)
    row.update(
        {
            "status": "rejected",
            "rejection_reason": reason,
            "error_code": ModelBudgetExceeded.error_code,
        }
    )
    _insert_event(conn, row)


def _event_values(context: ModelCallContext, now: float) -> dict[str, Any]:
    return {
        "request_id": context.request_id,
        "logical_request_id": context.request_id,
        "parent_request_id": context.parent_request_id,
        "reserved_at": now,
        "sent_at": None,
        "finished_at": None,
        "owner_id": context.owner_id,
        "user_id": context.user_id,
        "session_id": context.session_id,
        "turn_id": context.turn_id,
        "task_id": context.task_id,
        "provider_id": context.provider_id,
        "model_id": context.model_id,
        "service_type": context.service_type,
        "source": context.source,
        "background": int(context.background),
        "retry": int(context.retry),
        "fallback": int(context.fallback),
        "test_mode": int(context.test_mode),
        "status": "reserved",
        "http_status": None,
        "rejection_reason": None,
        "error_code": None,
        "prompt_tokens": None,
        "completion_tokens": None,
        "total_tokens": None,
        "cache_read_input_tokens": None,
        "cache_creation_input_tokens": None,
        "reasoning_tokens": None,
        "duration_seconds": None,
        "usage_source": None,
        "estimated": None,
    }


def _insert_event(conn: sqlite3.Connection, values: dict[str, Any]) -> None:
    columns = list(values)
    conn.execute(
        f"INSERT INTO model_request_events ({','.join(columns)}) "
        f"VALUES ({','.join('?' for _ in columns)})",
        tuple(values[column] for column in columns),
    )


def reserve_request(
    *,
    context: ModelCallContext | None = None,
    span: RequestSpan | None = None,
    meter: Any = None,
) -> Reservation:
    """Atomically reserve one network attempt before the transport sends it."""
    active_span = span or _current_span.get()
    base_context = (
        context
        or (active_span.context if active_span is not None else None)
        or _current_context.get()
        or build_model_call_context()
    )
    config = load_budget_config()
    if not config.enabled:
        request_id = f"mreq_{uuid.uuid4().hex}"
        return Reservation(request_id, replace(base_context, request_id=request_id), time.time())
    if not base_context.test_mode and not config.live_enabled:
        config = replace(config, live_max_calls=0)

    attempt_context = replace(base_context, request_id=f"mreq_{uuid.uuid4().hex}")
    now = time.time()
    path = budget_path()
    conn = _connect(path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        _ensure_db(conn)
        # A crashed process must not hold a slot forever.
        expiry = now - config.reservation_ttl_seconds
        conn.execute(
            """UPDATE model_request_events
               SET status = 'cancelled_before_send', finished_at = ?,
                   error_code = 'reservation_expired'
               WHERE status = 'reserved' AND reserved_at < ?""",
            (now, expiry),
        )
        checks = [
            ("service", config.embedding_max_calls if base_context.service_type == "embedding" else config.llm_max_calls),
            ("task", config.task_max_calls),
            ("session", config.session_max_calls),
            ("global", config.global_max_calls),
            ("test_run", config.test_run_max_calls if base_context.test_mode else None),
            ("live", config.live_max_calls if not base_context.test_mode else None),
        ]
        for scope, limit in checks:
            if limit is None:
                continue
            used = _count_requested_scope(conn, scope, base_context)
            if used >= limit:
                reason = f"{scope}_budget_exhausted"
                _record_rejection(conn, attempt_context, reason=reason, now=now)
                conn.execute("COMMIT")
                raise ModelBudgetExceeded(
                    (
                        f"Model request budget exhausted ({scope}: {used}/{limit} "
                        f"{base_context.service_type} calls)."
                    ),
                    reason=reason,
                    limit=limit,
                    used=used,
                    service_type=base_context.service_type,
                )
        values = _event_values(attempt_context, now)
        values["status"] = "reserved"
        _insert_event(conn, values)
        conn.execute("COMMIT")
    except ModelBudgetExceeded:
        raise
    except BaseException:
        with suppress(Exception):
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()

    if active_span is not None:
        active_span.attempt_ids.append(attempt_context.request_id)
        active_span.last_request_id = attempt_context.request_id
    if meter is not None:
        meter.budget_request_ids = list(active_span.attempt_ids if active_span else [attempt_context.request_id])
    return Reservation(attempt_context.request_id, attempt_context, now)


def update_request(
    request_id: str,
    *,
    status: str | None = None,
    http_status: int | None = None,
    error_code: str | None = None,
    finished: bool = False,
) -> None:
    if not request_id:
        return
    path = budget_path()
    if not path.exists():
        return
    now = time.time()
    updates = ["status = COALESCE(?, status)"]
    values: list[Any] = [status]
    if http_status is not None:
        updates.append("http_status = ?")
        values.append(http_status)
    if error_code is not None:
        updates.append("error_code = ?")
        values.append(error_code)
    if finished:
        updates.append("finished_at = ?")
        values.append(now)
    values.append(request_id)
    conn = _connect(path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        _ensure_db(conn)
        conn.execute(
            f"UPDATE model_request_events SET {', '.join(updates)} WHERE request_id = ?",
            tuple(values),
        )
        conn.execute("COMMIT")
    except BaseException:
        with suppress(Exception):
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()


def mark_request_sent(request_id: str) -> None:
    path = budget_path()
    if not path.exists():
        return
    conn = _connect(path)
    try:
        conn.execute(
            """UPDATE model_request_events
               SET status = 'sent', sent_at = COALESCE(sent_at, ?)
               WHERE request_id = ?""",
            (time.time(), request_id),
        )
    finally:
        conn.close()


def cancel_request(
    request_id: str,
    *,
    sent: bool = False,
    reason: str = "cancelled",
) -> None:
    update_request(
        request_id,
        status="cancelled_after_send" if sent else "cancelled_before_send",
        error_code=reason,
        finished=True,
    )


def settle_usage(
    request_id: str,
    record: dict[str, Any],
    *,
    status: str = "success",
) -> None:
    """Attach provider usage to the final attempt without duplicating it."""
    if not request_id:
        return
    path = budget_path()
    if not path.exists():
        return
    usage_known = any(
        record.get(key) is not None
        for key in ("prompt_tokens", "completion_tokens", "total_tokens")
    ) and not bool(record.get("estimated"))
    if status in {"completed", "success", "sent"}:
        resolved_status = "success" if usage_known else "usage_unknown"
    else:
        resolved_status = status
    conn = _connect(path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        _ensure_db(conn)
        conn.execute(
            """UPDATE model_request_events SET
               status = ?, finished_at = COALESCE(finished_at, ?),
               prompt_tokens = COALESCE(?, prompt_tokens),
               completion_tokens = COALESCE(?, completion_tokens),
               total_tokens = COALESCE(?, total_tokens),
               cache_read_input_tokens = COALESCE(?, cache_read_input_tokens),
               cache_creation_input_tokens = COALESCE(?, cache_creation_input_tokens),
               reasoning_tokens = COALESCE(?, reasoning_tokens),
               duration_seconds = COALESCE(?, duration_seconds),
               usage_source = COALESCE(?, usage_source),
               estimated = COALESCE(?, estimated)
               WHERE request_id = ?""",
            (
                resolved_status,
                time.time(),
                record.get("prompt_tokens"),
                record.get("completion_tokens"),
                record.get("total_tokens"),
                record.get("cache_read_input_tokens"),
                record.get("cache_creation_input_tokens"),
                record.get("reasoning_tokens"),
                record.get("duration_seconds"),
                record.get("usage_source") or ("estimated" if record.get("estimated") else "provider"),
                int(bool(record.get("estimated"))),
                request_id,
            ),
        )
        conn.execute("COMMIT")
    except BaseException:
        with suppress(Exception):
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()


def request_records(
    start_at: float = 0,
    end_at: float = 9_999_999_999,
    *,
    path: Path | None = None,
) -> list[dict[str, Any]]:
    path = path or budget_path()
    if not path.exists():
        return []
    conn = _connect(path)
    try:
        _ensure_db(conn)
        rows = conn.execute(
            """SELECT * FROM model_request_events
               WHERE reserved_at >= ? AND reserved_at < ?
               ORDER BY reserved_at, request_id""",
            (start_at, end_at),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def budget_status(
    *,
    context: ModelCallContext | None = None,
) -> dict[str, Any]:
    context = context or build_model_call_context()
    config = load_budget_config()
    path = budget_path()
    scopes: dict[str, Any] = {}
    if path.exists():
        conn = _connect(path)
        try:
            _ensure_db(conn)
            for scope, limit in (
                (
                    "llm",
                    config.llm_max_calls,
                ),
                (
                    "embedding",
                    config.embedding_max_calls,
                ),
                ("task", config.task_max_calls),
                ("session", config.session_max_calls),
                ("global", config.global_max_calls),
                (
                    "test_run",
                    config.test_run_max_calls if context.test_mode else None,
                ),
                (
                    "live",
                    config.live_max_calls if not context.test_mode else None,
                ),
            ):
                count_scope = "service" if scope in {"llm", "embedding"} else scope
                scoped_context = (
                    replace(context, service_type=scope)
                    if scope in {"llm", "embedding"}
                    else context
                )
                used = _count_requested_scope(conn, count_scope, scoped_context)
                scopes[scope] = {
                    "limit": limit,
                    "used": used,
                    "remaining": None if limit is None else max(0, limit - used),
                    "exhausted": limit is not None and used >= limit,
                }
        finally:
            conn.close()
    else:
        for scope in ("llm", "embedding", "task", "session", "global", "test_run", "live"):
            scopes[scope] = {
                "limit": None,
                "used": 0,
                "remaining": None,
                "exhausted": False,
            }
    return {
        "enabled": config.enabled,
        "test_mode": context.test_mode,
        "live_enabled": config.live_enabled,
        "scope": {
            "owner_id": context.owner_id,
            "session_id": context.session_id,
            "task_id": context.task_id,
        },
        "scopes": scopes,
    }


def _governed_request_sync(
    request: httpx.Request,
    send: Any,
    *,
    span: RequestSpan | None,
) -> httpx.Response:
    reservation = reserve_request(span=span)
    try:
        mark_request_sent(reservation.request_id)
        response = send(request)
        update_request(
            reservation.request_id,
            status="success" if response.status_code < 400 else "failed",
            http_status=response.status_code,
            error_code=None if response.status_code < 400 else f"http_{response.status_code}",
            finished=True,
        )
        return response
    except BaseException as exc:
        cancel_request(
            reservation.request_id,
            sent=True,
            reason=type(exc).__name__,
        )
        raise


class GovernedAsyncTransport(httpx.AsyncBaseTransport):
    """Count every real HTTP send made by SDK and raw-httpx clients."""

    def __init__(self, transport: httpx.AsyncBaseTransport) -> None:
        self._transport = transport

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        context = _current_context.get()
        if context is None or request.method.upper() == "GET":
            return await self._transport.handle_async_request(request)
        reservation = reserve_request()
        try:
            mark_request_sent(reservation.request_id)
            response = await self._transport.handle_async_request(request)
            update_request(
                reservation.request_id,
                status="success" if response.status_code < 400 else "failed",
                http_status=response.status_code,
                error_code=(
                    None if response.status_code < 400 else f"http_{response.status_code}"
                ),
                finished=True,
            )
            return response
        except BaseException as exc:
            cancel_request(
                reservation.request_id,
                sent=True,
                reason=type(exc).__name__,
            )
            raise

    async def aclose(self) -> None:
        await self._transport.aclose()


def governed_async_client(
    *,
    timeout: Any = None,
    verify: bool | Any = True,
    **kwargs: Any,
) -> httpx.AsyncClient:
    client = httpx.AsyncClient(timeout=timeout, verify=verify, **kwargs)
    transport = getattr(client, "_transport", None)
    if transport is not None and not isinstance(transport, GovernedAsyncTransport):
        client._transport = GovernedAsyncTransport(transport)
    return client


def governed_openai_http_client_kwargs(
    *,
    disable_ssl_verify: bool = False,
    **kwargs: Any,
) -> dict[str, Any]:
    return {
        "http_client": governed_async_client(
            verify=not disable_ssl_verify,
            **kwargs,
        )
    }


async def governed_external_call(
    call: Any,
    *,
    provider_id: str,
    model_id: str,
    service_type: str = "llm",
    source: str = "external-runtime",
) -> Any:
    """Guard a provider SDK/subprocess whose internal sends are opaque.

    This counts the one observable invocation. Providers with native transports
    use ``GovernedAsyncTransport`` instead and get one reservation per send.
    """
    with model_call_scope(
        provider_id=provider_id,
        model_id=model_id,
        service_type=service_type,
        source=source,
    ):
        reservation = reserve_request()
        try:
            mark_request_sent(reservation.request_id)
            result = await call()
            update_request(reservation.request_id, status="success", finished=True)
            return result
        except BaseException as exc:
            cancel_request(
                reservation.request_id,
                sent=True,
                reason=type(exc).__name__,
            )
            raise


@asynccontextmanager
async def governed_external_context(
    factory: Any,
    *,
    provider_id: str,
    model_id: str,
    service_type: str = "llm",
    source: str = "external-runtime",
):
    """Guard an SDK context manager whose HTTP stack cannot be injected."""
    with model_call_scope(
        provider_id=provider_id,
        model_id=model_id,
        service_type=service_type,
        source=source,
    ):
        reservation = reserve_request()
        try:
            mark_request_sent(reservation.request_id)
            async with factory() as value:
                yield value
            update_request(reservation.request_id, status="success", finished=True)
        except BaseException as exc:
            cancel_request(
                reservation.request_id,
                sent=True,
                reason=type(exc).__name__,
            )
            raise


__all__ = [
    "BudgetConfig",
    "GovernedAsyncTransport",
    "ModelBudgetExceeded",
    "ModelCallContext",
    "RequestSpan",
    "budget_path",
    "budget_exceeded_from",
    "budget_status",
    "build_model_call_context",
    "cancel_request",
    "current_model_call_context",
    "current_request_span",
    "governed_async_client",
    "governed_external_call",
    "governed_external_context",
    "governed_openai_http_client_kwargs",
    "load_budget_config",
    "mark_request_sent",
    "mark_span_retry",
    "model_call_scope",
    "request_records",
    "reserve_request",
    "settle_usage",
    "update_request",
]
