# Source conversion status

## Source archive and extraction

The original map is **I Am Legend Beta 4.3c**, stored as an MPQ v0 W3X archive. The original 2,394,841-byte map payload is preserved in the full offline archive at I_Am_Legend_Source_Archive.html. The canonical source workbench is I_Am_Legend_Source_Workbench.zip.

The recovered JASS source is war3map.j (589,956 bytes; 13,789 lines; 1,128 functions and 182 trigger initializer functions). Static catalogs and audits are retained as structured JSON/CSV. The MPQ listfile is decoded and contains two paths (`scripts\\war3map.j` and `war3map.wts`). The anonymous-block recovery now decodes all 89 of 89 anonymous blocks: 35 MDX models, 30 BLP1 textures, 20 RIFF/WAVE files, one `[Misc]` text payload, and three opaque payloads. Exact hash/object-manifest evidence resolves 22 model paths and 20 texture paths. All 30 BLP textures convert to PNG; all 20 WAVE files are preserved with numeric block IDs and parsed audio metadata. The 12 formerly failing `0x41` blocks now decode through adaptive Huffman followed by mono IMA ADPCM. No anonymous blocks remain undecoded, although many original filenames and asset-to-object mappings remain unknown. See `anonymous_asset_recovery.json` and `I_Am_Legend_Anonymous_Asset_Recovery.zip`.

## Anonymous MPQ asset recovery — 2026-12-29

- Occupied MPQ blocks: 108. Nineteen are named through the listfile/standard map paths; all 89 remaining anonymous blocks now decode.
- Recovered payloads: 35 MDX models, 30 BLP1 textures, 20 RIFF/WAVE files, one `[Misc]` text payload, and three opaque payloads.
- Twenty-two MDX model filenames are corroborated by exact MPQ hash-table or original object-manifest lookups. Twenty BLP texture paths are similarly corroborated through model texture records or the object manifest.
- All 30 recovered BLP1 textures are converted to PNG previews. All 20 WAVE files are preserved under numeric block IDs with parsed format/rate/duration metadata.
- The 12 blocks that previously failed on compression mask `0x41` now decode using adaptive Huffman followed by mono IMA ADPCM. The Go codec is bundled under Apache-2.0 with its license and tests.
- All anonymous payloads are decoded, but some original filenames and object-to-asset mappings remain unknown. Recovered models/textures/audio are source assets only; they have not yet been wired to world placements, sound events, or browser rendering.

## Terrain and placements

- The browser-controlled survivor starts at original map Player 0: W3I `(-2,752, 640)` plus the `16,384` world-coordinate translation gives `(13,632, 17,024)`. The active runtime uses a named source constant and CI checks the binding. Remaining player records are not yet exposed as character selection.

