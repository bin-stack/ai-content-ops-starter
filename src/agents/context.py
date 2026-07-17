"""Shared context and reporting primitives for agent orchestration."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from src.utils.project_paths import project_root as resolve_project_root


@dataclass(frozen=True)
class AgentContext:
    """Runtime settings shared by all phase agents."""

    root: Path
    project_id: str
    prediction_mode: str = "local"
    allow_demo_samples: bool = False

    @property
    def project_root(self) -> Path:
        return resolve_project_root(self.root, self.project_id)

    def relative(self, path: Path) -> str:
        try:
            return str(path.relative_to(self.root))
        except ValueError:
            return str(path)


@dataclass(frozen=True)
class AgentStepResult:
    """One agent step result in the orchestrated pipeline."""

    agent_name: str
    phase: str
    status: str
    message: str
    outputs: tuple[Path, ...] = ()


@dataclass
class AgentRunReport:
    """Serializable report returned by an orchestrator run."""

    project_id: str
    root: Path
    steps: list[AgentStepResult] = field(default_factory=list)

    def add(self, result: AgentStepResult) -> None:
        self.steps.append(result)

    @property
    def completed(self) -> int:
        return sum(1 for step in self.steps if step.status == "completed")

    @property
    def skipped(self) -> int:
        return sum(1 for step in self.steps if step.status == "skipped")

    def as_markdown(self) -> str:
        lines = [
            f"# Agent Pipeline Report: {self.project_id}",
            "",
            f"- Root: {self.root}",
            f"- Completed steps: {self.completed}",
            f"- Skipped steps: {self.skipped}",
            "",
            "## Steps",
            "",
        ]
        for step in self.steps:
            lines.append(f"- [{step.status}] {step.phase} / {step.agent_name}: {step.message}")
            for output in step.outputs:
                lines.append(f"  - {output}")
        lines.append("")
        return "\n".join(lines)
