# Story campaign source dependency map

Last reviewed: 2026-12-29  
Source baseline: I Am Legend Beta 4.3c, recovered `war3map.j` and `mission_trigger_catalog.json`  
Status: **source audit / implementation plan — not playable campaign logic**

## Scope and interpretation

This map records the 16 Story trigger initializers catalogued from the original JASS. It is a static extraction, not an execution trace. Trigger names and order below are source identifiers; the sequence is inferred from the enable/disable links and objective text. Do not treat the order as a verified playthrough until all trigger conditions and external invocations have been traced.

The original scenario is multiplayer: player slots 0–7, neutral/enemy slots, hero checks, ownership transfers, group-wide XP, and defeat calls. The browser target is a standalone single-player game. A conversion therefore needs an explicit one-player mapping for squad members, friendly survivors, hostile factions, XP, and failure conditions; simply replaying the text is not a faithful conversion.

## Trigger inventory

| Source trigger / JASS lines | Event / activation | Objective or main action | Source dependencies |
|---|---|---|---|
| `InitTrig_Mission_1` (9228–9240) | Action invoked externally / no event registered | Mission : A Supply Crate Has Just Been Dropped Go To The Drop Zone and Arm Yourselfs. / Go To The Drop Zone and Arm Yourselfs.  Type -ping at any time to ping your objective. | Regions: gg_rct_Drop_Zone; units: —; items: —; XP: —; links: — |
| `InitTrig_Mission__1` (9302–9333) | TriggerRegisterEnterRectSimple: gg_rct_Drop_Zone | Secure Roberts location.  Type -ping at any time to ping your objective. / Base Command : We Have Been Receiving Radio Transmissions From These Locations. We Believe That He is At One of These Locations. | Regions: gg_rct_Inside_Grave, gg_rct_Rect_047, gg_rct_Robert, gg_rct_Zombie_Spawn_2; units: —; items: —; XP: —; links: enable gg_trg_Mission_2 |
| `InitTrig_Mission_2` (9351–9382) | TriggerRegisterEnterRectSimple: gg_rct_Robert | Next Mission : Survive The Night and Protect Robert. / Survive the night and protect robert.  Type -ping at any time to ping your objective. | Regions: gg_rct_Rect_047, gg_rct_Rect_048; units: gg_unit_ndog_0016, gg_unit_nenf_0009; items: —; XP: —; links: — |
| `InitTrig_Mission_3` (9401–9453) | TriggerRegisterGameStateEventTimeOfDay | Mission Failed! / Mission Failed! | Regions: gg_rct_School_2; units: gg_unit_nenf_0009; items: —; XP: 500; links: enable gg_trg_Lvl_2, disable gg_trg_Prevent |
| `InitTrig_Mission_4` (9464–9528) | Hero enters `gg_rct_School_1` | Transfers nine preplaced `nvl2` survivors to the entering hero's owner; makes three gates vulnerable and closes them; creates 12 `nvil` units at the `School_3` center and orders units in that region to attack the `School_2` center; then pings `Radio_Tower`, destroys `DTg7_0810`, and enables `gg_trg_Untitled_Trigger_006`. | Regions: gg_rct_In_Radio, gg_rct_Radio_Tower, gg_rct_School_1, gg_rct_School_2, gg_rct_School_3; units: nine `nvl2` survivors and 12 spawned `nvil`; XP: —; links: enable gg_trg_Untitled_Trigger_006 |
| `InitTrig_Mission_5` (9588–9635) | TriggerRegisterEnterRectSimple: gg_rct_Radio_Tower | Next Mission : Go into The Radio Station and Call for Extraction. Protect The Survivors Till They Arrive. / Go into The Radio Station and Call for Extraction. Protect The Survivors Till They Arrive.  Type -ping at any time to ping your objective. | Regions: gg_rct_In_Radio; units: —; items: —; XP: 2000; links: enable gg_trg_Mission_6, disable gg_trg_Untitled_Trigger_006 |
| `InitTrig_Mission_6` (9649–9692) | TriggerRegisterEnterRectSimple: gg_rct_In_Radio | Extraxtion Team : We will Be Their ASAP. / Base Command : Protect Those Survivors Until The Extraction Team Arrives. | Regions: gg_rct_Extraction, gg_rct_Radio_2, gg_rct_Rect_030; units: —; items: hmtt, zmar; XP: —; links: — |
| `InitTrig_Mission__6` (9750–9838) | TriggerRegisterEnterRectSimple: gg_rct_Radio_2 | Next Mission : Terminate 3 Zombie Hideouts. / Go into The Radio Station and Call for Extraction. Protect The Survivors Till They Arrive.  Type -ping at any time to ping your objective. | Regions: gg_rct_Extraction, gg_rct_Radio_2, gg_rct_Region_032, gg_rct_Region_033, gg_rct_Region_034; units: gg_unit_nvl2_0019, gg_unit_nvl2_0047, gg_unit_nvl2_0048, gg_unit_nvl2_0049, gg_unit_nvl2_0050, gg_unit_nvl2_0051, gg_unit_nvl2_0052, gg_unit_nvl2_0053, gg_unit_nvl2_0054; items: —; XP: 5000; links: enable gg_trg_Mission_7 |
| `InitTrig_Mission_7` (9925–9962) | TriggerRegisterTimerEventPeriodic | Next Mission : Go To The Sewage Plant and Destroy the Things Attached to The Walls. / Go To The Sewage Plant and Destroy the Things Attached to The Walls.  Type -ping at any time to ping your objective. | Regions: gg_rct_Rect_046, gg_rct_Region_043; units: —; items: —; XP: 9000; links: enable gg_trg_Lvl_3, enable gg_trg_Mission_8, disable gg_trg_Prevent_Copy |
| `InitTrig_Mission_8` (9996–10033) | TriggerRegisterUnitEvent: gg_unit_h003_0196; TriggerRegisterUnitEvent: gg_unit_h003_0197; TriggerRegisterUnitEvent: gg_unit_h003_0135; TriggerRegisterUnitEvent: gg_unit_h003_0132; TriggerRegisterUnitEvent: gg_unit_h003_0134; TriggerRegisterUnitEvent: gg_unit_h003_0136 | Next Mission : Go to the docks and obtain the equiptment for next mission. / Go to the docks and obtain the equiptment for next mission.  Type -ping at any time to ping your objective. | Regions: gg_rct_Region_104; units: —; items: I00K; XP: 10000; links: enable gg_trg_Mission___8 |
| `InitTrig_Mission___8` (10051–10068) | TriggerRegisterEnterRectSimple: gg_rct_Region_104 | Base Command : Now take those Light down into the sewers and plant them on the locations. / Go into the sewers and plant the Lights in the 2 locations  Type -ping at any time to ping your objective. | Regions: gg_rct_Region_067, gg_rct_Region_068; units: —; items: —; XP: —; links: enable gg_trg_Mission_8, enable gg_trg_Mission_8New |
| `InitTrig_Mission_8New` (10105–10139) | TriggerRegisterAnyUnitEventBJ | Next Mission : Go and Eliminate The Large Moving Object. / Go and Eliminate The Large Moving Object.  Type -ping at any time to ping your objective. | Regions: gg_rct_Region_083; units: —; items: —; XP: 7000; links: disable gg_trg_Prevent_Copy_2 |
| `InitTrig_Mission_9` (10152–10175) | TriggerRegisterUnitEvent: gg_unit_h006_0137 | Base Command : Grab a Sludge Sample From the Parasite and Take it Back to Robert. / Grab a Sludge Sample From the Parasite and Take it Back to Robert.  Type -ping at any time to ping your objective. | Regions: gg_rct_Rect_047; units: —; items: —; XP: 14000; links: — |
| `InitTrig_Mission__9` (10207–10221) | TriggerRegisterEnterRectSimple: gg_rct_Rect_047 | Robert : Thank You. Go Back to The Area Where You Killed the Parasite and Seach the Eggs For a Zombie DNA Sample. / Go Back to The Area Where You Killed the Parasite and Seach the Eggs For a Zombie DNA Sample.  Type -ping at any time to ping your objective. | Regions: gg_rct_Region_083; units: —; items: I00A; XP: —; links: enable gg_trg_Lvl_4, enable gg_trg_Mission___9 |
| `InitTrig_Mission___9` (10254–10279) | TriggerRegisterEnterRectSimple: gg_rct_Rect_047 | Protect Robert Until He Finds The Cure.  Type -ping at any time to ping your objective. / Time Till Robert Is Done | Regions: gg_rct_Region_050, gg_rct_Region_051; units: gg_unit_nenf_0009; items: I00D; XP: —; links: — |
| `InitTrig_Mission_10` (10367–10541) | TriggerRegisterTimerExpireEventBJ | Mission Failed! / Mission Failed! | Regions: gg_rct_Region_050, gg_rct_Region_051, gg_rct_Region_052, gg_rct_Region_053, gg_rct_Region_055, gg_rct_Region_103; units: gg_unit_nenf_0009; items: N000, h002, h007, h008, h00A, h00B, nzom, o000; XP: —; links: enable gg_trg_Untitled_Trigger_003 |

