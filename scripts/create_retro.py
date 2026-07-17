#!/usr/bin/env python3
"""Create Phase 5 T+3/T+7 retro files from publish logs."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.retro.cheat_on_content import DEFAULT_PROJECT_ID, Phase5RetroError, content_ids_with_predictions, create_retro  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Create retro.md files.")
    parser.add_argument("--project", default=DEFAULT_PROJECT_ID)
    parser.add_argument("--content-id", default=None)
    parser.add_argument("--demo-sample", action="store_true")
    args = parser.parse_args()

    try:
        content_ids = [args.content_id] if args.content_id else content_ids_with_predictions(args.project, ROOT)
        paths = [create_retro(args.project, content_id, ROOT, demo_sample=args.demo_sample) for content_id in content_ids]
    except Phase5RetroError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Created {len(paths)} retros")
    for path in paths:
        print(f"  - {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

