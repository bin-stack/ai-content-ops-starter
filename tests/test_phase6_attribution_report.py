from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from init_project import init_project  # noqa: E402
from src.abc.local_compiler import write_a, write_b, write_c  # noqa: E402
from src.core.content_factors import write_demo_candidates  # noqa: E402
from src.prediction.pre_publish import predict_project  # noqa: E402
from src.reports.attribution import generate_attribution_report, generate_project_attribution_reports  # noqa: E402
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


def seed_templates(root: Path) -> None:
    templates = root / "templates"
    templates.mkdir(parents=True, exist_ok=True)
    (templates / "product_asset_template.yaml").write_text(
        'project_id: ""\nproduct:\n  name: ""\n',
        encoding="utf-8",
    )
    (templates / "project_readme_template.md").write_text("# 项目说明\n", encoding="utf-8")


def create_phase5_ready_project(root: Path) -> Path:
    seed_templates(root)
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
    return project_root


def test_complete_retro_generates_four_layer_attribution(tmp_path: Path) -> None:
    create_phase5_ready_project(tmp_path)

    report = generate_attribution_report("demo-product", "content_001", root=tmp_path)
    text = report.read_text(encoding="utf-8")

    assert "当前归因为 demo 示例，不代表真实发布表现。" in text
    assert "## A 类归因：用户是否被吸引" in text
    assert "标题是否有效" in text
    assert "封面是否有效" in text
    assert "开头钩子是否有效" in text
    assert "情绪是否有效" in text
    assert "结尾引导是否有效" in text
    assert "播放" in text and "3 秒留存" in text and "5 秒留存" in text and "完播" in text
    assert "点赞" in text and "评论" in text and "收藏" in text and "转发" in text
    assert "## B 类归因：平台是否识别" in text
    assert "关键词是否有效" in text
    assert "视频描述是否清楚" in text
    assert "话题和 FAQ 是否有效" in text
    assert "搜索锚定是否有效" in text
    assert "## C 类归因：AI 是否理解" in text
    assert "AI 是否提到产品" in text
    assert "AI 是否理解品类" in text
    assert "AI 是否复述 C 语义" in text
    assert "AI 是否形成推荐理由" in text
    assert "AI 是否错误归类" in text
    assert "## 转化归因：是否带来业务结果" in text
    assert "私信是否有效" in text
    assert "咨询是否有效" in text
    assert "成交是否有效" in text
    assert "信任理由是否有效" in text
    assert "用户高频问题是否暴露转化阻碍" in text
    assert "评论区购买意向" in text


def test_incomplete_retro_outputs_pending_data_list(tmp_path: Path) -> None:
    project_root = create_phase5_ready_project(tmp_path)
    retro = project_root / "retros" / "content_001" / "retro.md"
    retro.write_text(
        """# T+3/T+7 复盘：content_001
- 内容编号：content_001
- 数据状态：user_entered
- 播放量：1000
- 3 秒留存：60%
""",
        encoding="utf-8",
    )

    report = generate_attribution_report("demo-product", "content_001", root=tmp_path)
    text = report.read_text(encoding="utf-8")

    assert "待补充数据清单" in text
    assert "复盘数据不足，不能编造归因结论。" in text
    assert "5 秒留存" in text
    assert "完播率" in text
    assert "AI 复测结果" in text
    assert "## A 类归因：用户是否被吸引" not in text


def test_project_generation_does_not_create_phase7_files(tmp_path: Path) -> None:
    project_root = create_phase5_ready_project(tmp_path)

    paths = generate_project_attribution_reports("demo-product", root=tmp_path)

    assert len(paths) == 3
    for content_id in ("content_001", "content_002", "content_003"):
        assert (project_root / "reports" / content_id / "attribution_report.md").is_file()
    assert not (project_root / "reports" / "rubric_update_suggestion.yaml").exists()
    assert not (project_root / "reports" / "factor_learning_report.md").exists()
    assert not (project_root / "reports" / "next_round_content_plan.md").exists()

