# Build progress — standalone I Am Legend

Last reviewed: 2026-12-29  
Working branch: `main` only  
Current source baseline: original **I Am Legend Beta 4.3c** Warcraft III map  
Target: independent, single-player HTML5/browser recreation. Warcraft III is the source container, not the target engine.

## Overall estimate

**Approximately 50% of the planned single-player feature conversion is implemented.** This is a reasoned project estimate, not a percentage of source files parsed or automated test coverage. The map's primary terrain and placement payloads are embedded, the seven-weapon/pickup systems are present, and the original WPM no-walk grid is now embedded in browser movement collision. The remaining work is weighted toward large gameplay systems and interactive verification, so the remaining 50% is not simply a list of small finishing touches.

There are **8 major conversion workstreams remaining**. Several have partial implementations; none should be treated as complete until source behavior and browser behavior have both been checked.

## What is already in the game

| Area | Current integration |
|---|---|
| World data | Original 257 × 257 W3E terrain (66,049 vertices), 6,063 regular W3D placements, and 22 JASS-created gate placements integrated; 521 source-matched custom placements have type-specific browser silhouettes |
| Player start | Original Player 0 start translated into browser world coordinates |
| Modes and infected | Partial Last Stand and Survival, six night spawn regions, Day/Night cleanup, jumper behavior, House infected and stair portals |
| Weapons | Seven browser weapon slots |
| Fixed pickups | 217 original fixed item placements: 53 Ammo Boxes plus 164 other placements |
| Weapon pickups | 49 fixed placements equip one of the seven browser weapons |
| Ammo Drop | 12 fixed I00E items deploy nine Ammo Boxes each; Q drops one for 50 reserve |
| Stimpack | Six fixed I006 pickups; 15-second duration is source-confirmed, 1.35× speed is provisional |
| Periodic supplies | Source 34-item batch every 130 seconds |
| Story reference | 16 original Story trigger records surfaced in the Quest Journal; not playable mission logic |
| Source preservation | Original JASS, structured audits, 162-record archive, and canonical workbench ZIP retained |

The remaining 97 of the 164 non-ammo fixed placements are inspect-only. Their source names, base-item IDs, and descriptions are available, but effects are not invented.

## Remaining workstreams — 8

1. **WPM pathing and collision — integrated; needs play-testing and navigation.** The 1024 × 1024 no-walk grid is embedded in both HTML entry points and is now consulted by player, infected, and vehicle movement through the shared collision check. The source grid's top-down Y orientation is corroborated by all 11 W3I player starts against all 11 type-2 MMP markers (maximum mismatch 6.464 on the 255-unit minimap scale). CI also checks seven source-derived walkable landmarks and four blocked map-edge cells. Interactive browser tests are still needed for doors, stairs, tight passages, infected navigation, and false-positive blocking.
2. **World/object fidelity.** The runtime renders procedural silhouettes for all 516 custom doodads and the B000 bridge-like placement. Separately, all 22 gate placements explicitly created in `CreateAllDestructables` are instantiated in Last Stand and the shared world initializer with source coordinates, orientation, initial open/closed state, and source-confirmed invulnerability flags; closed gates participate in browser collision. Last Stand no longer replaces this catalog with a two-gate approximation, so source-ID-based infected targeting now resolves. B002 HP values (2,000) and B005 (350) are retained where the custom object table supplies them. Story/level-triggered state changes, source-accurate destructible destruction, standard destructible HP, original models, water, shadows, and the other 5,542 unmatched placements remain unfinished. Last Stand infected already have a browser gate-pursuit/attack loop; this pass corrects its target to match the JASS order for `B002_6876`. Browser per-hit gate damage remains provisional.
3. **Remaining items, Tank, and vehicles.** Port verified effects for the 97 inspect-only placements; implement the two original Tank units and their ownership/acquisition rules; finish vehicle interactions. Tank source recovery confirms custom rawcode `h00B` derives from `hmtt`, is named `Tank`, and replaces the original-table `hmtt` model (`war3mapImported\M113 APC.mdl`) with `war3mapImported\TankT34.mdl`. The custom unit record supplies no health, armor, movement-speed, or attack-stat overrides. The asset manifest marks both imported model paths as not found in the MPQ; neither is recovered. The two preplaced units use level-60 and 7,200-gold region-entry acquisition with a one-per-player vehicle slot, and their attack trigger applies 400-unit splash damage for randomized 400–500 damage to non-player-owned units. These rules are documented, but the browser lacks the progression, economy, region, ownership, and unit-stat systems needed for a faithful implementation; generic cars are not treated as Tanks.
4. **Infected AI and lifecycle.** Complete remaining infected abilities, spawn/lifecycle transitions, target behavior, and source-derived stats. Some inherited unit values and current browser AI remain provisional.
5. **Story campaign.** Convert the 16 indexed Story triggers into playable mission progression, regions, objectives, dialogue, escorts, and win/fail conditions.
6. **Death Match — respawn converted; multiplayer scoring pending.** The browser now exposes a Death Match mode with the source 10-second delayed respawn, random walkable playable-map placement, and a short post-respawn protection window. This is a single-player adaptation of the source dm2 hero-respawn trigger. The original Dm PvP hero-kill XP/message path and the separate multiplayer scoreboard are not represented; there are no other player heroes in the browser runtime.
7. **Buffs, upgrades, ranks, and persistence.** Recover and implement source-confirmed buffs/upgrades, rank/progression, save/load, and session state. Do not infer rules from names alone.
8. **Full verification and polish.** Browser play-throughs, movement/collision checks, balancing of provisional values, performance checks, mobile controls, and regression tests across the completed systems.

