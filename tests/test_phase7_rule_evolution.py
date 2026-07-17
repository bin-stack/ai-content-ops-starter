from pathlib import Path
import hashlib
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from init_project import init_project  # noqa: E402
from src.abc.local_compiler import write_a, write_b, write_c  # noqa: E402
from src.core.content_factors import write_demo_candidates  # noqa: E402
from src.prediction.pre_publish import predict_project  # noqa: E402
from src.reports.attribution import generate_project_attribution_reports  # noqa: E402
from src.reports.evolution import evolve_content, evolve_project  # noqa: E402
from src.retro.cheat_on_content import calibrate_prediction, create_publish_log, create_retro  # noqa: E402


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


def seed_templates_and_config(root: Path) -> None:
    templates = root / "templates"
    templates.mkdir(parents=True, exist_ok=True)
    (templates / "product_asset_template.yaml").write_text(
        'project_id: ""\nproduct:\n  name: ""\n',
        encoding="utf-8",
    )
    (templates / "project_readme_template.md").write_text("# 项目说明\n", encoding="utf-8")

    config = root / "config"
    config.mkdir(parents=True, exist_ok=True)
    for name in CONFIG_FILES:
        (config / name).write_text(f'version: "test"\nname: "{name}"\n', encoding="utf-8")


def file_hash(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()


def config_hashes(root: Path) -> dict[str, str]:
    return {name: file_hash(root / "config" / name) for name in CONFIG_FILES}


def create_phase6_ready_project(root: Path) -> Path:
    seed_templates_and_config(root)
    init_project("demo-product", root=root)
    project_root = root / "projects" / "demo-product"
    (project_root / "product_asset.yaml").write_text(COMPLETE_PRODUCT_ASSET, encoding="utf-8")
    write_c("demo-product", root=root)
    write_b("demo-product", root=root)
    write_a("demo-product", root=root)
    write_demo_candidates("demo-product", root=root)
    predict_project("demo-product", "local", root=root)
    for content_id in ("content_001", "content_002", "content_003"):
        create_publish_log("demo-product", content_id, root=root, demo_sample=True)
        create_retro("demo-product", content_id, root=root, demo_sample=True)
        calibrate_prediction("demo-product", content_id, root=root)
    generate_project_attribution_reports("demo-product", root=root)
    return project_root


def test_incomplete_retro_outputs_pending_rule_evolution(tmp_path: Path) -> None:
    project_root = create_phase6_ready_project(tmp_path)
    retro = project_root / "retros" / "content_001" / "retro.md"
    retro.write_text(
        """# T+3/T+7 复盘：content_001
- 内容编号：content_001
- 数据状态：user_entered
- 播放量：1000
""",
        encoding="utf-8",
    )

    outputs = evolve_content("demo-product", "content_001", root=tmp_path)

    rubric = outputs["rubric"].read_text(encoding="utf-8")
    learning = outputs["learning"].read_text(encoding="utf-8")
    plan = outputs["plan"].read_text(encoding="utf-8")

    assert "should_update_scoring_weights: false" in rubric
    assert "待补充数据后再进化规则" in rubric
    assert "retro.md 数据不足，不能编造真实学习结论" in learning
    assert "retro.md 数据不足，不能生成真实下一轮内容计划" in plan


def test_demo_sample_is_marked_and_required_files_are_generated(tmp_path: Path) -> None:
    project_root = create_phase6_ready_project(tmp_path)

    outputs = evolve_content("demo-product", "content_001", root=tmp_path)

    rubric = outputs["rubric"].read_text(encoding="utf-8")
    learning = outputs["learning"].read_text(encoding="utf-8")
    plan = outputs["plan"].read_text(encoding="utf-8")

    for required in (
        "should_update_scoring_weights:",
        "increase_weight:",
        "decrease_weight:",
        "keep_weight:",
        "add_factor:",
        "reduce_factor:",
        "add_c_semantic_suggestion:",
        "rewrite_b_keyword_suggestion:",
        "rewrite_a_expression_suggestion:",
        "risk_warning:",
        "reason:",
        "confidence:",
    ):
        assert required in rubric
    assert "demo_learning_only: true" in rubric
    assert "not_for_real_rubric_update: true" in rubric
    for scenario_key in (
        "high_play_low_private",
        "low_play_high_consultation",
        "ai_cannot_restate_c",
        "repeated_user_question",
        "no_search_hit",
        "higgsfield_high_actual_low",
        "higgsfield_low_actual_high_conversion",
    ):
        assert scenario_key in rubric

    assert "当前只是 demo 示例，不代表真实学习结论。" in learning
    assert "本条内容学到的爆款因子" in learning
    assert "本条内容学到的转化因子" in learning
    assert "本条内容暴露的风险因子" in learning
    assert "A 类表现学习" in learning
    assert "B 类识别学习" in learning
    assert "C 类理解学习" in learning
    assert "转化路径学习" in learning
    assert "是否属于高播放因子" in learning
    assert "是否属于高 AI 复述因子" in learning

    assert "当前只是 demo 示例，不代表真实下一轮内容计划。" in plan
    assert "下一轮内容方向" in plan
    assert "推荐继续测试的 hook_type" in plan
    assert "推荐继续测试的 topic" in plan
    assert "推荐保留的 C 语义" in plan
    assert "推荐加强的 B 类关键词或 FAQ" in plan
    assert "推荐优化的 A 类标题、开头 3 秒和 CTA" in plan
    assert "不建议继续放大的方向" in plan
    assert "下一条内容候选建议" in plan
    assert "发布前需要补充的数据" in plan

    assert (project_root / "reports" / "content_001" / "rubric_update_suggestion.yaml").is_file()
    assert (project_root / "reports" / "content_001" / "factor_learning_report.md").is_file()
    assert (project_root / "reports" / "content_001" / "next_round_content_plan.md").is_file()


def test_project_evolution_does_not_modify_config_or_create_phase8_files(tmp_path: Path) -> None:
    project_root = create_phase6_ready_project(tmp_path)
    before = config_hashes(tmp_path)

    results = evolve_project("demo-product", root=tmp_path)

    assert len(results) == 3
    assert config_hashes(tmp_path) == before
    assert not (project_root / "reports" / "higgsfield_real_result.yaml").exists()
    assert not (tmp_path / "scripts" / "setup_higgsfield_real.py").exists()
    assert not (tmp_path / "src" / "higgsfield" / "real_adapter.py").exists()

