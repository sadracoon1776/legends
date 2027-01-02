# I Am Legend — standalone HTML5 conversion

A browser-playable, independent 2.5D conversion of **I Am Legend Beta 4.3c**. Warcraft III is only the source container for the original map data; it is not the target engine or platform.

## Play

- **GitHub Pages entry point:** [index.html](./index.html)
- **Standalone game:** [I_Am_Legend.html](./I_Am_Legend.html)

The two active HTML files are byte-identical and self-contained. The active build embeds the original 257 × 257 terrain grid and all 6,063 source doodad placements. The recovered Vette and Jeep models are now embedded as eight-direction sprites and used for their matching source custom doodad placements. Vette.blp and jeep.blp are hash-confirmed; the Jeep model's two auxiliary cloud/flame textures remain unavailable, so this is a partial visual recovery rather than full material parity. Other recovered model sheets remain unused until their object mappings and texture dependencies are sufficiently verified.

## New verified progression checkpoint

[4.3c progression checkpoint](./checkpoints/4.3c-progression/README.md) — rebuild the standalone offline candidate with `python3 checkpoints/4.3c-progression/rebuild.py`. It retains all 108 recovered source blocks and 444 archive records, passes 40 controlled regression checks, and reaches all ten Story missions. Chromium smoke passed and [I_Am_Legend_Progression.html](./I_Am_Legend_Progression.html) is published on main. The existing two active HTML entry points remain untouched until release promotion.

## New defense and supplies checkpoint

[4.3c defense checkpoint](./checkpoints/4.3c-defense/README.md) — exact parent-bound reconstruction with six finite-charge supplies, buildable barricades and turrets, navigation collision, enemy damage and destruction, mine activation, and new HUD controls. All 45 controlled regression checks pass, including the prior mission suite and all five mode startups. Source parameters and browser approximations are separately recorded. Chromium validation passed; [I_Am_Legend_Defense.html](./I_Am_Legend_Defense.html) is published on main.

## UV defenses and night vision checkpoint

[4.3c utility checkpoint](./checkpoints/4.3c-utility/README.md) — source UV-light construction and combat, improved targeting-ray selection, and an explicitly provisional night-vision scope placement and numeric bonus. 47 controlled engine checks pass; the custom-item runtime ledger records remaining unresolved inherited mechanics and multiplayer revival. Rebuild with `python3 checkpoints/4.3c-utility/rebuild.py`; Chromium validation passed; [I_Am_Legend_Utility.html](./I_Am_Legend_Utility.html) is published on main.

## Rank supply checkpoint

[4.3c rank supply checkpoint](./checkpoints/4.3c-rank-supply/README.md) — four recovered rank-gated periodic item timers, with source thresholds, counts and intervals; revive kits can now be collected but require a future teammate-body bridge to activate. All 51 controlled scenario checks pass. Rebuild with `python3 checkpoints/4.3c-rank-supply/rebuild.py`; Chromium validation passed; [I_Am_Legend_Rank_Supply.html](./I_Am_Legend_Rank_Supply.html) is published on main.

## Source weather and rank abilities checkpoint

[4.3c rank rewards checkpoint](./checkpoints/4.3c-rank-rewards/README.md) — restores the periodic 42-infected weather event, forecast, cumulative rank-unlocked Motivate, Deadly Aim and Critical Strike, and an explicitly provisional road-flare repair for I00L. All 56 controlled engine checks pass; all 108 raw blocks and 444 embedded archive records remain unchanged. Rebuild with `python3 checkpoints/4.3c-rank-rewards/rebuild.py`; Chromium validation passed; [I_Am_Legend_Rank_Rewards.html](./I_Am_Legend_Rank_Rewards.html) is published on main. Inherited spell effects, level gates and the unproven flare linkage are documented separately. Active entry points remain unchanged.

## Captain's marine reinforcements checkpoint

[4.3c reinforcements checkpoint](./checkpoints/4.3c-reinforcements/README.md) — source 6,000-gold Captain reward, two player-owned z000 allies at Extraction, source health/speed/attack cadence, shared allocation across subsequent officer ranks, real hold/follow pathing, combat, and permanent unit losses. Inherited damage/range and the single-avatar squad interface are explicit browser adaptations. All 61 controlled checks pass; the 108 raw blocks and 444 archived records are unchanged. Rebuild with `python3 checkpoints/4.3c-reinforcements/rebuild.py`. Chromium validation passed; [I_Am_Legend_Reinforcements.html](./I_Am_Legend_Reinforcements.html) is published on main; active entry points remain unchanged.

## Hero progression and source vehicles checkpoint

