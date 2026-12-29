#!/usr/bin/env python3
"""Regression checks for source/recovered model crosswalk provenance."""
import csv
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def rows(name):
    with (root / name).open("r", encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


assets = rows("source_model_asset_inventory.csv")
usage = rows("recovered_model_usage_crosswalk.csv")

assert len(assets) == 64, len(assets)
assert sum(row["asset_status"] == "extracted" for row in assets) == 4
assert sum(row["asset_status"] == "not-found-in-mpq" for row in assets) == 60
assert sum(row["catalog_exact_path_match"] == "true" for row in assets) == 4
assert all(int(row["object_reference_count"]) > 0 for row in assets)

space_marie = [row for row in assets if row["source_model_path"].casefold().endswith("spacemariefinal.mdx")]
assert len(space_marie) == 1
assert space_marie[0]["asset_status"] == "not-found-in-mpq"
assert space_marie[0]["catalog_exact_path_match"] == "false"

assert len(usage) == 22, len(usage)
exact = [row for row in usage if int(row["exact_object_reference_count"]) > 0]
candidate = [row for row in usage if int(row["candidate_match_count"]) > 0]
exact_and_candidate = [row for row in usage if int(row["exact_object_reference_count"]) > 0 and int(row["candidate_match_count"]) > 0]
candidate_only = [row for row in usage if int(row["exact_object_reference_count"]) == 0 and int(row["candidate_match_count"]) > 0]
no_direct_match = [row for row in usage if int(row["exact_object_reference_count"]) == 0 and int(row["candidate_match_count"]) == 0]

assert len(exact) == 4
assert sum(int(row["exact_object_reference_count"]) for row in exact) == 9
assert len(candidate) == 11
assert len(exact_and_candidate) == 2
assert len(candidate_only) == 9
assert len(no_direct_match) == 9
assert all(row["usage_evidence"] == "exact_source_object_manifest_reference" for row in exact)
assert all(row["usage_evidence"] == "unverified_same_basename_candidate" for row in candidate_only)
assert all(row["usage_evidence"] == "no_direct_object_manifest_path_match" for row in no_direct_match)
assert all(row["candidate_match_basis"] == "same_basename_only_path_or_extension_mismatch" for row in candidate)

print("Verified 64 source model references and 22 recovered models: 4 exact, 9 candidate-only, 9 without a direct object-manifest path match.")
