from pathlib import Path
import sys

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from init_project import init_project  # noqa: E402
from src.abc.local_compiler import write_a, write_b, write_c  # noqa: E402
from src.core.content_factors import write_demo_candidates  # noqa: E402
from src.prediction.pre_publish import predict_project  # noqa: E402
from src.retro.cheat_on_content import (  # noqa: E402
    Phase5RetroError,
    calibrate_prediction,
    create_publish_log,
    create_retro,
    publish_log_path,
)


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


def create_phase4_ready_project(root: Path) -> Path:
    seed_templates(root)
    init_project("demo-product", root=root)
    project_root = root / "projects" / "demo-product"
    (project_root / "product_asset.yaml").write_text(COMPLETE_PRODUCT_ASSET, encoding="utf-8")
    write_c("demo-product", root=root)
    write_b("demo-product", root=root)
    write_a("demo-product", root=root)
    write_demo_candidates("demo-product", root=root)
    predict_project("demo-product", "local", root=root)
    return project_root


def test_missing_blind_prediction_blocks_publish_log(tmp_path: Path) -> None:
    seed_templates(tmp_path)
    init_project("demo-product", root=tmp_path)

    with pytest.raises(Phase5RetroError, match="缺少发布前盲预测"):
        create_publish_log("demo-product", "content_001", root=tmp_path, demo_sample=True)


def test_missing_public_url_blocks_retro_creation(tmp_path: Path) -> None:
    create_phase4_ready_project(tmp_path)
    path = publish_log_path("demo-product", "content_001", root=tmp_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        """# 发布记录：content_001
- 内容编号：content_001
- 公开视频 URL：
- 发布时间：2026-06-15 09:00:00 Asia/Shanghai
- 标题：demo
- 标签：#demo
- 封面：cover.png
- 数据状态：user_entered
""",
        encoding="utf-8",
    )

    with pytest.raises(Phase5RetroError, match="公开视频 URL"):
        create_retro("demo-product", "content_001", root=tmp_path, demo_sample=True)


def test_demo_phase5_flow_creates_publish_retro_and_calibration(tmp_path: Path) -> None:
    project_root = create_phase4_ready_project(tmp_path)

    publish = create_publish_log("demo-product", "content_001", root=tmp_path, demo_sample=True)
    retro = create_retro("demo-product", "content_001", root=tmp_path, demo_sample=True)
    report = calibrate_prediction("demo-product", "content_001", root=tmp_path)

    publish_text = publish.read_text(encoding="utf-8")
    retro_text = retro.read_text(encoding="utf-8")
    report_text = report.read_text(encoding="utf-8")

    assert "公开视频 URL：" in publish_text
    assert "demo_sample_not_real" in publish_text
    assert "T+3 数据" in retro_text
    assert "T+7 数据" in retro_text
    for field in ("播放量", "3 秒留存", "5 秒留存", "完播率", "点赞", "评论", "收藏", "转发", "私信", "咨询", "成交", "成交金额", "用户高频问题", "评论区典型反馈", "AI 复测结果", "搜索可见性结果"):
        assert field in retro_text
    assert "预测是否准确" in report_text
    assert "哪些指标高于预测" in report_text
    assert "哪些指标低于预测" in report_text
    assert "偏差原因" in report_text
    assert "A 失败、B 失败、C 失败、转化路径失败" in report_text
    assert not (project_root / "reports" / "content_001" / "attribution_report.md").exists()

