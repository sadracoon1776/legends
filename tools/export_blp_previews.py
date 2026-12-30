#!/usr/bin/env python3
"""Publish recovered BLP1 PNG previews with exact source-block provenance."""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import zipfile
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", type=Path, default=Path("I_Am_Legend_Anonymous_Asset_Recovery.zip"))
    parser.add_argument("--report", type=Path, default=Path("anonymous_asset_recovery.json"))
    parser.add_argument("--out", type=Path, default=Path("assets/textures/recovered"))
    parser.add_argument("--manifest", type=Path, default=Path("assets/textures/manifest.json"))
    args = parser.parse_args()

    report = json.loads(args.report.read_text(encoding="utf-8"))
    block_hashes = {int(row["block_index"]): row["sha256"] for row in report["blocks"] if row.get("sha256")}
    named_paths: dict[int, list[dict]] = {}
    for row in report.get("named_texture_files", []):
        named_paths.setdefault(int(row["block_index"]), []).append(row)

    args.out.mkdir(parents=True, exist_ok=True)
    records = []
    with zipfile.ZipFile(args.bundle) as archive:
        for texture in report["textures"]:
            block = int(texture["block_index"])
            png_name = texture.get("png_conversion", {}).get("png")
            if not png_name:
                raise ValueError(f"BLP block {block} has no successful PNG conversion")
            source = f"recovered/png/{png_name}"
            data = archive.read(source)
            if data[:8] != b"\x89PNG\r\n\x1a\n":
                raise ValueError(f"Invalid PNG preview for BLP block {block}")
            width, height = struct.unpack(">II", data[16:24])
            if [width, height] != [
                texture["png_conversion"]["width"], texture["png_conversion"]["height"]
            ]:
                raise ValueError(f"PNG dimensions disagree with recovery report for block {block}")
            relative = f"assets/textures/recovered/block_{block:03d}.png"
            destination = Path(relative)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
            records.append({
                "block_index": block,
                "source_blp_sha256": block_hashes.get(block),
                "png_path": relative,
                "png_sha256": hashlib.sha256(data).hexdigest(),
                "width": width,
                "height": height,
                "resolved_texture_paths": sorted({row["path"] for row in named_paths.get(block, [])}),
                "name_resolution": "exact_mpq_hash_lookup" if named_paths.get(block) else None,
            })

    manifest = {
        "schema": "iamlegend.blp-preview-assets.v1",
        "source_report": "anonymous_asset_recovery.json",
        "source_bundle": args.bundle.name,
        "interpretation": "These are decoded visual previews of recovered BLP1 blocks. Unnamed blocks retain numeric identities; no filename is inferred from image appearance.",
        "summary": {
            "preview_count": len(records),
            "exactly_named_count": sum(bool(row["resolved_texture_paths"]) for row in records),
            "unnamed_count": sum(not row["resolved_texture_paths"] for row in records),
        },
        "textures": records,
    }
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("Published BLP previews:", json.dumps(manifest["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