## Recovered mission-region geometry

Coordinates are the original JASS rectangle bounds in Warcraft world coordinates, in the order `minX, minY, maxX, maxY`. The browser's established map translation is +16,384 on each axis; when implementing, transform all four bounds and verify against the browser's terrain/pathing grid before using them. The table preserves source coordinates so the transformation remains auditable.

| JASS region | Source bounds |
|---|---|
| `gg_rct_Drop_Zone` | -8032, -896, -7200, 64 |
| `gg_rct_Extraction` | 14912, -15840, 15520, -15360 |
| `gg_rct_In_Radio` | -13728, 2752, -13248, 3104 |
| `gg_rct_Inside_Grave` | -11040, 10528, -10176, 11392 |
| `gg_rct_Radio_2` | -13792, 1056, -13600, 2336 |
| `gg_rct_Radio_Tower` | -14496, 2432, -13056, 3584 |
| `gg_rct_Rect_030` | 13760, -15808, 14848, -15424 |
| `gg_rct_Rect_046` | 9824, 4448, 9920, 4576 |
| `gg_rct_Rect_047` | -5216, -6304, -4896, -6112 |
| `gg_rct_Rect_048` | -6208, -6016, -5888, -5792 |
| `gg_rct_Region_032` | -3168, 5600, -1248, 6592 |
| `gg_rct_Region_033` | -1600, -13248, -864, -12320 |
| `gg_rct_Region_034` | -9856, -4960, -9760, -4768 |
| `gg_rct_Region_043` | 10112, 2528, 10176, 2688 |
| `gg_rct_Region_050` | -5152, -5216, -4992, -5056 |
| `gg_rct_Region_051` | -5472, -4928, -5184, -4672 |
| `gg_rct_Region_052` | -5312, -5952, -4896, -5632 |
| `gg_rct_Region_053` | -5408, -4064, -5184, -3840 |
| `gg_rct_Region_055` | 64, 14976, 928, 15328 |
| `gg_rct_Region_067` | 13760, -928, 14656, 192 |
| `gg_rct_Region_068` | 12864, 1664, 13504, 2336 |
| `gg_rct_Region_083` | -3040, 9248, -2816, 9888 |
| `gg_rct_Region_103` | -13792, -14208, -13440, -13888 |
| `gg_rct_Region_104` | 8672, -6240, 8992, -5600 |
| `gg_rct_Robert` | -5312, -6432, -4800, -5856 |
| `gg_rct_School_2` | 1408, -7392, 2016, -6848 |
| `gg_rct_School_3` | 3040, -8224, 3264, -8000 |
| `gg_rct_Zombie_Spawn_2` | 4320, -15488, 5024, -14976 |

