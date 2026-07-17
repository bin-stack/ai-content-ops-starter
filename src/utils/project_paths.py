"""Resolve category project data independently from the reusable core repository."""

from __future__ import annotations

import os
from pathlib import Path


PROJECTS_ROOT_ENV = "CONTENT_OPS_PROJECTS_ROOT"


def projects_root(core_root: Path) -> Path:
    configured = os.environ.get(PROJECTS_ROOT_ENV, "").strip()
    if not configured:
        return core_root / "projects"
    path = Path(configured).expanduser()
    return path if path.is_absolute() else core_root / path


def project_root(core_root: Path, project_id: str) -> Path:
    return projects_root(core_root) / project_id