[4.3c vehicles checkpoint](./checkpoints/4.3c-vehicles/README.md) — source hero level cap, XP range and mission awards connected to an explicitly repaired level-cost/kill-XP curve. Three original Humvees and two tanks replace the provisional vehicles, with source locations, neutral ownership, dual level/gold gates, shared ownership slot and death reset; driving and target-centred tank siege combat are integrated. All 68 controlled checks pass, and all 108 raw blocks and 444 archive entries remain unchanged. Missing inherited XP, engine/cargo mechanics, tank textures and native missile/armor behavior are documented. Rebuild with `python3 checkpoints/4.3c-vehicles/rebuild.py`. Chromium validation passed; [I_Am_Legend_Vehicles.html](./I_Am_Legend_Vehicles.html) is published on main. Active entry points remain unchanged.

## Character persistence checkpoint

[4.3c persistence checkpoint](./checkpoints/4.3c-persistence/README.md) — recovered source save-code bit layout, signed name hash, checksum, level/stat/gold fields, 140-second load cutoff, and original character spawn. Adds an explicit missing-symbol repair, character-only local browser persistence, exact portable XP/gold profile, and safe pre-start or live import. 75 controlled scenarios pass; all 108 raw blocks and 444 archive records remain unchanged. Rebuild with `python3 checkpoints/4.3c-persistence/rebuild.py`. Chromium validation passed and [I_Am_Legend_Persistence.html](./I_Am_Legend_Persistence.html) is published on main; neither active entry point changes. Native client compatibility and full-world saves are not claimed.

## Infected abilities and lifecycle checkpoint

[4.3c infected checkpoint](./checkpoints/4.3c-infected/README.md) — recovered uabo/ugho object overrides, the complete trigger-selected blink roster, source sewer entrance/timer/exit and 15-unit waves, collision-safe house intrusions, u000 ranged homing missiles with real delayed hits, and h006 source regeneration. Six new controlled scenarios bring the suite to 81 checks; all 108 source blocks and 444 archived records are unchanged. Missing inherited spell/tech parameters and browser combat adaptations remain explicitly identified. Rebuild with `python3 checkpoints/4.3c-infected/rebuild.py`; dedicated Chromium validation gates separate [standalone publication](./I_Am_Legend_Infected.html). Active entry points remain unchanged.

## Preserved source material

- [Full offline source archive](./I_Am_Legend_Source_Archive.html) — the preserved 162-record archive, including the original W3X map, recovered source payloads, audits, assets, tools, and tests.
- [Source workbench ZIP](./I_Am_Legend_Source_Workbench.zip) — canonical extracted-data/tool/test bundle, including pathing and object-definition data not yet fully merged into the active runtime.
- [Anonymous MPQ asset recovery bundle](./I_Am_Legend_Anonymous_Asset_Recovery.zip) — all 89 anonymous blocks decoded, including 35 MDX models, 30 BLP1 textures, and 20 RIFF/WAVE files; 22 model paths and 20 texture paths are hash-confirmed, with 30 BLP-to-PNG conversions.
- [MDX model catalog](./model_catalog.csv) — 22 parsed models, 5,660 vertices, 3,659 triangles, and animation/texture metadata.
- [Candidate model/object crosswalk](./candidate_model_basename_matches.csv) — 11 same-basename-only candidates, explicitly unverified.
- [Anonymous asset recovery report](./anonymous_asset_recovery.json) — source-map hash, block-level provenance, model/texture path evidence, and unresolved compression records.
- [Source integration index](./docs/SOURCE_INTEGRATION_INDEX.md) — integrated systems, remaining evidence, and conversion priorities.
- [Consolidated source audit summary](./source_audit_summary.json) — combined pathing, object-resolution, shadow-payload, and auxiliary object-table summaries.
- [Complete file integration matrix](./docs/FILE_INTEGRATION_MATRIX.md) — audit of every tracked file, its role, game-integration state, and retention decision.
- [Conversion completeness audit](./docs/CONVERSION_COMPLETENESS.md) — separates decoded, browser-converted, integrated, and still-unresolved source data.
- [Conversion status](./SOURCE_STATUS.md) and [verification record](./docs/VERIFICATION.md).
- [Build progress](./docs/BUILD_PROGRESS.md) — current conversion estimate and the 8 remaining workstreams.

Generated HTML report duplicates and superseded ZIP snapshots were removed during consolidation. Structured source evidence and the three canonical source bundles remain: the historical archive, source workbench, and anonymous asset recovery bundle.

## Current implementation

