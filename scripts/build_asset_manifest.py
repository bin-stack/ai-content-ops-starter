#!/usr/bin/env python3
"""Build a portable inventory for media that should live outside normal Git history."""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MEDIA_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4", ".mov", ".webm", ".m4v", ".mp3", ".wav"}
EXCLUDED_PARTS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "tmp_edge_profile"}
CONTENT_ID_PATTERN = re.compile(r"content[_-](\d+)", re.IGNORECASE)


@dataclass(frozen=True)
class AssetRecord:
    relative_path: str
    project_id: str
    content_id: str
    asset_class: str
    suffix: str
    size_bytes: int
    sha256: str
    migration_target: str
    keep_policy: str


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def project_id_for(relative: Path) -> str:
    parts = relative.parts
    if len(parts) >= 2 and parts[0] == "projects":
        return parts[1]
    return ""


def content_id_for(relative: Path) -> str:
    match = CONTENT_ID_PATTERN.search(relative.as_posix())
    return f"content_{int(match.group(1)):03d}" if match else ""


def classify(relative: Path) -> tuple[str, str, str]:
    parts = set(relative.parts)
    if relative.parts and relative.parts[0] == "outputs":
        return "generated_output", "asset_store", "review_then_archive"
    if "videos" in parts:
        return "project_video", "asset_store", "keep_approved_and_published"
    if "visual_assets" in parts or "references" in parts:
        return "project_reference", "review_lfs_or_asset_store", "keep_identity_anchors"
    if "docs" in parts:
        return "documentation_media", "core_repo_or_lfs", "keep_if_required_by_docs"
    return "unclassified_media", "asset_store", "manual_review"


def iter_assets(root: Path) -> list[Path]:
    assets: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in MEDIA_SUFFIXES:
            continue
        relative = path.relative_to(root)
        if any(part in EXCLUDED_PARTS for part in relative.parts):
            continue
        assets.append(path)
    return sorted(assets, key=lambda item: item.relative_to(root).as_posix())


def build_records(root: Path, include_hash: bool = True) -> list[AssetRecord]:
    records: list[AssetRecord] = []
    for path in iter_assets(root):
        relative = path.relative_to(root)
        asset_class, migration_target, keep_policy = classify(relative)
        records.append(
            AssetRecord(
                relative_path=relative.as_posix(),
                project_id=project_id_for(relative),
                content_id=content_id_for(relative),
                asset_class=asset_class,
                suffix=path.suffix.lower(),
                size_bytes=path.stat().st_size,
                sha256=file_sha256(path) if include_hash else "",
                migration_target=migration_target,
                keep_policy=keep_policy,
            )
        )
    return records


def write_manifest(records: list[AssetRecord], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(AssetRecord.__dataclass_fields__))
        writer.writeheader()
        for record in records:
            writer.writerow(record.__dict__)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, default=ROOT / "manifests" / "assets.csv")
    parser.add_argument("--no-hash", action="store_true", help="Skip SHA-256 calculation for a fast draft inventory.")
    args = parser.parse_args()

    root = args.root.resolve()
    output = args.output if args.output.is_absolute() else root / args.output
    records = build_records(root, include_hash=not args.no_hash)
    write_manifest(records, output)

    total_bytes = sum(record.size_bytes for record in records)
    print(f"Assets: {len(records)}")
    print(f"Bytes: {total_bytes}")
    print(f"Manifest: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

