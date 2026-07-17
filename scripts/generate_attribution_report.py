#!/usr/bin/env python3
"""Generate Phase 6 A/B/C/conversion attribution reports."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.reports.attribution import (  # noqa: E402
    DEFAULT_PROJECT_ID,
    Phase6AttributionError,
    generate_attribution_report,
    generate_project_attribution_reports,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate attribution_report.md files.")
    parser.add_argument("--project", default=DEFAULT_PROJECT_ID)
    parser.add_argument("--content-id", default=None)
    args = parser.parse_args()

    try:
        if args.content_id:
            paths = [generate_attribution_report(args.project, args.content_id, ROOT)]
        else:
            paths = generate_project_attribution_reports(args.project, ROOT)
    except (Phase6AttributionError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Created {len(paths)} attribution reports")
    for path in paths:
        print(f"  - {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

