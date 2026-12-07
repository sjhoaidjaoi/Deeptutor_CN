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
from enum import Enum
import os
from pathlib import Path
import sqlite3
import time
from typing import Any, Iterator
from urllib.parse import urlsplit
import uuid

import httpx

from .exceptions import LLMError

class ModelRuntimeMode(str, Enum):
    NORMAL = "normal"
    OFFLINE_TEST = "offline_test"
    LIVE_TEST = "live_test"


_TRUE_VALUES = frozenset({"1", "true", "yes", "on"})
_MODE_ALIASES = {
    "normal": ModelRuntimeMode.NORMAL,
    "prod": ModelRuntimeMode.NORMAL,
    "production": ModelRuntimeMode.NORMAL,
    "offline": ModelRuntimeMode.OFFLINE_TEST,
    "offline_test": ModelRuntimeMode.OFFLINE_TEST,
    "test": ModelRuntimeMode.OFFLINE_TEST,
    "live": ModelRuntimeMode.LIVE_TEST,
    "live_test": ModelRuntimeMode.LIVE_TEST,
}
_METADATA_GET_SUFFIXES = ("/models",)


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


class ModelBudgetReservationError(LLMError):
    """A reservation no longer authorizes a network send."""

    error_code = "model_budget_reservation_invalid"
    retryable = False

    def __init__(self, request_id: str, *, reason: str) -> None:
        super().__init__(
            f"Model request reservation {request_id or '(missing)'} cannot be "
            f"used for sending: {reason}.",
            details={"reason": reason, "request_id": request_id},
        )
        self.reason = reason
        self.request_id = request_id


class ModelBudgetContextMissing(LLMError):
    """A governed model send was attempted outside a server-owned call scope."""

    error_code = "model_budget_context_missing"
    retryable = False

    def __init__(self, message: str = "A governed model request has no call context.") -> None:
        super().__init__(message)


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
    logical_request_id: str = ""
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
    runtime_mode: str = ModelRuntimeMode.NORMAL.value
    test_run_id: str = ""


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
    tracked: bool = True


@dataclass(frozen=True, slots=True)
class SendAuthorization:
    request_id: str
    authorized: bool
    tracked: bool
    reason: str = ""


_current_context: ContextVar[ModelCallContext | None] = ContextVar(
    "model_budget_context", default=None
)
_current_span: ContextVar[RequestSpan | None] = ContextVar(
    "model_budget_span", default=None
)
_current_test_run_id: ContextVar[str] = ContextVar(
    "model_budget_test_run_id", default=""
)


def model_runtime_mode() -> ModelRuntimeMode:
    """Resolve the execution mode from trusted process configuration."""
    raw = os.getenv("DEEPTUTOR_MODEL_RUNTIME_MODE", "").strip().lower()
    mode = _MODE_ALIASES.get(raw, ModelRuntimeMode.NORMAL)
    if mode is ModelRuntimeMode.NORMAL and os.getenv(
        "DEEPTUTOR_MODEL_BUDGET_TEST_MODE", ""
    ).strip().lower() in _TRUE_VALUES:
        # Compatibility for pre-R1 runners. The setting is never read from the
        # user profile or a request payload.
        return ModelRuntimeMode.OFFLINE_TEST
    return mode


def live_test_authorized() -> bool:
    return (
        model_runtime_mode() is ModelRuntimeMode.LIVE_TEST
        and os.getenv("DEEPTUTOR_MODEL_LIVE_TEST_AUTHORIZED", "").strip().lower()
        in _TRUE_VALUES
    )


def current_test_run_id() -> str:
    return (
        _current_test_run_id.get()
        or os.getenv("DEEPTUTOR_MODEL_TEST_RUN_ID", "").strip()
    )


@contextmanager
def model_test_run_scope(run_id: str) -> Iterator[str]:
    """Scope model-call accounting to one independent test batch."""
    token = _current_test_run_id.set(str(run_id or "").strip())
    try:
        yield _current_test_run_id.get()
    finally:
        _current_test_run_id.reset(token)