- W3E terrain: version 11, custom tileset Y, 257 × 257 vertices (66,049 total).
- Original terrain origin: (-16,384, -16,384); vertex spacing: 128 world units.
- 6,063 regular W3D placements across 113 raw FourCC IDs, plus 7 special doodad entries.
- The active HTML embeds the 257 × 257 terrain payload and all 6,063 placement records in window.IAL_SOURCE.
- The runtime preserves source terrain height/texture/cliff fields used by its renderer and the placement rawcodes/coordinates/transform fields. It does not yet implement all water-level, pathing, shadow, model, and object-definition semantics.
- 521 regular placements match recovered custom object definitions: 516 custom doodads and 5 custom destructibles. The browser renders type-specific procedural silhouettes for the 516 doodads and B000 bridge-like placement. In addition, all 22 gate placements explicitly created in JASS `CreateAllDestructables` are instantiated in Last Stand and the shared world initializer with source coordinates, rotations, initial open/closed state, and initial invulnerability flags; closed gates participate in collision. Last Stand now uses the complete source gate catalog rather than a separate two-gate approximation, so its source-ID-based gate-target condition actually resolves at runtime. HP is known from custom object data only for B002 (2,000) and B005 (350). The source-triggered Story/level gate transitions are not yet executed by the browser. Last Stand infected now pursue `B002_6876`, matching the explicit JASS group attack order; the source condition checks whether either `B002_6876` or `B002_6877` is alive. The Last Stand start path now instantiates the full 22-gate source catalog, allowing that ID-based target condition to work in an actual run. Browser per-hit gate damage is provisional, and source-accurate destructible destruction/state handling remains unfinished. Four recovered vehicle models are integrated as eight-direction sprites for custom doodad IDs D000 (Jeep, 5 placements), D00B (Vette, 5), D00R (Police Car, 8), and D00S (Ford Falcon, 14): 32 vehicle doodad placements total. Their base textures are recovered; auxiliary vehicle effects remain incomplete. The source object table also identifies model-path candidates D00C Blood (366 placements), D00G Wall (24), D00O Iron Fence (84), and D00P Iron Fence Corner (4), but their recovered MDX sheets lack the required textures and remain unintegrated. The remaining custom-matched population is 489 placements: 484 other doodads and 5 custom destructibles. Model-path basename matches are evidence for investigation, not proof of exact file identity. The remaining 5,542 placements are unmatched to custom definitions; they may be standard Warcraft objects or unrecovered definitions and are not silently renamed.
- The WPM MP3W header, opaque four-byte extension, 1024 × 1024 payload, and raw flag histogram are CI-validated. All 11 W3I player starts align with all 11 type-2 minimap markers under top-down Y inversion (maximum mismatch 6.464/255); seven source-derived walkable landmarks and four blocked boundary cells also pass. The standard 0x02 no-walk bit is now embedded in the standalone game and used by shared movement collision. Interactive browser play-testing remains outstanding.

## Gameplay merged into the active HTML

### Last Stand and Survival

- Last Stand wave tiers use recovered trigger evidence and source region centers. The JASS wave functions test whether either `B002_6876` or `B002_6877` remains alive, but their group attack orders explicitly target `B002_6876`. The browser now mirrors that target rule rather than selecting the first positive-HP gate (which could incorrectly redirect infected to the unrelated `B002_6188` Great Hall gate). Browser gate-hit damage remains a provisional adaptation; source-accurate destructible destruction/state handling is still pending.
- Survival follows the actual mode-selection flow: the original mode selector disables the standalone Night trigger, enables Level 3, and enables Level 4 after 860 seconds.
- Level 3 source groups: uabo 12, u004 12, e001 12, u004 12, uabo 6, ugho 12.
- Level 4 source groups: u000 5 × ModeX, u000 5 × ModeX, e001 6, e001 6, u004 6, uabo 12.
- Both level triggers use night-only 60-second checks and one-second pauses between sequential spawn groups.
- The first regular Night spawn center is source-derived as (7,680, 27,760), matching the `Zombies_Spawn1` rectangle; the browser Night and Survival modes now share this exact center.
- Easy/Medium map to ModeX 1; Hard/Legendary map to ModeX 2.
- Inherited uabo/ugho stats and browser collision/movement/targeting remain provisional.

### Death Match

The source dm2 trigger waits 10 seconds after a hero death, then revives that hero at a random location in the playable map rectangle. The browser now exposes a single-player Death Match mode with that 10-second respawn and a random walkable browser-map location. The source Dm kill trigger is initialized disabled and contains hero-vs-hero XP/message handling plus an infected-kill message branch; those multiplayer scoring semantics and the original multiboard are not fully reproduced. The browser mode is therefore a bounded single-player adaptation, not full multiplayer Death Match parity.

### Weapons, ammunition, and infected score

- Seven browser weapon slots and ammunition/reload behavior are implemented using recovered source ammo costs and magazine values.
- Source skin text maps LUMBER to “Ammo:” and its tooltip to “Ammo Can Be Replenished From Ammo Boxes.”
- The infected-death trigger awards +1 to the player GOLD resource for each qualifying infected death. The custom skin remaps GOLD to “Zombies Killed”; the browser HUD therefore displays one kill counter, not separate gold and kill counters.
- Firing damage/timing and several weapon effects remain provisional.

### Weapon area damage

