#!/usr/bin/env python3
"""Build conservative texture-origin and model-usage triage from source evidence."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


STANDARD_ROOTS = (
    "abilities\\\\",
    "buildings\\\\",
    "replaceabletextures\\\\",
    "units\\\\",
    "textures\\\\",
)


def build(audit: dict, crosswalk_rows: list[dict]) -> dict:
    model_usage = {int(row["block_index"]): row for row in crosswalk_rows}
    records = []
    for dep in audit.get("dependencies", []):
        usage = model_usage.get(int(dep["source_model_block_index"]), {})
        exact_refs = [x for x in usage.get("exact_object_references", "").split(";") if x]
        candidate_paths = [x for x in usage.get("candidate_object_paths", "").split(";") if x]
        candidate_count = int(usage.get("candidate_match_count") or 0)
        path = dep.get("texture_path") or ""
        normalized = path.replace("/", "\\\\").lower()
        if dep["status"] == "recovered_exact":
            origin = "recovered_from_source_mpq"
        elif dep["status"] == "source_mpq_reference_not_exported":
            origin = "source_mpq_block_not_exported"
        elif normalized.startswith(STANDARD_ROOTS):
            origin = "warcraft_standard_path_candidate"
        else:
            origin = "custom_or_ambiguous_external_candidate"

        if exact_refs:
            linkage = "confirmed_source_object_reference"
            priority = "high"
        elif candidate_count:
            linkage = "unverified_same_basename_candidate"
            priority = "medium"
        else:
            linkage = "no_direct_object_manifest_match"
            priority = "unassigned"

        records.append({
            "source_model_block_index": dep["source_model_block_index"],
            "source_model_internal_name": dep["source_model_internal_name"],
            "texture_path": path,
            "texture_status": dep["status"],
            "texture_block_index": dep.get("texture_block_index"),
            "origin_candidate": origin,
            "object_linkage": linkage,
            "priority": priority,
            "exact_object_references": exact_refs,
            "unverified_candidate_object_paths": candidate_paths,
            "evidence_limit": (
                "Path convention is a triage hint only; it does not prove the file exists in a Warcraft III installation."
                if origin == "warcraft_standard_path_candidate"
                else "No exact source-MPQ match; do not replace or assign without additional source evidence."
                if origin == "custom_or_ambiguous_external_candidate"
                else "Classification follows the exact MPQ recovery report."
            ),
        })

    unresolved = [x for x in records if x["texture_status"] != "recovered_exact"]
    unique_unresolved = sorted({x["texture_path"] for x in unresolved})
    summary = {
        "texture_references": len(records),
        "unique_texture_paths": len({x["texture_path"] for x in records}),
        "unresolved_references": len(unresolved),
        "unique_unresolved_paths": len(unique_unresolved),
        "standard_path_candidates": sum(x["origin_candidate"] == "warcraft_standard_path_candidate" for x in unresolved),
        "custom_or_ambiguous_candidates": sum(x["origin_candidate"] == "custom_or_ambiguous_external_candidate" for x in unresolved),
        "confirmed_object_linked_unresolved_references": sum(
            x["texture_status"] != "recovered_exact" and x["object_linkage"] == "confirmed_source_object_reference"
            for x in records
        ),
        "candidate_linked_unresolved_references": sum(
            x["texture_status"] != "recovered_exact" and x["object_linkage"] == "unverified_same_basename_candidate"
            for x in records
        ),
    }
    return {
        "schema": "iamlegend.texture-dependency-triage.v1",
        "source_audit": "assets/models/texture_dependencies.json",
        "source_crosswalk": "recovered_model_usage_crosswalk.csv",
        "classification_policy": {
            "warcraft_standard_path_candidate": "A conventional Warcraft III asset-directory prefix was observed. This is not proof the file exists in a particular game installation.",
            "custom_or_ambiguous_external_candidate": "The unresolved path does not use one of the recognized standard directory prefixes; it may be custom, renamed, or otherwise external.",
            "confirmed_source_object_reference": "The model block has an exact source-object-manifest relationship in the model usage crosswalk.",
            "unverified_same_basename_candidate": "The crosswalk reports only a same-basename or path/extension candidate; this is not a confirmed assignment.",
            "no_direct_object_manifest_match": "No direct source-object-manifest model path match is recorded.",
        },
        "summary": summary,
        "dependencies": records,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", type=Path, default=Path("assets/models/texture_dependencies.json"))
    parser.add_argument("--crosswalk", type=Path, default=Path("recovered_model_usage_crosswalk.csv"))
    parser.add_argument("--out", type=Path, default=Path("assets/models/texture_dependency_triage.json"))
    args = parser.parse_args()
    audit = json.loads(args.audit.read_text(encoding="utf-8"))
    with args.crosswalk.open(encoding="utf-8", newline="") as stream:
        crosswalk = list(csv.DictReader(stream))
    result = build(audit, crosswalk)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\\n", encoding="utf-8")
    print("Texture dependency triage:", json.dumps(result["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
