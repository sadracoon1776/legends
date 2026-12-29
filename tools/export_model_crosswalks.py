#!/usr/bin/env python3
"""Build provenance-safe crosswalks between source object data and recovered MDX files."""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

MODEL_SUFFIXES = (".mdx", ".mdl")


def normalize(path: str) -> str:
    return path.replace("\\", "/").casefold()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def collect_object_references(manifest: dict) -> dict[str, list[str]]:
    references: dict[str, list[str]] = defaultdict(list)
    for record in manifest.get("objects", []):
        source_file = str(record.get("source_file", ""))
        base_id = str(record.get("base_id", ""))
        for field, value in (record.get("modifications") or {}).items():
            if isinstance(value, str) and value.casefold().endswith(MODEL_SUFFIXES):
                references[normalize(value)].append(f"{source_file}:{base_id}.{field}")
    return references


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--asset-out", type=Path, required=True)
    parser.add_argument("--usage-out", type=Path, required=True)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    catalog = read_csv(args.catalog)
    candidates = read_csv(args.candidates)
    object_refs = collect_object_references(manifest)

    catalog_by_path = {normalize(row["path"]): row for row in catalog if row.get("path")}
    candidates_by_path: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in candidates:
        if row.get("recovered_path"):
            candidates_by_path[normalize(row["recovered_path"])].append(row)

    asset_rows: list[dict[str, str]] = []
    for asset in manifest.get("assets", []):
        path = str(asset.get("path", ""))
        if not path.casefold().endswith(MODEL_SUFFIXES):
            continue
        key = normalize(path)
        exact_refs = sorted(set(object_refs.get(key, [])))
        catalog_row = catalog_by_path.get(key)
        asset_rows.append({
            "source_model_path": path,
            "asset_status": str(asset.get("status", "")),
            "asset_bytes": str(asset.get("bytes", "")),
            "block_index": str(asset.get("block_index", "")),
            "local_file": str(asset.get("local_file", "")),
            "catalog_exact_path_match": "true" if catalog_row else "false",
            "catalog_path": str(catalog_row.get("path", "")) if catalog_row else "",
            "object_reference_count": str(len(exact_refs)),
            "object_references": ";".join(exact_refs),
        })
    asset_rows.sort(key=lambda row: (normalize(row["source_model_path"]), row["source_model_path"]))

    usage_rows: list[dict[str, str]] = []
    for model in catalog:
        path = str(model.get("path", ""))
        key = normalize(path)
        exact_refs = sorted(set(object_refs.get(key, [])))
        candidate_refs = candidates_by_path.get(key, [])
        candidate_paths = sorted({str(row.get("object_path", "")) for row in candidate_refs})
        candidate_bases = sorted({str(row.get("match_basis", "")) for row in candidate_refs})
        if exact_refs:
            evidence = "exact_source_object_manifest_reference"
        elif candidate_refs:
            evidence = "unverified_same_basename_candidate"
        else:
            evidence = "no_direct_object_manifest_path_match"
        usage_rows.append({
            "recovered_path": path,
            "block_index": str(model.get("block_index", "")),
            "internal_name": str(model.get("internal_name", "")),
            "structural_class": str(model.get("structural_class", "")),
            "exact_object_reference_count": str(len(exact_refs)),
            "exact_object_references": ";".join(exact_refs),
            "candidate_match_count": str(len(candidate_refs)),
            "candidate_object_paths": ";".join(candidate_paths),
            "candidate_match_basis": ";".join(candidate_bases),
            "usage_evidence": evidence,
        })
    usage_rows.sort(key=lambda row: (normalize(row["recovered_path"]), row["recovered_path"]))

    write_csv(args.asset_out, [
        "source_model_path", "asset_status", "asset_bytes", "block_index", "local_file",
        "catalog_exact_path_match", "catalog_path", "object_reference_count", "object_references",
    ], asset_rows)
    write_csv(args.usage_out, [
        "recovered_path", "block_index", "internal_name", "structural_class",
        "exact_object_reference_count", "exact_object_references",
        "candidate_match_count", "candidate_object_paths", "candidate_match_basis", "usage_evidence",
    ], usage_rows)

    exact_models = sum(bool(row["exact_object_reference_count"] != "0") for row in usage_rows)
    candidate_models = sum(bool(row["candidate_match_count"] != "0") for row in usage_rows)
    print(
        f"Wrote {len(asset_rows)} source model references "
        f"({sum(row['asset_status'] == 'extracted' for row in asset_rows)} extracted) and "
        f"{len(usage_rows)} recovered model usage rows "
        f"({exact_models} exact, {candidate_models} with unverified basename candidates)."
    )


if __name__ == "__main__":
    main()
