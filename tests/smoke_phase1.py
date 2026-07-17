#!/usr/bin/env python3
"""No-dependency smoke test for the Phase 1 project skeleton."""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from init_project import DATA_DIRS, PROJECT_SUBDIRS, init_project  # noqa: E402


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


def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def run() -> None:
    with tempfile.TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        seed_templates(root)

        result = init_project("demo-product", root=root)
        project_root = root / "projects" / "demo-product"

        assert_true(result.project_id == "demo-product", "project id should be demo-product")
        assert_true(project_root.is_dir(), "project directory should exist")
        assert_true((project_root / "product_asset.yaml").is_file(), "product asset should exist")
        assert_true((project_root / "README.md").is_file(), "project README should exist")

        for rel_dir in DATA_DIRS:
            assert_true((root / rel_dir).is_dir(), f"{rel_dir} should exist")
            assert_true((root / rel_dir / ".gitkeep").is_file(), f"{rel_dir}/.gitkeep should exist")

        for subdir in PROJECT_SUBDIRS:
            assert_true((project_root / subdir).is_dir(), f"{subdir} should exist")
            assert_true((project_root / subdir / ".gitkeep").is_file(), f"{subdir}/.gitkeep should exist")

        product_asset = project_root / "product_asset.yaml"
        product_asset.write_text(
            "project_id: demo-product\nproduct:\n  name: 已填写产品\n",
            encoding="utf-8",
        )
        init_project("demo-product", root=root)
        assert_true("已填写产品" in product_asset.read_text(encoding="utf-8"), "existing product asset must not be overwritten")

        assert_true(not (project_root / "c_semantic_matrix.yaml").exists(), "Phase 1 must not create C output")
        assert_true(not (project_root / "b_platform_semantics.yaml").exists(), "Phase 1 must not create B output")
        assert_true(not (project_root / "a_conversion_corpus.yaml").exists(), "Phase 1 must not create A output")


if __name__ == "__main__":
    run()
    print("Phase 1 smoke test passed")

