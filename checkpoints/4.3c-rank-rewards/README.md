# I Am Legend 4.3c — source weather and rank abilities checkpoint

Run `python3 checkpoints/4.3c-rank-rewards/rebuild.py` from the repository root, then open the generated `I_Am_Legend_Rank_Rewards.html` offline. The parent HTML and output SHA-256 are pinned. The builder independently extracts the source thresholds, weather timer and six spawn groups, abilities and fields from the archived JASS/object tables. All 108 recovered blocks and 444 embedded records are unchanged.

## Source weather

`Trig_Random` registers a 1,000-second periodic event, starts RAhr rain, waits 2 seconds, disables day cleanup and spawns six groups in the named source regions: 16 u001, 8 uabo, 13 ugho, and 5 nzom (42 total). After 90 seconds it stops weather, reenables day cleanup and disables the generic Night trigger. Last Stand disables the storm trigger. The browser uses source rectangles with existing walkable placement and infected pursuit, bounded procedural rain, and a GySgt-only countdown. It preserves independent Story campaign-tier and Survival wave schedules; sky rendering is original browser art, not the native weather asset. The original external soundtrack and sounds are not reconstructed.

## Rank abilities

| Reward | Source threshold | Source data and browser repair |
|---|---:|---|
| Forecast | 3,000 | Source rain timer dialog; HUD countdown |
| Motivate (M) | 3,900 | A005; 60 s cooldown; inherited duration/multipliers absent, use 15 s and 1.2x movement/fire rate |
| Deadly Aim | 4,900 | A00M Hbh1=40; interpreted as 40% proc chance; inherited damage/stun unavailable, use 0.75 s stun without bonus damage |
| Critical Strike | 8,500 | A00N Ocr2=1.5; exact multiplier, inherited chance unavailable, repaired 15% proc chance |

The recovered rank triggers share a skill flag set to 2 after the first skill dummy; subsequent triggers check whether it equals 1. Cumulative source gold gates repair the documented reward progression instead of duplicating that lockout. The nonhero ability records include required-level fields 80 and 90, but the original hero leveling bridge is not yet implemented; active/passive rank unlocks use acquired gold as a browser adaptation. Rank abilities affect only the player's direct weapon shots and movement, not turrets or splash, where the source native ability interactions are unavailable.

## Previously unhandled item I00L

Its custom fgun record specifies no explicit item ability, name, or charge count. A separate orphaned A010 is named Road Flare, has zero explicit damage and area, 1000 range and 30-second duration; no direct linkage to I00L was recovered. The browser now provides one provisional, non-damaging illumination charge per recovered I00L pickup (L or HUD button), using the candidate A010 range and duration and a bounded 8-active-flare limit. The original source placement/drop quantities are untouched. This is an explicit repair, not a proven Warcraft inherited effect.

56/56 controlled tests pass, including the previous 51, actual source weather group quantities/positions, Last Stand exclusion, cooldown/rank gates, live projectile critical and stun, and flare pickup/expiry. Test with `node checkpoints/4.3c-rank-rewards/test_rewards.cjs` after rebuilding and making @napi-rs/canvas available. Actual Chromium test includes five mode startups, offline archive, original controls, and rank/flare/weather testing in a temporary fixture copy; no test globals are included in the published HTML.

Remaining: Capt's source back-up marine spawn and owned-unit control, vehicle and tank-factory access including a genuine hero-level bridge, teammate-body multiplayer resurrection, exact inherited spell data, original external dependencies, and full player-controlled campaign playthrough. The active entry points and every previously published HTML remain unchanged.