- The source Shotgun trigger is represented with a 250-world-unit splash around the attacked infected and randomized 100–175 damage to each eligible nearby infected.
- Both source Minigun triggers are represented: a 300-unit splash for randomized 3–7 damage and a 500-unit splash for fixed 3 damage. Both source callbacks are retained as separate effects.
- For multi-pellet browser shotgun fire, the source attack-event splash is applied once per shot, not once per pellet. Direct projectile damage and the rest of the browser weapon timing remain provisional adaptations.
- **Tank source recovery — trigger behavior and custom unit identity confirmed; browser integration pending.** The `war3map.w3u.json` manifest contains two distinct `hmtt` records: the original-table record changes the base model to `war3mapImported\M113 APC.mdl`, while the custom-table record creates rawcode `h00B`, names it `Tank`, sets the training tooltip to `Train Tank`, and replaces the model with `war3mapImported\TankT34.mdl`. The custom `h00B` record contains no health, armor, movement-speed, or attack-stat overrides; those values are inherited from the applicable standard `hmtt` unit data, not from the map's custom modifications. The asset manifest explicitly marks both imported model paths (`M113 APC.mdl` and `TankT34.mdl`) as not found in the MPQ, so neither model is currently available to render. Two preplaced `h00B` Tanks exist at source coordinates `(-13,899, 6,561.9)` and `(-13,855, 5,953.2)`. Two distinct region-entry triggers are attached to exact source rectangles: `Region_089` `(-14144, 6400)` to `(-13568, 6912)` acquires `h00B_0356` at `(-13899.0, 6561.9)`, and `Region_090` `(-14144, 5760)` to `(-13536, 6144)` acquires `h00B_0357` at `(-13855.0, 5953.2)`. Each trigger requires `GetHeroLevel(GetTriggerUnit()) >= 60`, the entering unit owner's gold >= 7,200, and that player's `udg_Car` slot == 0; the slot is then set to one. The attack trigger filters attackers to `h00B` and damages non-player-owned units within 400 world units of the attacked unit for randomized 400–500 damage (siege attack type, normal damage type). Browser integration remains blocked on the absent hero-level/gold economy, region geometry, ownership/faction model, and Tank stats/assets. The generic driveable cars are not being relabeled as Tanks.
- Flamethrower (`N003`) is now represented in the browser loadout; its source-derived 300-unit area effect applies randomized 3–7 damage on projectile impact, a browser adaptation.

### House infected and stair portals

- The four source stair/portal triggers are represented with their exact translated entry rectangles, destination centers, and `udg_UpStairs` / `udg_DownStairs` counter changes.
- The House trigger runs on a 10-second night check. When the corresponding stair counter is positive, it spawns one `u006` at the source spawn region, blinks it to the source region, waits 10 seconds, then sends it toward the recovered attack region.
- The browser implementation models the delayed point order as movement to the source target area, then resumes its ordinary infected pursuit. This is a bounded adaptation; full Warcraft unit order, blink ability, and multiplayer trigger semantics remain unverified.

### Story evidence

- The 16 recovered Story mission trigger records are embedded in the in-game Quest Journal.
- Each record displays its original objective/dialogue strings, trigger identifier, and JASS line range.
- This is a source reference index only. The original Story mission event logic, region progression, escorts, timed objectives, and win/fail behavior are not yet playable.

## Source evidence retained for unfinished conversion

Structured JSON/CSV, the original JASS source, source-object manifest, infected/weapon/mission/trigger audits, map metadata, minimap markers, custom-skin records, previews, the WPM inspection tool, and the canonical workbench bundle remain available. The workbench bundle also retains pathing, object-table data, extraction tools, and test files that are not yet present as root-level runtime inputs.

Important unresolved areas:
- Interactive browser verification of WPM pathing/collision and infected navigation.
- Water-level and shadow behavior.
- Resolution of 5,542 unmatched placement IDs, recovery of original custom model assets, and true destructible health/state behavior. The remaining 489 custom-matched placements are not yet represented by recovered model sprites.
- Missing imported assets and full custom object definitions.
- Story mission mechanics and Death Match scoring/match rules.
- Infected abilities, lifecycle beyond the ported jumper/House behaviors, and upgrade/buff systems.
- Persistent progression, save/load, and multiplayer behavior.

## Repository consolidation

