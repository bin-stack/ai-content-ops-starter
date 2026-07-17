"""Higgsfield mode adapter.

Phase 4 reserves the real integration point only. It must never block the local
prediction flow when the CLI or subscription is unavailable.
"""

from __future__ import annotations


def real_mode_unavailable_result() -> dict[str, str | int]:
    return {
        "source": "higgsfield_real_reserved",
        "status": "unavailable",
        "score": 0,
        "message": "Higgsfield real mode is reserved for a future phase or paid CLI setup. Use manual/local fallback.",
    }


def mock_mode_result() -> dict[str, str | int]:
    return {
        "source": "higgsfield_mock",
        "status": "mock",
        "score": 72,
        "message": "Stable mock score for Phase 4 development flow.",
    }

