#!/usr/bin/env python3
"""Audit migration blockers without printing secret values."""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {
    ".md", ".txt", ".yaml", ".yml", ".json", ".py", ".sh", ".ps1", ".bat", ".toml", ".ini", ".cfg", ".csv"
}
EXCLUDED_PARTS = {
    ".git", ".venv", "venv", "__pycache__", ".pytest_cache", "tmp_edge_profile", "outputs", "AI内容增长系统_Codex交接包"
}
ABSOLUTE_PATH_PATTERNS = (
    re.compile("/" + r"Users/[^/\s]+/"),
    re.compile(r"[A-Za-z]:\\" + r"Users\\[^\\\s]+\\"),
)
SECRET_PATTERNS = (
    re.compile(r"\bak_[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bsk_[A-Za-z0-9]{16,}\b"),
    re.compile(r"(?i)(access[_-]?key|secret[_-]?key|api[_-]?key|token)\s*[:=]\s*[\"']?[^\s\"'<>]{12,}"),
)


@dataclass(frozen=True)
class Finding:
    severity: str
    issue: str
    path: str


def iter_text_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        relative = path.relative_to(root)
        if any(part in EXCLUDED_PARTS for part in relative.parts):
            continue
        yield path, relative


def audit(root: Path) -> list[Finding]:
    findings: list[Finding] = []

    forbidden_dirs = ("tmp_edge_profile", "AI内容增长系统_Codex交接包")
    for name in forbidden_dirs:
        if (root / name).exists():
            findings.append(Finding("BLOCK", "excluded local or duplicate directory exists", name))

    nested_git = root / ".git"
    if nested_git.exists() and not any(nested_git.iterdir()):
        findings.append(Finding("WARN", "empty nested .git directory", ".git"))

    for path, relative in iter_text_files(root):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if any(pattern.search(text) for pattern in SECRET_PATTERNS):
            findings.append(Finding("BLOCK", "potential embedded credential", relative.as_posix()))
        if any(pattern.search(text) for pattern in ABSOLUTE_PATH_PATTERNS):
            findings.append(Finding("WARN", "machine-specific absolute path", relative.as_posix()))

    return sorted(set(findings), key=lambda item: (item.severity, item.issue, item.path))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--strict", action="store_true", help="Exit non-zero for warnings as well as blockers.")
    args = parser.parse_args()

    findings = audit(args.root.resolve())
    if not findings:
        print("Migration audit: PASS")
        return 0

    for finding in findings:
        print(f"{finding.severity:<5} {finding.issue}: {finding.path}")

    blockers = any(finding.severity == "BLOCK" for finding in findings)
    warnings = any(finding.severity == "WARN" for finding in findings)
    return 1 if blockers or (args.strict and warnings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
