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
assert report["decoded_anonymous_count"] == 89
assert report["failed_anonymous_count"] == 0
assert len(report["models"]) == 35
assert len(report["named_model_files"]) == 22
assert len(report["candidate_model_basename_matches"]) == 11
assert len(report["model_catalog"]) == 22
assert report["model_catalog_summary"]["parsed"] == 22
assert report["model_catalog_summary"]["errors"] == 0
assert report["model_catalog_summary"]["static_geometry"] == 3
assert report["model_catalog_summary"]["animated_geometry"] == 17
assert report["model_catalog_summary"]["particle_effects"] == 1
assert report["model_catalog_summary"]["non_geometry"] == 1
assert report["model_catalog_summary"]["total_vertices"] == 5660
assert report["model_catalog_summary"]["total_triangles"] == 3659
assert all(chr(0) not in item.get("internal_name", "") for item in report["model_catalog"])
assert all(chr(0) not in seq.get("name", "") for item in report["model_catalog"] for seq in item.get("sequences", []))
assert all(item["parse_status"] == "ok" and item["block_index"] is not None for item in report["model_catalog"])
assert all(item["match_basis"] == "same_basename_only_path_or_extension_mismatch" for item in report["candidate_model_basename_matches"])
assert len(report["textures"]) == 30
assert len(report["audio_files"]) == 20
assert len(report["named_texture_files"]) == 20
assert len(report["object_manifest_asset_matches"]) == 10
assert sum(1 for item in report["textures"] if item.get("png_conversion", {}).get("png")) == 30

failed = [item for item in report["blocks"] if item["status"] != "decoded"]
assert len(failed) == 0
previously_undecoded = {47, 48, 55, 57, 58, 59, 60, 61, 62, 64, 69, 84}
assert all(item["status"] == "decoded" for item in report["blocks"] if item["block_index"] in previously_undecoded)

with zipfile.ZipFile(bundle_path) as archive:
    names = set(archive.namelist())
    raw = [name for name in names if "/raw/block_" in name and name.endswith(".bin")]
    models = [name for name in names if "/named/models/" in name and name.lower().endswith(".mdx")]
    textures = [name for name in names if "/named/textures/" in name and name.lower().endswith(".blp")]
    pngs = [name for name in names if name.endswith(".png")]
    audio = [name for name in names if "/audio/block_" in name and name.endswith(".wav")]
    assert len(raw) == 89, len(raw)
    assert len(models) == 22, len(models)
    assert len(textures) == 20, len(textures)
    assert len(pngs) == 50, len(pngs)
    assert len(audio) == 20, len(audio)
    for name in audio:
        wav = archive.read(name)
        assert wav[:4] == b"RIFF" and wav[8:12] == b"WAVE"
    assert "recovered/anonymous_asset_recovery.json" in names
    assert "recovered/candidate_model_basename_matches.csv" in names
    assert "recovered/source_object_manifest.json" in names
    assert "recovered/source_model_asset_inventory.csv" in names
    assert "recovered/recovered_model_usage_crosswalk.csv" in names
    assert "tools/export_model_crosswalks.py" in names
    assert "tests/test_model_crosswalks.py" in names
    assert "recovered/model_catalog.json" in names
    assert "recovered/model_catalog.csv" in names
    assert "tools/model-catalog/catalog_models.mjs" in names
    assert "tools/model-catalog/dist/index.html" in names
    assert "tools/recover_anonymous_mpq_assets.py" in names
    assert "tools/pkware.py" in names
    assert "tools/mpqcodec/go.mod" in names
    assert "tools/mpqcodec/cmd/decompress/main.go" in names
    embedded = json.loads(archive.read("recovered/anonymous_asset_recovery.json"))
    assert embedded["source_sha256"] == report["source_sha256"]

print("Verified all 89 anonymous MPQ blocks, including 20 WAVE files, 22 named MDX files, 20 named BLP textures, and 30 BLP-to-PNG conversions.")

# The bundled model previewer must be a standalone offline HTML document.
preview_path = Path("tools/model-catalog/dist/index.html")
assert preview_path.exists(), "standalone model previewer was not built"
preview_html = preview_path.read_text(encoding="utf-8")
assert '<script type="module" src="./src/main.js"></script>' not in preview_html
assert '<link rel="stylesheet" href="./src/style.css">' not in preview_html
assert "/*__INLINE_CSS__*/" not in preview_html
assert "/*__INLINE_JS__*/" not in preview_html
