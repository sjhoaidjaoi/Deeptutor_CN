"""Check the Phase 01-R3 symlink and offline test prerequisites."""

from __future__ import annotations

import argparse
from datetime import datetime
import ipaddress
import json
import os
from pathlib import Path
import platform
import socket
import subprocess
import sys
import tempfile
import time
import winreg

from r2_preflight import token_identity


REPO = Path(__file__).resolve().parents[2]
PROVIDER_KEYS = (
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "DASHSCOPE_API_KEY",
    "DEEPSEEK_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "GROQ_API_KEY",
    "MISTRAL_API_KEY",
    "COHERE_API_KEY",
    "XAI_API_KEY",
    "AZURE_OPENAI_API_KEY",
)


def _extended(path: Path) -> str:
    absolute = str(path.resolve())
    return absolute if absolute.startswith("\\\\?\\") else "\\\\?\\" + absolute


def _registry() -> dict[str, object]:
    values: dict[str, object] = {}
    try:
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\AppModelUnlock",
        ) as key:
            for name in ("AllowDevelopmentWithoutDevLicense", "AllowAllTrustedApps"):
                try:
                    values[name] = int(winreg.QueryValueEx(key, name)[0])
                except FileNotFoundError:
                    values[name] = None
    except OSError as exc:
        values["error"] = f"{type(exc).__name__}: {exc}"
    return values