## Story campaign source dependency map

The 16 original Story triggers have now been cross-referenced into `docs/STORY_CAMPAIGN_DEPENDENCY_MAP.md`, including JASS line ranges, registered event types, source region/unit/item references, objective text, enable/disable links, and 28 recovered region rectangles. This is a source-backed dependency map, not playable campaign logic. It also records the multiplayer-to-single-player conversion requirements and explicitly distinguishes the current unrelated three-stop free-roam placeholder questline from the original campaign. The first implementation pass must add a dedicated Story mode and build its NPC/squad, region-event, timer, gate, and campaign-state foundations before claiming mission parity.

## Object-definition conversion checkpoint

The recovered `war3map.w3d.json` and `war3map.w3b.json` tables match 521 of the 6,063 regular placements: 516 custom doodads and 5 custom destructibles. The browser gives the ten placed custom doodad IDs distinct silhouettes (Blood, Iron Fence, Iron Fence Corner, Torture, vette, Ford Falcon, PoliceCar, Jeep, Wall, and Farm); B000 is drawn as a bridge-like silhouette. Separately, the JASS `CreateAllDestructables` function explicitly creates 22 gate placements. All 22 now have source-derived coordinates/orientations and initial state in the browser, and closed gates participate in collision. `InitTrig_Inti` opens LTg1_1796, DTg5_0001, DTg3_2747, and LTg3_1336 at initialization; the Last Stand setup also makes LTg3_6676 and LTg3_6687 invulnerable. Other initial invulnerability flags are retained, including B005_0894. The JASS Last Stand wave functions check whether either B002_6876 or B002_6877 has positive life, but all recovered group attack orders target B002_6876. The browser now preserves that explicit target instead of falling through the placement array to B002_6188 after B002_6876 is depleted. B002_6188 opens only after the source hero-level-25 Great Hall unlock, not at game start. The browser now instantiates the complete 22-gate catalog in Last Stand and the shared world initializer; story/level-driven transitions and source-accurate destructible destruction are not yet implemented; infected gate pursuit/attacks are present as a browser adaptation with provisional per-hit damage. Custom object HP is retained where source tables provide it: B002 = 2,000 and B005 = 350. The referenced imported model files were not recovered from the MPQ, so silhouettes remain visual approximations. The other 5,542 placements remain unmatched to custom definitions and may be standard Warcraft objects.

CI verifies the 6,063/521/5,542 placement counts, custom FourCC groups, 22 source gate placements, their key initial-state records, and runtime rendering/collision hooks.

## Pathing conversion checkpoint

The canonical workbench contains the original `war3map.wpm`. The consolidated audit records:

- Format: `MP3W`, version 0.
- Dimensions: 1024 × 1024 (1,048,576 cells).
- Raw flag histogram: 10 distinct byte values, preserved in `source_audit_summary.json`.

A new standard-library inspection tool, `tools/inspect_wpm.py`, reads the WPM directly from the canonical ZIP and verifies its header, dimensions, 1,048,576-cell payload, and exact raw flag histogram. The recovered file has a four-byte extension between the standard 12-byte MP3W header and the cell array; the inspector preserves and reports it as opaque. The 1,048,576-byte grid begins at byte offset 16, matching the preserved raw flag histogram. CI runs this check.

