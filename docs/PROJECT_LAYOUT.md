# Repository layout and consolidation

## Active runtime

| Path | Role |
|---|---|
| index.html | GitHub Pages entry point; byte-identical to the active game |
| I_Am_Legend.html | Single-file HTML5 game runtime |
| I_Am_Legend_Source_Archive.html | Full 162-record offline historical source archive |
| I_Am_Legend_Source_Workbench.zip | Canonical extracted-data, tooling, and test bundle |

The active HTML embeds the original W3E terrain grid and all 6,063 W3D placement records. The in-game Quest Journal contains the 16 recovered Story trigger records as source evidence, not as implemented Story logic.

## Structured source evidence

The repository retains structured JSON/CSV records needed for unfinished conversion: JASS/trigger catalogs, mission and dependency evidence, infected and weapon audits, object definitions/manifests, map metadata, minimap markers, custom-skin records, terrain and placement exports, and diagnostic previews. The flattened `source_object_catalog.csv` view was removed because all 433 records are represented in the richer object manifest; the separate auxiliary-object catalog remains.

The source workbench ZIP retains additional extracted payloads (including WPM pathing and object-table data), parser/build tools, and tests. The full HTML source archive preserves the historical 162-record collection.

Generated HTML report views and old packaged snapshots were removed after their structured counterparts and canonical source bundles were retained. A stale duplicate status file, a duplicate PNG with identical blob content, and an unrelated arcade build ZIP were also removed.

## Provenance rules

1. Original map data and extracted payloads are evidence, not automatically implemented gameplay.
2. Source-confirmed behavior must remain distinct from browser adaptations and unresolved values.
3. Do not discard structured source data while its fields or semantics remain unimplemented.
4. The target is a standalone HTML5 recreation of the I Am Legend experience, not a Warcraft III runtime/platform clone.
5. Keep the active game self-contained in one HTML file; preserve source evidence in the canonical archive/workbench.