- 2.5D angled/diamond-overhead presentation; original terrain and 6,063 W3D placements embedded.
- Partially ported Last Stand mode and source-grounded Survival Level 3/4 waves.
- Six original night spawn regions, night-only 60-second spawn checks, source Day/Night behavior, and daybreak cleanup.
- Seven browser weapons: M16, SMG, Shotgun, Minigun, Laser Gun, Flamethrower, and Sniper Rifle. The two added weapons use source-confirmed item mappings and magazine/reload values; Flamethrower area damage is source-derived. Sniper damage/cadence remain explicitly provisional.
- 49 fixed weapon pickups now equip the matching browser weapon, including 1 Flamethrower and 5 Sniper Rifle placements, plus the existing M16, SMG, Shotgun, Minigun, and Laser pickups. This adapts source item-use triggers to browser interaction; it does not reproduce Warcraft inventory or unit morphing.
- All 53 original I00C Ammo Box placements are restored with source-derived identity and icon. The +18 reserve pickup amount remains provisional.
- All 217 fixed source item placements are restored. The 49 weapon pickups equip browser weapons, 12 Ammo Drop items deploy nine Ammo Boxes each, and six source I006 Stimpack pickups apply the source-documented 15-second movement-speed boost (the 1.35× multiplier is a provisional browser value). The remaining 97 non-ammo placements remain inspectable; their recovered object names, base-item IDs, and original descriptions are surfaced in-game without inventing unverified effects.
- House/Lab/Rooms portals with source stair counters and night House infected behavior.
- Source-derived gate destructibles, infected data, and +1 score for each qualifying infected death, displayed as Zombies Killed.
- Story mode uses the 16-trigger source catalog; mission sequences through Mission 10 and the ending are partially implemented, with documented browser adaptations and unresolved source behaviors. This is not full campaign parity.
- Three source-backed, hero-only Story progression barriers with original entry regions and teleport destinations. Mission 3 releases the first barrier; Mission 7 and Mission 8 release logic is still pending.

## Remaining conversion work

Original WPM pathing/collision is integrated and source-checked; interactive movement tests remain. Source sewer entry/exit teleports are integrated, but the original 60-second sewer spawn groups remain pending because inherited stats for ugho/uabo are unresolved. Many object definitions, mapping recovered models to world placements and gameplay rendering, 97 remaining static item effects, Tank acquisition/combat, infected abilities/lifecycle, buffs/upgrades, most Story mission mechanics, and full Death Match multiplayer scoring/match rules remain unfinished. Three source-backed, hero-only Story progression barriers now use their original regions and teleport destinations; the Mission 7 and Mission 8 release conditions remain pending those mission implementations. Some inherited unit stats, browser movement/targeting, projectile damage/timing, and world interactions remain provisional.

Death Match has a source-timed 10-second respawn at a random walkable map location as a single-player adaptation. Its original multiplayer hero-vs-hero XP/kill feed and scoreboard are not represented because the browser build has no other player heroes. Persistent progression/save-load and multiplayer behavior are not yet ported.

## Controls

WASD move/drive · Mouse aim · Click fire · R reload · Q drop one Ammo Box for 50 reserve · Shift sprint · E interact/search/equip/deploy Ammo Drop · F enter/exit vehicle · J Quest Journal · Esc pause.

## Conversion rules

- Keep source-confirmed behavior distinct from browser adaptations and unresolved values.
- Do not delete original evidence until its unique information has been incorporated and independently preserved in a canonical source bundle.
- Run the repository validation workflow before calling a code change verified.


## Recovered model tools

The recovered Vette and Jeep sprites are integrated for source doodads D00B and D000. Police Car and Ford Falcon are now also integrated for D00R and D00S, respectively; those mappings are confirmed by the custom doodad object table rather than inferred from model names. Their base textures are recovered, but Police Car still lacks GenericGlow64 and FlamingArrow/fire10022, while Ford Falcon lacks FlamingArrow/fire10022. The sprite exports therefore preserve the available model geometry and base texture but do not claim full source material/effect parity. Procedural vehicle rendering remains as a fallback if a sprite fails to load. The offline model viewer can inspect the recovered static and animated MDX assets with their BLP textures and export transparent eight-direction sprite sheets. These exports are an intermediate asset-conversion step; each model still needs a verified mapping to its original world object before it is used in gameplay. The new source crosswalks keep 64 source model references separate from the 22 recovered models: four recovered models have exact object-table references, nine have only unverified same-basename candidates, and nine have no direct object-manifest path match. None of those candidate or unmatched models is silently assigned to a world object.


## Mission 6 extraction checkpoint

After the source radio-building sequence, the browser now marks the original Radio_2 region as the extraction arrival objective. The source trigger requires a non-enemy hmtt to enter Radio_2; the source data confirms four hmtt and eight zmar spawned at Extraction and ordered to attack Radio_2. The browser does not claim that those units have been instantiated or moved, and it does not activate Mission 7 until the actual hmtt arrival condition is implemented. The nine survivor handles, success/failure branches, XP award, survivor removal, and 30/40-second branch timing are source-catalogued and covered by validation.
