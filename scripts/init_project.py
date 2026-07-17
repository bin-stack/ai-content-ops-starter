#!/usr/bin/env python3
"""Initialize the local project skeleton for Phase 1."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils.project_paths import projects_root  # noqa: E402


DEFAULT_PROJECT_ID = "demo-product"


DATA_DIRS = (
    "data/products",
    "data/contents",
    "data/predictions",
    "data/retros",
    "data/factors",
    "data/search",
    "data/ai_retests",
)

PROJECT_SUBDIRS = (
    "account",
    "benchmarks",
    "trends",
    "research",
    "content_candidates",
    "ai_video_prompts",
    "shooting_scripts",
    "visual_assets",
    "videos",
    "predictions",
    "publish",
    "retros",
    "reports",
)


@dataclass
class InitResult:
    project_id: str
    created: list[Path] = field(default_factory=list)
    existing: list[Path] = field(default_factory=list)


def _read_template(root: Path, name: str) -> str:
    return (root / "templates" / name).read_text(encoding="utf-8")


def _read_optional_template(root: Path, name: str, fallback: str) -> str:
    path = root / "templates" / name
    return path.read_text(encoding="utf-8") if path.exists() else fallback


def _ensure_dir(path: Path, result: InitResult) -> None:
    if path.exists():
        result.existing.append(path)
        return
    path.mkdir(parents=True, exist_ok=True)
    result.created.append(path)


def _write_if_missing(path: Path, content: str, result: InitResult) -> None:
    if path.exists():
        result.existing.append(path)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    result.created.append(path)


def _display_path(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def init_project(project_id: str = DEFAULT_PROJECT_ID, root: Path | None = None) -> InitResult:
    root = root or ROOT
    project_id = project_id.strip() or DEFAULT_PROJECT_ID
    result = InitResult(project_id=project_id)

    for rel_dir in DATA_DIRS:
        _ensure_dir(root / rel_dir, result)
        _write_if_missing(root / rel_dir / ".gitkeep", "", result)

    project_root = projects_root(root) / project_id
    _ensure_dir(project_root, result)

    for subdir in PROJECT_SUBDIRS:
        _ensure_dir(project_root / subdir, result)
        _write_if_missing(project_root / subdir / ".gitkeep", "", result)

    product_asset = _read_template(root, "product_asset_template.yaml").replace(
        'project_id: ""',
        f'project_id: "{project_id}"',
        1,
    )
    _write_if_missing(project_root / "product_asset.yaml", product_asset, result)
    project_manifest = _read_optional_template(
        root,
        "project_manifest_template.yaml",
        'schema_version: "1.0"\nproject_id: ""\nstatus: "onboarding"\n',
    ).replace(
        'project_id: ""',
        f'project_id: "{project_id}"',
        1,
    )
    _write_if_missing(project_root / "project_manifest.yaml", project_manifest, result)
    _write_if_missing(
        project_root / "account" / "account_baseline.yaml",
        _read_optional_template(
            root,
            "account_baseline_template.yaml",
            'schema_version: "1.0"\nproject_id: ""\ndata_status: "not_collected"\n',
        ).replace(
            'project_id: ""',
            f'project_id: "{project_id}"',
            1,
        ),
        result,
    )
    _write_if_missing(
        project_root / "benchmarks" / "benchmark_pool.yaml",
        _read_optional_template(
            root,
            "benchmark_pool_template.yaml",
            'schema_version: "1.0"\nproject_id: ""\naccounts: {}\n',
        ).replace(
            'project_id: ""',
            f'project_id: "{project_id}"',
            1,
        ),
        result,
    )
    _write_if_missing(
        project_root / "README.md",
        _read_template(root, "project_readme_template.md"),
        result,
    )

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize a Phase 1 project skeleton.")
    parser.add_argument("--project", default=DEFAULT_PROJECT_ID, help="Project id to initialize.")
    args = parser.parse_args()

    result = init_project(args.project)
    print(f"Initialized project: {result.project_id}")
    print(f"Created: {len(result.created)}")
    print(f"Existing: {len(result.existing)}")
    for path in result.created:
        print(f"  + {_display_path(path, ROOT)}")
    for path in result.existing:
        print(f"  = {_display_path(path, ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