## Dependency clusters and implementation gates

1. **Opening supply / Robert sequence (triggers 1–3).** Trigger 1 is an action-only initializer; its caller is not established by the catalog. Trigger 2 fires when a non-Player(11) unit enters `Drop_Zone`, then activates the Robert trigger after dialogue delays. Trigger 3 requires a non-Player(11) entrant to `Robert`; it orders the preplaced Robert and dog units toward `Rect_048`, grants 200 XP to eligible units, and changes the objective to protecting Robert. Trigger 3 then waits for the 06:00 time-of-day event. Its success branch requires Robert alive, awards 500 + `udg_ExpBoost` XP, enables the level-2 trigger, makes Robert invulnerable, disables `Prevent`, and opens three named gates; its failure branch defeats player slots 0–7.
2. **School rescue and radio extraction (triggers 4–6 and the second extraction trigger).** The School_1 entry trigger transfers nine named marine/survivor units to the entering hero's owner, closes and unlocks three gates, and begins dialogue. Trigger 5 is tied to the Radio_Tower region; trigger 6 to In_Radio; the follow-on extraction trigger listens at Radio_2 and checks survivor outcomes. Source unit identities, ownership, survivor death checks, and extraction timing must be modelled, not replaced by a generic proximity counter.
3. **Three hideouts and sewage plant (triggers 7–8 plus the sewer-light trigger).** Trigger 7 is periodic and links to Level 3 and Mission 8. Trigger 8 listens to six unit-death events and references `I00K`; the next trigger uses Region_104 and requires two sewer planting regions. The two placement targets and the death-count condition need to be recovered from the complete action bodies before coding.
4. **Parasite, samples, Robert's cure, and finale (remaining triggers).** The later chain includes a large moving-object kill, a parasite/sludge sample returned to Robert, a zombie-DNA sample recovered from eggs, a timed Robert protection phase, and a cure hand-off to the safe zone. The source also contains cinematic sequences, unit creation, gate changes, timer expiry, and player defeat branches. Each needs source entity/trigger references and verified geometry before implementation.

## Single-player conversion requirements

- Add an explicit **Story** mode rather than silently reusing the current free-roam questline or Survival/Last Stand logic.
- Replace the current unrelated three-stop police-radio / fuel / clinic quest definitions with source-derived objectives only when Story mode is selected; retain no false claim that those three stops came from the Warcraft map.
- Implement a campaign state machine driven by source events and state guards, not by elapsed-time guesses. Keep source dialogue, objective text, and delays distinct from browser UI presentation.
- Create or recover Robert, the dog, nine school survivors, extraction team, parasite, eggs, cure carrier, and other referenced units. Preserve their source rawcodes and placements where available.
- Translate all region rectangles using the verified coordinate transform; add automated checks for region centers and bounds against the world grid.
- Map original player ownership and XP semantics to the single-player player/squad model. Preserve the original multi-slot defeat logic as source evidence, but define the single-player fail state deliberately.
- Port gate operations, timers, death-count triggers, item acquisition, unit orders, and cinematic transitions as separate testable behaviours.
- Keep unknown unit models/stats and unresolved item effects explicitly provisional or inspect-only; do not fabricate them.

## Verified versus pending

**Source-confirmed:** 16 trigger records; their JASS line ranges, registered event APIs, referenced region/unit/item identifiers, objective strings, and enable/disable references as extracted in `mission_trigger_catalog.json`; rectangle bounds listed above where present in JASS.

**Not yet verified:** complete runtime activation path for action-only Trigger 1; exact full chain ordering where triggers are enabled externally; every condition/action inside the later trigger bodies; all NPC/hostile unit placements and stats; source timer durations and death conditions not represented in the compact catalog; faithful single-player squad/ownership semantics.

**Browser status (2026-12-29):** a dedicated Story mode now implements the first two source-region checkpoints: entering `Drop_Zone` starts the 10.3-second source command delay, then enables the `Find Robert Neville` objective; entering `Robert` records the source trigger checkpoint. The unrelated three-step free-roam quest is disabled in Story mode. This is a partial playable conversion, not full mission parity: the Robert and dog unit orders, 200 XP award, Robert survival check, dawn event, and subsequent campaign systems remain pending. The browser runtime, region data, Robert/Sam placements, shared random move-order target, and delayed 200-point Story XP ledger are checked against source-derived records by `tools/validate_story_conversion.py`.

