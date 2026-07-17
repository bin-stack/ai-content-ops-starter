"""Thin agent wrappers and orchestrator for the v0.1 MVP workflow."""

from __future__ import annotations

from pathlib import Path

from src.abc.local_compiler import parse_product_asset, write_a, write_b, write_c
from src.agents.context import AgentContext, AgentRunReport, AgentStepResult
from src.agents.guard import ComplianceGuard, ComplianceGuardError
from src.core.content_factors import write_demo_candidates
from src.prediction.pre_publish import predict_project
from src.reports.attribution import generate_project_attribution_reports
from src.reports.evolution import evolve_project
from src.retro.cheat_on_content import (
    calibrate_prediction,
    content_ids_with_predictions,
    create_publish_log,
    create_retro,
)


class PhaseAgent:
    """Base class for deterministic phase agents."""

    agent_name = "PhaseAgent"
    phase = "phase"

    def __init__(self, context: AgentContext, guard: ComplianceGuard) -> None:
        self.context = context
        self.guard = guard

    def completed(self, message: str, outputs: list[Path] | tuple[Path, ...] = ()) -> AgentStepResult:
        return AgentStepResult(self.agent_name, self.phase, "completed", message, tuple(outputs))

    def skipped(self, message: str) -> AgentStepResult:
        return AgentStepResult(self.agent_name, self.phase, "skipped", message)


class ProductFactAgent(PhaseAgent):
    agent_name = "ProductFactAgent"
    phase = "phase-1-product-facts"

    def run(self) -> AgentStepResult:
        self.guard.ensure_project_exists()
        path = self.context.project_root / "product_asset.yaml"
        asset = parse_product_asset(path)
        return self.completed(f"产品事实已校验：{asset.name}", [path])


class CSemanticAgent(PhaseAgent):
    agent_name = "CSemanticAgent"
    phase = "phase-2-c-semantics"

    def run(self) -> AgentStepResult:
        return self.completed("已生成 C 类 AI 语义矩阵", [write_c(self.context.project_id, self.context.root)])


class BPlatformAgent(PhaseAgent):
    agent_name = "BPlatformAgent"
    phase = "phase-2-b-platform"

    def run(self) -> AgentStepResult:
        return self.completed("已生成 B 类平台结构语料", [write_b(self.context.project_id, self.context.root)])


class AConversionAgent(PhaseAgent):
    agent_name = "AConversionAgent"
    phase = "phase-2-a-conversion"

    def run(self) -> AgentStepResult:
        return self.completed("已生成 A 类用户转化语料", [write_a(self.context.project_id, self.context.root)])


class CandidateAgent(PhaseAgent):
    agent_name = "CandidateAgent"
    phase = "phase-3-content-candidates"

    def run(self) -> AgentStepResult:
        outputs = write_demo_candidates(self.context.project_id, self.context.root)
        return self.completed(f"已生成并标注 {len(outputs)} 条内容候选", outputs)


class BlindPredictionAgent(PhaseAgent):
    agent_name = "BlindPredictionAgent"
    phase = "phase-4-blind-prediction"

    def run(self) -> AgentStepResult:
        outputs = predict_project(self.context.project_id, self.context.prediction_mode, self.context.root)
        return self.completed(f"已用 {self.context.prediction_mode} 模式生成 {len(outputs)} 份发布前盲预测", outputs)


class PublishRegistryAgent(PhaseAgent):
    agent_name = "PublishRegistryAgent"
    phase = "phase-5-publish-registry"

    def run_demo(self) -> AgentStepResult:
        self.guard.ensure_demo_samples_allowed("创建发布记录")
        content_ids = content_ids_with_predictions(self.context.project_id, self.context.root)
        outputs = [create_publish_log(self.context.project_id, content_id, self.context.root, demo_sample=True) for content_id in content_ids]
        return self.completed(f"已创建 {len(outputs)} 份 demo 发布记录", outputs)


class RetroAgent(PhaseAgent):
    agent_name = "RetroAgent"
    phase = "phase-5-retro"

    def run_demo(self) -> AgentStepResult:
        self.guard.ensure_demo_samples_allowed("创建 T+3/T+7 复盘")
        content_ids = content_ids_with_predictions(self.context.project_id, self.context.root)
        outputs = [create_retro(self.context.project_id, content_id, self.context.root, demo_sample=True) for content_id in content_ids]
        return self.completed(f"已创建 {len(outputs)} 份 demo 复盘", outputs)


class CalibrationAgent(PhaseAgent):
    agent_name = "CalibrationAgent"
    phase = "phase-5-calibration"

    def run(self) -> AgentStepResult:
        content_ids = content_ids_with_predictions(self.context.project_id, self.context.root)
        outputs = [calibrate_prediction(self.context.project_id, content_id, self.context.root) for content_id in content_ids]
        return self.completed(f"已生成 {len(outputs)} 份校准报告", outputs)


class AttributionAgent(PhaseAgent):
    agent_name = "AttributionAgent"
    phase = "phase-6-attribution"

    def run(self) -> AgentStepResult:
        outputs = generate_project_attribution_reports(self.context.project_id, self.context.root)
        return self.completed(f"已生成 {len(outputs)} 份 A/B/C/转化归因报告", outputs)


class RuleEvolutionAgent(PhaseAgent):
    agent_name = "RuleEvolutionAgent"
    phase = "phase-7-rule-evolution"

    def run(self) -> AgentStepResult:
        results = evolve_project(self.context.project_id, self.context.root)
        outputs: list[Path] = []
        for result in results:
            outputs.extend(result.values())
        return self.completed(f"已生成 {len(results)} 组规则进化建议和下一轮计划", outputs)


class ContentGrowthOrchestrator:
    """Coordinates deterministic phase agents without changing existing rules."""

    def __init__(self, context: AgentContext) -> None:
        self.context = context
        self.guard = ComplianceGuard(context.root, context.project_id, context.allow_demo_samples)

    def _report(self) -> AgentRunReport:
        return AgentRunReport(project_id=self.context.project_id, root=self.context.root)

    def run_to_prediction(self) -> AgentRunReport:
        report = self._report()
        for agent in (
            ProductFactAgent(self.context, self.guard),
            CSemanticAgent(self.context, self.guard),
            BPlatformAgent(self.context, self.guard),
            AConversionAgent(self.context, self.guard),
            CandidateAgent(self.context, self.guard),
            BlindPredictionAgent(self.context, self.guard),
        ):
            report.add(agent.run())
        return report

    def run_reports_from_existing_retro(self) -> AgentRunReport:
        report = self._report()
        for agent in (
            CalibrationAgent(self.context, self.guard),
            AttributionAgent(self.context, self.guard),
            RuleEvolutionAgent(self.context, self.guard),
        ):
            report.add(agent.run())
        return report

    def run_demo_closed_loop(self) -> AgentRunReport:
        if not self.context.allow_demo_samples:
            raise ComplianceGuardError("demo closed loop 必须显式开启 --demo-sample")

        report = self.run_to_prediction()
        for result in (
            PublishRegistryAgent(self.context, self.guard).run_demo(),
            RetroAgent(self.context, self.guard).run_demo(),
            CalibrationAgent(self.context, self.guard).run(),
            AttributionAgent(self.context, self.guard).run(),
            RuleEvolutionAgent(self.context, self.guard).run(),
        ):
            report.add(result)
        return report

