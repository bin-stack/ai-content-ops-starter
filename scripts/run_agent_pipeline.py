#!/usr/bin/env python3
"""Run the v0.2 agent orchestration layer over the local MVP workflow."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.agents.context import AgentContext  # noqa: E402
from src.agents.guard import ComplianceGuardError  # noqa: E402
from src.agents.orchestrator import ContentGrowthOrchestrator  # noqa: E402
from src.prediction.pre_publish import DEFAULT_PROJECT_ID, SUPPORTED_MODES  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Run agent orchestration for the AI content growth MVP.")
    parser.add_argument("--project", default=DEFAULT_PROJECT_ID)
    parser.add_argument("--mode", choices=SUPPORTED_MODES, default="local", help="Prediction mode.")
    parser.add_argument(
        "--stage",
        choices=("to-prediction", "reports", "demo-closed-loop"),
        default="to-prediction",
        help="Pipeline segment to run.",
    )
    parser.add_argument("--demo-sample", action="store_true", help="Allow demo_sample_not_real publish and retro files.")
    args = parser.parse_args()

    context = AgentContext(
        root=ROOT,
        project_id=args.project,
        prediction_mode=args.mode,
        allow_demo_samples=args.demo_sample,
    )
    orchestrator = ContentGrowthOrchestrator(context)

    try:
        if args.stage == "to-prediction":
            report = orchestrator.run_to_prediction()
        elif args.stage == "reports":
            report = orchestrator.run_reports_from_existing_retro()
        else:
            report = orchestrator.run_demo_closed_loop()
    except (ComplianceGuardError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(report.as_markdown())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

