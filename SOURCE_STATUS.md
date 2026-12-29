# Source conversion status

## Original map archive — verified

Source: `I am Legend..w3x` (2,394,841 bytes), classic MPQ v0 archive beginning at byte offset 512. The decoded archive tables contain 128 hash slots, 108 block records, and 108 occupied hash entries.

The MPQ extraction utility is `tools/extract_mpq.py`. It successfully extracted 16 named standard map payloads. The archive's `(listfile)` uses the MPQ PKWARE/implode compression flag and is not yet decoded, so imported resource names and the remaining anonymous blocks are still unknown. The extractor records this failure rather than pretending the file list is complete.

## Terrain payload — extracted and parsed

`war3map.w3e` was extracted and parsed with exact byte-count validation:

- W3E version: 11
- Tileset: `Y`, custom tileset enabled
- Terrain vertex grid: 257 × 257 (66,049 vertices)
- Source center offset: (-16,384, -16,384)
- Ground tileset FourCCs: `Ydrt`, `Ydtr`, `Ysqd`, `Yrtl`, `Ygsb`, `Yhdg`, `Xwmb`, `Iice`, `Xbtl`
- Cliff tileset FourCCs: `CYdi`, `CYsq`
- Raw ground-height range: 7,575–10,981
- All five source vertex fields are preserved in `source_data/terrain.json` without normalization.

`source_data/terrain_source_index.png` is a diagnostic visualization of raw ground-texture codes and elevation. Its colors are generated for inspection and are **not** the original game textures. `tools/build_terrain_preview.py` regenerates it.

## Original map preview — extracted

`war3mapPreview.tga` was extracted and converted without altering its image content to `source_data/original_map_preview.png` (256 × 256). The standalone start screen now displays this source-provided preview. This is a confirmed original map asset, not a generated replacement.

## Other extracted payloads

The extraction report is `source_extracted/extraction_report.csv`. Successfully extracted files include `war3map.w3i`, `war3map.doo`, `war3map.wpm`, `war3map.shd`, custom unit/item/destructible/doodad/ability/buff/upgrade data, `war3mapMap.blp`, `war3map.mmp`, and `war3mapSkin.txt`.

Important boundary: `war3map.doo` is now parsed with variable-length item-set handling and exact end-of-file alignment. It contains 6,063 regular doodad placements across 113 distinct raw FourCC identifiers, plus 7 special doodad entries. The regular placement coordinates are preserved in `source_data/doodads.json`; their raw identifiers are not yet mapped to named objects or original art. One 32-bit field in the special-doodad section is retained as unclassified, and those entries are not yet semantically interpreted. `source_data/doodad_placement_index.png` visualizes the source placements over the diagnostic terrain raster. `war3map.w3i` metadata has not yet been fully decoded. Trigger/script content and imported resources remain unidentified; absence of a recognized filename hash is not proof they do not exist.

## Current HTML5 field build — implemented but provisional

- Standalone browser startup with a classic script tag.
- Early 2.5D presentation: 2:1 diamond projection, raised building faces and roof planes, layered scenery, depth sorting, follow camera, and inverse-projected aiming.
- Provisional systems: movement, shooting/reloading, stamina, day/night, infected, vehicles/fuel/condition, pickups, named sites, and a three-stage questline.
- The original map preview is displayed on the start screen.

The playable scene, object placements, building functions, vehicles, infected behavior, quests, dialogue, balance, and win/loss rules are **not yet verified against the original game**. The current synthetic city remains scaffolding. The next conversion work is to resolve the raw doodad/unit FourCCs against object definitions and imported visual resources, then map the original pathing and object placements into the 2.5D world before replacing the provisional city.


## Latest gameplay conversion — infected kill bounty

- Implemented the recovered `Untitled_Trigger_001` infected-death reward in the standalone browser game: each infected killed by the player awards +1 gold.
- Source evidence: `infected_combat_audit.json`, system `infected_kill_reward`, JASS lines 8603–8662. The source trigger filters for hostile infected rawcodes and excludes neutral/passive or hostile killers before adding one player gold.
- Browser implementation increments a visible `GOLD EARNED` counter alongside zombie kills. This is an in-run counter; save/load persistence and the broader Warcraft player economy are not yet ported.

## Source archive preservation

- The complete prior 162-record archive-bearing HTML build is preserved at `I_Am_Legend_Source_Archive.html`.
- The active `I_Am_Legend.html` and `index.html` remain self-contained browser game files, but carry a compact archive notice instead of duplicating the multi-megabyte source archive payload. The title-screen link opens the preserved archive-bearing build.


## Gameplay conversion — Night survival trigger and source spawn regions

- Corrected the Survival port to use the recovered `Night` trigger rather than the campaign `Lvl_3`/`Lvl_4` mission triggers.
- Source behavior: a periodic 60-second timer checks whether game time is at/after 18:00 or at/before 06:00. When night, it creates six groups of `6 * udg_ModeX` `nzom` units, one group at each named region: `Zombies_Spawn1`, `Church`, `Street_Corner`, `Zombie_Spawn_2`, `In_Building`, and `Zombie_Spawn3`.
- Region centers were read from `CreateRegions()` in `war3map.j` and converted from map-centered JASS coordinates to the browser world by adding 16,384 to each axis.
- Difficulty mapping from `Trig_Difficulty_Select_Actions`: Easy and Medium set `udg_ModeX=1`; Hard and Legendary set `udg_ModeX=2`. The browser menu now exposes these source difficulty labels and uses the same multiplier for Night survival.
- Browser units are distributed in a small deterministic spiral around each exact source region center to prevent identical-position stacking. Browser movement, collision, and target selection remain adaptations.
- Removed the prior provisional `uabo`/`ugho` Survival fallback stats and campaign Level 3/4 wave composition from the Survival mode implementation.
- Last Stand group spawns now use source region centers with small collision spacing instead of broad random offsets. Infected targeting now switches to a surviving gate rather than continuing to attack a destroyed first gate.


## Survival trigger correction — mode selection traced

- A follow-up trace of `Trig_Mode_Selection_Actions` established that Survival mode explicitly disables `gg_trg_Night`, enables `gg_trg_Lvl_3`, waits 860 seconds, then enables `gg_trg_Lvl_4`. The standalone Night trigger is therefore not the correct Survival implementation.
- The browser Survival mode now follows the actual Level 3/4 composition at the six source region centers. Both source level triggers use 60-second periodic timers and only spawn when the time-of-day condition is night.
- Level 3 source groups: `uabo` 12, `u004` 12, `e001` 12, `u004` 12, `uabo` 6, `ugho` 12.
- Level 4 source groups: `u000` `5 * udg_ModeX`, `u000` `5 * udg_ModeX`, `e001` 6, `e001` 6, `u004` 6, `uabo` 12.
- Easy/Medium map to ModeX 1; Hard/Legendary map to ModeX 2. The two u000 groups therefore scale to 5 or 10 units each.
- `uabo` and `ugho` inherit base Warcraft object values not resolved in the custom object audit. Their browser stat profiles remain provisional and are flagged on spawned units.
- The earlier interpretation that Night's six groups of `6 * ModeX` nzom represented Survival was superseded by this mode-selection trace and is not used by the active Survival implementation.

- Browser Survival now preserves the source trigger's one-second pauses between its six sequential region groups by queueing one group per second after the first immediate group.