## Primary source files

- `war3map.j` — original JASS actions, conditions, initializers, region geometry.
- `mission_trigger_catalog.json` — structured 16-trigger static extraction.
- `I_Am_Legend.html` — current browser runtime and reference journal.
- `docs/BUILD_PROGRESS.md` — overall conversion status.


## Robert and Sam source-entity conversion checkpoint

**Source-confirmed:** `CreateUnitsForPlayer8` creates Robert (`nenf`) at (-4988.8, -6029.7), facing 270°, and Sam (`ndog`) at (-5138.7, -6034.6), facing 198.64°, both owned by Player(8). The original unit object table changes their names to Robert Neville and Sam but supplies no stat overrides. On the Robert-region trigger, JASS creates one random point in `gg_rct_Rect_048` and sends both units the same `move` order. It then grants 200 XP to every unit in the playable map rectangle whose owner is not Player(11).

**Browser conversion:** Story mode renders both source entities at the exact translated placements, records a shared random move-order target in the translated `Rect_048` bounds, and adds 200 points to a Story XP ledger after 7.3 seconds, preserving the source action's post-order dialogue delays. This is an explicit single-player adaptation, not the original multiplayer group award.

**Still pending:** actual NPC locomotion (base movement speeds are inherited and were not recovered), source hero/squad XP and level semantics, Robert's death/health rules, and the night-protection/dawn phase.

## Mission 3 — dawn event and School_2 objective

**Source-confirmed:** startup JASS enables time-of-day and sets it to 08:00 at line 5560. `InitTrig_Mission_3` registers `TriggerRegisterGameStateEventTimeOfDay` at 06:00. Its condition is Robert life >= 1.0. Success awards 500 + `udg_ExpBoost` XP; source difficulty selection sets the bonus to Easy 0, Medium 500, Hard 2,000, Legendary 4,000. After dialogue intervals, it pings `gg_rct_School_2`, sets the objective to “Locate The Survivors That Are Sending Out The Distress Call”, makes Robert invulnerable, disables `gg_trg_Prevent`, enables `gg_trg_Lvl_2`, and opens `DTg5_0576`, `DTg7_0810`, and `DTg7_0577`.

**Browser conversion:** the 08:00-to-06:00 interval is mapped to 275 seconds on the existing 300-second browser day. The source XP difficulty values are used; the success dialogue delays are represented; the School_2 region is included in the runtime region catalog; the three named gates open; and Robert receives an invulnerable flag. This is a single-player Story XP ledger rather than the original group-wide hero XP distribution.

**Still pending:** Robert's real alive/dead state and the failure branch (the recovered unit stats and a browser damage/death loop are not yet available), `gg_trg_Lvl_2` effects, and `gg_trg_Prevent` effects. The source event condition is retained as an explicit limitation rather than claimed as full survival parity.


## Mission 4 conversion checkpoint — 2026-12-29

The browser now uses the exact `School_1`, `School_3`, `School_2`, and `Radio_Tower`/`In_Radio` rectangles. The nine preplaced `nvl2` survivor references are recovered from `CreateUnitsForPlayer8` with their original source coordinates and facings; they are rendered at translated positions and transferred to the single-player owner when the hero enters `School_1`. The source gate vulnerability/close operations and timed six-line dialogue sequence are represented. The 12-unit `nvil` creation and `attack` order are retained as an exact structured source event (count, owner, spawn center, target center); actual hostile AI/combat is not claimed. The Radio_Tower marker is shown, `DTg7_0810` is destroyed at the source sequence point, and the source's enabled 10-second failure guard (all nine survivors dead) is recorded but not yet converted. Survivor inherited stats/models and actual escort movement/death checks remain pending.


## Mission 5 — survivor reaches Radio Tower

**Source-confirmed:** `InitTrig_Mission_5` registers an enter-region event on `gg_rct_Radio_Tower`. Its condition is that the entering unit is one of the nine named `nvl2` survivor handles. The action disables `gg_trg_Untitled_Trigger_006`, awards `2000 + udg_ExpBoost` XP to each unit in the playable map rectangle not owned by Player(11), waits 10 seconds and then 2 seconds across the source dialogue sequence, and enables `gg_trg_Mission_6` with the next objective at `gg_rct_In_Radio`. Source text IDs are retained because the corresponding WTS strings are not yet recovered in the current conversion inputs.

**Browser conversion:** the Mission 5 event now checks survivor entry into the exact Radio_Tower region, disables the recorded failure guard, awards the source base XP plus the existing difficulty bonus to the single-player Story ledger, follows the source 10/2-second delays, and marks the In_Radio objective. This does not yet create the original multiplayer-wide XP distribution or enable a converted Mission 6 event. **Important limitation:** survivor locomotion is not yet implemented, so the event path is source-aligned but cannot be reached through normal gameplay until the survivor control/movement system is converted.


## Mission 6 — radio entry and extraction deployment

**Source-confirmed:** `InitTrig_Mission_6` is enabled by Mission 5 and listens for a non-Player(11) unit entering `gg_rct_In_Radio`. It announces three source text IDs, then creates four `hmtt` and eight `zmar` units for Player(8) at `gg_rct_Extraction`, ordering both groups to attack `gg_rct_Radio_2`. The four `hmtt` units are made invulnerable. The trigger also reveals `gg_rct_Rect_030` and shares vision of the last-created `zmar` with player slots 0–7. The base `hmtt` and `zmar` stats/models remain unresolved; the original imported M113 APC asset is unavailable.

