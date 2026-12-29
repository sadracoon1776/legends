# Verification record

## Checks completed for the consolidated repository entry point

- The game HTML is a single self-contained document; its inline executable JavaScript passed `node --check`.
- The embedded gzip archive decompressed successfully.
- The archive contains 162 records.
- The original `I am Legend..w3x` payload was recovered from the embedded archive and decoded to exactly 2,394,841 bytes.
- `index.html` and `I_Am_Legend.html` reference the same Git blob, avoiding a second stored copy of the game.

## Automated source tests

The embedded historical Python test suite was extracted and run. Result: **63 passed, 1 failed**.

The remaining failure is a stale test assumption: `tests/test_custom_skin_hud.py` expects a split-source layout at `src/style.css` and `src/game.js`. The current deliverable is deliberately a single-file HTML game, with CSS and JavaScript inline, so those paths do not exist. The test should be rewritten to inspect the embedded HTML and its in-game source archive rather than adding unused placeholder source files.

The suite also contains environment-specific absolute paths for the original map. Those paths were supplied during this verification run; they are not portable repository-relative test fixtures.

## Not verified

- A full interactive browser play-through was not completed in this environment.
- No claim is made that Story, Death Match, all original triggers, or all original models/animations have been fully converted.


## Gameplay increment — infected kill bounty and archive split

- Ported the source-confirmed infected death reward into the active single-file HTML5 build: +1 gold per infected killed by the player.
- Added a visible `GOLD EARNED` run counter; it resets on page reload and is not a persistent economy/save system.
- Source basis: `infected_combat_audit.json` (`infected_kill_reward`) and `war3map.j` lines 8603–8662.
- Preserved the previous full 162-record archive-bearing HTML artifact at `I_Am_Legend_Source_Archive.html`; active `index.html` and `I_Am_Legend.html` are a compact runtime build and link to that preserved archive.
- Full browser play-through remains unverified.


## Gameplay conversion — Night survival source alignment

- Replaced the incorrectly reused Story campaign Level 3/4 wave composition with the source `Night` trigger behavior (`war3map.j` lines 8702–8767): 60-second periodic check, night-only, six groups of `6 * udg_ModeX` `nzom` units.
- Ported all six spawn-region centers from `CreateRegions()`: Zombies_Spawn1, Church, Street_Corner, Zombie_Spawn_2, In_Building, and Zombie_Spawn3. Applied the documented map-center offset (+16,384 on each axis).
- Added the source difficulty mapping: Easy/Medium = ModeX 1; Hard/Legendary = ModeX 2.
- Added deterministic local collision spacing around each source center; this is a browser adaptation, not a recovered Warcraft placement algorithm.
- Corrected Last Stand spawn dispersion and gate target selection.
- Automated JavaScript syntax and browser execution checks are pending for this revision.


## Survival mode-selection correction

- Traced `Trig_Mode_Selection_Actions`: Survival disables `gg_trg_Night`, enables `gg_trg_Lvl_3`, waits 860 seconds, then enables `gg_trg_Lvl_4`.
- Active port now follows the source Level 3 and Level 4 spawn compositions at all six exact source region centers, with 60-second night-only checks.
- Level 3 group counts: 12/12/12/12/6/12 for `uabo/u004/e001/u004/uabo/ugho`.
- Level 4 group counts: `5 * ModeX`, `5 * ModeX`, 6/6/6/12 for `u000/u000/e001/e001/u004/uabo`.
- Easy/Medium use ModeX 1; Hard/Legendary use ModeX 2.
- `uabo` and `ugho` inherited stats remain provisional; the game marks these spawns accordingly.

- Implemented the source trigger's one-second delay between the six region groups using a browser spawn queue; first group spawns immediately, subsequent groups one second apart.
