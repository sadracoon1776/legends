# Complete repository file integration matrix

Audited against the complete `main` tree before this audit document was added: 84 tracked files across 13 directories (97 tree entries including directories). The active target is the standalone HTML5 I Am Legend game. Warcraft III files are source evidence only.

## Runtime and canonical launch files

| File | Role | Game integration | Decision |
|---|---|---|---|
| `index.html` | GitHub Pages launch point | Byte-identical to the active game | Keep; Pages requires this name |
| `I_Am_Legend.html` | Standalone game runtime | Canonical playable build; terrain, placements, 22 source gate instances, and converted mechanics embedded | Keep; direct standalone entry point |

The two HTML files intentionally have identical content but distinct deployment roles. Deleting either would break a supported launch route.

## Canonical source preservation

| File | Role | Game integration | Decision |
|---|---|---|---|
| `I_Am_Legend_Source_Archive.html` | 162-record offline historical archive | Accessible from the game; source evidence is not executed | Keep as immutable historical reference |
| `I_Am_Legend_Source_Workbench.zip` | Extracted source, parser/build tools, tests, original WPM and object data | Development source for pending conversion; includes the 1024×1024 pathing grid | Keep as canonical rebuild workbench |
| `I_Am_Legend_Anonymous_Asset_Recovery.zip` | All 89 decoded anonymous MPQ blocks, 22 hash-confirmed MDX model paths, 20 hash-confirmed BLP texture paths, 30 PNG previews, 20 WAVE files, codec source, and recovery tools | Recovered source assets are preserved but not yet integrated into browser rendering or sound events | Keep as canonical recovered-asset bundle |
| `anonymous_asset_recovery.json` | Block-level recovery report and source-map SHA-256 | All 89 anonymous blocks decoded; 22 model paths and 20 texture paths hash-resolved; 30 BLP-to-PNG previews and 20 WAVE metadata records retained | Keep as machine-readable recovery ledger |

The workbench contains the original `war3map.wpm`, the parsed `source_data/pathing.json`, object-table extracts, parsers and tests. The separate anonymous asset bundle preserves all 89 anonymous blocks, 20 WAVE files, converted BLP previews, parsed model catalog, candidate crosswalk, and their provenance. `tools/inspect_wpm.py` now validates the WPM header, opaque extension, grid size, and raw flag histogram in CI. The row/axis coordinate model is not yet verified against live map behavior, so its data must not be treated as collision truth yet.

## Source code and build tooling

| File | Role | Game integration | Decision |
|---|---|---|---|
| `war3map.j` | Recovered original JASS | Trigger source; 22 exact gate placements and their initial states are integrated; 217 fixed map item placements are parsed into runtime pickups (53 Ammo Boxes are collectible; among the other 164, 49 equip weapons, 12 deploy Ammo Boxes, 6 apply the source-documented Stimpack duration with provisional speed magnitude, and 97 remain inspect-only) | Keep until all relevant triggers and item effects are ported and verified |
| `inspect_mpq.py` | MPQ inspection utility | Supports source extraction/recovery | Keep with source tooling |
| `tools/inspect_wpm.py` | Reproducible WPM payload inspector | Reads the canonical workbench ZIP and validates MP3W header, 1024 × 1024 dimensions, payload size, and raw flag histogram; does not infer axis orientation or flag semantics | Keep; CI pathing-source integrity check |
| `tools/validate_pathing_alignment.py` | WPM row-orientation landmark validator | Cross-checks all 11 W3I player starts against all 11 type-2 minimap markers and verifies top-down Y inversion; does not claim full cell collision validation | Keep; CI geometry check |
| `tools/build_pathing_payload.py` | WPM-to-browser collision payload builder | Extracts the validated 0x02 no-walk bit, run-length encodes the 1024 × 1024 grid, embeds it into both standalone HTML entry points, and verifies round-trip integrity | Keep; deterministic runtime data builder |
| `tools/recover_anonymous_mpq_assets.py` | Reproducible anonymous MPQ recovery and asset conversion | Reopens the original W3X, decodes all anonymous blocks including Huffman+ADPCM sectors, resolves only hash-confirmed names, converts BLP1 textures, indexes WAVE audio, and emits a provenance bundle | Keep; source extraction and asset conversion tool |
| `tools/mpqcodec/` | Bundled MPQ adaptive Huffman and mono IMA ADPCM codec | Decodes the former `0x41` sectors; Go unit tests and vet run in CI; upstream Apache-2.0 license and notice are retained | Keep; required source decompression dependency |
| `tools/model-catalog/` | Pinned MDX parser and geometry catalog generator | Uses war3-model 4.0.1; all 22 recovered named MDX files parse; MIT license and package lock retained | Keep; required source-model inspection tool |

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
| `weapon_ammo_audit.json` | Weapon/ammunition source data | Seven browser weapon slots, ammo/reload and selected splash effects converted; 53 original I00C Ammo Box placements and item identity embedded | Keep; weapon behavior and pickup quantity still have unresolved source details |
| `war3map.j` periodic item trigger | `Trig_Death_Actions` / `InitTrig_Death` | 34-item supply batch is spawned every 130 seconds at random playable-map locations; unverified item effects remain inspect-only | Keep as source trigger evidence until all item behavior is verified |
| `custom_skin.json` | Original UI/skin strings | HUD labels and kill-score mapping partly converted | Keep |
| `custom_skin_asset_audit.json` | Skin asset verification | Reference and asset provenance | Keep |
| `aux_object_catalog.csv` | Auxiliary W3H/W3Q records | Not represented by the main object manifest | Keep |


