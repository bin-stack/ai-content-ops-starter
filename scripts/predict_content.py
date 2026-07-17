#!/usr/bin/env python3
"""Generate Phase 4 pre-publication predictions for tagged candidates."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.prediction.pre_publish import (  # noqa: E402
    DEFAULT_PROJECT_ID,
    SUPPORTED_MODES,
    Phase4PredictionError,
    predict_project,
)
from src.core.content_factors import Phase3InputError  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate blind predictions for content candidates.")
    parser.add_argument("--project", default=DEFAULT_PROJECT_ID, help="Project id.")
    parser.add_argument("--mode", choices=SUPPORTED_MODES, default="local", help="Prediction mode.")
    args = parser.parse_args()

    try:
        paths = predict_project(args.project, args.mode, ROOT)
    except (Phase3InputError, Phase4PredictionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Generated {len(paths)} blind predictions in {args.mode} mode")
    for path in paths:
        print(f"  - {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