def _symlink_probe(root: Path) -> dict[str, object]:
    basic = root / "basic"
    basic.mkdir()
    file_target = basic / "target.txt"
    file_target.write_text("unchanged", encoding="utf-8")
    file_link = basic / "file-link.txt"
    directory_target = basic / "directory-target"
    directory_target.mkdir()
    marker = directory_target / "marker.txt"
    marker.write_text("preserved", encoding="utf-8")
    directory_link = basic / "directory-link"

    long_parent = root / "long-路径" / ("nested-" + "x" * 36)
    for _ in range(7):
        long_parent /= "segment-" + "y" * 32
    long_target_dir = long_parent / "target"
    long_link_dir = long_parent / "links"
    os.makedirs(_extended(long_target_dir), exist_ok=True)
    os.makedirs(_extended(long_link_dir), exist_ok=True)
    long_file = long_target_dir / "long-target.txt"
    long_file_link = long_link_dir / "long-file-link.txt"
    long_dir_target = long_target_dir / "directory"
    os.makedirs(_extended(long_dir_target), exist_ok=True)
    long_dir_marker = long_dir_target / "marker.txt"
    with open(_extended(long_dir_marker), "w", encoding="utf-8") as stream:
        stream.write("long-preserved")
    long_directory_link = long_link_dir / "long-directory-link"
    result: dict[str, object] = {
        "developer_mode_registry": _registry(),
        "filesystem": "NTFS",
        "symlink_evaluation": subprocess.run(
            ["fsutil", "behavior", "query", "SymlinkEvaluation"],
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip().splitlines(),
    }
    try:
        with open(_extended(long_file), "w", encoding="utf-8") as stream:
            stream.write("long-unchanged")
        os.symlink(file_target, file_link)
        file_ok = (
            os.path.islink(file_link)
            and file_link.read_text(encoding="utf-8") == "unchanged"
        )
        file_link.unlink()
        file_safe = file_target.read_text(encoding="utf-8") == "unchanged"

        os.symlink(directory_target, directory_link, target_is_directory=True)
        directory_ok = (
            os.path.islink(directory_link)
            and (directory_link / "marker.txt").read_text(encoding="utf-8") == "preserved"
        )
        directory_link.rmdir()
        directory_safe = marker.read_text(encoding="utf-8") == "preserved"

        os.symlink(_extended(long_file), _extended(long_file_link))
        long_file_ok = (
            os.path.islink(_extended(long_file_link))
            and open(_extended(long_file_link), encoding="utf-8").read() == "long-unchanged"
        )
        os.unlink(_extended(long_file_link))
        long_file_safe = os.path.isfile(_extended(long_file))

        os.symlink(
            _extended(long_dir_target),
            _extended(long_directory_link),
            target_is_directory=True,
        )
        long_directory_ok = (
            os.path.islink(_extended(long_directory_link))
            and open(_extended(long_dir_marker), encoding="utf-8").read()
            == "long-preserved"
        )
        os.rmdir(_extended(long_directory_link))
        long_directory_safe = os.path.isfile(_extended(long_dir_marker))
        result.update(
            {
                "status": "PASS"
                if all(
                    (
                        file_ok,
                        file_safe,
                        directory_ok,
                        directory_safe,
                        long_file_ok,
                        long_file_safe,
                        long_directory_ok,
                        long_directory_safe,
                    )
                )
                else "FAIL",
                "file_symlink": bool(file_ok),
                "file_target_preserved": bool(file_safe),
                "directory_symlink": bool(directory_ok),
                "directory_target_preserved": bool(directory_safe),
                "long_path_file_symlink": bool(long_file_ok),
                "long_path_file_target_preserved": bool(long_file_safe),
                "long_path_directory_symlink": bool(long_directory_ok),
                "long_path_directory_target_preserved": bool(long_directory_safe),
                "long_file_path_length": len(_extended(long_file_link)),
                "long_directory_path_length": len(_extended(long_directory_link)),
            }
        )
    except OSError as exc:
        result.update(
            {
                "status": "BLOCKED",
                "error": f"{type(exc).__name__}: {exc}",
            }
        )
    return result


def _loopback_probe() -> dict[str, object]:
    records: dict[str, object] = {}
    for host, family in (("127.0.0.1", socket.AF_INET), ("::1", socket.AF_INET6)):
        with socket.socket(family, socket.SOCK_STREAM) as server:
            server.bind((host, 0))
            server.listen()
            port = server.getsockname()[1]
            with socket.create_connection((host, port), timeout=2):
                records[host] = "PASS"
    return records


def _adapter_state() -> dict[str, object]:
    script = r"""
$adapters = @(Get-NetAdapter -ErrorAction SilentlyContinue | Where-Object Status -eq 'Up' | ForEach-Object {
  [pscustomobject]@{ name=$_.Name; description=$_.InterfaceDescription; status=$_.Status }
})
$configs = @(Get-NetIPConfiguration -ErrorAction SilentlyContinue | ForEach-Object {
  [pscustomobject]@{
    name=$_.InterfaceAlias
    ipv4=@($_.IPv4Address.IPAddress)
    ipv6=@($_.IPv6Address.IPAddress)
    ipv4_gateway=$_.IPv4DefaultGateway.NextHop
    ipv6_gateway=$_.IPv6DefaultGateway.NextHop
  }
})
$gateways = @($configs | Where-Object { $_.ipv4_gateway -or $_.ipv6_gateway })
[pscustomobject]@{ adapters=$adapters; configs=$configs; gateways=$gateways } | ConvertTo-Json -Depth 5 -Compress
"""
    completed = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    if completed.returncode != 0 or not completed.stdout.strip():
        return {
            "query_status": "UNKNOWN",
            "error": completed.stderr[-2000:],
        }
    try:
        payload = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        return {"query_status": "UNKNOWN", "error": str(exc)}
    adapters = payload.get("adapters") or []
    configs = payload.get("configs") or []
    gateways = payload.get("gateways") or []
    def external_address(value: object) -> bool:
        text = str(value or "").split("%", 1)[0]
        try:
            address = ipaddress.ip_address(text)
        except ValueError:
            return False
        return not (
            address.is_loopback
            or address.is_link_local
            or address.is_unspecified
        )

    active_external = [
        item
        for item in configs
        if any(
            external_address(address)
            for key in ("ipv4", "ipv6")
            for address in (item.get(key) or [])
        )
    ]
    return {
        "query_status": "PASS",
        "up_adapters": adapters,
        "ip_configs": configs,
        "default_gateway_configs": gateways,
        "active_external_interfaces": active_external,
        "external_interfaces_absent": not active_external,
    }


def _external_probe(timeout: float = 0.75) -> dict[str, object]:
    targets = [
        ("192.0.2.1", 9),
        ("198.51.100.1", 9),
        ("203.0.113.1", 9),
        ("2001:db8::1", 9),
    ]
    reached = []
    observations = []
    for host, port in targets:
        family = socket.AF_INET6 if ":" in host else socket.AF_INET
        try:
            with socket.socket(family, socket.SOCK_STREAM) as sock:
                sock.settimeout(timeout)
                sock.connect((host, port))
            reached.append(host)
            observations.append({"host": host, "result": "CONNECTED"})
        except OSError as exc:
            observations.append(
                {
                    "host": host,
                    "result": "BLOCKED_OR_UNREACHABLE",
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )
    return {
        "provider_contacted": False,
        "targets_connected": reached,
        "all_external_probes_blocked": not reached,
        "observations": observations,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scratch", type=Path, default=REPO / ".pytest_tmp")
    parser.add_argument("--json", type=Path)
    parser.add_argument(
        "--require-offline",
        action="store_true",
        help="Fail unless external interfaces are inactive and all external probes fail.",
    )
    args = parser.parse_args()
    args.scratch.mkdir(parents=True, exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix="r3-preflight-", dir=args.scratch))
    symlink = _symlink_probe(root)
    loopback = _loopback_probe()
    adapters = _adapter_state()
    external = _external_probe()
    offline_ready = bool(
        adapters.get("external_interfaces_absent")
        and external.get("all_external_probes_blocked")
        and all(value == "PASS" for value in loopback.values())
    )
    result = {
        "phase": "01-R3",
        "recorded_at": datetime.now().astimezone().isoformat(),
        "host": platform.platform(),
        "token": token_identity(),
        "symlink": symlink,
        "loopback": loopback,
        "network_adapters": adapters,
        "external_probe": external,
        "provider_environment_names_present": [
            name for name in PROVIDER_KEYS if name in os.environ
        ],
        "offline_ready": offline_ready,
        "scratch": str(root),
    }
    symlink_ok = symlink.get("status") == "PASS"
    passed = symlink_ok and (offline_ready if args.require_offline else True)
    result["status"] = (
        "PASS" if passed and symlink_ok else "BLOCKED" if not passed else "PASS"
    )
    result["symlink_preflight_status"] = "PASS" if symlink_ok else "BLOCKED"
    result["offline_preflight_status"] = "PASS" if offline_ready else "BLOCKED"
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