**Important boundary:** the standard MP3W format assigns 0x02 = no walk, 0x04 = no fly, 0x08 = no build, 0x20 = blight, and 0x40 = no water; 0x01 and 0x10 are unused, while 0x80 is documented as unknown. The recovered four-byte extension is `00040000` and remains opaque. The source bytes and histogram validate in CI. The top-down row orientation is corroborated against all eleven source player starts and their eleven minimap markers; seven source-derived walkable landmarks and four blocked boundary cells also pass. The documented 0x02 no-walk bit is compressed into a 63,076-character base64 RLE payload, decoded at game startup, and consulted by the shared movement collision function. Interactive browser play-testing remains outstanding.

## Additional source findings recorded for the next passes

- Original Tank unit rawcode is `h00B`; two fixed units are created at source coordinates (-13899.0, 6561.9) and (-13855.0, 5953.2). The source attack trigger applies randomized 400–500 damage within 400 world units to units not owned by player slots 0–7.
- The two Tank acquisition triggers require hero level 60, at least 7,200 gold, entry into their respective regions, and an unused vehicle slot. The source assigns ownership of one of the two fixed Tank units to the entering player's owner. These requirements must be represented or explicitly adapted before claiming Tank parity.
- Death Match mode selection enables the source `dm2` hero-respawn trigger and the `Dm` kill/XP trigger. `dm2` waits 10 seconds, revives the dying hero at a random playable-map location, and pans that player's camera. The browser now implements a bounded single-player respawn adaptation; source camera behavior, PvP XP/message handling, and the multiplayer scoreboard remain pending.

## Verification and deletion policy

- GitHub Actions syntax and structural checks are not a full interactive browser play-through.
- Keep source-derived facts separate from browser adaptations and provisional values.
- Do not delete a source file until its unique information is integrated into the runtime or another canonical structured source, all consumers are updated, and CI verifies the change.
- Keep all work on `main`; do not create branches or pull requests.

## Story mode conversion increment — 2026-12-29

A dedicated `STORY · ORIGINAL CAMPAIGN` mode now uses the original JASS `Drop_Zone` and `Robert` entry rectangles, translated by the verified +16,384 world-coordinate offset. Entering the Drop Zone starts the source-backed 10.3-second command delay before the Robert objective becomes active; entering Robert's region records the next source trigger checkpoint. The unrelated police-station / fuel-stop / clinic prototype is disabled while Story mode is active. Robert and Sam now appear at their exact JASS-created placements in Story mode. On entering Robert's mission region, the browser creates one random target inside source `gg_rct_Rect_048` and records the original shared `move` order for both units; the 200-point award is added to a Story XP ledger after the source action delay. Their actual movement speed, inherited base stats, hero-level effects, squad-wide XP mapping, and the protect-Robert night phase remain pending because those values/semantics are not recovered or implemented. `tools/validate_story_conversion.py` checks the runtime regions against the source-derived region catalog and the 16-trigger mission catalog.


## Robert and Sam source-entity increment — 2026-12-29

The original `CreateUnitsForPlayer8` JASS creates Robert (`nenf`, `gg_unit_nenf_0009`) at (-4988.8, -6029.7), facing 270°, and Sam (`ndog`, `gg_unit_ndog_0016`) at (-5138.7, -6034.6), facing 198.64°. The original object table renames these base units “Robert Neville” and “Sam”; it does not override their inherited base statistics. Story mode now renders both at their translated browser coordinates. Entering the Robert mission region samples one random target in `gg_rct_Rect_048` and records the same `move` order for both, matching the JASS action. After the source dialogue delay, the browser adds 200 to a Story XP ledger as the explicit single-player adaptation of the original group-wide `AddHeroXPSwapped` award. This ledger does not yet implement hero levels or squad-wide XP. Actual NPC locomotion is deliberately not simulated until inherited movement values are recovered; the protect-Robert night phase remains pending.

## Mission 3 dawn / school objective increment — 2026-12-29

The recovered startup JASS sets the game clock to 08:00 and leaves the time-of-day scale at 100% (JASS line 5560). `InitTrig_Mission_3` registers a 06:00 time-of-day event. The browser clock uses a 300-second day, so the next 06:00 event after the source 08:00 start is represented at 275 elapsed seconds. On the success path, the browser awards 500 plus the source difficulty bonus (Easy 0, Medium 500, Hard 2,000, Legendary 4,000; JASS lines 6292–6325), preserves the 10 / 170 / 5 second dialogue intervals, marks the source `School_2` region, and opens the original three gates `DTg5_0576`, `DTg7_0810`, and `DTg7_0577`. Robert is marked invulnerable at the end of the sequence. The original success condition checks Robert's unit life; the browser actor has not yet been given a recovered health/damage model, so Robert's death/failure branch is still not playable. The level-2 trigger and `Prevent` trigger effects are recorded but not converted.


## Mission 4 source conversion increment — 2026-12-29

