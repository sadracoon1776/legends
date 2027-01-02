# I Am Legend 4.3c — defense and supplies checkpoint

Build on the verified progression checkpoint. Requires Python 3 and Node; the archived object tables are read from the standalone parent itself, not external game assets.

```sh
python3 checkpoints/4.3c-defense/rebuild.py
```

Open the generated root-level `I_Am_Legend_Defense.html` offline. The builder validates the parent SHA-256, derives the defense profiles from the archived source object tables, checks the generated HTML SHA-256 and JavaScript syntax, and compares the full embedded archive byte-for-byte. All 108 original decoded blocks and 444 archive entries remain intact.

## New player controls

- E: collect supplies; barricades, spiked barricades, Vulcan turrets, mines, grenades and stimpacks now have finite charges.
- V: cycle defense types; B: place selected defense on clear ground in the aim direction; U: dismantle nearby owned defense (no refund).
- G: use a grenade; X: use a stimpack. HUD buttons provide a pointer-accessible alternative for cycle/build/grenade/stimpack.
- Structures have construction duration, collision and navigation invalidation, damage and destruction; infected can attack them. Vulcan fires live, range-limited projectiles through the existing damage and progression pipeline.

Source-derived fields and explicit approximations are distinguished in `profiles.json`: barricade and spiked barricade 350 HP, 5 charges and 7/12-second build; Vulcan 300 HP, 12-second build, 75 base + 9d9 attack, range 750, projectile speed 1000. Vulcan inherited charge count is a one-charge fallback; its source 0.01-second cooldown is capped at 0.075 seconds for this browser engine. Spiked damage, mine mechanics, certain inherited item effects, and placement/structure presentation are browser repairs, not recovered Warcraft defaults. Grenade and stimpack source charges are 3 and 2 respectively; prior browser effects preserved.

## Verification

Local controlled Node VM/native Canvas suite: 45/45 checks, including all five mode startups, existing ten-mission scenario progression, barricade health/charge/collision, spike contact damage, turret projectile kill and rank credit, mine activation, and consumable limits. `test_results.json` records the exact verified hash. To reproduce controlled tests, use Node with `@napi-rs/canvas` available (the harness uses a simulated DOM/audio interface); run `node checkpoints/4.3c-defense/test_defense.cjs` from the repo root after rebuilding. Results report defaults to the OS temporary directory.

The dedicated Actions workflow additionally verifies actual Chromium startup, controls, archive access and offline requests, then publishes a separate standalone HTML only on successful checks. The original entry points remain untouched. Full human-controlled campaign playthrough, multiplayer behavior, and remaining model/animation and inherited mechanics are not certified by the controlled tests.
