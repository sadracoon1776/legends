# Complete repository file integration matrix

Audited against the complete `main` tree (45 files before this matrix was added; 46 files after it was added, across 3 directories). The active target is the standalone HTML5 I Am Legend game. Warcraft III files are source evidence only.

## Runtime and canonical launch files

| File | Role | Game integration | Decision |
|---|---|---|---|
| `index.html` | GitHub Pages launch point | Byte-identical to the active game | Keep; Pages requires this name |
| `I_Am_Legend.html` | Standalone game runtime | Canonical playable build; terrain, placements, and converted mechanics embedded | Keep; direct standalone entry point |

The two HTML files intentionally have identical content but distinct deployment roles. Deleting either would break a supported launch route.

## Canonical source preservation

| File | Role | Game integration | Decision |
|---|---|---|---|
| `I_Am_Legend_Source_Archive.html` | 162-record offline historical archive | Accessible from the game; source evidence is not executed | Keep as immutable historical reference |
| `I_Am_Legend_Source_Workbench.zip` | Extracted source, parser/build tools, tests, original WPM and object data | Development source for pending conversion; includes the 1024×1024 pathing grid | Keep as canonical rebuild workbench |

The workbench contains the original `war3map.wpm`, the parsed `source_data/pathing.json`, object-table extracts, parsers and tests. The pathing coordinate model is not yet fully verified against live map behavior, so its data must not be discarded or treated as collision truth yet.

## Source code and build tooling

| File | Role | Game integration | Decision |
|---|---|---|---|
| `war3map.j` | Recovered original JASS | Trigger source for implemented and pending mechanics | Keep until all relevant triggers are ported and verified |
| `inspect_mpq.py` | MPQ inspection utility | Supports source extraction/recovery | Keep with source tooling |

## Gameplay and trigger evidence

| File | Role | Game integration | Decision |
|---|---|---|---|
| `gameplay_source_spec.json` | Consolidated gameplay specification | Used as source for mode and trigger conversion | Keep; unfinished systems remain |
| `all_trigger_catalog.json` | Full trigger catalog | Selected trigger behavior ported; remainder is evidence | Keep |
| `mission_trigger_catalog.json` | Story/mission trigger records | 16 Story records surfaced in the Quest Journal; mission mechanics unfinished | Keep |
| `trigger_dependency_graph.json` | Trigger relationships | Reference for multi-trigger conversion | Keep |
| `trigger_recovery_audit.json` | Trigger extraction/recovery audit | Verification evidence | Keep |
| `jass_source_audit.json` | JASS function/trigger index | Source navigation and provenance | Keep |
| `infected_combat_audit.json` | Infected combat evidence | Partially converted; several stats/behaviors provisional | Keep |
| `infected_lifecycle_audit.json` | Infected lifecycle evidence | Jumper blink and selected lifecycle behavior converted | Keep |
| `infected_roster_audit.json` | Infected roster | Infected types partially represented | Keep |
| `infected_systems_audit.json` | Infected system evidence | Day/night and spawn behavior partially converted | Keep |
| `weapon_ammo_audit.json` | Weapon/ammunition source data | Five browser weapon slots, ammo/reload and selected splash effects converted; 53 original I00C Ammo Box placements and item identity embedded | Keep; weapon behavior and pickup quantity still have unresolved source details |
| `custom_skin.json` | Original UI/skin strings | HUD labels and kill-score mapping partly converted | Keep |
| `custom_skin_asset_audit.json` | Skin asset verification | Reference and asset provenance | Keep |
| `aux_object_catalog.csv` | Auxiliary W3H/W3Q records | Not represented by the main object manifest | Keep |
| `aux_object_tables_summary.json` | Auxiliary table summary | Supports auxiliary object interpretation | Keep |

## World, terrain, objects and map geometry

