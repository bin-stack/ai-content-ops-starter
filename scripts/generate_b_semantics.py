#!/usr/bin/env python3
"""Generate B platform semantics from C semantics and product facts."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.abc.local_compiler import DEFAULT_PROJECT_ID, Phase2InputError, write_b  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate B platform semantics.")
    parser.add_argument("--project", default=DEFAULT_PROJECT_ID, help="Project id to compile.")
    args = parser.parse_args()

    try:
        output = write_b(args.project, ROOT)
    except Phase2InputError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Generated {output.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