## World, terrain, objects and map geometry

| File | Role | Game integration | Decision |
|---|---|---|---|
| `terrain.json` | Original W3E terrain grid | 257×257 terrain embedded in the game | Keep as editable source |
| `doodads.json` | Original W3D placement records | 6,063 placements embedded in the game; 516 custom doodads and B000 bridge-like object use type-specific browser silhouettes | Keep as editable source |
| `resolved_doodad_placements.json` | Resolved placement data | 521 custom-matched placements (516 doodads, 5 destructibles); custom visuals are procedural approximations. 5,542 remain unmatched to custom definitions | Keep |

| `source_object_manifest.json` | Custom object definitions | Runtime embeds a compact item catalog (rawcode, base-item ID, and recovered descriptions) for in-game inspection; unresolved object definitions remain | Keep; canonical source for item metadata |
| `map_info.json` | Original map metadata | Used for source map identity and configuration | Keep |

| `pathing_source_index.png` | Pathing visualization | Reference image; no runtime dependency | Keep |
| `world_grid_alignment.json` | Terrain/pathing/placement coordinate alignment | Standard MP3W flag bits and raw histogram CI-verified; top-down Y orientation corroborated by 11 player-start/minimap-marker pairs; 0x02 no-walk mask embedded and used by shared movement collision; interactive play-test pending | Keep |
| `world_grid_alignment_preview.png` | Alignment diagnostic image | Reference only | Keep |
| `doodad_placement_index.png` | Placement diagnostic image | Reference only | Keep |
| `terrain_source_index.png` | Terrain diagnostic image | Reference only | Keep |
| `minimap_markers.json` | Original minimap markers | Map navigation/reference data | Keep |
| `minimap_marker_overlay.png` | Marker overlay preview | Reference only | Keep |


## Consolidated source audit summary

| File | Role | Game integration | Decision |
|---|---|---|---|
| `source_audit_summary.json` | Canonical consolidation of WPM header/flag counts, resolved doodad coverage by FourCC, raw shadow payload audit, and auxiliary W3H/W3Q table summary | Preserves all four original summary records without discarding underlying source datasets | Keep as the single summary record |

## MPQ extraction diagnostics and source asset

| File | Role | Game integration | Decision |
|---|---|---|---|
| `mpq_inventory.csv` | Extracted MPQ inventory | Source provenance and unresolved asset tracking | Keep |
| `mpq_unmatched_blocks.csv` | Original unmatched MPQ inventory | Historical inventory before anonymous-block decompression and hash-based path recovery | Keep as prior audit evidence |
| `anonymous_asset_recovery.json` | Current anonymous-block recovery report | Records 89/89 decoded anonymous blocks, including 35 MDX, 30 BLP1, 20 WAVE, one [Misc] and three opaque payloads; 22 model and 20 texture paths hash-resolved | Keep; current recovery ledger |
| `I_Am_Legend_Anonymous_Asset_Recovery.zip` | Raw recovered anonymous assets, named model/texture aliases, PNG previews, scripts, and manifest | All anonymous blocks decoded; BLP textures converted to PNG; MDX models catalogued and inspectable offline; audio preserved with metadata; most model, texture and audio assets are not yet wired to gameplay | Keep as canonical recovery bundle |
| `BTNRifle Ammo.png` | Recovered original I00C Ammo Box item icon | Loaded by the browser runtime and rendered as the source-item badge above each recovered Ammo Box pickup | Keep; active runtime dependency |

## Documentation and validation

