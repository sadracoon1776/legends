#!/usr/bin/env python3
"""CI checks for source-derived anonymous MPQ asset recovery."""
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
report = json.loads((ROOT / "anonymous_asset_recovery.json").read_text(encoding="utf-8"))
bundle_path = ROOT / "I_Am_Legend_Anonymous_Asset_Recovery.zip"

assert report["schema"] == "iamlegend.anonymous-mpq-recovery.v1"
assert report["source_bytes"] == 2_394_841
assert report["source_sha256"] == "0fe743aaa5566612ab1586b4a554aaa282a31b6ed30fd64c0e6332819a6bf06d"
assert report["occupied_block_count"] == 108
assert report["named_block_count"] == 19
assert report["anonymous_block_count"] == 89
assert report["decoded_anonymous_count"] == 77
assert report["failed_anonymous_count"] == 12
assert len(report["models"]) == 35
assert len(report["named_model_files"]) == 22
assert len(report["textures"]) == 30
assert len(report["named_texture_files"]) == 20
assert len(report["object_manifest_asset_matches"]) == 10
assert sum(1 for item in report["textures"] if item.get("png_conversion", {}).get("png")) == 30

failed = [item for item in report["blocks"] if item["status"] != "decoded"]
assert len(failed) == 12
assert all(item.get("compression_mask") == "41" for item in failed)

with zipfile.ZipFile(bundle_path) as archive:
    names = set(archive.namelist())
    raw = [name for name in names if "/raw/block_" in name and name.endswith(".bin")]
    models = [name for name in names if "/named/models/" in name and name.lower().endswith(".mdx")]
    textures = [name for name in names if "/named/textures/" in name and name.lower().endswith(".blp")]
    pngs = [name for name in names if name.endswith(".png")]
    assert len(raw) == 77, len(raw)
    assert len(models) == 22, len(models)
    assert len(textures) == 20, len(textures)
    assert len(pngs) == 50, len(pngs)
    assert "recovered/anonymous_asset_recovery.json" in names
    assert "tools/recover_anonymous_mpq_assets.py" in names
    assert "tools/pkware.py" in names
    embedded = json.loads(archive.read("recovered/anonymous_asset_recovery.json"))
    assert embedded["source_sha256"] == report["source_sha256"]

print("Verified 77 decoded anonymous MPQ blocks, 22 named MDX files, 20 named BLP textures, 30 BLP-to-PNG conversions, and 12 explicitly unresolved 0x41 blocks.")
