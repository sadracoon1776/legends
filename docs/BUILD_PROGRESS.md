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
| World data | Original 257 × 257 W3E terrain (66,049 vertices) and 6,063 regular W3D placements embedded; 521 source-matched custom placements now have type-specific browser silhouettes |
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
2. **World/object fidelity.** The runtime now renders browser silhouettes for all 516 placements across 10 recovered custom doodad IDs and all 5 placements across 3 recovered custom destructible IDs. These are procedural 2.5D stand-ins, not recovered models; the referenced imported model files were not found in the map archive. The other 5,542 placements remain unmatched to custom definitions and may be standard Warcraft objects or unrecovered definitions. Standard-object resolution, true model assets, destructible health/state behavior, water, shadows, and remaining terrain semantics are still outstanding.
3. **Remaining items, Tank, and vehicles.** Port verified effects for the 97 inspect-only placements; implement the two original Tank units and their ownership/acquisition rules; finish vehicle interactions. Source Tank evidence includes a 400-unit attack area and 400–500 damage, but no Tank behavior is yet integrated.
4. **Infected AI and lifecycle.** Complete remaining infected abilities, spawn/lifecycle transitions, target behavior, and source-derived stats. Some inherited unit values and current browser AI remain provisional.
5. **Story campaign.** Convert the 16 indexed Story triggers into playable mission progression, regions, objectives, dialogue, escorts, and win/fail conditions.
6. **Death Match.** Port the source mode selection, respawn, scoring, and related rules. The source includes a 10-second hero respawn at a random playable-map location and a separate kill/XP trigger; these are not yet a playable browser mode.
7. **Buffs, upgrades, ranks, and persistence.** Recover and implement source-confirmed buffs/upgrades, rank/progression, save/load, and session state. Do not infer rules from names alone.
8. **Full verification and polish.** Browser play-throughs, movement/collision checks, balancing of provisional values, performance checks, mobile controls, and regression tests across the completed systems.

## Object-definition conversion checkpoint

The recovered `war3map.w3d.json` and `war3map.w3b.json` tables match 521 of the 6,063 regular placements: 516 custom doodads and 5 custom destructibles. The browser now gives the ten placed custom doodad IDs distinct silhouettes (Blood, Iron Fence, Iron Fence Corner, Torture, vette, Ford Falcon, PoliceCar, Jeep, Wall, and Farm) and renders the three custom destructible rawcodes as bridge/gate silhouettes. The source manifest preserves each custom doodad's original model path; those imported model files were not recovered from the MPQ, so the renderer is explicitly a visual approximation. The five destructible placements are B000 (base YT22; unresolved trigger-string name), B002 (Gate; 2,000 HP in the object definition), and B005 (Gate; 350 HP in the object definition). These HP fields are recorded as source metadata only; destructible damage/state transitions are not implemented. The remaining 5,542 placements are not silently classified as missing custom definitions because many may be standard Warcraft objects.

CI now verifies the 6,063/521/5,542 counts, the known custom FourCC groups, and the runtime renderer hooks.

## Pathing conversion checkpoint

The canonical workbench contains the original `war3map.wpm`. The consolidated audit records:

- Format: `MP3W`, version 0.
- Dimensions: 1024 × 1024 (1,048,576 cells).
- Raw flag histogram: 10 distinct byte values, preserved in `source_audit_summary.json`.

A new standard-library inspection tool, `tools/inspect_wpm.py`, reads the WPM directly from the canonical ZIP and verifies its header, dimensions, 1,048,576-cell payload, and exact raw flag histogram. The recovered file has a four-byte extension between the standard 12-byte MP3W header and the cell array; the inspector preserves and reports it as opaque. The 1,048,576-byte grid begins at byte offset 16, matching the preserved raw flag histogram. CI runs this check.

**Important boundary:** the standard MP3W format assigns 0x02 = no walk, 0x04 = no fly, 0x08 = no build, 0x20 = blight, and 0x40 = no water; 0x01 and 0x10 are unused, while 0x80 is documented as unknown. The recovered four-byte extension is `00040000` and remains opaque. The source bytes and histogram validate in CI. The top-down row orientation is corroborated against all eleven source player starts and their eleven minimap markers; seven source-derived walkable landmarks and four blocked boundary cells also pass. The documented 0x02 no-walk bit is compressed into a 63,076-character base64 RLE payload, decoded at game startup, and consulted by the shared movement collision function. Interactive browser play-testing remains outstanding.

## Additional source findings recorded for the next passes

- Original Tank unit rawcode is `h00B`; two fixed units are created at source coordinates (-13,899, 6,561.9) and (-13,855, 5,953.2). The source attack trigger applies randomized 400–500 damage within 400 world units to units not owned by player slots 0–7.
- The two Tank acquisition triggers require hero level 60, at least 7,200 gold, entry into their respective regions, and an unused vehicle slot. The source assigns ownership of one of the two fixed Tank units to the entering player's owner. These requirements must be represented or explicitly adapted before claiming Tank parity.
- Death Match mode selection enables the source `dm2` hero-respawn trigger and the `Dm` kill/XP trigger. `dm2` waits 10 seconds, revives the dying hero at a random playable-map location, and pans that player's camera. The browser mode still needs its complete source setup and scoring loop.

## Verification and deletion policy

- GitHub Actions syntax and structural checks are not a full interactive browser play-through.
- Keep source-derived facts separate from browser adaptations and provisional values.
- Do not delete a source file until its unique information is integrated into the runtime or another canonical structured source, all consumers are updated, and CI verifies the change.
- Keep all work on `main`; do not create branches or pull requests.
