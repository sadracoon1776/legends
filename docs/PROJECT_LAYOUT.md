# Repository layout and consolidation

## Canonical game

| Path | Role |
|---|---|
| `index.html` | Browser-hosting entry point; identical to the standalone game file |
| `I_Am_Legend.html` | Canonical named, self-contained game build |
| `SOURCE_STATUS.md` | Detailed source extraction and conversion status |

Both HTML paths point to the same Git blob in this revision, so the hosting alias does not create a second stored copy of the game.

## Source evidence and conversion records

The repository root retains the previously recovered structured catalogs, JSON/CSV source exports, audit reports, and preview images. These are retained in place for backwards compatibility with existing links and build scripts. The in-game offline Source Archive also embeds the consolidated source record set.

The `I_Am_Legend_*_Build.zip` files are historical snapshots and audit bundles. They are not separate game launchers and should not be treated as the current canonical build.

## Provenance rules

1. Original map data and extracted payloads are evidence, not automatically implemented gameplay.
2. Source-derived behavior must be labelled separately from provisional browser behavior.
3. Missing models, unresolved rawcodes, and unverified trigger behavior must remain explicitly unresolved until validated.
4. The target is a standalone HTML5 game that reproduces the I Am Legend experience—not a Warcraft III runtime or platform clone.
5. Keep the game self-contained as one HTML file unless a browser capability makes a single-file build impractical.
