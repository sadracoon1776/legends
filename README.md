# I Am Legend — standalone HTML5 conversion

A browser-playable, independent 2.5D conversion project based on **I Am Legend Beta 4.3c**. Warcraft III is the source container for the original map data; it is not the target engine or platform.

## Play

- **GitHub Pages entry point:** [index.html](./index.html)
- **Standalone game file:** [I_Am_Legend.html](./I_Am_Legend.html)

Download either HTML file and open it in a modern browser. The two active game files are identical and self-contained. The full archive-bearing historical build is preserved separately as [I_Am_Legend_Source_Archive.html](./I_Am_Legend_Source_Archive.html).

## Full source archive

Use **OPEN FULL SOURCE ARCHIVE** on the active game's title screen to open the preserved archive-bearing build. In that build, use **OPEN CONSOLIDATED SOURCE ARCHIVE**, the in-game **SOURCE ARCHIVE** control, or press **C** to browse the full 162-record offline archive. The archive includes the original W3X map, recovered source data, extracted scripts, audits, assets, tools, and tests. Archive records are data only; they are not executed as game code.

## Current implementation

The active build includes:
- A 2.5D angled/diamond-overhead presentation.
- Original source terrain and 6,063 recovered doodad placements.
- A partially ported Last Stand mode and source-grounded Survival Level 3/4 waves (six original regions, night-only 60-second checks, one-second group sequencing, and the 860-second Level 4 transition).
- Five source weapon slots and ammunition/reload handling.
- Source-derived gate destructibles and infected data.
- The source-confirmed +1 infected-kill score, displayed using the original custom-skin label “Zombies Killed”.
- A compact in-game archive notice linking to the preserved full archive build.

## Important conversion boundaries

This is an active conversion, not a claim of feature parity with Beta 4.3c. Some gameplay values and behaviors remain provisional. Survival spawn centers, wave composition, night gating, timer, and Level 4 transition are source-derived; uabo/ugho inherited stats and browser collision spacing, movement, and targeting remain provisional. Firing damage/timing are provisional; rawcode glyphs stand in for unavailable models. Story and Death Match are not yet fully converted. The source archive and audit records distinguish recovered facts from implemented, provisional, unresolved, and unverified behavior. Gold is currently a per-run counter; persistent economy and save/load behavior are not ported.

See [SOURCE_STATUS.md](./SOURCE_STATUS.md) for the detailed extraction and conversion record, [docs/PROJECT_LAYOUT.md](./docs/PROJECT_LAYOUT.md) for repository organization, and [docs/VERIFICATION.md](./docs/VERIFICATION.md) for checks and known test limitations.

## Project contents

The root retains recovered audit reports, structured source catalogs, and ZIP snapshots for traceability. The active playable entry point is the single HTML game, not the older ZIP snapshots.

## Controls

WASD move/drive · Mouse aim · Click fire · R reload · Shift sprint · E interact/search · F enter/exit vehicle · J quest journal · Esc pause · C compact archive notice; use OPEN FULL SOURCE ARCHIVE for the complete 162-record archive.

## Development notes

- Keep source-derived facts separate from provisional design choices.
- Preserve original map evidence and historical build artifacts; do not silently overwrite provenance.
- When changing the game, update this README and SOURCE_STATUS.md if the implementation or verification status changes.
- Run available automated checks before describing a change as verified.
