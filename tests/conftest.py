"""Keep tests isolated from machine-specific content-ops configuration."""

from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def isolate_projects_root(monkeypatch: pytest.MonkeyPatch) -> None:
    """Prevent a developer's private projects path from redirecting test writes."""

    monkeypatch.delenv("CONTENT_OPS_PROJECTS_ROOT", raising=False)
