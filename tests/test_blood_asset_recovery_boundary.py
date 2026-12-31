#!/usr/bin/env python3
"""Keep the Blood asset's source-evidence boundary explicit."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
recovery = json.loads((root / "anonymous_asset_recovery.json").read_text(encoding="utf-8"))
dependencies = json.loads(
    (root / "assets/models/texture_dependencies.json").read_text(encoding="utf-8")
)
triage = json.loads(
    (root / "assets/models/texture_dependency_triage.json").read_text(encoding="utf-8")
)
manifest = json.loads((root / "assets/models/manifest.json").read_text(encoding="utf-8"))
objects = json.loads((root / "source_object_manifest.json").read_text(encoding="utf-8"))

blood_model = next(x for x in recovery["models"] if x["block_index"] == 35)
assert blood_model["internal_name"] == "Blood"
assert blood_model["resolved_path"] == "war3mapImported\\\\Blood.mdx"
assert blood_model["textures"] == [{
    "path": "textures\\\\BloodSplash.blp",
    "block_index": None,
    "hash_match": False,
}]

blood_dependency = next(
    x for x in dependencies["dependencies"]
    if x["source_model_block_index"] == 35
    and x["texture_path"].lower() == "textures\\\\bloodsplash.blp"
)
assert blood_dependency["status"] == "not_found_in_source_mpq"
assert blood_dependency["texture_block_index"] is None
assert blood_dependency["recovered_texture_paths"] == []

blood_triage = next(
    x for x in triage["dependencies"]
    if x["source_model_block_index"] == 35
    and x["texture_path"].lower() == "textures\\\\bloodsplash.blp"
)
assert blood_triage["object_linkage"] == "unverified_same_basename_candidate"
assert blood_triage["exact_object_references"] == []
assert blood_triage["unverified_candidate_object_paths"] == [
    "war3mapImported\\\\blood.mdl"
]

blood_export = next(x for x in manifest["models"] if x["source_block_index"] == 35)
assert blood_export["texture_diagnostics"].startswith("Loaded 0/1 textures.")

blood_object = next(
    x for x in objects["objects"]
    if x.get("new_id") == "D00C"
)
assert blood_object["modifications"]["dfil"] == "war3mapImported\\\\blood.mdl"

print("Blood source boundary validated: model recovered, texture absent, object linkage candidate-only.")