Mission 4 now starts on the original hero-entry `School_1` rectangle. The nine `nvl2` survivor units are included with source references, original coordinates, and facings recovered from `CreateUnitsForPlayer8`; Story mode renders them at translated positions and transfers them to the local player when Mission 4 starts. The source's three gate vulnerability/close operations, dialogue sequence delays, 12-unit `nvil` spawn event and attack target, Radio_Tower ping, and final `DTg7_0810` destruction are represented. The 12 `nvil` units are currently recorded as a source event rather than simulated combatants: their AI, pathing, and damage are not implemented. Survivor inherited statistics/models, escort locomotion and death conditions, and the enabled 10-second all-nine-survivors-dead failure check remain pending. `tools/validate_story_conversion.py` checks the nine source placements, mission geometry, spawn count/coordinates, and runtime Story event hooks.


## Mission 5 — survivor reaches Radio Tower

**Source-confirmed:** `InitTrig_Mission_5` registers an enter-region event on `gg_rct_Radio_Tower`. Its condition is that the entering unit is one of the nine named `nvl2` survivor handles. The action disables `gg_trg_Untitled_Trigger_006`, awards `2000 + udg_ExpBoost` XP to each unit in the playable map rectangle not owned by Player(11), waits 10 seconds and then 2 seconds across the source dialogue sequence, and enables `gg_trg_Mission_6` with the next objective at `gg_rct_In_Radio`. Source text IDs are retained because the corresponding WTS strings are not yet recovered in the current conversion inputs.

**Browser conversion:** the Mission 5 event now checks survivor entry into the exact Radio_Tower region, disables the recorded failure guard, awards the source base XP plus the existing difficulty bonus to the single-player Story ledger, follows the source 10/2-second delays, and marks the In_Radio objective. This does not yet create the original multiplayer-wide XP distribution or enable a converted Mission 6 event. **Important limitation:** survivor locomotion is not yet implemented, so the event path is source-aligned but cannot be reached through normal gameplay until the survivor control/movement system is converted.


## Mission 6 — radio entry and extraction-force source event

**Source-confirmed:** `InitTrig_Mission_6` registers entry into `gg_rct_In_Radio`, with the condition that the entering unit is not owned by Player(11). It runs announcements `TRIGSTR_643`, `TRIGSTR_644`, and `TRIGSTR_645` with the source 0.3 / 10 / 0.3 / 30 / 0.3 / 1 second waits. It then creates four base `hmtt` units and eight base `zmar` units for Player(8) at the center of `gg_rct_Extraction`, orders both groups to attack the center of `gg_rct_Radio_2`, makes the four `hmtt` units invulnerable, creates visible fog on `gg_rct_Rect_030`, and shares vision of the last-created `zmar` unit with player slots 0–7. The source rectangle coordinates are now in the region catalog. The base `hmtt` and `zmar` inherited stats are not recovered; the referenced imported M113 APC model is unavailable.

**Browser conversion:** entering the source `In_Radio` region now runs the source timing and records the exact 4+8 extraction spawn/order event and vision parameters in `storyMission6Extraction`. The UI advances to an extraction-dispatched state. **It does not instantiate or move the units**; their inherited data, models, combat, and squad/vehicle locomotion are unresolved.

**Follow-on trigger recovered, not yet playable:** `InitTrig_Mission__6` listens for a non-Player(11) `hmtt` entering `gg_rct_Radio_2`. Its branch condition checks whether at least one of the nine named `nvl2` survivors is still alive. The success path awards 5,000 + difficulty bonus XP to eligible source units, removes the nine survivors, orders Player(8) units in `Radio_2` toward `Extraction`, enables Mission 7, makes five named gates vulnerable, and pings three regions. The no-survivors branch has a 40-second delay and a different quest-text identifier, then also enables Mission 7 and changes the same gate states. Both branches and their exact region/gate references are catalogued. A bounded resolver now enforces the source `hmtt`/owner/Radio_2 gate and refuses to decide an outcome unless all nine referenced survivor actors are present; however, no browser `hmtt` arrival entity or survivor life/death simulation exists, so the resolver is not reachable through normal gameplay. If the success branch is invoked in a future connected runtime, removed survivors are excluded from rendering.

## Mission 7 — infected-target source recovery

The original Mission 7 trigger is a five-second periodic poll, not a player region-entry event. Its condition requires all 22 named emtg units owned by Player(11) to have zero life. Their exact source handles, rawcodes, owner, coordinates, and facings are recorded in story_source_units.json; source coordinates are translated into the browser coordinate system. The original object-table entry only renames base emtg to “Infected Human”; inherited life, armor, attack, and movement values are not recovered. A full parse of CreateUnitsForPlayer11 confirms 38 emtg placements total: the 22 named condition targets plus 16 additional local-handle placements that are not included in the all-dead condition.