**Browser conversion:** the radio-entry condition and source delay sequence are active. At the source spawn point, the browser records the exact two group definitions, counts, owner, spawn/target regions, attack orders, invulnerability, and vision-sharing metadata. It does not fake the units as functioning NPCs: no source-accurate unit instantiation, locomotion, or combat is claimed.

**Follow-on `InitTrig_Mission__6`:** a non-enemy `hmtt` must enter `gg_rct_Radio_2`. The trigger checks whether at least one of the nine named survivors has positive life. Its success branch awards 5,000 + `udg_ExpBoost` XP, removes the survivors, orders Player(8)'s units in `Radio_2` toward `Extraction`, enables Mission 7, changes five gates to vulnerable, and pings `Region_032`, `Region_034`, and `Region_033`. The alternate branch waits 40 seconds, uses a different quest text, and enables Mission 7 with the same gate changes and a shorter `Region_034` ping. Both branches are source-catalogued but remain unimplemented in browser play until the `hmtt` vehicle and survivor life/death systems exist.

## Mission 7 — infected targets and sewage objective

**Source-confirmed:** InitTrig_Mission_7 is a disabled five-second periodic trigger enabled by either branch of the Radio_2 extraction-arrival trigger. Its condition checks exactly 22 named emtg handles, all created for Player(11) by CreateUnitsForPlayer11; every one must have UNIT_STATE_LIFE == 0.00. The 22 handles, source positions, facings, owner slot, rawcode, and translated browser positions are stored in story_source_units.json. The original emtg object-table record only changes the displayed name to “Infected Human”; it does not override inherited stats. Six other unnamed emtg units in the same JASS creation function are not part of this condition.

On success, the source disables the polling trigger and gg_trg_Prevent_Copy, enables gg_trg_Lvl_3, awards 9000 + udg_ExpBoost XP to each eligible unit in the playable map rectangle, follows the source announcement delays, makes DTg5_1404 and DTg5_1405 vulnerable, pings gg_rct_Rect_046, and enables gg_trg_Mission_8. The objective marker rectangle gg_rct_Region_043 and minimap ping rectangle gg_rct_Rect_046 are now included in the source/runtime region catalog.

**Browser status:** source metadata and validation are integrated. The browser does not yet instantiate the 22 infected units with source-accurate life, damage, or death behavior, so the all-dead condition is not represented as a playable trigger. The original group-wide XP semantics and dependent Level 3 / Prevent Copy trigger effects remain pending.

## Mission 8 — Parasite and sewer UV lights

**Source-confirmed:** Mission 7 enables `InitTrig_Mission_8`, which listens for death events from six exact Player(11) `h003` Parasite units. All six must have `UNIT_STATE_LIFE == 0.00`. Their rawcodes, handles, source placements/facings, translated browser positions, and custom object data are recorded in `story_source_units.json`. `h003` is a custom `hpea` variant named Parasite with the SludgeMonster model; inherited combat statistics remain unresolved.

The success action awards `10000 + udg_ExpBoost` XP to eligible units, performs the source announcement delays, creates four `I00K` Ultra-Voilet Light items at the center of `Region_104`, pings that region, and enables `InitTrig_Mission___8`. A non-enemy unit entering `Region_104` changes the objective to carrying lights into the two sewer sites, enables the UV-light build trigger, and pings `Region_068` then `Region_067`.

The build trigger listens for spell ability `A00Y` (“Build UV Light”) and requires at least one `h00J` (“Ultra-Violet Light”) unit in each of `Region_067` and `Region_068`. Success sets mission 9, awards `7000 + udg_ExpBoost` XP, disables `gg_trg_Prevent_Copy_2`, makes `DTg7_1403` vulnerable, and pings `Region_083`.

**Browser status:** exact source unit/item/ability references, all six parasite placements, three region bounds, objective sequencing, XP formulas, and terminal actions are integrated as metadata and validator assertions. The browser does not yet implement Parasite health/death, I00K pickup/consumption, A00Y casting/build mechanics, or h00J light placement. The original multiplayer-wide XP distribution also remains pending.

## Mission 9 — parasite and sludge sample return

**Source-confirmed:** `InitTrig_Mission_9` registers `EVENT_UNIT_DEATH` on `gg_unit_h006_0137`. This Player(11) `h006` unit is at (-2069.9, 9260.6), facing 131.3 degrees. The custom unit inherits `hpea` and changes its name to “Evolved Infected Human”, model, tooltip, and icon; inherited stats are unresolved. Its death action awards `14000 + udg_ExpBoost` XP to eligible units and updates the objective to return to `Rect_047`.

`InitTrig_Mission__9` listens for entry into `Rect_047` and checks all six inventory slots for `I00A` (“Parasite Sludge”). On success it removes one sample, enables `gg_trg_Lvl_4` and `gg_trg_Mission___9`, and updates the objective. `Rect_047` and `Region_083` source geometries are integrated into the browser region catalog.

**Browser status:** source data and validation are integrated. The browser does not yet simulate h006's health/combat/death, item pickup, or inventory delivery, and the original multiplayer-wide XP distribution remains pending.

