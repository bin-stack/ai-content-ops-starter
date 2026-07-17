#!/usr/bin/env python3
"""Create and validate Phase 3 content candidates with factor tags."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core.content_factors import (  # noqa: E402
    DEFAULT_PROJECT_ID,
    Phase3InputError,
    validate_project_candidates,
    write_demo_candidates,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Tag content candidates with growth and conversion factors.")
    parser.add_argument("--project", default=DEFAULT_PROJECT_ID, help="Project id.")
    parser.add_argument("--validate-only", action="store_true", help="Only validate existing candidates.")
    args = parser.parse_args()

    try:
        if args.validate_only:
            paths = validate_project_candidates(args.project, ROOT)
            action = "Validated"
        else:
            paths = write_demo_candidates(args.project, ROOT)
            action = "Tagged"
    except Phase3InputError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"{action} {len(paths)} content candidates")
    for path in paths:
        print(f"  - {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

