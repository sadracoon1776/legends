# Verification record

## Current repository checks

The GitHub Actions workflow .github/workflows/validate-game.yml checks:
- index.html and I_Am_Legend.html are byte-identical.
- All executable inline JavaScript blocks pass node --check.
- The active game contains the embedded source map payload and 16-record Story trigger index.
- The duplicate GOLD HUD counter is absent; the original custom-skin “Zombies Killed” score is retained.
- The preserved 162-record source archive and canonical source workbench remain present.
- CI extracts the original W3X from the offline archive and decodes all 89 anonymous MPQ blocks, including the 12 former Huffman+ADPCM (`0x41`) blocks; it verifies 22 model paths, 20 texture paths, 30 BLP-to-PNG conversions, and 20 valid RIFF/WAVE files with metadata.

The workflow result for the latest consolidation commit is the authoritative automated syntax result. A successful syntax check is not a full gameplay/browser play-through.

## Previously completed source checks

The historical extracted Python test suite previously reported **63 passed, 1 failed**. The failure was a stale test assumption: tests/test_custom_skin_hud.py expected split-source files at src/style.css and src/game.js, while the deliverable is intentionally a single-file HTML game. That baseline predates the current in-game campaign journal and should not be represented as a fresh run.

## Current implementation verification boundaries

- The active HTML embeds 66,049 terrain vertices and 6,063 W3D placement records.
- Survival source groups, six spawn centers, night-only 60-second checks, one-second group sequencing, and the 860-second Level 4 transition are statically represented.
- The first Night/Survival spawn center is asserted as (7,680, 27,760), derived from the original `Zombies_Spawn1` rectangle.
- The Story journal contains 16 recovered source trigger records with objective/dialogue text and JASS line references. Story gameplay is not implemented by the journal index.
- GOLD-to-“Zombies Killed” source custom-skin mapping is reflected by one kill-score HUD counter.
- index.html and I_Am_Legend.html are kept byte-identical.
- Full interactive browser play-through, pathing collision equivalence, Story, Death Match, and full source feature parity remain unverified.


- The validation workflow syntax-checks the inline game scripts and checks the standalone HTML mirror. The infected jumper blink is source-derived and should receive a browser play-test for range, collision, and cadence; automated structural checks do not prove its in-game feel.

- Day/Night integration is checked structurally in CI: six region centers, the 60-second cadence, the 6 × ModeX group size, the 18:00–06:00 night window, and the source Day cleanup rawcode set. Browser play-testing is still required to validate map alignment, spawn pressure, and the 300-second time-scale feel.

- CI asserts the obsolete random-near-player spawn routine and its timer/cap are absent, so a second non-source spawn stream cannot silently return.

## House and stair portal integration

- The active game carries all four recovered stair portal rectangles and their destination centers after the source-to-browser coordinate translation.
- Entering a portal updates the corresponding up/down stair counter by the source trigger's +1/-1 operation.
- Every 10 seconds during night, a positive up/down counter spawns one source `u006` through the corresponding spawn/blink/attack regions.
- The delayed attack-location behavior is an explicit browser adaptation; source JASS trigger references remain in `war3map.j` and the audit records.


## Weapon area-damage integration

- Shotgun hit events apply one source splash per browser shot: 250 world units, randomized 100–175 damage per eligible infected.
- Minigun hit events apply both source trigger effects: 300 world units for randomized 3–7 damage, and 500 world units for fixed 3 damage.
- The browser shotgun's six visual pellets share one source attack-event marker so the area-damage callback is not multiplied by pellet count.
- Tank (`h00B`) behavior remains source-evidence-only. Flamethrower (`N003`) is now in the browser loadout and applies the source-derived 300-unit, randomized 3–7 area callback on projectile impact (browser adaptation).


## Original ammunition box placement merge

- All 53 `CreateItem('I00C', x, y)` placements in `war3map.j` are embedded in the browser runtime and translated by +16,384 into browser world coordinates.
- Randomly positioned ammunition loot was removed in favor of the recovered source placements; medical loot remains a browser adaptation.
- The source pickup trigger adds the item's charge count to player ammunition. The exact source charge value has not yet been verified, so the current +18 browser reserve award is explicitly provisional.
- CI checks for the embedded source placement array, the single source rawcode integration point, and identical launch files.


- The source object manifest identifies custom item `I00C` as `Ammo Box` (base item `pghe`) and references `war3mapImported\\BTNRifle Ammo.blp`; the browser pickup has a distinct visual, prompt, and item label. The current +18 reserve remains provisional because the source item's default charge count has not been independently decoded.


## Source item art integration

The game loads `BTNRifle Ammo.png` as the recovered original I00C Ammo Box icon and draws it above source-placed Ammo Box pickups when the image has loaded. CI checks the runtime asset reference and the tracked PNG dependency.


## Static item placement integration

CI verifies that the browser runtime embeds 164 additional fixed item placements parsed from `CreateAllItems` (excluding the 53 separately represented I00C Ammo Boxes), adds them to the world with the +16,384 coordinate translation, and labels unported items as inspectable rather than granting invented effects. The six source I006 Stimpack placements are an exception: CI verifies their 15-second duration, pickup consumption, and provisional 1.35× movement multiplier.


