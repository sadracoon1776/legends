# I Am Legend 4.3c — source rank supply checkpoint

Run `python3 checkpoints/4.3c-rank-supply/rebuild.py` at repository root to rebuild the exact parent-bound offline game; open `I_Am_Legend_Rank_Supply.html`. This builder reads original rank thresholds, trigger enable calls, item rawcodes/counts, initial disabled state and timer intervals from the recovered JASS in the preserved archive; verifies the generated hash, JavaScript syntax and unchanged 444-record archive.

| Rank | Gold | Source trigger | Item / event | Period |
|---|---:|---|---|---:|
| Cpl | 200 | Trig_Drops_Copy | 5 spiked barricade packs (I008) | 100 s |
| Sgt | 500 | Trig_Drops | 3 ammo drop kits (I00E) | 100 s |
| SSgt | 1,000 | Trig_Revive_Drops | 1 revive kit (I00G) | 120 s |
| MSgt | 1,500 | Trig_Turret_Drops | 1 turret kit (I00I) | 120 s |

Independent global timers match the initially-disabled source trigger schedule: earlier intervals are not retroactively spawned, each interval fires only once, and prior unlocks remain active. Browser elapsed time begins at mode selection rather than Warcraft's pre-mode lobby. The browser uses its existing walkable placement repair within the source playable-map bounds. Revive kits can now be picked up and retained, but the source A00G ability requires an N000 fallen-player body and retained hero state; the single-player browser has no multiplayer teammate-body system. No fake self-resurrection is introduced.

Controlled tests cover all previous campaign, defense, UV, scope and archive regressions, all four rank boundaries and timer cadences, exact batch quantities, walkable drop positions, no duplicates, and revive kit pickup. Actual browser checks run in the dedicated workflow before publishing a separate standalone on main. All previous active and published entry points are preserved.

Unresolved: actual multiplayer revival, unnamed inherited I00L fgun effect, several inherited base object quantities/effects, source rendering/animation dependencies, full human-controlled campaign completion.