| File | Role | Decision |
|---|---|---|
| `README.md` | Project entry point and play instructions | Keep |
| `SOURCE_STATUS.md` | Conversion status and uncertainty ledger | Keep |
| `docs/SOURCE_INTEGRATION_INDEX.md` | Source-to-game integration record | Keep |
| `docs/VERIFICATION.md` | Static and runtime verification record | Keep |
| `docs/BUILD_PROGRESS.md` | Current conversion estimate and remaining workstreams | Keep; single progress ledger |
| `docs/FILE_INTEGRATION_MATRIX.md` | Complete tracked-file inventory and integration/deletion decisions | Keep; this audit is the consolidation ledger |
| `tests/test_anonymous_asset_recovery.py` | Deterministic checks for the anonymous MPQ report and bundle | Verifies source hash, 89/89 decode count, 22/20 exact paths, 30 BLP conversions, and 20 valid WAVE files | Keep; CI regression test |
| `.github/workflows/validate-game.yml` | CI validation of entry points, scripts, source integrations, and anonymous asset recovery | Keep |

## Consolidation and deletion results

The tracked tree has one exact duplicate-content group: `index.html` and `I_Am_Legend.html`. They are deliberately retained because they are the Pages entry point and standalone game entry point, respectively.

Earlier committed cleanup already removed superseded generated HTML reports, old packaged snapshots, redundant placement exports, the flattened object catalog, duplicate images, obsolete random-spawn code, unrelated artifacts, and the now-consolidated `docs/PROJECT_LAYOUT.md` summary. This pass merged `pathing_summary.json`, `resolved_doodad_summary.json`, `shadow_map_audit.json`, and `aux_object_tables_summary.json` without loss into `source_audit_summary.json`, then removed the four standalone summary files. Those deletions are recorded in the commit history and integration documentation.

No other current file is safe to delete merely because some of its contents have been used. The remaining machine-readable source records, audits, images, and extraction diagnostics support unfinished Story, Death Match, pathing/collision, object/model, infected lifecycle, Tank/vehicle behavior, the 97 remaining static item effects, buff, upgrade, and progression work. The 164 additional static item placements are represented in the runtime: 49 source weapon pickups now equip browser weapons through source-trigger mappings, while 97 remain inspectable pending effects. The canonical archive/workbench preserve recovery options, while the top-level structured files keep active conversion and review practical.


### Consolidated repository architecture and preservation rules

- The active build is a self-contained single-file HTML5 game. `index.html` and `I_Am_Legend.html` are intentionally identical but serve different launch routes: GitHub Pages and direct standalone play.
- The game embeds the original 257 × 257 W3E terrain grid and all 6,063 W3D placement records. The 16 recovered Story trigger records in the Quest Journal remain a source index, not an implemented Story campaign.
- Structured JSON/CSV evidence is retained for unfinished conversion: JASS and trigger catalogs, mission/dependency records, infected and weapon audits, object definitions, map metadata, minimap markers, custom-skin records, terrain/placement exports, and diagnostic previews.
- The flattened `source_object_catalog.csv` was removed because its 433 records are represented in the richer `source_object_manifest.json`; the auxiliary-object catalog remains because it covers separate W3H/W3Q records.
- The canonical workbench ZIP preserves the full WPM pathing grid, object-table payloads, parser/build tools, and tests. The offline HTML archive preserves the 162-record historical collection.
- Earlier cleanup removed generated HTML report views after their structured counterparts were retained, superseded ZIP snapshots, redundant placement exports, a stale duplicate status file, a byte-identical duplicate PNG, and an unrelated arcade build ZIP.

### Source-preservation and deletion criteria

1. Original map data and extracted payloads are evidence, not automatically implemented gameplay.
2. Keep source-confirmed behavior distinct from browser adaptations, provisional values, and unresolved semantics.
3. Do not discard structured source data while its fields or meanings remain unimplemented.
4. The target is an independent HTML5 recreation of the I Am Legend experience; Warcraft III is only the original source container/runtime.
5. Retain original evidence until its relevant information is integrated into the runtime or independently preserved in a canonical machine-readable archive, all consumers/tests are updated, and validation confirms that removal does not break an active dependency.

## Next merge order

1. Verify WPM row/axis orientation and raw flag meanings against map landmarks and actual walkability.
2. Convert pathing to browser collision and movement, with tests for source-coordinate samples and known walkable/blocked landmarks.
3. Extend the custom-object renderer, resolve the 5,542 unmatched standard/custom FourCC placements, recover original model assets, and implement source destructible behavior. The 521 matched placements currently use procedural silhouettes only.
4. Finish remaining infected lifecycle/abilities and weapon/vehicle interactions.
5. Implement Story mission events and Death Match from recovered trigger dependencies.
6. Convert buffs, upgrades, and progression only after source behavior is corroborated.

A source record is considered removable only after its information has been merged into the runtime or a canonical machine-readable archive, its consumers/tests have been updated, and a validation pass proves the deletion does not remove an active dependency.


## Current completeness audit

See [`CONVERSION_COMPLETENESS.md`](./CONVERSION_COMPLETENESS.md) for the authoritative source-family ledger separating decoded/parsed data, browser-compatible conversion, runtime integration, and remaining work. Extraction counts are not treated as completion of gameplay or asset integration.
