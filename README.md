# I Am Legend — standalone HTML5 conversion

A browser-playable, independent 2.5D conversion project based on **I Am Legend Beta 4.3c**. Warcraft III is the source container for the original map data; it is not the target engine or platform.

## Play

- **GitHub Pages entry point:** [index.html](./index.html)
- **Standalone game file:** [I_Am_Legend.html](./I_Am_Legend.html)

Download either HTML file and open it in a modern browser. The two files are identical; `index.html` is the hosting entry point and `I_Am_Legend.html` is the named portable build.

## In-game source archive

Open **OPEN CONSOLIDATED SOURCE ARCHIVE** from the title screen, use the **SOURCE ARCHIVE** control during play, or press **C**. The archive is embedded in the HTML and can be searched offline. It preserves recovered map payloads, source data, script/trigger records, audits, assets, tools, and prior project records. Archive records are data only; they are not executed as game code.

## Current implementation

The current build includes:
- A 2.5D angled/diamond-overhead presentation.
- Original source terrain and 6,063 recovered doodad placements.
- A partially ported Last Stand mode and Survival wave timing.
- Five source weapon slots and ammunition/reload handling.
- Source-derived gate destructibles and infected data.
- A searchable embedded source archive.

## Important conversion boundaries

This is an active conversion, not a claim of feature parity with Beta 4.3c. Some gameplay values and behaviors remain provisional. Survival spawn placement and fallback unit profiles are provisional; firing damage/timing are provisional; rawcode glyphs stand in for unavailable models. Story and Death Match are not yet fully converted. The source archive and audit records distinguish recovered facts from implemented, provisional, unresolved, and unverified behavior.

See [SOURCE_STATUS.md](./SOURCE_STATUS.md) for the detailed extraction and conversion record, [docs/PROJECT_LAYOUT.md](./docs/PROJECT_LAYOUT.md) for repository organization, and [docs/VERIFICATION.md](./docs/VERIFICATION.md) for checks and known test limitations.

## Project contents

The root retains earlier audit reports, structured source catalogs, and ZIP snapshots for traceability. The authoritative playable entry point is the single HTML game, not the older ZIP snapshots.

## Controls

WASD move/drive · Mouse aim · Click fire · R reload · Shift sprint · E interact/search · F enter/exit vehicle · J quest journal · Esc pause · C source archive.

## Development notes

- Keep source-derived facts separate from provisional design choices.
- Preserve original map evidence and historical build artifacts; do not silently overwrite provenance.
- When changing the game, update this README and SOURCE_STATUS.md if the implementation or verification status changes.
- Run available automated checks before describing a change as verified.