## Mission 9 cure sample and Mission 10

The follow-on return trigger checks `I00D` (“Zombie DNA Sample”, custom item based on `ratc`) in any of six inventory slots when a unit enters `Rect_047`. It removes one sample, waits 10 seconds, sets the game time to 18:00, relocates Robert to `Region_050` facing 90 degrees, closes `DTg3_2747`, and starts the 300-second `udg_CureTimer` with a timer dialog.

Mission 10 runs on that timer's expiration. If Robert is alive, it creates 12 invulnerable Player(11) `nzom` units at `Region_052`, kills all units of types `h002`, `h00A`, `h00B`, `h008`, and `o000`, orders the created zombie group to attack `DTg3_2747`, relocates player-owned units to `Region_103`, `N000` units to `Region_053`, and Robert to `Region_052`, closes `DTg5_0001`, and runs a camera/dialogue sequence. It then destroys `DTg3_2747`, creates three Player(8) `h007` Dummy Units at Regions 050, 052, and 051, kills Robert and all `nzom` units, enables `Untitled_Trigger_003`, and pings `Region_055`. If Robert is dead at timer expiry, Player(0)–Player(7) are defeated.

The exact source/runtime bounds for Regions 050–053, 055–057, and 103 have been added. Browser status is source metadata and validation only; no working cure timer, inventory delivery, Robert health/movement, zombie combat, mass relocation, or cinematic is claimed.

## Post-Mission 10 ending and choice

After Mission 10, the disabled hero-entry trigger at `Region_055` moves the entering hero to `Region_056`, applies source camera setup 009, opens `LTe1_2280`, waits two seconds, then orders the hero toward `Region_057`.

Entering `Region_057` as a hero triggers the ending: Mission Success text, a source XP award of `30000 + udg_ExpBoost` to all eligible units in the playable map, camera setup 010 for Player(0)–Player(7), and the exact source dialogue: “Robert Neville is A Hero.”, “and This Is His Legend.”, and “Thanks For Playing. You have Beaten Story Mode. Save Your Character and Try to Rank Him Up in Some of The Other Game Modes.” The final dialog asks “Would You Like to Go Back To The City?” with Yes and No.

Yes announces Player(0)'s choice, disables the Region_055 entry trigger, moves every hero to Region_055, pans the eight player cameras there, and destroys the selection trigger. No announces the choice and destroys the selection trigger without further action. The source describes the choice as returning to the city, but its actual destination is Region_055.

All ending strings, camera parameters, trigger branches, and source XP scope are catalogued. Browser ending gameplay remains unimplemented.


## Complete Story dependency audit — 2026-12-29

The 16 core mission/ending trigger records are not the entire Story-mode dependency chain. The source audit traced the Story button in `gg_trg_Mode_Selection` to the previously action-only `gg_trg_Mission_1`: after the selection announcement, the source waits 5 seconds, displays the `-ping` hint, waits 10 seconds, then executes Mission 1's intro/ping action. The intro sets the Drop Zone objective and minimap ping; the player then enters Drop_Zone to activate the Robert objective trigger.

### Mission-linked night-wave tiers

Three initially disabled 60-second periodic triggers are enabled by campaign milestones and only spawn when source time is night (`GetTimeOfDay() >= 18.00` or `<= 6.00`):

- `gg_trg_Lvl_2` is enabled by Mission 3 success. It spawns six Player(11) groups at Zombies_Spawn1, Church, Street_Corner, Zombie_Spawn_2, In_Building, and Zombie_Spawn3. Group rawcodes are `nzom`, `uabo`, `ugho`, `nzom`, `ugho`, `ugho`; each group count is `5 * udg_ModeX`. Each group attacks a randomly selected hero. It disables the Night trigger.
- `gg_trg_Lvl_3` is enabled by Mission 7 success, disables Lvl_2, and spawns counts 12/12/12/12/6/12 using rawcodes `uabo`, `u004`, `e001`, `u004`, `uabo`, `ugho` at those same six regions. Each group attacks a randomly selected hero.
- `gg_trg_Lvl_4` is enabled when the Parasite Sludge (`I00A`) is returned in Mission 9; it disables Lvl_3 and spawns `u000` at the first two regions with `5 * udg_ModeX` each, then `e001` 6, `e001` 6, `u004` 6, and `uabo` 12 at the remaining regions. Each group attacks a randomly selected hero.

These are campaign-linked enemy-wave systems, not the separate Last Stand/Survival wave scripts. The `udg_ModeX` multiplier and inherited unit stats are not resolved here, so the exact unit totals and combat strength for those multiplied groups remain unknown. Browser Story mode does not yet instantiate or run these source wave triggers.

### Mission progression barriers

Three hero-only teleport barriers are initialized enabled and are explicitly removed by mission success actions:

- `gg_trg_Prevent`: entry to Region_085, Region_086, or Region_087 returns the hero to Region_088; Mission 3 success disables it.
- `gg_trg_Prevent_Copy`: entry to Region_095 or Region_096 returns the hero to Region_097; Mission 7 success disables it.
- `gg_trg_Prevent_Copy_2`: entry to Region_083 returns the hero to Region_094; Mission 8 UV-light success disables it.

The eight barrier rectangles/destinations are now included in `story_source_regions.json` and the runtime source-region catalog. Their teleport behavior is catalogued, not yet implemented.

### Sewer and elevator world support

