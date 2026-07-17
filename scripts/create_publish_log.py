#!/usr/bin/env python3
"""Create Phase 5 publish logs from blind predictions."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.retro.cheat_on_content import (  # noqa: E402
    DEFAULT_PROJECT_ID,
    Phase5RetroError,
    content_ids_with_predictions,
    create_publish_log,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Create publish_log.md files.")
    parser.add_argument("--project", default=DEFAULT_PROJECT_ID)
    parser.add_argument("--content-id", default=None)
    parser.add_argument("--public-url", default=None)
    parser.add_argument("--published-at", default=None)
    parser.add_argument("--title", default=None)
    parser.add_argument("--tags", default=None)
    parser.add_argument("--cover", default=None)
    parser.add_argument("--demo-sample", action="store_true")
    args = parser.parse_args()

    try:
        content_ids = [args.content_id] if args.content_id else content_ids_with_predictions(args.project, ROOT)
        paths = [
            create_publish_log(
                args.project,
                content_id,
                ROOT,
                public_url=args.public_url,
                published_at=args.published_at,
                title=args.title,
                tags=args.tags,
                cover=args.cover,
                demo_sample=args.demo_sample,
            )
            for content_id in content_ids
        ]
    except Phase5RetroError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Created {len(paths)} publish logs")
    for path in paths:
        print(f"  - {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