| File | Role | Game integration | Decision |
|---|---|---|---|
| `terrain.json` | Original W3E terrain grid | 257×257 terrain embedded in the game | Keep as editable source |
| `doodads.json` | Original W3D placement records | 6,063 placements embedded in the game | Keep as editable source |
| `resolved_doodad_placements.json` | Resolved placement data | Placement set embedded; unresolved models remain | Keep |
| `resolved_doodad_summary.json` | Resolution counts/summary | Audit summary | Keep; useful for checking resolution coverage |
| `source_object_manifest.json` | Custom object definitions | Only a subset resolves to custom definitions; unresolved objects remain | Keep |
| `map_info.json` | Original map metadata | Used for source map identity and configuration | Keep |
| `pathing_summary.json` | WPM header and flag counts | Summary only; full pathing grid remains in workbench | Keep |
| `pathing_source_index.png` | Pathing visualization | Reference only; pathing/collision not yet ported | Keep |
| `world_grid_alignment.json` | Terrain/pathing/placement coordinate alignment | Geometric candidate; axis orientation and raw flag semantics unverified | Keep |
| `world_grid_alignment_preview.png` | Alignment diagnostic image | Reference only | Keep |
| `doodad_placement_index.png` | Placement diagnostic image | Reference only | Keep |
| `terrain_source_index.png` | Terrain diagnostic image | Reference only | Keep |
| `minimap_markers.json` | Original minimap markers | Map navigation/reference data | Keep |
| `minimap_marker_overlay.png` | Marker overlay preview | Reference only | Keep |
| `shadow_map_audit.json` | Shadow map extraction audit | Shadow semantics not yet ported | Keep |

## MPQ extraction diagnostics and source asset

| File | Role | Game integration | Decision |
|---|---|---|---|
| `mpq_inventory.csv` | Extracted MPQ inventory | Source provenance and unresolved asset tracking | Keep |
| `mpq_unmatched_blocks.csv` | Unmatched MPQ blocks | Recovery evidence; archive is not fully decoded | Keep |
| `BTNRifle Ammo.png` | Recovered original I00C Ammo Box item icon | Loaded by the browser runtime and rendered as the source-item badge above each recovered Ammo Box pickup | Keep; active runtime dependency |

## Documentation and validation

| File | Role | Decision |
|---|---|---|
| `README.md` | Project entry point and play instructions | Keep |
| `SOURCE_STATUS.md` | Conversion status and uncertainty ledger | Keep |
| `docs/PROJECT_LAYOUT.md` | Repository architecture | Keep |
| `docs/SOURCE_INTEGRATION_INDEX.md` | Source-to-game integration record | Keep |
| `docs/VERIFICATION.md` | Static and runtime verification record | Keep |
| `docs/FILE_INTEGRATION_MATRIX.md` | Complete tracked-file inventory and integration/deletion decisions | Keep; this audit is the consolidation ledger |
| `.github/workflows/validate-game.yml` | CI validation of entry points, scripts, and source integrations | Keep |

## Consolidation and deletion results

The tracked tree has one exact duplicate-content group: `index.html` and `I_Am_Legend.html`. They are deliberately retained because they are the Pages entry point and standalone game entry point, respectively.

Earlier committed cleanup already removed superseded generated HTML reports, old packaged snapshots, redundant placement exports, the flattened object catalog, duplicate images, obsolete random-spawn code, and unrelated artifacts. Those deletions are recorded in the commit history and integration documentation.

No other current file is safe to delete merely because some of its contents have been used. The remaining machine-readable source records, audits, images, and extraction diagnostics support unfinished Story, Death Match, pathing/collision, object/model, infected lifecycle, vehicle/weapon, buff, upgrade, and progression work. The canonical archive/workbench preserve recovery options, while the top-level structured files keep active conversion and review practical.

## Next merge order

1. Verify WPM row/axis orientation and raw flag meanings against map landmarks and actual walkability.
2. Convert pathing to browser collision and movement, with tests for source-coordinate samples and known walkable/blocked landmarks.
3. Resolve object definitions and imported models; map known object FourCCs to browser entities.
4. Finish remaining infected lifecycle/abilities and weapon/vehicle interactions.
5. Implement Story mission events and Death Match from recovered trigger dependencies.
6. Convert buffs, upgrades, and progression only after source behavior is corroborated.

A source record is considered removable only after its information has been merged into the runtime or a canonical machine-readable archive, its consumers/tests have been updated, and a validation pass proves the deletion does not remove an active dependency.
