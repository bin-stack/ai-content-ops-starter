#!/usr/bin/env python3
"""Create Phase 5 calibration reports from blind predictions and retros."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.retro.cheat_on_content import (  # noqa: E402
    DEFAULT_PROJECT_ID,
    Phase5RetroError,
    calibrate_prediction,
    content_ids_with_predictions,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Create calibration_report.md files.")
    parser.add_argument("--project", default=DEFAULT_PROJECT_ID)
    parser.add_argument("--content-id", default=None)
    args = parser.parse_args()

    try:
        content_ids = [args.content_id] if args.content_id else content_ids_with_predictions(args.project, ROOT)
        paths = [calibrate_prediction(args.project, content_id, ROOT) for content_id in content_ids]
    except Phase5RetroError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Created {len(paths)} calibration reports")
    for path in paths:
        print(f"  - {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

