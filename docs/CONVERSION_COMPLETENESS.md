# Conversion completeness audit

Reviewed: 2026-12-30  
Target: independent, single-player HTML5 recreation of I Am Legend Beta 4.3c. Warcraft III remains the source container only.

## Result

**File extraction and source-data conversion are not the same as game integration. The conversion is not complete.** The original map and all recovered source records remain preserved, and the major map datasets have structured browser/source representations. Several asset families and gameplay systems are still only catalogued or preserved, not rendered or executed in the browser.

This audit deliberately reports the three states separately:

- **Decoded / parsed:** source bytes have been recovered into a readable or structured representation.
- **Converted / embedded:** a browser-compatible representation exists in the standalone build.
- **Integrated / verified:** the browser actually uses that representation and automated or interactive checks cover it.

## File and payload conversion ledger

| Source file or family | Conversion result | Browser integration | Remaining work |
|---|---|---|---|
| `war3map.w3e` | Parsed to `terrain.json`; 257 × 257 terrain grid (66,049 vertices) | Embedded in both identical game entry points | Terrain fidelity/play-testing |
| `war3map.doo` | Parsed to `doodads.json`; 6,063 placements | All placements embedded; 521 custom matches have procedural browser visuals | Resolve/render the other 5,542 placements; replace approximations where assets are recovered |
| `war3map.wpm` | Original 1024 × 1024 grid preserved in the workbench; inspected and converted to a compact no-walk payload | 0x02 no-walk mask is embedded and used by shared movement collision | Interactive tests for doors, stairs, tight passages, vehicles and infected navigation |
| `war3map.w3i`, `war3map.mmp` | Map/player metadata and minimap markers parsed into structured records | Player 0 start is used; marker data supports pathing orientation checks | Remaining player/configuration behavior is not fully exposed |
| `war3map.w3u/.w3t/.w3b/.w3d/.w3a/.w3h/.w3q` | Object tables parsed into `source_object_manifest.json` and `aux_object_catalog.csv`; 433 object records and 95 referenced asset paths are catalogued | Selected item metadata, gate definitions and known object behaviors are used | Most object fields, inherited stats, model links and effects are not yet runtime implementations |
| `war3map.j` | Recovered JASS source (13,789 lines); trigger/function catalogs and dependency audits generated | Selected Last Stand, Survival, Story and Death Match behavior is ported; Story ending and multiple mission sequences are represented | Not all 182 trigger initializers or their dependencies are implemented; combat, AI, vehicle and multiplayer semantics remain partial |
| `war3map.wts` | Trigger-string data is preserved in the source archive and extracted evidence | Selected text is surfaced; unresolved IDs remain explicit | Complete string-to-trigger mapping and remaining text integration |
| `war3map.shd` | Raw shadow payload audited and retained in `source_audit_summary.json` | Not rendered as source-accurate shadows | Decode semantics and browser shadow rendering |
| Anonymous MPQ blocks | 89/89 decoded: 35 MDX, 30 BLP1, 20 RIFF/WAVE, one `[Misc]` payload and three opaque payloads | Recovery report and bundle preserve every decoded block | Opaque payload semantics and original filenames for unresolved blocks |
| BLP1 textures | All 30 converted to PNG previews; 20 source texture paths are hash-confirmed | Only selected icon art is used in the game | Map textures to source models/objects and integrate relevant textures into rendering |
| MDX models | 35 model payloads recovered; offline catalog parses 22 named models; 22 model paths have hash-confirmed names; 19 world-geometry models have reproducible eight-direction transparent PNG sprite sheets with source/output hashes in `assets/models/manifest.json`; three UI/effect models are explicitly excluded and preserved | Sprite sheets are validated and committed, but remain inspection/conversion outputs rather than a general model-to-world renderer; many source texture references are unavailable in the recovered bundle and use explicit fallback materials, so previews are not texture-faithful | Recover/map missing texture dependencies; implement effect-specific conversion for excluded models; resolve exact object mapping; wire only verified assets into placements and animations |
| WAVE audio | All 20 files extracted and format/rate/duration metadata recorded | No source sound-event mapping is integrated | Identify source trigger/audio references and wire verified clips to browser events |
| `war3mapPreview.tga` and diagnostic imagery | Source image and generated map/pathing/placement previews are preserved | Reference only | No runtime conversion required unless the chosen browser presentation needs them |
| Historical archive / workbench ZIP | Preserved as canonical source evidence and rebuild tools | Not executed by the game | Intentionally retained; these are source/development artifacts, not browser assets |