On success, the source disables the polling trigger and gg_trg_Prevent_Copy, enables gg_trg_Lvl_3, awards 9000 + udg_ExpBoost XP to eligible units, runs the source announcement/objective delays, makes DTg5_1404 and DTg5_1405 vulnerable, pings Rect_046, and enables gg_trg_Mission_8. The objective marker region Region_043 and minimap ping region Rect_046 are now in the source/runtime region catalog.

**Not yet playable:** the browser does not instantiate these 22 units with recovered life/combat mechanics, so the all-dead gate is source metadata only. Sixteen additional unnamed emtg units created in the same JASS function are not included in the 22-unit condition; their exact placements are now preserved separately. The original group-wide XP semantics and dependent Level 3 / Prevent Copy triggers also remain pending.

## Mission 8 — Parasite deaths and UV-light objective

**Source-confirmed:** Mission 7 enables a disabled trigger listening for death events from six named `h003` units owned by Player(11): `gg_unit_h003_0132`, `0134`, `0135`, `0136`, `0196`, and `0197`. The condition requires all six to have zero life. The exact source handles, rawcode, owner, positions, facings, custom object name/model, and browser-translated positions are recorded in `story_source_units.json`. Custom `h003` inherits `hpea`; the map's object modification changes its name/model/tooltip/icon but does not provide inherited combat statistics.

On success, the source awards `10000 + udg_ExpBoost` XP to eligible units, runs its announcement delays, creates four `I00K` Ultra-Voilet Light items at the same center point of `Region_104`, pings that region, and enables the Region_104 entry trigger. The four items are separate stacked source item creations.

A non-Player(11) unit entering `Region_104` starts Mission 8's UV-light phase, sets `udg_Mission=8`, enables the light-build trigger, updates the objective, and pings `Region_068` and `Region_067`. The next trigger listens for the `A00Y` Build UV Light spell effect and requires at least one `h00J` Ultra-Violet Light unit in each of those two regions. Success sets mission 9, awards `7000 + udg_ExpBoost` XP, makes `DTg7_1403` vulnerable, and pings `Region_083`.

**Browser status:** the six exact Parasite source placements and conditions, three region geometries, item/build rawcodes, source XP formulas, objective sequence, and follow-up actions are integrated as source metadata and validated. The browser does not yet implement Parasite health/death, the four-item pickup flow, the Warcraft `A00Y` build ability, or `h00J` placement. No working light-building gameplay is claimed.

## Mission 9 — evolved infected and Parasite Sludge return

**Source-confirmed:** the death of `gg_unit_h006_0137` triggers Mission 9's announcement and `14000 + udg_ExpBoost` group-wide eligible-unit XP award, then changes the objective to returning to `Rect_047`. The unit is a Player(11) preplacement at source (-2069.9, 9260.6), facing 131.3 degrees. Custom `h006` inherits `hpea` and changes its display name to “Evolved Infected Human”, model, tooltip, and icon; inherited combat/life statistics are not recovered.

The return trigger listens for a non-specified-owner entrant in `Rect_047` who carries item `I00A` (“Parasite Sludge”) in any of inventory slots 1–6. It removes one `I00A`, enables `gg_trg_Lvl_4` and `gg_trg_Mission___9`, and updates the objective. The source `Rect_047` and the earlier `Region_083` parasite objective location are now in the source/runtime region catalog.

**Browser status:** the h006 source identity/placement/object modifications, death-trigger metadata, XP formula, sample item definition, six-slot inventory predicate, return region, and trigger dependencies are recorded and validated. The browser does not yet simulate h006 combat/death or the inventory pickup-and-return flow; no playable parasite fight or sample delivery is claimed.

## Mission 9 cure handoff and Mission 10 timer expiry

**Source-confirmed:** after a unit enters `Rect_047` carrying `I00D` (“Zombie DNA Sample”) in any of its six inventory slots, the source disables the return trigger, removes one sample, waits 10 seconds, sets time to 18:00, updates the objective, moves Robert to `Region_050` facing 90 degrees, closes `DTg3_2747`, and starts the 300-second `udg_CureTimer` with timer dialog text `TRIGSTR_781`. The item is custom `I00D` based on `ratc`; its source object data identifies its name, description, icon, and ThunderLizardEgg model.

