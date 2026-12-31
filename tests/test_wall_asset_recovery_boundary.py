#!/usr/bin/env python3
"""Keep Wall01's standard-texture candidate distinct from recovered source art."""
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

wall_model = next(x for x in recovery["models"] if x["block_index"] == 36)
assert wall_model["internal_name"] == "Wall01"
assert wall_model["resolved_path"] == "war3mapImported\\\\Wall01.mdx"
assert wall_model["textures"] == [{
    "path": "Textures\\\\HumanTower.blp",
    "block_index": None,
    "hash_match": False,
}]

wall_dependency = next(
    x for x in dependencies["dependencies"]
    if x["source_model_block_index"] == 36
    and x["texture_path"].lower() == "textures\\\\humantower.blp"
)
assert wall_dependency["status"] == "not_found_in_source_mpq"
assert wall_dependency["texture_block_index"] is None
assert wall_dependency["recovered_texture_paths"] == []

wall_triage = next(
    x for x in triage["dependencies"]
    if x["source_model_block_index"] == 36
    and x["texture_path"].lower() == "textures\\\\humantower.blp"
)
assert wall_triage["origin_candidate"] == "warcraft_standard_path_candidate"
assert wall_triage["object_linkage"] == "unverified_same_basename_candidate"
assert wall_triage["exact_object_references"] == []
assert wall_triage["unverified_candidate_object_paths"] == [
    "war3mapImported\\\\Wall01.mdl"
]

wall_export = next(x for x in manifest["models"] if x["source_block_index"] == 36)
assert wall_export["texture_diagnostics"].startswith("Loaded 0/1 textures.")

wall_object = next(x for x in objects["objects"] if x.get("new_id") == "D00G")
assert wall_object["modifications"]["dfil"] == "war3mapImported\\\\Wall01.mdl"

print("Wall01 source boundary validated: model recovered, HumanTower texture absent, standard-path and object links candidate-only.")
