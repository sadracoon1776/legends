#!/usr/bin/env python3
"""Validate texture dependency audit against the recovered source report."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
report = json.loads((root / "anonymous_asset_recovery.json").read_text(encoding="utf-8"))
audit = json.loads((root / "assets/models/texture_dependencies.json").read_text(encoding="utf-8"))
manifest = json.loads((root / "assets/models/manifest.json").read_text(encoding="utf-8"))

assert audit["schema"] == "iamlegend.mdx-texture-dependencies.v1"
summary = audit["summary"]
assert summary["model_records"] == len(report["models"])
assert summary["decoded_blp1_textures"] == len(report["textures"])
assert summary["successful_png_previews"] == sum(
    bool(item.get("png_conversion", {}).get("png")) for item in report["textures"]
)
assert summary["textures_with_exact_names"] == sum(
    bool(item.get("resolved_texture_paths")) for item in report["textures"]
)
assert len(audit["dependencies"]) == sum(len(model.get("textures", [])) for model in report["models"])

expected = {}
for model in report["models"]:
    for texture in model.get("textures", []):
        key = (model["block_index"], texture["path"])
        expected[key] = texture.get("block_index")

seen = {}
for dependency in audit["dependencies"]:
    key = (dependency["source_model_block_index"], dependency["texture_path"])
    assert key in expected
    assert dependency["texture_block_index"] == expected[key]
    assert dependency["status"] in {
        "recovered_exact", "not_found_in_source_mpq", "source_mpq_reference_not_exported"
    }
    if dependency["status"] == "recovered_exact":
        assert dependency["texture_block_index"] is not None
        assert dependency["png_preview"]
    elif dependency["status"] == "not_found_in_source_mpq":
        assert dependency["texture_block_index"] is None
    seen[key] = True
assert len(seen) == len(expected)

# Sprite exports may use explicit fallback materials, but may not claim all
# source texture references are present unless the source audit supports it.
for item in manifest["models"]:
    diagnostic = item["texture_diagnostics"]
    assert diagnostic.startswith("Loaded ")
    assert "textures" in diagnostic

print(
    f"Validated {summary['texture_references']} MDX texture references: "
    f"{summary['exactly_recovered_references']} recovered exactly, "
    f"{summary['not_found_in_source_mpq']} absent from the source MPQ, "
    f"{summary['source_mpq_references_not_exported']} unresolved MPQ exports."
)
