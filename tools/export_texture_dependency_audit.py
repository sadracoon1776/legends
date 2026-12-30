#!/usr/bin/env python3
"""Export a provenance-preserving audit of MDX texture dependencies."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def build(report: dict) -> dict:
    texture_by_block = {int(item["block_index"]): item for item in report.get("textures", [])}
    named_by_block: dict[int, list[dict]] = {}
    for item in report.get("named_texture_files", []):
        named_by_block.setdefault(int(item["block_index"]), []).append(item)

    dependencies = []
    for model in report.get("models", []):
        for texture in model.get("textures", []):
            block = texture.get("block_index")
            recovered = texture_by_block.get(int(block)) if block is not None else None
            if recovered and recovered.get("png_conversion", {}).get("png"):
                status = "recovered_exact"
            elif block is None:
                status = "not_found_in_source_mpq"
            else:
                status = "source_mpq_reference_not_exported"
            dependencies.append({
                "source_model_block_index": model["block_index"],
                "source_model_path": model.get("resolved_path"),
                "source_model_internal_name": model.get("internal_name"),
                "texture_path": texture.get("path"),
                "texture_block_index": block,
                "status": status,
                "name_resolution": "exact_mpq_hash_lookup" if block is not None else None,
                "recovered_texture_paths": sorted({
                    item["path"] for item in named_by_block.get(int(block), [])
                }) if block is not None else [],
                "png_preview": recovered.get("png_conversion", {}).get("png") if recovered else None,
            })

    texture_inventory = []
    for item in report.get("textures", []):
        texture_inventory.append({
            "block_index": item["block_index"],
            "resolved_texture_paths": item.get("resolved_texture_paths", []),
            "name_resolution": item.get("name_resolution"),
            "png_conversion": item.get("png_conversion"),
        })

    counts = {
        "model_records": len(report.get("models", [])),
        "texture_references": len(dependencies),
        "exactly_recovered_references": sum(x["status"] == "recovered_exact" for x in dependencies),
        "not_found_in_source_mpq": sum(x["status"] == "not_found_in_source_mpq" for x in dependencies),
        "source_mpq_references_not_exported": sum(x["status"] == "source_mpq_reference_not_exported" for x in dependencies),
        "decoded_blp1_textures": len(texture_inventory),
        "textures_with_exact_names": sum(bool(x["resolved_texture_paths"]) for x in texture_inventory),
        "textures_without_recovered_names": sum(not x["resolved_texture_paths"] for x in texture_inventory),
        "successful_png_previews": sum(bool(x.get("png_conversion", {}).get("png")) for x in texture_inventory),
    }
    return {
        "schema": "iamlegend.mdx-texture-dependencies.v1",
        "source_report": "anonymous_asset_recovery.json",
        "interpretation": {
            "recovered_exact": "The source MDX path resolved to a source MPQ block and that BLP block was decoded and converted to PNG.",
            "not_found_in_source_mpq": "The MDX texture path did not resolve in the original map MPQ; this may be a Warcraft III base-game dependency or an unavailable external asset.",
            "source_mpq_reference_not_exported": "The MDX path resolved to an MPQ block, but no decoded BLP output is recorded for that block.",
            "name_resolution": "Texture paths are retained only when established by exact MPQ hash lookup. Similar filenames are never treated as a match.",
        },
        "summary": counts,
        "dependencies": dependencies,
        "texture_inventory": texture_inventory,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, default=Path("anonymous_asset_recovery.json"))
    parser.add_argument("--out", type=Path, default=Path("assets/models/texture_dependencies.json"))
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    result = build(report)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Texture dependency audit:", json.dumps(result["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
