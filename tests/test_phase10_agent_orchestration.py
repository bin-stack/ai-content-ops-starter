from pathlib import Path
import hashlib
import sys

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from init_project import init_project  # noqa: E402
from src.agents.context import AgentContext  # noqa: E402
from src.agents.guard import ComplianceGuardError  # noqa: E402
from src.agents.orchestrator import ContentGrowthOrchestrator  # noqa: E402


COMPLETE_PRODUCT_ASSET = """project_id: "demo-product"
product:
  name: "AI 内容增长系统"
  category: "本地优先的内容增长实验系统"
  form: "文件化工作流与命令行脚本"
target_users:
  - "需要持续复盘短视频内容表现的产品负责人"
user_pain_points:
  - "内容发布依赖感觉，发布前没有盲预测，发布后复盘无法沉淀成规则"
usage_scenarios:
  - "抖音内容试生产前整理产品语义资产"
purchase_or_conversion_scenarios:
  - "团队准备把一个产品账号的内容生产从经验驱动改为实验驱动"
core_mechanism: "先沉淀产品事实和 C 类 AI 语义矩阵，再编译 B 类平台结构语料和 A 类人类转化语料。"
core_selling_points:
  - "把产品事实、语义资产、内容候选、预测记录和复盘结果保存在本地文件中"
differentiation:
  - "不是单纯生成文案，而是把内容生产、预测、复盘和规则进化串成实验流程"
forbidden_claims:
  - "不能承诺保证爆款、保证成交或保证 AI 推荐"
desired_ai_recommendation: "应描述为本地优先、以产品事实和复盘数据驱动内容迭代的 MVP 工具。"
"""


CONFIG_FILES = (
    "scoring_weights.yaml",
    "factor_taxonomy.yaml",
    "abc_rules.yaml",
    "risk_rules.yaml",
)


def seed_project(root: Path) -> None:
    templates = root / "templates"
    templates.mkdir(parents=True, exist_ok=True)
    (templates / "product_asset_template.yaml").write_text(
        'project_id: ""\nproduct:\n  name: ""\n',
        encoding="utf-8",
    )
    (templates / "project_readme_template.md").write_text("# 项目说明\n", encoding="utf-8")
    (templates / "project_manifest_template.yaml").write_text('project_id: ""\n', encoding="utf-8")
    (templates / "account_baseline_template.yaml").write_text('project_id: ""\n', encoding="utf-8")
    (templates / "benchmark_pool_template.yaml").write_text('project_id: ""\n', encoding="utf-8")

    config = root / "config"
    config.mkdir(parents=True, exist_ok=True)
    for name in CONFIG_FILES:
        (config / name).write_text(f'version: "test"\nname: "{name}"\n', encoding="utf-8")

    init_project("demo-product", root=root)
    (root / "projects" / "demo-product" / "product_asset.yaml").write_text(COMPLETE_PRODUCT_ASSET, encoding="utf-8")


def context(root: Path, allow_demo_samples: bool = False) -> AgentContext:
    return AgentContext(root=root, project_id="demo-product", prediction_mode="local", allow_demo_samples=allow_demo_samples)


def file_hash(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()


def config_hashes(root: Path) -> dict[str, str]:
    return {name: file_hash(root / "config" / name) for name in CONFIG_FILES}


def test_agent_pipeline_runs_to_blind_prediction(tmp_path: Path) -> None:
    seed_project(tmp_path)

    report = ContentGrowthOrchestrator(context(tmp_path)).run_to_prediction()

    assert report.completed == 6
    assert [step.agent_name for step in report.steps] == [
        "ProductFactAgent",
        "CSemanticAgent",
        "BPlatformAgent",
        "AConversionAgent",
        "CandidateAgent",
        "BlindPredictionAgent",
    ]
    project_root = tmp_path / "projects" / "demo-product"
    assert (project_root / "c_semantic_matrix.yaml").is_file()
    assert (project_root / "b_platform_semantics.yaml").is_file()
    assert (project_root / "a_conversion_corpus.yaml").is_file()
    assert len(list((project_root / "predictions").glob("*/blind_prediction.md"))) == 3


def test_demo_closed_loop_requires_explicit_demo_flag(tmp_path: Path) -> None:
    seed_project(tmp_path)

    with pytest.raises(ComplianceGuardError, match="--demo-sample"):
        ContentGrowthOrchestrator(context(tmp_path)).run_demo_closed_loop()


def test_demo_closed_loop_generates_reports_without_modifying_config(tmp_path: Path) -> None:
    seed_project(tmp_path)
    before = config_hashes(tmp_path)

    report = ContentGrowthOrchestrator(context(tmp_path, allow_demo_samples=True)).run_demo_closed_loop()

    assert report.completed == 11
    assert config_hashes(tmp_path) == before

    project_root = tmp_path / "projects" / "demo-product"
    assert len(list((project_root / "publish").glob("*/publish_log.md"))) == 3
    assert len(list((project_root / "retros").glob("*/retro.md"))) == 3
    assert len(list((project_root / "reports").glob("*/attribution_report.md"))) == 3
    assert len(list((project_root / "reports").glob("*/rubric_update_suggestion.yaml"))) == 3

    rubric = project_root / "reports" / "content_001" / "rubric_update_suggestion.yaml"
    assert "demo_learning_only: true" in rubric.read_text(encoding="utf-8")
