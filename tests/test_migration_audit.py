from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from audit_migration import audit  # noqa: E402


def test_audit_reports_paths_and_secrets_without_values(tmp_path: Path) -> None:
    (tmp_path / "safe.md").write_text("portable content", encoding="utf-8")
    absolute_path = "/" + "Users/example/project/file.md"
    fake_secret = "sk_" + "abcdefghijklmnopqrstuvwxyz123456"
    (tmp_path / "path.md").write_text(absolute_path, encoding="utf-8")
    (tmp_path / "secret.txt").write_text("API_KEY=" + fake_secret, encoding="utf-8")

    findings = audit(tmp_path)
    summary = {(finding.issue, finding.path) for finding in findings}

    assert ("machine-specific absolute path", "path.md") in summary
    assert ("potential embedded credential", "secret.txt") in summary
    assert all("abcdefghijklmnopqrstuvwxyz" not in finding.path for finding in findings)


def test_audit_ignores_generated_and_environment_directories(tmp_path: Path) -> None:
    fake_secret = "sk_" + "abcdefghijklmnopqrstuvwxyz123456"
    for relative in (".venv/config.txt", "outputs/job/prompt.txt", "tmp_edge_profile/state.txt"):
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("API_KEY=" + fake_secret, encoding="utf-8")

    findings = audit(tmp_path)
    assert {(finding.issue, finding.path) for finding in findings} == {
        ("excluded local or duplicate directory exists", "tmp_edge_profile")
    }
