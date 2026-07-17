from pathlib import Path
import sys

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from init_project import init_project  # noqa: E402
from src.abc.local_compiler import Phase2InputError, write_a, write_b, write_c  # noqa: E402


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
    (templates / "project_readme_template.md").write_text(
        "# 项目说明\n",
        encoding="utf-8",
    )


def create_temp_project(root: Path, product_asset: str = COMPLETE_PRODUCT_ASSET) -> Path:
    seed_templates(root)
    init_project("demo-product", root=root)
    project_root = root / "projects" / "demo-product"
    (project_root / "product_asset.yaml").write_text(product_asset, encoding="utf-8")
    return project_root


def test_missing_product_facts_block_c_generation(tmp_path: Path) -> None:
    seed_templates(tmp_path)
    init_project("demo-product", root=tmp_path)

    with pytest.raises(Phase2InputError, match="产品语义资产不完整"):
        write_c("demo-product", root=tmp_path)


def test_missing_c_blocks_b_and_a_generation(tmp_path: Path) -> None:
    create_temp_project(tmp_path)

    with pytest.raises(Phase2InputError, match="缺少 C 语义矩阵"):
        write_b("demo-product", root=tmp_path)

    with pytest.raises(Phase2InputError, match="缺少 C 语义矩阵"):
        write_a("demo-product", root=tmp_path)


def test_complete_product_generates_c_b_a_outputs(tmp_path: Path) -> None:
    project_root = create_temp_project(tmp_path)

    c_path = write_c("demo-product", root=tmp_path)
    b_path = write_b("demo-product", root=tmp_path)
    a_path = write_a("demo-product", root=tmp_path)

    c_text = c_path.read_text(encoding="utf-8")
    b_text = b_path.read_text(encoding="utf-8")
    a_text = a_path.read_text(encoding="utf-8")

    assert c_text.count("- id:") >= 8
    for required in ("entity:", "attribute:", "mechanism:", "result:", "boundary:"):
        assert required in c_text

    for required in ("product_definition:", "keyword_clusters:", "faq:", "search_anchors:", "compliance_boundary:"):
        assert required in b_text

    for required in ("conversion_angles:", "user_pain:", "contrast_expression:", "product_value:", "call_to_action:"):
        assert required in a_text

    assert not (project_root / "content_candidates" / "content_001.yaml").exists()

