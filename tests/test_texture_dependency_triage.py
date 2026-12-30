# Keep standard Warcraft path detection aligned with the exporter's normalized single-separator prefixes.
#!/usr/bin/env python3
"""Validate conservative texture dependency triage and its evidence boundaries."""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
audit = json.loads((root / "assets/models/texture_dependencies.json").read_text(encoding="utf-8"))
triage = json.loads((root / "assets/models/texture_dependency_triage.json").read_text(encoding="utf-8"))
with (root / "recovered_model_usage_crosswalk.csv").open(encoding="utf-8", newline="") as stream:
    crosswalk = {int(row["block_index"]): row for row in csv.DictReader(stream)}

assert triage["schema"] == "iamlegend.texture-dependency-triage.v1"
assert len(triage["dependencies"]) == len(audit["dependencies"])
assert triage["summary"]["texture_references"] == 94
assert triage["summary"]["unresolved_references"] == 77
assert triage["summary"]["standard_path_candidates"] == 75
assert triage["summary"]["custom_or_ambiguous_candidates"] == 2

for source, item in zip(audit["dependencies"], triage["dependencies"]):
    assert item["source_model_block_index"] == source["source_model_block_index"]
    assert item["texture_path"] == source["texture_path"]
    assert item["texture_status"] == source["status"]
    usage = crosswalk.get(int(source["source_model_block_index"]), {})
    exact_refs = [x for x in usage.get("exact_object_references", "").split(";") if x]
    if exact_refs:
        assert item["object_linkage"] == "confirmed_source_object_reference"
        assert item["exact_object_references"] == exact_refs
    elif int(usage.get("candidate_match_count") or 0):
        assert item["object_linkage"] == "unverified_same_basename_candidate"
    else:
        assert item["object_linkage"] == "no_direct_object_manifest_match"

    if source["status"] == "recovered_exact":
        assert item["origin_candidate"] == "recovered_from_source_mpq"
    elif (source.get("texture_path") or "").replace("/", "\\").lower().startswith((
        "abilities\\", "buildings\\", "replaceabletextures\\", "units\\", "textures\\"
    )):
        assert item["origin_candidate"] == "warcraft_standard_path_candidate"
        assert item["evidence_limit"].startswith("Path convention is a triage hint only")
    elif item["origin_candidate"] == "warcraft_standard_path_candidate":
        assert item["evidence_limit"].startswith("Path convention is a triage hint only")
    else:
        assert item["origin_candidate"] in {
            "custom_or_ambiguous_external_candidate",
            "source_mpq_block_not_exported",
        }

assert triage["summary"]["confirmed_object_linked_unresolved_references"] == sum(
    x["texture_status"] != "recovered_exact"
    and x["object_linkage"] == "confirmed_source_object_reference"
    for x in triage["dependencies"]
)
print("Validated conservative texture triage for all 94 MDX texture references.")