def is_local_model_target(url: str | httpx.URL) -> bool:
    """Whether a model URL is an isolated loopback test target."""
    parsed = urlsplit(str(url))
    host = (parsed.hostname or "").strip().lower().rstrip(".")
    if not host:
        return False
    if host == "localhost" or host.endswith(".localhost"):
        return True
    try:
        import ipaddress

        address = ipaddress.ip_address(host)
    except ValueError:
        return False
    return address.is_loopback


def _is_exempt_metadata_request(request: httpx.Request) -> bool:
    """Only model/metrics discovery GETs are exempt from call accounting."""
    method = request.method.upper()
    if method not in {"GET", "HEAD"}:
        return False
    path = request.url.path.rstrip("/").lower()
    return any(path.endswith(suffix) for suffix in _METADATA_GET_SUFFIXES)


def budget_path() -> Path:
    """The existing account usage database, extended with request events."""
    from .usage_ledger import ledger_path

    return ledger_path()


def load_budget_config() -> BudgetConfig:
    from deeptutor.services.config.runtime_settings import load_model_budget_settings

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
    runtime_mode = model_runtime_mode()
    if test_mode is True and runtime_mode is ModelRuntimeMode.NORMAL:
        # Internal test helpers may opt into isolation, but the public settings
        # API and ordinary clients never reach this argument.
        runtime_mode = ModelRuntimeMode.OFFLINE_TEST
    logical_request_id = f"mreq_{uuid.uuid4().hex}"
    return ModelCallContext(
        request_id=logical_request_id,
        logical_request_id=logical_request_id,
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
        test_mode=runtime_mode is not ModelRuntimeMode.NORMAL,
        runtime_mode=runtime_mode.value,
        test_run_id=current_test_run_id(),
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
    """Bind one logical model call, creating a child for a different service."""
    existing = _current_span.get()
    if existing is not None:
        same_service = existing.context.service_type == (
            service_type or existing.context.service_type
        )
        provider_matches = (
            not provider_id or provider_id == existing.context.provider_id
        )
        model_matches = not model_id or model_id == existing.context.model_id
        if same_service and provider_matches and model_matches:
            if fallback and not existing.context.fallback:
                existing.context = replace(existing.context, fallback=True)
            if retry and not existing.context.retry:
                existing.context = replace(existing.context, retry=True)
            if source and source != existing.context.source:
                existing.context = replace(existing.context, source=source)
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
        parent_request_id=(
            existing.context.logical_request_id
            or existing.context.request_id
            if existing is not None
            else ""
        ),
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
            runtime_mode TEXT NOT NULL DEFAULT 'normal',
            test_run_id TEXT NOT NULL DEFAULT '',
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
            estimated_prompt_tokens INTEGER,
            estimated_completion_tokens INTEGER,
            estimated_total_tokens INTEGER,
            duration_seconds REAL,
            usage_source TEXT,
            estimated INTEGER
        )"""
    )
    existing = {
        str(row[1]) for row in conn.execute("PRAGMA table_info(model_request_events)")
    }
    for column, ddl in (
        ("logical_request_id", "TEXT"),
        ("runtime_mode", "TEXT NOT NULL DEFAULT 'normal'"),
        ("test_run_id", "TEXT NOT NULL DEFAULT ''"),
        ("estimated_prompt_tokens", "INTEGER"),
        ("estimated_completion_tokens", "INTEGER"),
        ("estimated_total_tokens", "INTEGER"),
    ):
        if column not in existing:
            conn.execute(
                f"ALTER TABLE model_request_events ADD COLUMN {column} {ddl}"  # nosec B608
            )
    conn.execute(
        "UPDATE model_request_events "
        "SET logical_request_id = request_id "
        "WHERE logical_request_id IS NULL OR logical_request_id = ''"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_model_requests_time "
        "ON model_request_events(reserved_at)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_model_requests_scope "
        "ON model_request_events(owner_id, session_id, task_id, service_type, status)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_model_requests_run "
        "ON model_request_events(test_run_id, sent_at, status)"
    )


def _connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=30, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=30000")
    # Concurrent first-use processes can briefly contend for the one-time WAL
    # conversion. The busy timeout protects normal transactions; WAL is an
    # optimization and must not turn a valid request into a hard failure.
    with suppress(sqlite3.OperationalError):
        conn.execute("PRAGMA journal_mode=WAL")
    return conn


def _count_sql(scope: str, context: ModelCallContext) -> tuple[str, tuple[Any, ...]]:
    # `sent_at` is immutable evidence that bytes may have crossed the wire.
    # Status is mutable business metadata and must never decide consumption.
    # An active reservation continues to hold capacity until it is sent,
    # cancelled, or reclaimed after expiry.
    base = (
        "SELECT COUNT(*) FROM model_request_events "
        "WHERE (sent_at IS NOT NULL OR status = 'reserved')"
    )
    args: list[Any] = []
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
        if not context.test_run_id:
            return base + " AND 0", tuple(args)
        clauses.append("test_run_id = ?")
        args.append(context.test_run_id)
    elif scope == "global":
        pass
    elif scope == "live":
        clauses.append("runtime_mode = ?")
        args.append(ModelRuntimeMode.LIVE_TEST.value)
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
        "logical_request_id": context.logical_request_id or context.request_id,
        "parent_request_id": (
            context.parent_request_id
            or context.logical_request_id
            or context.request_id
        ),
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
        "runtime_mode": context.runtime_mode,
        "test_run_id": context.test_run_id,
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
        "estimated_prompt_tokens": None,
        "estimated_completion_tokens": None,
        "estimated_total_tokens": None,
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


def _enforce_live_test_policy(config: BudgetConfig) -> None:
    mode = model_runtime_mode()
    if mode is not ModelRuntimeMode.LIVE_TEST:
        return
    if not live_test_authorized():
        raise ModelBudgetExceeded(
            "LIVE_TEST model calls require explicit server-side authorization.",
            reason="live_test_not_authorized",
            limit=int(config.live_max_calls or 0),
            used=0,
            service_type="llm",
        )
    if config.live_max_calls is None:
        raise ModelBudgetExceeded(
            "LIVE_TEST requires a finite non-zero live_max_calls limit.",
            reason="live_test_budget_required",
            limit=0,
            used=0,
            service_type="llm",
        )


def _reclaim_expired(
    conn: sqlite3.Connection,
    *,
    now: float,
    ttl_seconds: int,
) -> None:
    conn.execute(
        """UPDATE model_request_events
           SET status = 'cancelled_before_send', finished_at = ?,
               error_code = 'reservation_expired'
           WHERE status = 'reserved'
             AND sent_at IS NULL
             AND reserved_at < ?""",
        (now, now - ttl_seconds),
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
    mode = ModelRuntimeMode(base_context.runtime_mode)
    _enforce_live_test_policy(config)
    tracking_enabled = config.enabled or mode is ModelRuntimeMode.LIVE_TEST
    if not tracking_enabled:
        request_id = f"mreq_{uuid.uuid4().hex}"
        return Reservation(
            request_id,
            replace(
                base_context,
                request_id=request_id,
                logical_request_id=base_context.logical_request_id
                or base_context.request_id,
            ),
            time.time(),
            tracked=False,
        )

    attempt_context = replace(
        base_context,
        request_id=f"mreq_{uuid.uuid4().hex}",
        logical_request_id=base_context.logical_request_id or base_context.request_id,
        parent_request_id=(
            base_context.parent_request_id
            or base_context.logical_request_id
            or base_context.request_id
        ),
        runtime_mode=mode.value,
        test_mode=mode is not ModelRuntimeMode.NORMAL,
        test_run_id=base_context.test_run_id or current_test_run_id(),
    )
    now = time.time()
    path = budget_path()
    conn = _connect(path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        _ensure_db(conn)
        _reclaim_expired(
            conn,
            now=now,
            ttl_seconds=config.reservation_ttl_seconds,
        )
        checks = [
            (
                "service",
                config.embedding_max_calls
                if base_context.service_type == "embedding"
                else config.llm_max_calls,
            ),
            ("task", config.task_max_calls),
            ("session", config.session_max_calls),
            ("global", config.global_max_calls),
            (
                "test_run",
                config.test_run_max_calls if attempt_context.test_run_id else None,
            ),
            (
                "live",
                config.live_max_calls
                if mode is ModelRuntimeMode.LIVE_TEST
                else None,
            ),
        ]
        for scope, limit in checks:
            if limit is None:
                continue
            used = _count_requested_scope(conn, scope, attempt_context)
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
        meter.budget_request_ids = list(
            active_span.attempt_ids
            if active_span
            else [attempt_context.request_id]
        )
    return Reservation(attempt_context.request_id, attempt_context, now, tracked=True)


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


def mark_request_sent(
    request_id: str,
    *,
    tracked: bool | None = None,
) -> SendAuthorization:
    """Atomically convert one live reservation into immutable send evidence.

    The update is conditional on the row still being ``reserved``, unsent and
    unexpired. A caller must not perform the network operation unless this
    function returns an authorized result.
    """
    if not request_id:
        raise ModelBudgetReservationError("", reason="missing_request_id")
    config = load_budget_config()
    mode = model_runtime_mode()
    _enforce_live_test_policy(config)
    tracking_enabled = (
        config.enabled or mode is ModelRuntimeMode.LIVE_TEST
        if tracked is None
        else tracked
    )
    if not tracking_enabled:
        return SendAuthorization(
            request_id=request_id,
            authorized=True,
            tracked=False,
            reason="budget_disabled",
        )
    path = budget_path()
    if not path.exists():
        raise ModelBudgetReservationError(request_id, reason="database_missing")
    now = time.time()
    conn = _connect(path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        _ensure_db(conn)
        row = conn.execute(
            """SELECT status, sent_at, reserved_at, error_code
               FROM model_request_events WHERE request_id = ?""",
            (request_id,),
        ).fetchone()
        if row is None:
            conn.execute("ROLLBACK")
            raise ModelBudgetReservationError(request_id, reason="reservation_missing")
        if row["sent_at"] is not None or row["status"] == "sent":
            conn.execute("ROLLBACK")
            raise ModelBudgetReservationError(request_id, reason="already_sent")
        if row["status"] != "reserved":
            reason = (
                "reservation_expired"
                if row["error_code"] == "reservation_expired"
                else (
                    "reservation_cancelled"
                    if row["status"] == "cancelled_before_send"
                    else f"illegal_status:{row['status']}"
                )
            )
            conn.execute("ROLLBACK")
            raise ModelBudgetReservationError(request_id, reason=reason)
        if float(row["reserved_at"]) < now - config.reservation_ttl_seconds:
            conn.execute(
                """UPDATE model_request_events
                   SET status = 'cancelled_before_send', finished_at = ?,
                       error_code = 'reservation_expired'
                   WHERE request_id = ? AND sent_at IS NULL""",
                (now, request_id),
            )
            conn.execute("COMMIT")
            raise ModelBudgetReservationError(request_id, reason="reservation_expired")
        cursor = conn.execute(
            """UPDATE model_request_events
               SET status = 'sent', sent_at = ?
               WHERE request_id = ? AND status = 'reserved'
                 AND sent_at IS NULL AND reserved_at >= ?""",
            (now, request_id, now - config.reservation_ttl_seconds),
        )
        if cursor.rowcount != 1:
            conn.execute("ROLLBACK")
            raise ModelBudgetReservationError(
                request_id,
                reason="authorization_conflict",
            )
        conn.execute("COMMIT")
    finally:
        conn.close()
    return SendAuthorization(
        request_id=request_id,
        authorized=True,
        tracked=True,
    )


def cancel_request(
    request_id: str,
    *,
    sent: bool = False,
    reason: str = "cancelled",
) -> None:
    if not request_id:
        return
    path = budget_path()
    if not path.exists():
        return
    now = time.time()
    conn = _connect(path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        _ensure_db(conn)
        conn.execute(
            """UPDATE model_request_events
               SET status = CASE
                       WHEN sent_at IS NOT NULL OR status = 'sent'
                       THEN 'cancelled_after_send'
                       ELSE 'cancelled_before_send'
                   END,
                   finished_at = COALESCE(finished_at, ?),
                   error_code = COALESCE(error_code, ?)
               WHERE request_id = ?
                 AND status NOT IN (
                     'success', 'usage_unknown', 'usage_estimated',
                     'cancelled_before_send', 'cancelled_after_send'
                 )""",
            (now, reason, request_id),
        )
        conn.execute("COMMIT")
    except BaseException:
        with suppress(Exception):
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()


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
    measured = any(
        record.get(key) is not None
        for key in ("prompt_tokens", "completion_tokens", "total_tokens")
    )
    estimated = bool(record.get("estimated")) and measured
    usage_known = measured and not estimated
    if status in {"completed", "success", "sent", "streaming"}:
        resolved_status = (
            "success"
            if usage_known
            else ("usage_estimated" if estimated else "usage_unknown")
        )
    else:
        resolved_status = status
    token_values = (
        (
            record.get("prompt_tokens"),
            record.get("completion_tokens"),
            record.get("total_tokens"),
        )
        if usage_known
        else (None, None, None)
    )
    estimated_values = (
        (
            record.get("prompt_tokens"),
            record.get("completion_tokens"),
            record.get("total_tokens"),
        )
        if estimated
        else (None, None, None)
    )
    usage_source = (
        "provider"
        if usage_known
        else ("estimated" if estimated else "unknown")
    )
    conn = _connect(path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        _ensure_db(conn)
        conn.execute(
            """UPDATE model_request_events SET
               status = CASE
                   WHEN ? = 'usage_unknown'
                        AND status IN ('success', 'usage_estimated')
                   THEN status
                   ELSE ?
               END,
               finished_at = COALESCE(finished_at, ?),
               prompt_tokens = CASE
                   WHEN ? = 1 AND prompt_tokens IS NULL THEN ?
                   ELSE prompt_tokens END,
               completion_tokens = CASE
                   WHEN ? = 1 AND completion_tokens IS NULL THEN ?
                   ELSE completion_tokens END,
               total_tokens = CASE
                   WHEN ? = 1 AND total_tokens IS NULL THEN ?
                   ELSE total_tokens END,
               estimated_prompt_tokens = CASE
                   WHEN ? = 1 AND COALESCE(usage_source, '') != 'provider'
                        AND estimated_prompt_tokens IS NULL THEN ?
                   ELSE estimated_prompt_tokens END,
               estimated_completion_tokens = CASE
                   WHEN ? = 1 AND COALESCE(usage_source, '') != 'provider'
                        AND estimated_completion_tokens IS NULL THEN ?
                   ELSE estimated_completion_tokens END,
               estimated_total_tokens = CASE
                   WHEN ? = 1 AND COALESCE(usage_source, '') != 'provider'
                        AND estimated_total_tokens IS NULL THEN ?
                   ELSE estimated_total_tokens END,
               cache_read_input_tokens = COALESCE(?, cache_read_input_tokens),
               cache_creation_input_tokens = COALESCE(?, cache_creation_input_tokens),
               reasoning_tokens = COALESCE(?, reasoning_tokens),
               duration_seconds = COALESCE(?, duration_seconds),
               usage_source = CASE
                   WHEN usage_source = 'provider' THEN 'provider'
                   WHEN ? = 'provider' THEN 'provider'
                   ELSE COALESCE(usage_source, ?)
               END,
               estimated = CASE
                   WHEN usage_source = 'provider' THEN 0
                   ELSE COALESCE(estimated, ?)
               END
               WHERE request_id = ?""",
            (
                resolved_status,
                resolved_status,
                time.time(),
                1 if usage_known else 0,
                token_values[0],
                1 if usage_known else 0,
                token_values[1],
                1 if usage_known else 0,
                token_values[2],
                1 if estimated else 0,
                estimated_values[0],
                1 if estimated else 0,
                estimated_values[1],
                1 if estimated else 0,
                estimated_values[2],
                record.get("cache_read_input_tokens"),
                record.get("cache_creation_input_tokens"),
                record.get("reasoning_tokens"),
                record.get("duration_seconds"),
                usage_source,
                usage_source,
                int(estimated),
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
    mode = ModelRuntimeMode(context.runtime_mode)
    authorized = live_test_authorized()
    path = budget_path()
    scopes: dict[str, Any] = {}
    limits = {
        "llm": config.llm_max_calls,
        "embedding": config.embedding_max_calls,
        "task": config.task_max_calls,
        "session": config.session_max_calls,
        "global": config.global_max_calls,
        "test_run": config.test_run_max_calls if context.test_run_id else None,
        "live": config.live_max_calls if mode is ModelRuntimeMode.LIVE_TEST else None,
    }
    usage_counts = {scope: 0 for scope in limits}
    if path.exists():
        conn = _connect(path)
        try:
            _ensure_db(conn)
            _reclaim_expired(
                conn,
                now=time.time(),
                ttl_seconds=config.reservation_ttl_seconds,
            )
            for scope in limits:
                count_scope = "service" if scope in {"llm", "embedding"} else scope
                scoped_context = (
                    replace(context, service_type=scope)
                    if scope in {"llm", "embedding"}
                    else context
                )
                usage_counts[scope] = _count_requested_scope(
                    conn,
                    count_scope,
                    scoped_context,
                )
        finally:
            conn.close()
    for scope, limit in limits.items():
        used = usage_counts[scope]
        enforced = (
            mode is ModelRuntimeMode.LIVE_TEST
            if scope == "live"
            else config.enabled
        )
        scopes[scope] = {
            "limit": limit,
            "used": used,
            "remaining": None if limit is None else max(0, limit - used),
            "exhausted": limit is not None and used >= limit,
            "enforced": enforced,
        }
    mode_blocked = False
    mode_reason = ""
    if mode is ModelRuntimeMode.LIVE_TEST:
        if not authorized:
            mode_blocked = True
            mode_reason = "live_test_not_authorized"
        elif config.live_max_calls is None:
            mode_blocked = True
            mode_reason = "live_test_budget_required"
    return {
        "enabled": config.enabled or mode is ModelRuntimeMode.LIVE_TEST,
        "configured_enabled": config.enabled,
        "runtime_mode": mode.value,
        "live_test_authorized": authorized,
        "mode_blocked": mode_blocked,
        "mode_blocked_reason": mode_reason,
        "test_mode": context.test_mode,
        "test_run_id": context.test_run_id,
        "scope": {
            "owner_id": context.owner_id,
            "session_id": context.session_id,
            "task_id": context.task_id,
            "global": "current account usage.sqlite3 (not the whole deployment)",
        },
        "scopes": scopes,
    }


class GovernedAsyncTransport(httpx.AsyncBaseTransport):
    """Count every real HTTP send made by SDK and raw-httpx clients."""

    def __init__(self, transport: httpx.AsyncBaseTransport) -> None:
        self._transport = transport

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        if _is_exempt_metadata_request(request):
            return await self._transport.handle_async_request(request)
        context = _current_context.get()
        mode = ModelRuntimeMode(
            context.runtime_mode if context is not None else model_runtime_mode().value
        )
        if (
            mode is ModelRuntimeMode.OFFLINE_TEST
            and not is_local_model_target(request.url)
        ):
            raise ModelBudgetExceeded(
                "OFFLINE_TEST refused a non-loopback model target.",
                reason="offline_external_model_blocked",
                limit=0,
                used=0,
                service_type=context.service_type if context is not None else "model",
            )
        config = load_budget_config()
        if context is None:
            if config.enabled or mode is not ModelRuntimeMode.NORMAL:
                raise ModelBudgetContextMissing()
            return await self._transport.handle_async_request(request)
        reservation = reserve_request()
        try:
            mark_request_sent(
                reservation.request_id,
                tracked=reservation.tracked,
            )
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
    _govern_client_transports(client)
    return client


def _govern_client_transports(client: httpx.AsyncClient) -> None:
    """Wrap the root transport and every mounted proxy/custom transport.

    HTTPX 0.28.1 chooses a transport from ``_mounts`` after URL matching.
    Wrapping only ``client._transport`` leaves explicit proxies, environment
    proxies and custom mounts outside the send boundary. These are the private
    fields covered by the installed-version regression tests; public proxy and
    ``trust_env`` behavior remains unchanged.
    """
    transport = getattr(client, "_transport", None)
    if transport is not None and not isinstance(transport, GovernedAsyncTransport):
        client._transport = GovernedAsyncTransport(transport)
    mounts = getattr(client, "_mounts", None)
    if isinstance(mounts, dict):
        for pattern, mounted in list(mounts.items()):
            if mounted is not None and not isinstance(
                mounted, GovernedAsyncTransport
            ):
                mounts[pattern] = GovernedAsyncTransport(mounted)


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
    result_is_success: Any = None,
) -> Any:
    """Guard a provider SDK/subprocess whose internal sends are opaque.

    This counts one observable invocation. It is invocation-level governance:
    hidden retries or sends inside the SDK are not observable. Providers with
    native transports use ``GovernedAsyncTransport`` and get one reservation
    per actual HTTP send.
    """
    if model_runtime_mode() is ModelRuntimeMode.OFFLINE_TEST:
        raise ModelBudgetExceeded(
            "OFFLINE_TEST does not permit opaque external SDK or CLI invocation.",
            reason="offline_external_model_blocked",
            limit=0,
            used=0,
            service_type=service_type,
        )
    with model_call_scope(
        provider_id=provider_id,
        model_id=model_id,
        service_type=service_type,
        source=source,
    ):
        reservation = reserve_request()
        try:
            mark_request_sent(
                reservation.request_id,
                tracked=reservation.tracked,
            )
            result = await call()
            successful = (
                True
                if result_is_success is None
                else bool(result_is_success(result))
            )
            update_request(
                reservation.request_id,
                status="success" if successful else "failed",
                error_code=None if successful else "provider_result_error",
                finished=True,
            )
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
    if model_runtime_mode() is ModelRuntimeMode.OFFLINE_TEST:
        raise ModelBudgetExceeded(
            "OFFLINE_TEST does not permit opaque external SDK or CLI invocation.",
            reason="offline_external_model_blocked",
            limit=0,
            used=0,
            service_type=service_type,
        )
    with model_call_scope(
        provider_id=provider_id,
        model_id=model_id,
        service_type=service_type,
        source=source,
    ):
        reservation = reserve_request()
        try:
            mark_request_sent(
                reservation.request_id,
                tracked=reservation.tracked,
            )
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
    "ModelBudgetContextMissing",
    "ModelBudgetReservationError",
    "ModelCallContext",
    "ModelRuntimeMode",
    "RequestSpan",
    "SendAuthorization",
    "budget_path",
    "budget_exceeded_from",
    "budget_status",
    "build_model_call_context",
    "cancel_request",
    "current_model_call_context",
    "current_request_span",
    "current_test_run_id",
    "governed_async_client",
    "governed_external_call",
    "governed_external_context",
    "governed_openai_http_client_kwargs",
    "load_budget_config",
    "live_test_authorized",
    "mark_request_sent",
    "mark_span_retry",
    "model_call_scope",
    "model_runtime_mode",
    "model_test_run_scope",
    "request_records",
    "reserve_request",
    "settle_usage",
    "update_request",
]
