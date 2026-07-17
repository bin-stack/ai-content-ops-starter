#!/usr/bin/env python3
"""Verify the portable core and report external integrations without exposing secrets."""

from __future__ import annotations

import importlib.util
import os
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Check:
    name: str
    status: str
    detail: str
    required_for_core: bool = False


def local_env_names() -> set[str]:
    path = ROOT / ".env"
    if not path.is_file():
        return set()
    names: set[str] = set()
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        if name.strip() and value.strip():
            names.add(name.strip())
    return names


def secret_status(*names: str) -> tuple[str, str]:
    file_names = local_env_names()
    configured = [name for name in names if os.environ.get(name) or name in file_names]
    if len(configured) == len(names):
        return "CONFIGURED", "all required names are present in the environment or local .env"
    missing = [name for name in names if name not in configured]
    return "AUTH REQUIRED", "missing: " + ", ".join(missing)


def main() -> int:
    checks: list[Check] = []

    python_ok = sys.version_info >= (3, 11)
    checks.append(Check("Python", "OK" if python_ok else "FAIL", sys.version.split()[0], True))
    checks.append(
        Check(
            "pytest",
            "OK" if importlib.util.find_spec("pytest") else "FAIL",
            "test runner import",
            True,
        )
    )

    required_files = (
        "AGENTS.md",
        "docs/SYSTEM_CONSTITUTION.md",
        "config/abc_rules.yaml",
        "templates/product_asset_template.yaml",
        "manifests/tools.yaml",
    )
    missing_files = [name for name in required_files if not (ROOT / name).is_file()]
    checks.append(
        Check(
            "Core files",
            "OK" if not missing_files else "FAIL",
            "present" if not missing_files else "missing: " + ", ".join(missing_files),
            True,
        )
    )

    lovart_status, lovart_detail = secret_status("LOVART_ACCESS_KEY", "LOVART_SECRET_KEY")
    checks.append(Check("Lovart credentials", lovart_status, lovart_detail))

    higgsfield_status, higgsfield_detail = secret_status("HIGGSFIELD_API_KEY")
    if higgsfield_status == "AUTH REQUIRED":
        higgsfield_detail = "API not configured; manual web prediction remains available after login"
    checks.append(Check("Higgsfield", higgsfield_status, higgsfield_detail))

    libtv = shutil.which("libtv")
    checks.append(Check("LibTV", "AVAILABLE" if libtv else "OPTIONAL MISSING", libtv or "historical/optional tool"))

    browser_note = "browser login state is intentionally not portable; reauthorize Douyin and web tools"
    checks.append(Check("Browser sessions", "AUTH REQUIRED", browser_note))

    width = max(len(check.name) for check in checks)
    for check in checks:
        print(f"{check.name:<{width}}  {check.status:<15}  {check.detail}")

    return 1 if any(check.required_for_core and check.status == "FAIL" for check in checks) else 0


if __name__ == "__main__":
    raise SystemExit(main())
