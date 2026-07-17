from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from build_asset_manifest import build_records, write_manifest  # noqa: E402


def test_asset_manifest_classifies_project_and_generated_media(tmp_path: Path) -> None:
    project_asset = tmp_path / "projects" / "new-category" / "visual_assets" / "content_007_anchor.png"
    generated = tmp_path / "outputs" / "content_008" / "final.mp4"
    ignored = tmp_path / ".venv" / "cache.png"

    for path, payload in ((project_asset, b"anchor"), (generated, b"video"), (ignored, b"cache")):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)

    records = build_records(tmp_path)

    assert len(records) == 2
    by_path = {record.relative_path: record for record in records}
    reference = by_path["projects/new-category/visual_assets/content_007_anchor.png"]
    assert reference.project_id == "new-category"
    assert reference.content_id == "content_007"
    assert reference.asset_class == "project_reference"
    assert reference.migration_target == "review_lfs_or_asset_store"
    assert len(reference.sha256) == 64

    output = tmp_path / "manifests" / "assets.csv"
    write_manifest(records, output)
    text = output.read_text(encoding="utf-8")
    assert "relative_path,project_id,content_id" in text
    assert "outputs/content_008/final.mp4" in text

