# I Am Legend — standalone HTML5 conversion

A browser-playable, independent 2.5D conversion of **I Am Legend Beta 4.3c**. Warcraft III is only the source container for the original map data; it is not the target engine or platform.

## Play

- **GitHub Pages entry point:** [index.html](./index.html)
- **Standalone game:** [I_Am_Legend.html](./I_Am_Legend.html)

The two active HTML files are byte-identical and self-contained. The active build embeds the original 257 × 257 terrain grid and all 6,063 source doodad placements. It also includes the recovered Story trigger index in the in-game Quest Journal.

## Preserved source material

- [Full offline source archive](./I_Am_Legend_Source_Archive.html) — the preserved 162-record archive, including the original W3X map, recovered source payloads, audits, assets, tools, and tests.
- [Source workbench ZIP](./I_Am_Legend_Source_Workbench.zip) — canonical extracted-data/tool/test bundle, including pathing and object-definition data not yet fully merged into the active runtime.
- [Source integration index](./docs/SOURCE_INTEGRATION_INDEX.md) — what has been embedded, what remains source evidence, and what is still pending.
- [Complete file integration matrix](./docs/FILE_INTEGRATION_MATRIX.md) — audit of every tracked file, its role, game-integration state, and retention decision.
- [Conversion status](./SOURCE_STATUS.md) and [verification record](./docs/VERIFICATION.md).

Generated HTML report duplicates and superseded ZIP snapshots were removed during consolidation. Structured JSON/CSV evidence and the two canonical source bundles remain.

## Current implementation

- 2.5D angled/diamond-overhead presentation.
- Original W3E terrain and 6,063 W3D placements embedded in the active HTML.
- Partially ported Last Stand mode.
- Source-grounded Survival Level 3/4 waves: six original regions, night-only 60-second checks, one-second group sequencing, and the 860-second Level 4 transition.
- Five source weapon slots and ammunition/reload handling; all 53 original I00C Ammo Box placements are restored at source map coordinates with source-derived identity and distinct presentation (pickup quantity remains provisional).
- All 217 fixed source item placements are restored. The 164 non-ammo items are inspectable world pickups; their original effects are not yet ported.
- Source shotgun and minigun area-damage triggers: 250-unit shotgun splash (100–175 damage), plus minigun 300-unit (3–7) and 500-unit (3) splash effects.
- House/Lab/Rooms stair portals with source stair counters and night House infected spawns.
- Source-derived gate destructibles and infected data.
- Source-confirmed +1 score for each qualifying infected death. The original custom skin remaps GOLD to **Zombies Killed**, so the game displays one kill-score counter.
- In-game Quest Journal containing the 16 recovered Story trigger records, with original objective/dialogue text and JASS line references. This is a source index, not a claim that Story gameplay is complete.

## Remaining conversion work

Story mission mechanics, Death Match, original pathing/collision, many object definitions and imported models, infected ability/lifecycle behavior, and buff/upgrade systems still require conversion. The uabo/ugho inherited stats and browser movement/targeting remain provisional; direct projectile damage/timing and several world interactions are not yet source-verified. Tank and Flamethrower area effects remain unported because those weapons are not in the current browser loadout. The source workbench preserves pathing and object data while those systems are unfinished.

The +1 kill score is per run; persistent progression/save-load behavior is not yet ported.

## Controls

WASD move/drive · Mouse aim · Click fire · R reload · Shift sprint · E interact/search · F enter/exit vehicle · J Quest Journal (toggle the original campaign records) · Esc pause · C opens the compact source-archive notice; use **OPEN FULL SOURCE ARCHIVE** from the title screen for the full archive.

## Conversion rules

- Keep source-confirmed behavior distinct from browser adaptations and unresolved values.
- Do not delete original evidence until the relevant data has been incorporated and independently preserved in a canonical source bundle.
- Run the repository validation workflow before calling a code change verified.


The infected jumper behavior is also source-derived: `u003` infected within 1,000 world units blink toward the player on a 25-second trigger cadence, using collision-safe landing positions in the single-player browser port.

The non-wave modes now use the source Day/Night infected cycle: six map-authentic spawn regions, `6 × ModeX` `nzom` per region every 60 seconds at night, and the original Day trigger's eight-type cleanup at daybreak.

The former random-near-player infected spawner has been removed; the non-wave mode uses the recovered six-region Night system instead.

The original `BTNRifle Ammo.png` item icon is bundled with the game and displayed on the 53 source-derived Ammo Box pickups. Their +18 reserve pickup amount is still provisional.