The source also has a sewer traversal/spawn subsystem: any unit entering Rect_037 or Rect_038 is moved to the center of Sewage_Enter; a non-Player(11) unit entering Sewage_Start enables a 60-second periodic trigger; each pulse creates 5 `ugho`, 5 `nzom`, and 5 `uabo` units at Rect_041, Rect_039, and Rect_040 respectively, ordering each group to attack a randomly selected hero. A non-Player(11) unit entering Rect_042 disables those spawns and is moved to Region_043. The source does not explicitly enable/disable these sewer triggers from Mission 8, so they remain classified as independent world-level support even though Mission 8's UV sites are in the broader sewage area.

Three one-shot elevator triggers raise `gg_dest_DTrx_1771`, `gg_dest_DTrx_1773`, and `gg_dest_DTrx_1772` to height 3 when a unit enters Evli_1, Evli_2, or Evli_3, then destroy their own triggers. These are world traversal interactions, not campaign milestone triggers.

### Trigger scope exclusions and remaining work

The deceptively named `gg_trg_Story_multi` is a one-time 0.10-second initialization of a 3x9 multiboard showing player names, gold, and lumber; it is UI initialization, not a Story mission trigger. Vehicle acquisition, rank promotion, and the separate Last Stand/Survival wave tiers remain global/game-mode systems and are not folded into the campaign chain unless a direct Story dependency is source-confirmed.

The additional 25 source rectangles (six night-wave spawn areas, eight progression barrier areas, eight sewer areas, and three elevator activators) are now catalogued and validated against the browser coordinate transform. Trigger behavior remains metadata-only: no source sewer teleport/spawn loop, elevator height change, progression barrier teleport, or campaign night-wave AI is claimed as playable.


## Campaign wave object data and difficulty multiplier — 2026-12-29

The source difficulty selector (`gg_trg_Difficulty_Select`) sets `udg_ModeX` and `udg_ExpBoost` independently:

| Difficulty | `udg_ModeX` wave multiplier | `udg_ExpBoost` |
|---|---:|---:|
| Easy | 1 | 0 |
| Medium | 1 | 500 |
| Hard | 2 | 2,000 |
| Legendary | 2 | 4,000 |

The campaign wave triggers multiply only the groups explicitly expressed as `5 * udg_ModeX`; fixed-count groups do not scale. Per activation, the source counts are:

| Tier | Easy | Medium | Hard | Legendary |
|---|---:|---:|---:|---:|
| `Lvl_2` | 30 | 30 | 60 | 60 |
| `Lvl_3` | 66 | 66 | 66 | 66 |
| `Lvl_4` | 40 | 40 | 50 | 50 |

The six rawcodes used across the campaign tiers resolve as follows from the existing `war3map.w3u` object audit:

| Rawcode | Definition | Explicit source fields relevant to simulation |
|---|---|---|
| `nzom` | Original object record | Infected Human; 350 HP; 350 movement speed; attack base 25; abilities ACad/Apts. The campaign trigger creates `nzom`, not the separate custom replacement `n004`. |
| `uabo` | Original-table object record | Name changed to Infected Human; model changed to VillagerMan. Inherited combat/movement fields remain unresolved. |
| `ugho` | Original-table object record | Name changed to Infected Human. Inherited model and combat/movement fields remain unresolved. |
| `u000` | Custom object based on `uabo` | Infected Marine; 750 HP; 300 movement speed; attack base 100; abilities ACad/Acn2/Apts; source model path ZombieMarine2.mdl. |
| `u004` | Custom object based on `ugho` | Infected Human; 900 HP; 400 movement speed; attack base 70; model scale 2.0; abilities Apts/AEbl; source special name “(jump)”. |
| `e001` | Custom object based on `emtg` | Infected Human; 2,000 HP; 300 movement speed; attack base 150; no listed abilities. |

**Important limits:** these are explicit map object modifications, not a complete Warcraft combat simulation. Attack base is only the `ua1b` component; dice/sides, bonuses, armor, abilities, and trigger damage can affect final damage. `uabo` and `ugho` inherit Warcraft base data not resolved by this audit. Model paths are references, not confirmation that assets are present or browser-renderable. The custom `u004` ability list includes `AEbl`; browser blink/jump behavior has not been implemented as part of this catalog update.

The six profiles, source difficulty selector, per-tier count calculations, and explicit unresolved-inheritance markers are included in `story_source_units.json`, mirrored in the embedded browser source catalog, and checked by `tools/validate_story_conversion.py`. This is source-data integration only: the three campaign wave systems are still not playable in browser Story mode.


## Inherited campaign unit data and AEbl jump-system trace — 2026-12-29

The original-table object records show that uabo and ugho do have map-local changes, but those changes do not resolve their inherited combat statistics:

| Rawcode | Original-table map modifications | What remains inherited / unresolved |
|---|---|---|
| uabo | unam = Infected Human; umdl = units\critters\VillagerMan\VillagerMan.mdl | Health, armor, movement, attacks, abilities, and other base fields are not supplied by the map record. |
| ugho | unam = Infected Human | Model, health, armor, movement, attacks, abilities, and other base fields are not supplied by the map record. |

These are original rawcodes used directly by campaign waves. The custom u000/u002 (based on uabo) and u001/u003/u004/u006 (based on ugho) remain distinct custom records; their modified values must not be substituted for the base objects. The recovered map object manifest contains modification records, not the Warcraft game-data base tables needed to resolve inherited values. Those stats therefore remain unresolved rather than guessed.