When `udg_CureTimer` expires, Mission 10 checks Robert's life state. If alive, it creates 12 Player(11) `nzom` at `Region_052`, makes them invulnerable, kills all units of types `h002`, `h00A`, `h00B`, `h008`, and `o000`, orders the zombie group against gate `DTg3_2747`, relocates player-owned units and `N000` units to their source regions, relocates Robert, closes `DTg5_0001`, runs the cinematic sequence, destroys `DTg3_2747`, creates three Player(8) `h007` Dummy Units at Regions 050, 052, and 051, kills Robert and the zombie units, then enables `Untitled_Trigger_003` and pings `Region_055`. If Robert is dead at timer expiry, the source defeats Player(0) through Player(7).

The exact bounds of Regions 050–053, 055–057, and 103 are now included in the source/runtime region catalog.

**Browser status:** the I00D source item definition, six-slot condition, exact cure timer and Robert/gate actions, Mission 10 timer-expiry condition and branches, unit type references, and source region geometries are recorded and validated. The browser does not yet implement the cure timer, inventory delivery, Robert life/movement, Mission 10 mass unit actions, or cinematic. The custom `h007` model asset is not recovered, and its inherited `hpea` data is not fully resolved.

## Post-Mission 10 ending and city-return choice

**Source-confirmed:** the initially disabled `Untitled_Trigger_003` activates after Mission 10. A hero entering `Region_055` is moved to `Region_056`, receives camera setup 009, opens destructable `LTe1_2280` (source position `[14592,11520]`, facing 90°, scale 1), waits two seconds, and is ordered to `Region_057`.

A hero entering `Region_057` triggers the final briefing. It awards `30000 + udg_ExpBoost` XP to every eligible unit in the playable map (owners other than Player(11)), applies camera setup 010 to Player(0)–Player(7), displays the recovered ending text, and presents Player(0) with the dialog “Would You Like to Go Back To The City?” with Yes/No buttons.

**Yes:** announces Player(0)'s city-return choice, disables the Region_055 transition trigger, moves every hero in the playable map to Region_055, pans all eight player cameras to Region_055, and destroys the dialog selection trigger. **No:** announces the choice not to return, destroys the selection trigger, and performs no additional action. The source's “city” label is preserved; the actual Yes-branch destination is Region_055.

Recovered exact text: “Mission Success.”; “Robert Neville is A Hero.”; “and This Is His Legend.”; “Thanks For Playing. You have Beaten Story Mode. Save Your Character and Try to Rank Him Up in Some of The Other Game Modes.”; “Would You Like to Go Back To The City?”; “Yes”; “No”.

**Browser status:** ending trigger metadata, source strings, camera values, XP scope, and both dialog branches are validated. The browser does not yet implement the ending sequence, modal, camera behavior, hero teleport, or group-wide XP award.


## Anonymous MPQ asset recovery — 2026-12-29

The original W3X map is now decoded beyond the previously named standard payloads. The MPQ listfile yields two paths; 108 occupied blocks comprise 19 named blocks and 89 anonymous blocks. The repeatable recovery pass now decodes all 89 anonymous blocks, recovering 35 MDX models, 30 BLP1 textures, 20 RIFF/WAVE files, one `[Misc]` text payload, and three opaque payloads. Exact MPQ hash-table or original object-manifest evidence resolves 22 model paths and 20 texture paths. All 30 BLP textures are converted to PNG previews; all 20 WAVE files are preserved with numeric block IDs and parsed metadata. The report records the original map SHA-256 and per-block provenance.

The 12 sectors that previously failed under compression mask `0x41` now decode through adaptive Huffman followed by mono IMA ADPCM. The codec implementation is bundled with its Apache-2.0 license, upstream tests, and local wrapper. The pinned MDX parser validates all 22 named models: 5,660 vertices and 3,659 triangles; 19 models contain animation sequences, with three static-geometry models, 17 animated-geometry models, one particle effect, and one non-geometry model. Root-level CSVs expose the model catalog and the 11 unverified same-basename object/model candidates. All anonymous blocks now decode; remaining uncertainty concerns original filenames, asset-to-object mapping, and runtime integration rather than compressed payload recovery.

This improves source extraction and asset availability, but does not increase the gameplay-completion estimate: recovered models/textures still need mapping to world placements and browser rendering, and WAVE files need mapping to sound events. All previously identified gameplay workstreams remain open.

CI regenerates the report and recovery bundle directly from the embedded original W3X in `I_Am_Legend_Source_Archive.html`, tests/vets the Go codec, converts BLP1 textures, validates WAVE files, and commits generated artifacts directly to `main`.


## Story progression barrier increment — 2026-12-29

