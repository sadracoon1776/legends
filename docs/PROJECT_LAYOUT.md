# Repository layout and consolidation

## Active game

| Path | Role |
|---|---|
| `index.html` | Browser-hosting entry point; identical to the active standalone game file |
| `I_Am_Legend.html` | Active, self-contained HTML5 game build |
| `I_Am_Legend_Source_Archive.html` | Preserved previous archive-bearing build with the full 162-record offline source archive |
| `SOURCE_STATUS.md` | Detailed source extraction and conversion status |

The active `index.html` and `I_Am_Legend.html` files point to the same Git blob. The full archive-bearing artifact is kept separately so the playable build does not carry a second multi-megabyte copy of source records in its runtime payload. The active title screen links directly to the preserved archive-bearing build.

## Source evidence and conversion records

The repository root retains the previously recovered structured catalogs, JSON/CSV source exports, audit reports, and preview images. These are retained in place for backwards compatibility with existing links and build scripts. The full archive-bearing HTML contains the original map archive and consolidated 162-record source collection.

The `I_Am_Legend_*_Build.zip` files are historical snapshots and audit bundles. They are not separate game launchers and should not be treated as the current canonical build.

## Provenance rules

1. Original map data and extracted payloads are evidence, not automatically implemented gameplay.
2. Source-derived behavior must be labelled separately from provisional browser behavior.
3. Missing models, unresolved rawcodes, and unverified trigger behavior must remain explicitly unresolved until validated.
4. The target is a standalone HTML5 game that reproduces the I Am Legend experience—not a Warcraft III runtime or platform clone.
5. Keep the active game self-contained as one HTML file; keep the historical source archive as a separate preserved artifact.


## Consolidation policy

- `I_Am_Legend.html` and `index.html` are the only active runtime files and remain byte-identical. The W3E terrain and W3D placements are embedded in the active HTML.
- The 16 source Story trigger records are embedded in the in-game Quest Journal as evidence, not as executable Story logic.
- Structured JSON/CSV, original JASS, unresolved object/pathing data, previews, and extracted source evidence remain in the repository because they still support unfinished conversion work.
- Generated HTML audit views, duplicate starter/field build ZIPs, superseded packaged build snapshots, an unrelated arcade ZIP, a stale duplicate status file, and a byte-identical duplicate PNG are removed. The full offline source archive remains preserved.
