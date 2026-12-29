# Source integration and cleanup index

This file records what has been merged into the standalone game, what remains as source evidence, and why the remaining source files are retained.

## Merged into the active game

- **Original static map items:** all 217 fixed `CreateAllItems` placements in `war3map.j` are restored at source coordinates translated by +16,384. The 53 `I00C` Ammo Boxes retain their collectible ammo behavior; the other 164 item placements (weapons, medkits, grenades, mines, barricades, turrets, and equipment) render as inspectable source pickups. Their effects are deliberately inactive until their item triggers are ported.
- **Original ammunition boxes:** all 53 original `I00C` Ammo Box map placements recovered from `war3map.j` are now placed at their source coordinates (raw map coordinates translated by +16,384). The object manifest resolves `I00C` as custom item `Ammo Box`, based on `pghe`, with the original rifle-ammo button asset `BTNRifle Ammo.blp`. The browser now distinguishes these source boxes visually, displays the recovered original `BTNRifle Ammo.png` item icon above each box, and labels their pickup prompt. The browser currently awards +18 reserve per box as a clearly provisional pickup value; the extracted item charge count is not yet verified, so `sourceCharges` remains null.
- **Original survivor start:** the controlled browser player now initializes from Player 0 in recovered `map_info.json`: raw W3I coordinates `(-2,752, 640)` translated by the verified terrain-origin offset `+16,384` to browser coordinates `(13,632, 17,024)`. The runtime stores this as `SOURCE_PLAYER_START`; CI asserts both the source record and runtime binding. Other original player slots remain source metadata, not selectable browser characters yet.

| Source evidence | Active-game integration | Boundary |
|---|---|---|
| war3map.w3e / terrain.json | Packed into window.IAL_SOURCE; 257 × 257 terrain vertices render in the 2.5D world | Water, shadow, full texture rendering, and pathing are not yet ported |
| war3map.doo / doodads.json / resolved placements | All 6,063 regular placement records embedded; raw IDs and transforms used by the renderer | 5,542 placements are not matched to custom definitions; model fidelity remains incomplete |
| mission_trigger_catalog.json | 16 source trigger records shown in the in-game Quest Journal | Reference index only; no Story mission trigger simulation |
| weapon_ammo_audit.json | Five weapon slots and source magazine/reserve handling; Shotgun 250-unit 100–175 splash; Minigun 300-unit 3–7 and 500-unit fixed-3 splash | Direct projectile damage/timing remain provisional; Tank and Flamethrower source effects await those weapon systems |
| custom_skin.json | HUD uses source “Ammo:” label/tooltip and GOLD → “Zombies Killed” mapping | Original Warcraft UI skin itself is not reproduced |
| infected_combat_audit.json | +1 score for each qualifying infected death, shown once as Zombies Killed | Per-run only; no persistent resource/save system |
| infected_systems_audit.json / trigger catalogs | Last Stand and Survival source behavior partially implemented | AI targeting and inherited unit stats remain adaptations/provisional |
| `gg_trg_House` and stair portal triggers | Four source portal regions now teleport between the recovered House/Lab/Rooms centers and maintain the exact up/down stair counters; at night, each occupied stair branch spawns one `u006`, blinks it into its source region, then sends it toward the source attack region after 10 seconds | Browser point-order AI is an adaptation; original Warcraft blink/order timing and multiplayer unit triggers are not runtime-equivalent |

- **Night spawn coordinate correction:** `Zombies_Spawn1` is centered at source coordinates (-8,704, 11,376), translated by +16,384 to browser coordinates (7,680, 27,760). The non-wave Night spawn now matches the already-correct Survival spawn center; CI asserts both values.

## Retained as active source evidence

These files are not safe to delete because their information is not fully represented in the browser runtime:

- war3map.j, jass_source_audit.json, all_trigger_catalog.json, gameplay_source_spec.json, trigger_dependency_graph.json, and trigger_recovery_audit.json.
- mission_trigger_catalog.json, weapon_ammo_audit.json, and infected combat/lifecycle/roster/systems audits.
- source_object_manifest.json, auxiliary object tables, and custom-skin asset audit. The Ammo Box button icon is now a live runtime asset; other imported models and unresolved object art remain pending.
- terrain.json, doodads.json, resolved placement JSON, and world-grid alignment data. The active payload uses a compact subset; unresolved semantics and fields remain.
- Map metadata, player/force records, minimap markers, pathing summaries, and diagnostic previews.
- The canonical source workbench ZIP retains full WPM pathing, object-table payloads, parser tools, and test files. These have not been fully integrated into runtime collision or object rendering.

## Canonical preservation

- I_Am_Legend_Source_Archive.html: full 162-record offline archive, including the original W3X and recovered source records.
- I_Am_Legend_Source_Workbench.zip: canonical extracted-data/tool/test bundle for future source recovery and repeatable audits.
- Git commit history retains prior packaged snapshots and removed duplicate report files.

## Removed in this cleanup

- Superseded ZIP build snapshots, retaining the comprehensive source workbench bundle.
- Generated HTML report/catalog views whose structured JSON/CSV counterparts remain.
- SOURCE_STATUS(1).md, an obsolete duplicate that contradicted the recovered source status.
- BTNRifle Ammo(1).png, a byte-identical duplicate of BTNRifle Ammo.png.
- IRON_HORIZON_Arcade_Build.zip, an unrelated project artifact.

No original W3X, JASS, pathing, object-table, or unresolved source evidence was deleted from the canonical source archive/workbench.


- **Infected jumper blink:** implemented the recovered `gg_trg_Jumping` behavior in the browser runtime. Every 25 seconds, source rawcode `u003` infected within 1,000 world units of the controlled hero blink toward them. Because this port currently has one controlled hero and collision-safe browser placement, jumpers land at nearby clear points rather than stacking on the hero. Source evidence: `war3map.j` lines 8913–8950; object/ability linkage is recorded in `infected_lifecycle_audit.json`. This is a browser adaptation of the source order, not a Warcraft III runtime equivalence claim.

- **Original Day/Night infected cycle:** the non-wave game modes now use the recovered `gg_trg_Night` / `gg_trg_Day` behavior. The browser day is 300 seconds; night spans 18:00–06:00 (`t >= 0.75` or `t <= 0.25`). Every 60 seconds during night, six groups of `nzom` spawn at the six recovered region centers, with `6 × ModeX` units per region. Region centers are read from `war3map.j` rect definitions and translated by +16,384 into browser world coordinates. At daybreak, the exact eight rawcodes killed by `Trig_Day_Actions` are cleared. `u002` and `u003` are excluded because the source Day trigger does not list them. Original sound effects and full Warcraft order semantics remain unported.

- **Prototype spawn cleanup:** removed the obsolete random-near-player `spawn()` routine, its unused timer, and its unused day/night cap. The source-derived six-region Night trigger is now the non-wave mode spawn path; there is no second generic spawn stream.

- `resolved_doodad_placements.csv` was removed as a reduced duplicate of `resolved_doodad_placements.json` (same 6,063 placement records; JSON retains the richer resolved definitions). `world_grid_alignment_summary.json` was removed because it is an exact top-level subset of `world_grid_alignment.json` (same metadata and summary object). The full `world_grid_alignment.json`, raw `doodads.json`, terrain data, source archive, and workbench remain.
- `source_object_catalog.csv` was removed after verifying all 433 rows map one-to-one to `source_object_manifest.json`; its flattened fields are recoverable from the manifest's object modifications. `aux_object_catalog.csv` remains because its 13 W3H/W3Q records are not represented in that manifest.
- Stair portal and House infected behavior were merged from `gg_trg_House_To_Lab`, `gg_trg_Lab_To_House`, `gg_trg_House_to_Rooms`, `gg_trg_Rooms_to_House`, and `gg_trg_House`; their source regions and counters are now represented in the active runtime.