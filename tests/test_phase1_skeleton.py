from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from init_project import DATA_DIRS, PROJECT_SUBDIRS, _display_path, init_project  # noqa: E402


def seed_templates(root: Path) -> None:
    templates = root / "templates"
    templates.mkdir()
    (templates / "product_asset_template.yaml").write_text(
        'project_id: ""\nproduct:\n  name: ""\n',
        encoding="utf-8",
    )
    (templates / "project_readme_template.md").write_text(
        "# 项目说明\n",
        encoding="utf-8",
    )
    (templates / "project_manifest_template.yaml").write_text('project_id: ""\n', encoding="utf-8")
    (templates / "account_baseline_template.yaml").write_text('project_id: ""\n', encoding="utf-8")
    (templates / "benchmark_pool_template.yaml").write_text('project_id: ""\n', encoding="utf-8")


def test_init_project_creates_phase1_skeleton(tmp_path: Path) -> None:
    seed_templates(tmp_path)

    result = init_project("demo-product", root=tmp_path)
    project_root = tmp_path / "projects" / "demo-product"

    assert result.project_id == "demo-product"
    assert project_root.is_dir()
    assert (project_root / "product_asset.yaml").is_file()
    assert (project_root / "README.md").is_file()
    assert (project_root / "project_manifest.yaml").is_file()
    assert (project_root / "account" / "account_baseline.yaml").is_file()
    assert (project_root / "benchmarks" / "benchmark_pool.yaml").is_file()

    for rel_dir in DATA_DIRS:
        assert (tmp_path / rel_dir).is_dir()
        assert (tmp_path / rel_dir / ".gitkeep").is_file()

    for subdir in PROJECT_SUBDIRS:
        assert (project_root / subdir).is_dir()
        assert (project_root / subdir / ".gitkeep").is_file()


def test_init_project_does_not_overwrite_existing_product_asset(tmp_path: Path) -> None:
    seed_templates(tmp_path)
    init_project("demo-product", root=tmp_path)

    product_asset = tmp_path / "projects" / "demo-product" / "product_asset.yaml"
    product_asset.write_text("project_id: demo-product\nproduct:\n  name: 已填写产品\n", encoding="utf-8")

    init_project("demo-product", root=tmp_path)

    assert "已填写产品" in product_asset.read_text(encoding="utf-8")


def test_phase1_does_not_create_phase2_abc_outputs(tmp_path: Path) -> None:
    seed_templates(tmp_path)
    init_project("demo-product", root=tmp_path)

    project_root = tmp_path / "projects" / "demo-product"

    assert not (project_root / "c_semantic_matrix.yaml").exists()
    assert not (project_root / "b_platform_semantics.yaml").exists()
    assert not (project_root / "a_conversion_corpus.yaml").exists()


def test_display_path_supports_external_project_storage(tmp_path: Path) -> None:
    root = tmp_path / "core"
    external = tmp_path / "private-data" / "projects" / "category-a"

    assert _display_path(root / "projects" / "demo", root) == "projects/demo"
    assert _display_path(external, root) == str(external)