## Source weapon pickup integration

- JASS item-use handlers identify `I003` as M16, `I00J` as SMG, `I002` as Shotgun, `I00B` as Minigun, and `I00F` as Laser Gun.
- The 43 fixed placements across those five rawcodes now equip the corresponding browser weapon and are consumed on interaction. This is an explicit browser adaptation of source item-use behavior, not a claim of Warcraft inventory or unit-morph equivalence.
- CI checks the rawcode-to-weapon mapping, consumption/equip path, prompt, and identical HTML launch files.
- Flamethrower (`I000`/`N003`) and Sniper Rifle (`I001`/`N005`) now equip their browser weapons from the six fixed placements. Flamethrower area damage is source-derived; Sniper numeric damage/cadence remain provisional. The other 97 non-ammo fixed placements remain inspect-only pending source behavior verification.


## Flamethrower and Sniper Rifle source weapon merge

- Source item-use triggers map `I000` to `N003` (Flamethrower) and `I001` to `N005` (Sniper Rifle); their six fixed placements now equip the corresponding browser weapons.
- Flamethrower magazine/reload values are 50/50 from the source attack trigger. Its 300-unit area callback applies randomized 3–7 damage to eligible infected; the browser uses that callback on projectile impact.
- Sniper magazine/reload values are 10/10 from the source AWP trigger. The source item tooltip says high damage but does not provide a resolved numeric value in the inspected records; browser damage (120) and cadence are explicitly provisional.
- CI checks both pickup mappings, the source Flamethrower area-damage range, the source ammo/reload values, the explicit Sniper provisional note, and the seven weapon controls.


## Ammo Drop source-trigger integration

- CI checks that all 12 fixed I00E placements are represented by the source item array and that interacting with I00E deploys nine I00C Ammo Boxes.
- The Q action spends exactly 50 reserve and creates one Ammo Box, matching source ability A00B's cost and one-item creation. The browser action is a keyboard adaptation of the source spell.
- Ammo Box reserve yield remains provisional at +18 because source item charges remain unresolved.


## Periodic source supply-drop integration

- `Trig_Death_Actions` / `InitTrig_Death` creates a fixed 34-item batch every 130 seconds. The runtime mirrors the item counts and starts the timer at the beginning of each run.
- CI checks the complete batch and its counts: I006×3, I007×3, I009×3, I00C×5, I003×2, I00B×2, I002×2, I000×2, I001×2, I00H×6, and I00L×4.
- Browser random positions are sampled from the 32,768 × 32,768 world bounds; this approximates the source playable-map rectangle. Unverified item effects are not granted by the drop integration.

## Source item description catalog

- The active runtime embeds a compact catalog derived from custom item records in `source_object_manifest.json`, including rawcodes, base-item IDs, and recovered descriptions.
- Inspecting an unported fixed item displays its source description and base-item ID when available. Items without a recovered description are labeled explicitly.
- This integration does not grant unverified pickup effects: the remaining 97 non-ammo fixed placements remain inspect-only pending source behavior verification. CI checks the catalog and its use in the inspection path.


## Story progression barriers

- CI checks the three source barrier trigger regions, hero-only conditions, destination regions, and the corresponding `disabled_by` mission milestones against the recovered campaign-support catalog.
- The runtime applies the exact Region_088, Region_097, and Region_094 centers, only in Story mode and only while the player is on foot (the source conditions require a hero).
- Mission 3 success releases the first barrier. Mission 7 and Mission 8 release flags remain false until those mission success actions are implemented; the browser does not pretend those missions are complete.
- CI checks the runtime barrier definitions, cooldown, and exact source-region geometry. This does not replace interactive browser play-testing.


## Sewer transit

- CI verifies the exact source bounds for Rect_037, Rect_038, Sewage_Enter, Rect_042, and Region_043.
- The runtime teleports Rect_037/038 entrants to the Sewage_Enter center and Rect_042 entrants to the Region_043 center, with a cooldown and active-vehicle position synchronization.
- The original 60-second sewer wave remains pending: five ugho, five nzom, and five uabo at the three source spawn regions. The unresolved ugho/uabo inherited statistics are not fabricated.


## Recovered-model crosswalks

- CI generates and tests the 64-row source model asset inventory and 22-row recovered-model usage crosswalk.
- Four recovered MDX files have exact object-table references; nine recovered models have candidate-only matches; nine have no direct object-manifest path match.
- Candidate matches retain the explicit `same_basename_only_path_or_extension_mismatch` evidence label. They are not promoted to confirmed model-to-world mappings.
- The anonymous asset recovery ZIP includes the manifest, both crosswalks, generator, and crosswalk test.


## Mission 6 extraction checkpoint

- CI checks the source Mission 6 dispatch counts, owner slots, spawn region, attack target region, and order.
- CI checks the exact friendly-`hmtt` Radio_2 arrival condition and all nine survivor handles.
- CI checks both arrival branches: success XP/removal/follow-up, and no-survivors delay/follow-up.
- CI checks the browser's stage-9 arrival checkpoint and its marker at the exact Radio_2 source rectangle.
- The browser does not claim convoy movement, combat, survivor death, or Mission 7 activation before the source `hmtt` arrival event is simulated.