- index.html and I_Am_Legend.html are the identical active runtime.
- I_Am_Legend_Source_Archive.html preserves the 162-record offline archive.
- I_Am_Legend_Source_Workbench.zip preserves the canonical extracted-data, tools, and tests bundle.
- Structured JSON/CSV and original JASS are retained while their data is still needed for unfinished conversion.
- Generated HTML audit views, superseded ZIP snapshots, an unrelated arcade ZIP, a stale duplicate status file, and a byte-identical duplicate PNG were removed. Git history retains the removed snapshots; the canonical source bundles remain in the current tree.


- **Infected jumper blink:** implemented the recovered `gg_trg_Jumping` behavior in the browser runtime. Every 25 seconds, source rawcode `u003` infected within 1,000 world units of the controlled hero blink toward them. Because this port currently has one controlled hero and collision-safe browser placement, jumpers land at nearby clear points rather than stacking on the hero. Source evidence: `war3map.j` lines 8913–8950; object/ability linkage is recorded in `infected_lifecycle_audit.json`. This is a browser adaptation of the source order, not a Warcraft III runtime equivalence claim.

- **Original Day/Night infected cycle:** the non-wave game modes now use the recovered `gg_trg_Night` / `gg_trg_Day` behavior. The browser day is 300 seconds; night spans 18:00–06:00 (`t >= 0.75` or `t <= 0.25`). Every 60 seconds during night, six groups of `nzom` spawn at the six recovered region centers, with `6 × ModeX` units per region. Region centers are read from `war3map.j` rect definitions and translated by +16,384 into browser world coordinates. At daybreak, the exact eight rawcodes killed by `Trig_Day_Actions` are cleared. `u002` and `u003` are excluded because the source Day trigger does not list them. Original sound effects and full Warcraft order semantics remain unported.

- **Prototype spawn cleanup:** removed the obsolete random-near-player `spawn()` routine, its unused timer, and its unused day/night cap. The source-derived six-region Night trigger is now the non-wave mode spawn path; there is no second generic spawn stream.

## Latest source merge — original ammunition box placements

- Recovered all 53 `CreateItem('I00C', x, y)` placements from `war3map.j` and embedded them in the active runtime as `SOURCE_AMMO_BOXES_RAW`.
- Browser world positions use the established +16,384 translation. The prior random ammunition loot stream was removed; medical supply loot remains a browser-side provisional system.
- Each source box currently awards +18 reserve as a provisional browser pickup amount. The JASS pickup trigger transfers the item's charge count, but the exact source charge value has not yet been recovered from the item table. Runtime records `sourceCharges:null` rather than claiming the amount is source-authentic.
- CI now asserts the source placement payload and single I00C runtime integration point. Both HTML launch files must remain byte-identical.


- **Ammo Box presentation merge:** source manifest record `war3map.w3t.json` identifies `I00C` as custom item `Ammo Box`, based on `pghe`, with original icon asset `war3mapImported\\BTNRifle Ammo.blp`. The runtime now tags source boxes with that identity, renders them distinctly, and uses a dedicated pickup prompt. Their +18 reserve value remains provisional pending item charge verification.


### Original Ammo Box icon

`BTNRifle Ammo.png` is no longer reference-only: the standalone runtime loads it and renders it as the item badge for the 53 source-placed I00C Ammo Boxes. The world crate remains a browser placeholder, not a recovered Warcraft model. Pickup quantity (+18 reserve) remains provisional.


### Periodic source supply drops

- `Trig_Death_Actions` / `InitTrig_Death` in `war3map.j` runs every 130 seconds and creates a 34-item batch at random locations in the playable map rectangle. The browser runtime now reproduces that timer and batch: 3 Stimpacks, 3 Medkits, 3 Grenades, 5 Ammo Boxes, 2 Rifles, 2 Miniguns, 2 Shotguns, 2 Flamethrowers, 2 Sniper Rifles, 6 Barricades, and 4 unidentified `I00L` items.
- Browser positions are sampled within the 32,768 × 32,768 world bounds. This is a coordinate-level adaptation of `GetRandomLocInRect(GetPlayableMapRect())`; exact engine RNG and Warcraft item physics are not reproduced.
- Items whose effects remain unresolved still appear as inspect-only pickups. The existing +18 Ammo Box reserve award remains provisional, and Stimpack duration/multiplier retain their documented source-confirmed/provisional split.

