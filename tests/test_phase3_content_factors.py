from pathlib import Path
import sys

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from init_project import init_project  # noqa: E402
from src.abc.local_compiler import write_a, write_b, write_c  # noqa: E402
from src.core.content_factors import (  # noqa: E402
    REQUIRED_FACTOR_FIELDS,
    Phase3InputError,
    validate_candidate,
    validate_project_candidates,
    write_demo_candidates,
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


def create_phase2_ready_project(root: Path) -> Path:
    seed_templates(root)
    init_project("demo-product", root=root)
    project_root = root / "projects" / "demo-product"
    (project_root / "product_asset.yaml").write_text(COMPLETE_PRODUCT_ASSET, encoding="utf-8")
    write_c("demo-product", root=root)
    write_b("demo-product", root=root)
    write_a("demo-product", root=root)
    return project_root


def test_write_demo_candidates_creates_three_tagged_candidates(tmp_path: Path) -> None:
    project_root = create_phase2_ready_project(tmp_path)

    paths = write_demo_candidates("demo-product", root=tmp_path)

    assert len(paths) == 3
    assert (tmp_path / "data" / "factors" / "content_factor_registry.yaml").is_file()
    for path in paths:
        text = path.read_text(encoding="utf-8")
        assert 'status: "factor_tagged"' in text
        for field in REQUIRED_FACTOR_FIELDS:
            assert f"  {field}:" in text

    validated = validate_project_candidates("demo-product", root=tmp_path)
    assert validated == paths
    assert not (project_root / "predictions" / "blind_prediction.md").exists()


def test_candidate_missing_c_semantic_id_fails(tmp_path: Path) -> None:
    candidate = tmp_path / "candidate.yaml"
    factor_lines = [f"  {field}: \"ok\"" for field in REQUIRED_FACTOR_FIELDS if field != "c_semantic_id"]
    candidate.write_text("factors:\n" + "\n".join(factor_lines) + "\n", encoding="utf-8")

    with pytest.raises(Phase3InputError, match="c_semantic_id"):
        validate_candidate(candidate)


def test_candidate_missing_required_factor_reports_clear_error(tmp_path: Path) -> None:
    candidate = tmp_path / "candidate.yaml"
    factor_lines = [f"  {field}: \"ok\"" for field in REQUIRED_FACTOR_FIELDS if field != "cta_type"]
    candidate.write_text("factors:\n" + "\n".join(factor_lines) + "\n", encoding="utf-8")

    with pytest.raises(Phase3InputError, match="缺少关键因子：cta_type"):
        validate_candidate(candidate)


def test_missing_phase2_outputs_block_candidate_generation(tmp_path: Path) -> None:
    seed_templates(tmp_path)
    init_project("demo-product", root=tmp_path)

    with pytest.raises(Phase3InputError, match="缺少 Phase 2 C/B/A 产物"):
        write_demo_candidates("demo-product", root=tmp_path)

