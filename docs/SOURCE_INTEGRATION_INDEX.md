# Source integration and cleanup index

This is the concise source-to-runtime ledger for the standalone HTML5 conversion. Warcraft III is the source container; the browser game is the target. Source-derived behavior, browser adaptations, provisional values, and unfinished work are kept distinct.

## Integrated into the game

- **World:** original 257 × 257 terrain payload and all 6,063 regular placements are embedded. The 516 custom doodads and B000 bridge-like object use procedural silhouettes. All 22 gates created by JASS `CreateAllDestructables` are also represented at their source coordinates/orientations; initial open/closed and invulnerability states are ported, and closed gates participate in collision. B002 custom HP is 2,000 and B005 is 350. Source-triggered later gate state changes, damage/destruction, and infected attacks on B002_6876/B002_6877 are not implemented. All 89 anonymous MPQ blocks are now decoded. The bundle preserves 35 MDX models, 30 BLP textures, and 20 RIFF/WAVE files; 22 model paths and 20 texture paths are hash-resolved. Four vehicle models are integrated as eight-direction sprites for source custom doodad IDs D000 (Jeep, 5 placements), D00B (Vette, 5), D00R (Police Car, 8), and D00S (Ford Falcon, 14), totaling 32 vehicle placements. Their base textures are recovered; auxiliary effects remain incomplete. The source object table lists D00C Blood (366 placements), D00G Wall (24), D00O Iron Fence (84), and D00P Iron Fence Corner (4) as model-path candidates, but their recovered MDX sheets lack the required textures and remain unintegrated. The remaining custom-matched population is 489 placements: 484 other doodads and 5 custom destructibles. Same-basename model paths are candidate evidence, not proof of exact file identity; other world silhouettes remain procedural. Mapping WAVE files to sound events remains unfinished. The remaining 5,542 placements are unmatched to custom definitions and may include standard Warcraft objects.
- **Player start:** Player 0's W3I start `(-2752, 640)`, translated by +16,384, initializes the browser player at `(13632, 17024)`.
- **Modes and infected:** selected Last Stand and Survival wave groups, six-region night spawning, daybreak cleanup, jumper blink, House infected behavior, and stair/portal transitions are represented. Several inherited unit stats, AI behaviors, and timings remain browser adaptations or provisional.
- **Weapons:** seven browser weapons are selectable. Source I000 maps to the Flamethrower (N003) with 50-round magazine, 50-ammo reload, and source-confirmed 300-unit area damage of 3–7 per eligible infected. Source I001 maps to the Sniper Rifle (N005) with 10-round magazine and 10-ammo reload. Sniper damage (120) and firing cadence are explicitly provisional browser adaptations because the source audit only describes it as high damage; its exact inherited attack value is unresolved. Existing weapons retain their prior magazine/reserve foundations and selected splash triggers.
- **Weapon pickup triggers:** source item-use handlers map `I000` to Flamethrower, `I001` to Sniper Rifle, `I003` to M16, `I00J` to SMG, `I002` to Shotgun, `I00B` to Minigun, and `I00F` to Laser Gun. All 49 fixed placements across these seven weapon rawcodes now equip the corresponding browser weapon and are consumed. This is a browser interaction adaptation of the source use-item triggers; it does not recreate Warcraft inventory/unit morphing.
- **Ammo Boxes:** all 53 fixed `I00C` placements are restored and collectible. Source identity and original icon are integrated. The current +18 reserve award is provisional because the original item charge count remains unresolved.
- **Periodic supply drops:** `Trig_Death_Actions` runs every 130 seconds and creates a 34-item batch at random playable-map locations. The browser now reproduces the source batch counts (3 Stimpacks, 3 Medkits, 3 Grenades, 5 Ammo Boxes, 2 each of Rifle, Minigun, Shotgun, Flamethrower, and Sniper Rifle, 6 Barricades, and 4 unidentified `I00L` items). Unverified item effects remain inspect-only; the map-bounds RNG is a browser adaptation.
- **Ammo Drop:** all 12 fixed `I00E` placements now deploy nine `I00C` Ammo Boxes at the survivor's position, matching the source trigger's nine-item drop. The source spell `A00B` is also represented by `Q`, which spends 50 reserve and drops one Ammo Box. The amount awarded by each recovered box remains provisional (+18) because the source item charge value is unresolved.
- **Stimpack:** all six fixed `I006` placements are usable. The source object description says the Stimpack increases Marine movement speed for 15 seconds. The browser applies a 1.35× movement multiplier for 15 seconds; duration is source-confirmed, while the multiplier is a provisional browser value.
- **Other static items:** the remaining 97 of the 164 non-ammo fixed placements are visible and inspectable but do not yet apply effects. Their in-game inspection now displays the recovered custom-object description and base-item ID from `source_object_manifest.json`; descriptions are evidence, not proof that the effect is implemented. These include mines, medkits, grenades, barricades, revive kits, and turrets.
- **Story reference:** 16 recovered Story trigger records appear in the in-game Quest Journal. This is an index, not playable Story mission logic.
- **Score/UI:** source +1 infected kill score is displayed as one Zombies Killed counter, following the recovered custom-skin mapping.

