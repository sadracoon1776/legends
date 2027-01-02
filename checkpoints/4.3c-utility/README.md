# I Am Legend 4.3c — UV defenses and night-vision checkpoint

Rebuild using `python3 checkpoints/4.3c-utility/rebuild.py`. It verifies the exact defense candidate hash, reads object definitions and the original JASS directly from the preserved archive, verifies the generated standalone hash and JavaScript syntax, and requires the 444-record embedded archive to be byte-identical. Open the generated `I_Am_Legend_Utility.html` offline.

## Verified improvements

- Mission 8 UV-light items (I00K / A00Y / h00J) now produce structures with source 400 HP, 7-second construction and a 2x2 source pathing reference represented by the existing 64-unit browser footprint. They use the existing defense collision, target and destruction pipeline; the two mission sites must be alive and ready before stage progression. If destroyed before completion, another of the four source items can replace the site.
- Source `Trig_light_Conditions` and `Trig_light_Actions`: 400 attack range, 1-second cooldown; the trigger applies 200–250 damage in a 350 radius centred on the attacked unit. The browser applies that trigger damage to infected and uses its existing player-owned kill credit. It does not model the unrecovered inherited normal-attack dice, nonhuman noninfected player slots, or engine-specific artillery/armor rules.
- Corrected Vulcan targeting ray: conservative 4-unit obstacle sampling and collision padding align its clear-shot selection with the actual projectile collision path; verified from a different placement.
- I005 Night Vision Scope: source description confirms passive night sight while carried. Repaired the missing accessible placement in free-roam with one optional, reachable pickup, an explicit browser 1.5x night-vignette reach, and a HUD indicator. The exact Warcraft inherited numerical effect and native source placement were not recovered; the other modes' source drop tables remain untouched.

47/47 controlled Node VM and native Canvas scenario checks pass; see test_results.json. Includes all prior 45 checks (the existing Mission 8 test now verifies construction), the scope, actual UV trigger damage, and complete unchanged source archive. Reproduce with `node checkpoints/4.3c-utility/test_utility.cjs` after rebuild (with @napi-rs/canvas installed/available). Dedicated Chromium smoke tests gate publication. No active entry point is overwritten.

## Next source work

The archived JASS independently confirms rank-gated periodic supply triggers: Cpl: five I008 every 100 s; Sgt: three I00E every 100 s; SSgt: one I00G every 120 s; MSgt: one I00I every 120 s. These are not yet wired in this checkpoint. I00G's true revive requires an N000 fallen-player body and retained hero state, so full multiplayer revival is not yet implemented. I00L occurs four times in the Death mode supply trigger but its custom record carries no name or ability; inherited fgun behavior remains unresolved. A regular player-controlled full playthrough and external asset dependency verification are still pending.