The three source progression barriers are now active in browser Story mode. The JASS triggers `gg_trg_Prevent`, `gg_trg_Prevent_Copy`, and `gg_trg_Prevent_Copy_2` are hero-only entry-region triggers. They move the entering hero to the center of Region_088, Region_097, and Region_094 respectively. The browser uses the exact recovered Region_083/085/086/087/088/094/095/096/097 rectangles and a short teleport cooldown to prevent repeated application while the player is repositioned.

The first barrier is released by the already-integrated Mission 3 success state. Separate release flags are reserved for Mission 7 and Mission 8 UV-light success; those remain active until the corresponding mission completion actions are converted. Entering these regions in a vehicle does not trigger the browser barrier, matching the source hero-only condition. This is a bounded world-progression integration, not a claim that the Story campaign is complete.


## Sewer transit increment — 2026-12-29

The source sewer entry and exit transitions are now active in the browser. Entering Rect_037 or Rect_038 moves the player to the center of Sewage_Enter; entering Rect_042 moves the player to the center of Region_043. The original source rectangles are used, the transitions apply in every game mode, and the browser also repositions the active vehicle because the source triggers accept any non-Player(11) entrant.

The periodic sewer-spawn trigger remains unimplemented: the source timer fires every 60 seconds and creates five ugho, five nzom, and five uabo units at Rect_041, Rect_039, and Rect_040. The browser has no source-verified inherited combat statistics for ugho/uabo, so those waves are not replaced with guessed enemy values.


## Recovered-model provenance crosswalk — 2026-12-29

The build now emits two source-linked crosswalks. `source_model_asset_inventory.csv` records all 64 model paths referenced by the extracted object manifest, their MPQ recovery status, block index/local path, and exact object-table references. `recovered_model_usage_crosswalk.csv` classifies all 22 recovered MDX models by exact object-manifest reference, unverified same-basename candidate, or no direct object-manifest path match.

Current verified counts: four recovered models have exact object-table references (nine object-field references across them); eleven models have basename-only candidate rows, including two that also have exact references; nine models have neither an exact path match nor a basename candidate. The crosswalk deliberately does not infer world placements from names.


## Mission 6 extraction arrival objective — 2026-12-29

The browser Story journal now advances to an explicit extraction-arrival checkpoint after the existing radio-building dispatch sequence. It displays the original Radio_2 trigger region in-world and identifies the required arrival as a friendly `hmtt` (the source M113 APC rawcode), not an arbitrary player or vehicle.

Source facts retained in the validator: four Player(8) `hmtt` and eight Player(8) `zmar` units spawn at the exact Extraction region and receive attack orders toward Radio_2. The arrival trigger requires an entering `hmtt` not owned by Player(11). It checks whether any of nine named `nvl2` survivors remain alive. The success branch awards 5,000 + difficulty XP, removes all nine survivor handles, orders Player(8) units in Radio_2 toward Extraction, enables Mission 7, then after 30 seconds updates the objective. The no-survivors branch announces failure, waits 40 seconds, and also enables Mission 7.

This increment adds only the accurate arrival objective marker and journal checkpoint. The M113/zmar units, inherited combat statistics, locomotion, survivor damage/death, and the arrival branch remain unimplemented; Mission 7 is not falsely activated by entering Radio_2 on foot.


## Mission 6 extraction outcome state machine — 2026-12-29

The browser now contains a source-gated Mission 6 arrival resolver and the two original survivor outcomes. The resolver accepts only an `hmtt` entering the exact `Radio_2` region with an owner other than Player(11); it rejects other rawcodes, enemy-owned APCs, and units outside the arrival region. The nine survivor handles are evaluated by their explicit `alive` / `removed` state.

If at least one survivor remains, the success branch records the original 5,000 + difficulty XP award, marks all nine survivor actors removed, records the Player(8) attack order toward Extraction as pending until those units are simulated, and starts the original 30-second Mission 7 activation delay. If none remain, it records the original failure announcement, waits 40 seconds, records the follow-up announcement, and then activates Mission 7. Both outcomes release the same five source destructible vulnerability references where those destructibles are represented by the browser gate layer. The Story journal and objective now expose the Mission 7 activation state.

The validator now checks the source arrival gate (rawcode, owner, and region), all nine survivor references, both branch delays, XP, removal, pending extraction order, and the Mission 7 activation state.

This is deliberately a bounded trigger/state-machine increment, not a claim that the extraction sequence is playable end-to-end. The resolver is not yet called by a live M113 because the source `hmtt` convoy and its movement are still not instantiated. Survivor `alive` state is currently initialized but the browser has no source-accurate survivor damage/death model, so the no-survivors branch cannot yet occur through normal combat. The extraction attack order is recorded but cannot execute until the APC/marine units exist. Mission 7 activation is now represented, but its 22 target actors, source-accurate life states, combat, and five-second all-dead completion polling remain unimplemented. No inherited combat statistics or missing M113 model identity have been invented.


