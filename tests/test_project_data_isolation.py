from pathlib import Path

from src.utils.project_paths import project_root, projects_root


def test_projects_default_to_core_repository(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.delenv("CONTENT_OPS_PROJECTS_ROOT", raising=False)
    assert projects_root(tmp_path) == tmp_path / "projects"
    assert project_root(tmp_path, "category-a") == tmp_path / "projects" / "category-a"


def test_projects_can_live_in_separate_private_repository(monkeypatch, tmp_path: Path) -> None:
    private_root = tmp_path / "private-repo" / "projects"
    monkeypatch.setenv("CONTENT_OPS_PROJECTS_ROOT", str(private_root))
    assert projects_root(tmp_path) == private_root
    assert project_root(tmp_path, "category-b") == private_root / "category-b"


def test_relative_projects_root_is_resolved_from_core(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("CONTENT_OPS_PROJECTS_ROOT", "../private/projects")
    assert project_root(tmp_path, "category-c") == tmp_path / "../private/projects" / "category-c"
