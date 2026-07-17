#!/usr/bin/env python3
"""Generate Phase 7 rule evolution suggestion files."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.reports.evolution import DEFAULT_PROJECT_ID, Phase7EvolutionError, evolve_content, evolve_project  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate rubric update suggestions without modifying real rules.")
    parser.add_argument("--project", default=DEFAULT_PROJECT_ID)
    parser.add_argument("--content-id", default=None)
    args = parser.parse_args()

    try:
        results = [evolve_content(args.project, args.content_id, ROOT)] if args.content_id else evolve_project(args.project, ROOT)
    except (Phase7EvolutionError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Created {len(results)} Phase 7 suggestion sets")
    for result in results:
        print(f"  - {result['rubric'].relative_to(ROOT)}")
        print(f"  - {result['learning'].relative_to(ROOT)}")
        print(f"  - {result['plan'].relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