### Static map item placements

The runtime embeds all 164 fixed non-ammo placements from `CreateAllItems` (source JASS): 49 equip browser weapons, 12 I00E Ammo Drop items deploy nine Ammo Boxes, six I006 Stimpack pickups apply a 15-second movement-speed boost, and the remaining 97 are inspect-only. The 1.35× browser speed multiplier is provisional because the original object description specifies increased speed and duration but not magnitude. The 53 I00C Ammo Boxes remain on the dedicated collectible path. All source coordinates use the established +16,384 translation.


## Source weapon pickup merge

The source item-use triggers confirm these fixed pickup mappings: `I003` → M16/`N00A`, `I00J` → SMG/`N00C`, `I002` → Shotgun/`N009`, `I00B` → Minigun/`N002`, and `I00F` → Laser Gun/`N006`. The browser now equips the corresponding existing weapon when one of the 49 fixed placements is interacted with, then consumes that pickup. This is a browser adaptation of the source item-use event; Warcraft inventory, unit replacement, attachment effects, and multiplayer semantics are not recreated. Flamethrower (`I000`) and Sniper Rifle (`I001`) are now selectable browser weapons. The other 97 non-ammo static placements remain inspect-only pending source effects.


## Source Ammo Drop integration

- All 12 fixed `I00E` Ammo Drop placements now deploy nine `I00C` Ammo Boxes at the player's position, following `Trig_Ammo_Drop_Actions` in `war3map.j`.
- The original `A00B` Drop Clip spell is represented by the `Q` control: it spends 50 reserve and drops one Ammo Box, matching the source cost and creation count.
- The browser's +18 reserve amount per Ammo Box remains provisional because the source I00C charge count has not been resolved from the object table.
- Six fixed `I006` Stimpack pickups now apply a 15-second movement-speed boost, matching the original item description; the browser's 1.35× speed multiplier is provisional because the source does not specify a numeric increase.
- The remaining 97 non-ammo fixed placements are inspect-only pending their own verified effects.


## Story progression barriers

The browser Story mode now applies all three source hero-only progression barriers using their exact JASS entry regions and teleport destinations (Region_088, Region_097, Region_094). Mission 3 releases the first barrier. Mission 7 and Mission 8 UV-light release states remain pending the conversion of those mission-success actions. CI checks the source conditions, regions, destinations, runtime definitions, and region geometry.


## Sewer transit

Browser sewer entry/exit now follows the source rectangles: Rect_037/038 -> Sewage_Enter and Rect_042 -> Region_043. Vehicle coordinates are synchronized because the source triggers accept any non-enemy entrant. The 60-second five-ugho/five-nzom/five-uabo spawn cycle remains pending while ugho/uabo inherited combat stats are unresolved.


## Recovered-model provenance

The asset pipeline now emits `source_model_asset_inventory.csv` (64 source model references) and `recovered_model_usage_crosswalk.csv` (22 recovered MDX models). Four recovered models have exact object-table references, nine have only basename candidates, and nine have no direct object-manifest path match. Candidate-only matches remain unverified; world-object placement is not inferred.


## Mission 6 extraction arrival checkpoint

The browser now displays Radio_2 as the pending extraction-arrival objective after the dispatch sequence. The source condition is preserved in validation: a friendly `hmtt` must enter Radio_2. The four APC/eight marine spawn and order data, nine survivor handles, success and no-survivor branches, XP, and delays are checked. Convoy movement/combat, survivor damage/death, and Mission 7 activation remain pending.


### Mission 7 infected roster — source correction

A complete parse of JASS function CreateUnitsForPlayer11 (source lines 2925–3146) finds 38 Player(11) units with rawcode emtg. The Mission 7 periodic all-dead condition references 22 named global handles (placement lines 2931–2966); 16 further emtg units are created through a local unit handle and are not part of that condition. Both sets of exact coordinates, browser-translated positions, facings, and source line numbers are retained in story_source_units.json. The source object modification for base emtg changes its display name but does not recover inherited life, armor, attack, or movement values. Consequently, the roster is now accurately catalogued but is not yet a playable killable group in the browser runtime.