## Retained source evidence

The following files remain because their unique information still supports unfinished conversion or repeatable verification:

- `war3map.j`, JASS function/trigger catalogs, dependency graph, recovery audit, gameplay specification, and `tools/inspect_wpm.py` (WPM source integrity check).
- Mission, weapon/ammo, infected combat/lifecycle/roster/system audits, and custom-skin records.
- Terrain, doodad placements, resolved placement records, object manifest, auxiliary object tables, map/player metadata, minimap markers, pathing/alignment data, and shadow/MPQ diagnostics.
- `I_Am_Legend_Source_Archive.html`: canonical 162-record offline historical archive.
- `I_Am_Legend_Source_Workbench.zip`: canonical extracted-data, parser, test, WPM pathing, and object-table workbench.
- `I_Am_Legend_Anonymous_Asset_Recovery.zip` and `anonymous_asset_recovery.json`: all 89 anonymous MPQ blocks decoded, 22 exact-path MDX models, 20 exact-path BLP textures, 30 PNG conversions, 20 WAVE files, and block-level provenance.

The original WPM grid remains preserved in the workbench. CI validates its MP3W header, four-byte opaque extension, 1024 × 1024 cell payload, and raw flag histogram. All 11 W3I player starts corroborate top-down Y inversion against all 11 type-2 MMP markers; seven walkable source landmarks and four blocked boundary cells pass. The documented 0x02 no-walk bit is embedded in the standalone game and used by shared movement collision; interactive browser verification remains pending.

## Consolidation and deletion record

Earlier cleanup removed generated HTML report views when structured counterparts were retained, superseded ZIP snapshots, duplicate placement exports, the flattened 433-row object catalog after its records were verified in the richer manifest, a duplicate status file, a byte-identical duplicate PNG, an unrelated arcade artifact, and the redundant project-layout document. This pass merged `pathing_summary.json`, `resolved_doodad_summary.json`, `shadow_map_audit.json`, and `aux_object_tables_summary.json` into `source_audit_summary.json` with all original fields preserved, then removed the four standalone summary files.

The two active HTML files are intentionally retained as identical copies: `index.html` is the GitHub Pages entry point and `I_Am_Legend.html` is the standalone entry point.

No remaining source file is removable merely because a portion of it has been used. Remove a source file only after its unique information is merged into the runtime or canonical structured archive, consumers and tests are updated, and CI verifies that removal does not break a dependency.

## Next conversion priorities

1. **WPM pathing/collision — source data integrated; interactive play-testing remains.** The standard 0x02 no-walk mask is embedded in both browser entry points and used by player, infected, and vehicle movement. Orientation is corroborated against all 11 W3I player starts and matching type-2 MMP markers, plus seven walkable landmarks and four blocked boundary cells. Remaining work is interactive testing of doors, stairs, tight passages, infected navigation, and false-positive blocking.
2. Resolve the 5,542 unmatched standard/custom object placements and continue integrating the 489 custom-matched placements not covered by the 32 vehicle placements. Prioritize texture recovery and exact model/object linkage before rendering additional MDX assets; the current Blood, Wall01, IronFence, and IronFenceCorner sheets lack their required source textures. Map the 20 recovered WAVE files to source sound events and implement destructible behavior.
3. Port the 97 remaining static item effects and resolve Tank weapon behavior; Flamethrower and Sniper Rifle are already selectable, with Sniper damage/cadence still provisional.
4. Finish infected lifecycle/abilities, vehicle interactions, and buff/upgrade systems.
5. Continue Story mission conversion; complete the remaining Death Match multiplayer scoring/match rules beyond the now-integrated single-player respawn adaptation.
6. Add persistent progression/save-load only after the source rules are corroborated.


- **Blood asset audit:** [docs/BLOOD_ASSET_AUDIT.md](BLOOD_ASSET_AUDIT.md) records the D00C placement evidence, recovered MDX metadata, missing `textures\\BloodSplash.blp` dependency, and the decision to retain the procedural fallback until exact source artwork is recovered.