## MDX sprite conversion status

- CI run `52825744543` completed successfully and generated 19 eight-direction PNG sprite sheets. The manifest records source block, MDX SHA-256, model structure, sprite SHA-256, dimensions, alpha/visible-pixel counts, and texture-load diagnostics for each export.
- Three excluded models remain preserved in the source catalog: `LoadingScreen` is a UI backdrop with an unresolved texture; `LaserRay` is non-geometric; `MassiveExplosion` is a particle effect. They require separate conversion paths rather than being forced into static world sprites.
- The generated sheets are geometry previews, not proof of full visual fidelity. Multiple models have missing source BLP dependencies and therefore use the viewer's explicit fallback texture/material. Missing textures must be recovered or intentionally approximated before claiming texture-accurate rendering.
- `tests/test_model_sprite_manifest.py` verifies each sheet's PNG format, source model identity/hash, sprite hash, and separation of exact object references from candidate-only basename matches.

## MDX texture dependency audit

- The source recovery report records 30 decoded BLP1 textures; 20 have exact MPQ hash-confirmed names and 10 remain unnamed. All 30 have PNG previews.
- Each texture reference in each recovered MDX model is exported to `assets/models/texture_dependencies.json`. The audit distinguishes exact recovered BLP dependencies, paths not found in the source MPQ, and source MPQ references without a decoded export.
- A missing path is not automatically treated as a broken source asset: it may be a dependency supplied by the Warcraft III base installation rather than the map archive. Such paths remain unresolved until independently recovered or deliberately replaced.
- The audit preserves raw source paths and block indices. Basename similarity is never sufficient to resolve a texture. Sprite sheets continue to use explicit fallback materials where dependencies are unavailable; they are not described as texture-faithful.

## Recovered BLP preview assets

- All 30 decoded BLP1 textures now have reproducible PNG preview outputs under `assets/textures/recovered/`, with source MPQ block SHA-256 and PNG SHA-256 recorded in `assets/textures/manifest.json`.
- Twenty previews have exact MPQ hash-confirmed texture paths; ten remain numeric-block-only because their original names are not resolved. The previews are visual inspection assets, not automatically assigned to models or gameplay UI.
- CI verifies each preview's source block hash, PNG signature, dimensions and output hash. Unnamed images remain unnamed; no visual guess is promoted to a source filename.

## Current crosswalk and unresolved counts

- The original map has 108 occupied MPQ blocks: 19 named entries and 89 anonymous entries. All 89 anonymous entries decode; three decoded payloads remain opaque.
- The recovered model usage crosswalk contains 22 parsed model records: four have exact object-table references, nine have only unverified same-basename candidates, and nine have no direct object-manifest path match. Candidate names are not treated as verified assignments.
- The model/texture paths resolved by hash evidence are 22 MDX model paths and 20 BLP texture paths. This does not prove that every model is used by a placed object or that every texture dependency is available.
- Of 6,063 regular placements, 521 match custom object definitions (516 doodads and five destructibles); 5,542 remain unmatched to those custom definitions.
- Of 164 non-ammo fixed item placements, 49 equip weapons, 12 deploy Ammo Boxes, and six Stimpacks have a source-documented 15-second effect with a provisional browser magnitude. The remaining 97 are inspect-only.
- The source trigger catalog contains 16 Story trigger records. Several mission sequences through the ending are now represented in the browser, but source-to-browser parity is not complete; camera, multiplayer-wide XP/hero behavior, missing unit stats/models and several combat interactions remain explicit limitations.

## Completion criteria

A source file is not considered “converted” merely because it was extracted, catalogued, placed in a ZIP, or linked from a report. Mark a conversion complete only when:

1. Its unique source data is decoded or explicitly classified as opaque/unresolved.
2. Its fields, assets, dependencies and source references have a structured representation with provenance.
3. Every source element required by the standalone game's intended experience has a browser-compatible implementation, or a documented and justified single-player adaptation.
4. The browser implementation is exercised by deterministic tests and relevant interactive play-tests.
5. Source evidence is retained until the conversion and its dependencies are verified; no unresolved mapping is guessed.

The current build satisfies substantial parts of steps 1 and 2, and selected parts of steps 3 and 4. **It does not yet satisfy the full completion criteria.** Keep this ledger current as each family is integrated; do not mark the project 100% based on extraction counts alone.
