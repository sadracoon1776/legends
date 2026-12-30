#!/usr/bin/env python3
"""Verify committed BLP preview images against their recovered source blocks."""
import hashlib
import json
import struct
from pathlib import Path

root = Path(__file__).resolve().parents[1]
report = json.loads((root / "anonymous_asset_recovery.json").read_text(encoding="utf-8"))
manifest = json.loads((root / "assets/textures/manifest.json").read_text(encoding="utf-8"))
assert manifest["schema"] == "iamlegend.blp-preview-assets.v1"
assert manifest["summary"]["preview_count"] == len(report["textures"])
assert manifest["summary"]["exactly_named_count"] == sum(
    bool(item["resolved_texture_paths"]) for item in manifest["textures"]
)
assert manifest["summary"]["unnamed_count"] == sum(
    not item["resolved_texture_paths"] for item in manifest["textures"]
)
source_hashes = {int(row["block_index"]): row["sha256"] for row in report["blocks"] if row.get("sha256")}
assert len(manifest["textures"]) == len({row["block_index"] for row in manifest["textures"]})
for item in manifest["textures"]:
    assert item["source_blp_sha256"] == source_hashes[item["block_index"]]
    path = root / item["png_path"]
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    width, height = struct.unpack(">II", data[16:24])
    assert (width, height) == (item["width"], item["height"])
    assert hashlib.sha256(data).hexdigest() == item["png_sha256"]
print(f"Verified {len(manifest['textures'])} BLP previews against original MPQ block hashes and PNG hashes.")