### AEbl and infected jump linkage

The original war3map.w3a record for AEbl is an original-table ability record whose only map-local modification is asat = empty string. The map does not provide its inherited ability parameters. The JASS does, however, define the movement behavior used when the spell-effect event carries ability rawcode AEbl:

- gg_trg_Jump2 listens for any unit spell-effect event and accepts AEbl, A00I, or AHfs.
- The AEbl/A00I branch targets the spell target location and moves the spell-ability unit through the shared jump system. Source parameters are speed 11 world units per 0.02-second tick, jump-height amplitude 0.4 × ability level × travel distance, pathing disabled during travel, tree destruction flag false, collision flag false, walk animation at 0.6 time scale, then pathing/animation restored at completion.
- gg_trg_Jump_System_2 advances the movement every 0.02 seconds. Its source movement is a fixed-angle step with a sinusoidal vertical-height profile.
- u003, u004, and u006 carry AEbl in their unit ability lists. The wave-spawned u004 is therefore equipped with this ability, but the source evidence does not establish that its AI autonomously casts it.
- gg_trg_Jumping runs every 25 seconds, chooses a random hero in the playable map, selects u003 units within 1,000 units of that hero, and issues the point order blink. Because u003 carries AEbl and gg_trg_Jump2 listens for AEbl spell effects, this appears to feed the same jump system. The order-to-event link is marked inferred, not runtime-verified.

The source also checks udg_Point2 against the water terrain type in the AEbl/A00I branch; the branch does not assign that point from the spell target before this check. This detail is retained rather than silently rewriting the condition as a target-point check.

No Warcraft III runtime was executed. This update is a source audit only: it does not implement the jump animation, movement, collision/pathing state, or infected auto-blink in the browser. Inherited base unit/ability values remain open pending the exact game-data tables for the map's runtime version.


### External TFT base-unit reference baseline (not runtime-verified)

The recovered W3I metadata records file format 25, editor version 1069, and map save count 6059. Format 25 identifies the Frozen Throne map format. The game-version fields were introduced in W3I format 28, so this map does not record an exact Warcraft III client patch/build. The format and version-field distinction is documented in the W3I format reference: https://github-wiki-see.page/m/stijnherfst/HiveWE/wiki/war3map.w3i---Map-Info

For planning only, the archived Blizzard Classic unit pages provide these standard Undead baselines:

| Rawcode | Standard base unit | HP | Armor | Move speed | Average attack | Cooldown | Sight (day/night) |
|---|---|---:|---:|---:|---:|---:|---:|
| uabo | Abomination | 1,175 | 2 Heavy | 270 | 36 | 1.90 s | 140 / 80 |
| ugho | Ghoul | 340 | 0 Heavy | 270 | 13 | 1.30 s | 140 / 80 |

References: Blizzard Classic [Abomination](https://classic.battle.net/war3/undead/units/abomination.shtml) and [Ghoul](https://classic.battle.net/war3/undead/units/ghoul.shtml).

These are **external reference baselines**, not values extracted from this map's object files or verified against its exact client MPQ. The Ghoul's faster movement and attack cooldown are upgrade-dependent; the unupgraded values above are retained. Average attack values are not a substitute for the underlying object-editor damage base/dice/sides fields. The browser runtime must not mark these as source-verified combat values until the original client/base-data version and relevant game constants are confirmed.


## Story night-wave scheduler integration — 2026-12-29

The Story mode source starts with gg_trg_Night enabled. Its 60-second periodic trigger creates six groups of 6 × udg_ModeX nzom at the six source spawn-region centers. Group delays after each spawn are 1, 1, 0, 1, 1, and 5 seconds. Story mode selection does not disable this trigger.

Mission 3 success enables gg_trg_Lvl_2. On its next 60-second event, Lvl_2 disables gg_trg_Night and, during the source night window (18:00–06:00 inclusive), creates the six tier-2 groups from the source catalog. Tier 2 and Tier 3 wait 1 second after each of their first five groups and do not wait after the final group. Tier 4 waits 1 second after all six groups, including the final group. Lvl_3 and Lvl_4 use the same 60-second timer cadence and replace the preceding tier when their respective Mission 7 and Mission 9 progression events enable them.

The browser now models that progression:
- Before Mission 3 completes, Story uses the source generic Night composition (six nzom groups).
- At the Mission 3 completion sequence, the browser switches to tier 2; the shared 60-second clock preserves its session-start phase.
- At night ticks after that transition, the browser builds each tier's groups directly from campaign_wave_triggers and resolves spawn centers from the source region catalog.
- The single-player target adaptation is the controlled player in place of a random hero selected from all playable-map heroes.
- Browser group placement is spread around the source region center to avoid exact coordinate overlap. Inherited uabo/ugho health and movement use the external TFT baseline and remain flagged provisional; attack-average references are not represented as extracted object-editor base/dice values.
- Tier 3 and Tier 4 remain data-ready but are not activated until Mission 7 and Mission 9 source completion events are playable.

The source clock is now used consistently for the HUD and night condition: Story starts at 08:00; other current modes start at 06:00; the day cycle is 300 real seconds at 4.8 in-game minutes per second. This corrects the previous elapsed-phase approximation, which shifted the night window relative to the source 18:00–06:00 condition.
