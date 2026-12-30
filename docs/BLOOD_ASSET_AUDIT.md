# Blood asset recovery audit

**Status:** blocked on the original texture; no new Blood artwork has been integrated.

## Source-object evidence

- The custom doodad object table defines `D00C` as `Blood` and gives it the model path `war3mapImported\\blood.mdl`.
- The placement audit counts 366 `D00C` doodad placements.
- The recovered model catalog contains `war3mapImported/Blood.mdx` at anonymous MPQ block 35. Its internal name is `Blood`, with SHA-256 `cfa7bf8d9e6d68d59048dda11e49990a224bb1935cf3615c3ff316a8969dcd4e`.
- The map object path and recovered MDX path match by basename only, with an extension difference. This is a candidate association, not proof that the model files are identical.

## Model and texture dependency

The recovered MDX has one `Stand` sequence (0–3333), one geoset, four vertices, two triangles, one material, and one required texture path: `textures\\BloodSplash.blp`.

The exact-path texture dependency audit reports this texture as `not_found_in_source_mpq`; no recovered texture block or PNG preview is associated with it. The texture manifest contains 30 decoded BLP previews, but none is resolved to `textures/BloodSplash.blp`. Unnamed preview blocks remain unnamed: visual resemblance is not accepted as file-identity evidence.

The current sprite sheet `assets/models/spritesheets/block_035_Blood_8dir.png` was generated with 0/1 model textures loaded. It is therefore a geometry preview, not a source-faithful textured Blood asset.

## Integration decision

Do not integrate the current sheet as recovered Blood artwork and do not substitute another red, gore, or blood-like texture. Keep the 366 placements on their existing procedural fallback until the original BLP can be recovered or an exact hash/path mapping is established.

## Evidence to revisit

1. Re-run exact MPQ hash lookup for `textures\\BloodSplash.blp` if a more complete source archive or MPQ inventory becomes available.
2. If a candidate BLP is found, verify its exact MPQ hash/path association and model material/UV compatibility before rendering.
3. Revisit the `D00C` to `Blood.mdx` association if the original `.mdl` source or a direct object-to-model hash becomes available.
4. Only after those checks pass, regenerate the Blood sprite sheet and integrate it into both identical HTML entry points.
