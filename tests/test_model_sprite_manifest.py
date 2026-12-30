#!/usr/bin/env python3
"""Validate generated MDX sprite sheets against source catalogs and crosswalk provenance."""
from __future__ import annotations

import csv
import hashlib
import json
import struct
from pathlib import Path

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "assets/models/manifest.json").read_text(encoding="utf-8"))
catalog_rows = list(csv.DictReader((root / "model_catalog.csv").open(encoding="utf-8", newline="")))
crosswalk_rows = list(csv.DictReader((root / "recovered_model_usage_crosswalk.csv").open(encoding="utf-8", newline="")))
catalog = {row["path"]: row for row in catalog_rows}
crosswalk = {row["recovered_path"]: row for row in crosswalk_rows}

assert manifest["schema"] == "iamlegend.mdx-sprite-conversion.v1"
assert len(manifest["models"]) > 0
assert len({item["source_path"] for item in manifest["models"]}) == len(manifest["models"])
assert len({item["source_block_index"] for item in manifest["models"]}) == len(manifest["models"])

def verify_png(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    assert data[:8] == b"\\x89PNG\\r\\n\\x1a\\n", f"Invalid PNG signature: {path}"
    width, height = struct.unpack(">II", data[16:24])
    assert width == 1280 and height >= 400, f"Unexpected sprite dimensions: {path} {width}x{height}"
    assert data[25] == 6, f"Sprite must preserve RGBA transparency: {path}"
    assert hashlib.sha256(data).hexdigest()
    return width, height

for item in manifest["models"]:
    source = catalog[item["source_path"]]
    assert source["parse_status"] == "ok"
    assert int(source["block_index"]) == item["source_block_index"]
    assert source["sha256"] == item["source_sha256"]
    assert source["internal_name"] == item["internal_name"]
    assert source["structural_class"] == item["structural_class"]
    sprite = root / item["sprite_sheet"]
    verify_png(sprite)
    assert hashlib.sha256(sprite.read_bytes()).hexdigest() == item["sprite_sha256"]
    assert item["opaque_pixels"] >= 100
    assert item["transparent_pixels"] >= 1000
    assert item["source_path"] in crosswalk

for item in manifest["excluded"]:
    source = catalog[item["source_path"]]
    assert int(source["block_index"]) == item["source_block_index"]
    assert source["internal_name"] == item["internal_name"]

# Exact source-object references remain distinct from candidate-only basename matches.
for row in crosswalk_rows:
    if row["exact_object_reference_count"] != "0":
        assert row["usage_evidence"] == "exact_source_object_manifest_reference"
    elif row["candidate_match_count"] != "0":
        assert row["usage_evidence"] == "unverified_same_basename_candidate"
    else:
        assert row["usage_evidence"] == "no_direct_object_manifest_path_match"

print(
    f"Validated {len(manifest['models'])} generated sprite sheets and "
    f"{len(manifest['excluded'])} preserved exclusions against "
    f"{len(catalog_rows)} source models and {len(crosswalk_rows)} usage records."
)
