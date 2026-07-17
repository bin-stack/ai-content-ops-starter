#!/usr/bin/env python3
"""Phase 4 Higgsfield adapter entrypoint.

real mode is intentionally reserved. This script reports the fallback state
without calling external services.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.higgsfield.adapter import mock_mode_result, real_mode_unavailable_result  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Run reserved Higgsfield adapter.")
    parser.add_argument("--mode", choices=("mock", "real"), default="real")
    args = parser.parse_args()

    result = mock_mode_result() if args.mode == "mock" else real_mode_unavailable_result()
    for key, value in result.items():
        print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