## Death Match respawn conversion increment — 2026-12-29

The source InitTrig_dm2 trigger is represented in the browser Death Match mode. When the player is defeated, the run pauses for the source 10-second delay; the player then returns at a random walkable point within the browser map bounds with full player health and a short protection window. Random placement uses the integrated WPM no-walk collision mask so the browser adaptation does not deliberately place the player inside a blocked cell. This is a single-player translation of the source ReviveHeroLoc / random playable-map location sequence, not a claim that Warcraft hero stats or camera semantics are reproduced.

The original Dm death trigger is also catalogued: it distinguishes hero-vs-hero kills, applies source XP changes to the killer's player group, and has a separate infected-kill message branch. Those multiplayer branches and the original multiboard are not simulated because this browser build has one player-controlled character and no other player heroes. tools/validate_deathmatch_conversion.py checks the source trigger dependencies, the 10-second delay, random walkable placement, and identical entry points.


## Conversion validation update — 2026-12-29

The CI workflow now launches the standalone game in Chromium and smoke-tests all five selectable modes (Last Stand, Survival, Story, Death Match, and Free Roam), including pause/resume. The Death Match source-respawn validator and Story source-catalog validator both pass. The source asset recovery bundle is written with fixed ZIP entry timestamps and is checked for byte-for-byte reproducibility, avoiding unnecessary binary changes and publication races.

The Mission 7 roster audit parses the complete CreateUnitsForPlayer11 function: 38 Player(11) emtg placements are present, but only 22 named handles participate in the five-second all-dead condition. The browser now deploys all 38 at their recovered positions when Mission 7 activates, attaches source references to the 22 completion targets, and polls those targets at the source five-second interval. The 16 additional local-handle placements are deployed but do not count toward the source completion predicate. Mission 7 awards 9000 + difficulty XP, releases the two source gates, sets campaign wave tier 3, and unlocks the Mission 8 objective sequence after the recovered delay chain. Active named targets are protected from browser dawn cleanup so the objective cannot be silently erased. The runtime reuses the existing e001 infected combat profile (2000 HP / 300 speed / 150 attack) as a provisional browser stand-in; these values are not yet verified against the original Warcraft unit object data. Mission 8's six Parasite actors, UV-light pickups, and build sites are still not playable.

The Story validator now cross-checks the late-campaign catalog against the original JASS function bodies: Mission 7's 22-unit all-dead predicate; Mission 8's six Parasite death handles and A00Y/two-site UV-light condition; Mission 9's six-slot I00A/I00D inventory checks and 300-second cure timer; and Mission 10's Robert life gate, zombie/gate actions, and success/failure branches. These checks verify source extraction and catalog fidelity only; they do not claim that the corresponding combat, inventory, cure, cinematic, or ending systems are playable in the browser.

Verified CI run: https://github.com/sadracoon1776/legends/actions/runs/52559480110 (success). The browser entry points remain byte-identical.


## Mission 8 browser gameplay increment — 2026-12-29

Mission 8 now has a browser runtime sequence connected to Mission 7 completion. It deploys the six exact source-referenced `h003` Parasite placements and tracks all six deaths. The browser currently reuses the existing `e001` infected combat profile as a provisional stand-in; `h003` inherits `hpea` and its exact inherited combat statistics remain unresolved. The source Parasite model is also not yet reproduced in the browser renderer.

After all six targets are defeated, the runtime follows the recovered dialogue/XP delay sequence and spawns four `I00K` UV Light items stacked at the exact center of Region_104. Entering Region_104 enables the build phase and marks Regions_068 and _067. The player can collect the four items and use the interaction key inside each region to place one `h00J` UV Light. When both sites contain a light, the browser follows the recovered 7,000 + difficulty XP sequence, releases `DTg7_1403`, and unlocks the Mission 9 objective.

The build interaction is a browser adaptation of the source `A00Y` spell effect: the original ability's complete fields and casting semantics are not reconstructed, and the browser uses an explicit interaction at the two source regions. Group-wide Warcraft hero XP distribution is represented as Story XP, not simulated across multiple units. The source text IDs remain placeholders where resolved WTS text is unavailable. The validator now checks the six actor refs, four pickups, region-entry gate, both build sites, XP awards, cleanup protection, and Mission 9 transition. Both browser entry points are kept byte-identical.
