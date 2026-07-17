from pathlib import Path
import sys

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from init_project import init_project  # noqa: E402
from src.abc.local_compiler import write_a, write_b, write_c  # noqa: E402
from src.core.content_factors import REQUIRED_FACTOR_FIELDS, write_demo_candidates  # noqa: E402
from src.prediction.pre_publish import Phase4PredictionError, predict_candidate, predict_project  # noqa: E402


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
    return project_root


def test_local_mode_generates_blind_predictions_for_all_candidates(tmp_path: Path) -> None:
    project_root = create_phase4_ready_project(tmp_path)

    paths = predict_project("demo-product", "local", root=tmp_path)

    assert len(paths) == 3
    for path in paths:
        text = path.read_text(encoding="utf-8")
        assert "# 发布前盲预测：" in text
        assert "关联 C 语义编号：" in text
        assert "爆款因子标签" in text
        assert "A/B/C 评分" in text
        assert "综合预测分：" in text
        assert "预计播放区间：" in text
        assert "预计 3 秒留存：" in text
        assert "预计完播：" in text
        assert "预计互动：" in text
        assert "预计私信/咨询：" in text
        assert "预计成交：" in text
        assert "预计 AI 是否能复述 C 语义：" in text
        assert "预计搜索是否可能命中：" in text
        assert "最大风险：" in text
        assert "为什么建议发布或不发布：" in text

    assert not (project_root / "publish" / "publish_log.md").exists()
    assert not (project_root / "retros" / "retro.md").exists()


def test_mock_manual_and_real_modes_are_supported(tmp_path: Path) -> None:
    project_root = create_phase4_ready_project(tmp_path)
    candidate = project_root / "content_candidates" / "content_001.yaml"

    mock_prediction = predict_candidate(candidate, "mock", "demo-product", root=tmp_path)
    assert mock_prediction.higgsfield_status == "mock"
    assert mock_prediction.higgsfield_score == 72

    manual_file = project_root / "predictions" / "manual_higgsfield_result.yaml"
    manual_file.write_text(
        'source: "manual_higgsfield_result"\nscore: 81\nmessage: "人工填写结果"\n',
        encoding="utf-8",
    )
    manual_prediction = predict_candidate(candidate, "manual", "demo-product", root=tmp_path)
    assert manual_prediction.higgsfield_status == "manual"
    assert manual_prediction.higgsfield_score == 81

    real_prediction = predict_candidate(candidate, "real", "demo-product", root=tmp_path)
    assert real_prediction.higgsfield_source == "higgsfield_real_reserved"
    assert real_prediction.higgsfield_status == "unavailable"
    assert real_prediction.overall_score > 0


def test_manual_mode_requires_manual_higgsfield_result(tmp_path: Path) -> None:
    project_root = create_phase4_ready_project(tmp_path)
    candidate = project_root / "content_candidates" / "content_001.yaml"

    with pytest.raises(Phase4PredictionError, match="manual 模式缺少人工填写结果"):
        predict_candidate(candidate, "manual", "demo-product", root=tmp_path)


def test_candidate_without_c_semantic_id_cannot_enter_prediction(tmp_path: Path) -> None:
    project_root = create_phase4_ready_project(tmp_path)
    candidate = project_root / "content_candidates" / "broken.yaml"
    factor_lines = [f"  {field}: \"ok\"" for field in REQUIRED_FACTOR_FIELDS if field != "c_semantic_id"]
    candidate.write_text(
        'content_id: "broken"\ntitle: "broken"\nfactors:\n' + "\n".join(factor_lines) + "\n",
        encoding="utf-8",
    )

    with pytest.raises(Phase4PredictionError, match="c_semantic_id"):
        predict_candidate(candidate, "local", "demo-product", root=tmp_path)

