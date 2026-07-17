"""Compliance guardrails for the agent orchestration layer."""

from __future__ import annotations

from pathlib import Path

from src.utils.project_paths import project_root as resolve_project_root


FORBIDDEN_AUTOMATIONS = (
    "自动发布",
    "读取账号密码",
    "读取 Cookie",
    "抓隐藏接口",
    "自动爬同行账号",
    "伪造 Higgsfield",
    "伪造 AI 复测",
    "伪造搜索排名",
    "伪造成交数据",
    "承诺保证爆款",
    "承诺保证 AI 推荐",
)


class ComplianceGuardError(ValueError):
    """Raised when an agent action would violate MVP boundaries."""


class ComplianceGuard:
    """Centralized checks that keep agent runs inside the MVP boundary."""

    def __init__(self, root: Path, project_id: str, allow_demo_samples: bool = False) -> None:
        self.root = root
        self.project_id = project_id
        self.allow_demo_samples = allow_demo_samples

    @property
    def project_root(self) -> Path:
        return resolve_project_root(self.root, self.project_id)

    def ensure_project_exists(self) -> None:
        if not self.project_root.exists():
            raise ComplianceGuardError(f"项目不存在：{self.project_root}")

    def ensure_demo_samples_allowed(self, action: str) -> None:
        if not self.allow_demo_samples:
            raise ComplianceGuardError(f"{action} 会生成 demo_sample_not_real 数据，必须显式开启 --demo-sample")

    def ensure_no_forbidden_instruction(self, text: str) -> None:
        hit = [item for item in FORBIDDEN_AUTOMATIONS if item in text]
        if hit:
            raise ComplianceGuardError("请求包含 MVP 明确禁止的行为：" + "、".join(hit))

    def ensure_no_demo_learning_for_real_update(self, paths: list[Path]) -> None:
        for path in paths:
            if path.exists() and "demo_sample_not_real" in path.read_text(encoding="utf-8"):
                raise ComplianceGuardError(f"检测到 demo_sample_not_real，不允许作为真实规则更新依据：{path}")
