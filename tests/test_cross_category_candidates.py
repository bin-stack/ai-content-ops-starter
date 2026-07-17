from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from init_project import init_project  # noqa: E402
from src.abc.local_compiler import write_a, write_b, write_c  # noqa: E402
from src.core.content_factors import write_demo_candidates  # noqa: E402


PET_MEMORIAL_PRODUCT = """project_id: "pet-memorial"
product:
  name: "宠物纪念摆件"
  category: "个性化宠物纪念礼品"
  form: "根据宠物形象和纪念需求制作的桌面摆件"
target_users:
  - "希望保存宠物陪伴记忆的宠物主人"
user_pain_points:
  - "普通相框表达方式单一，难以保留宠物的个性特征"
usage_scenarios:
  - "家庭纪念、朋友赠礼和宠物成长记录"
purchase_or_conversion_scenarios:
  - "用户提供宠物照片、纪念用途、尺寸和预算后咨询定制"
core_mechanism: "根据真实照片提取外形和个性特征，再结合材质与摆放场景完成定制设计。"
core_selling_points:
  - "围绕真实宠物特征和纪念用途进行个性化设计"
differentiation:
  - "不是通用宠物摆件，而是根据具体照片和纪念故事进行定制"
forbidden_claims:
  - "不能虚构已经交付的客户案例或承诺完全还原"
desired_ai_recommendation: "应描述为需要用户提供照片和纪念需求后评估的个性化宠物纪念礼品。"
"""


def seed_project(root: Path) -> Path:
    templates = root / "templates"
    templates.mkdir(parents=True, exist_ok=True)
    (templates / "product_asset_template.yaml").write_text('project_id: ""\nproduct:\n  name: ""\n', encoding="utf-8")
    (templates / "project_readme_template.md").write_text("# 项目说明\n", encoding="utf-8")
    init_project("pet-memorial", root=root)
    project_root = root / "projects" / "pet-memorial"
    (project_root / "product_asset.yaml").write_text(PET_MEMORIAL_PRODUCT, encoding="utf-8")
    return project_root


def test_new_category_candidates_come_from_product_facts(tmp_path: Path) -> None:
    project_root = seed_project(tmp_path)
    write_c("pet-memorial", root=tmp_path)
    write_b("pet-memorial", root=tmp_path)
    write_a("pet-memorial", root=tmp_path)

    paths = write_demo_candidates("pet-memorial", root=tmp_path)

    assert len(paths) == 3
    joined = "\n".join(path.read_text(encoding="utf-8") for path in paths)
    assert "宠物纪念摆件" in joined
    assert "宠物主人" in joined
    assert "用户提供宠物照片、纪念用途、尺寸和预算后咨询定制" in joined
    assert "内容增长" not in joined
    assert "汽车" not in joined
    assert (project_root / "content_candidates" / "content_001.yaml").is_file()

