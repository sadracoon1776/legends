# I Am Legend 4.3c — Captain's reinforcements checkpoint

Rebuild from the published parent using `python3 checkpoints/4.3c-reinforcements/rebuild.py`. The standalone `I_Am_Legend_Reinforcements.html` is generated only from the pinned rank-rewards build, the embedded source tables, and this checkpoint. All 108 raw source blocks and 444 archive records are byte-identical.

## Recovered source behavior

- Trig_Capt requires 6,000 gold. The source initializes `udg_NumberCheck[player]` to two; Captain, Major, Colonel, General and both higher General triggers create that many player-owned z000 units at Extraction, then set the player's count to zero. The browser grants the same two-unit allocation once on reaching or crossing 6,000, including a jump to a later rank. No repeat allocation from later promotions or teammate death.
- Extraction source rectangle (14912, -15840, 15520, -15360) becomes [31296, 544, 31904, 1024] under the existing coordinate conversion. Distinct nearest walkable positions to its center replace overlapping native spawns.
- Custom z000 (base zmar) explicitly has 600 HP, 300 movement speed, 0.4-second attack cadence, and A00L spellbook. All seven member rawcodes are preserved in profiles.json.
- Enemies can target real squad units and damage or kill them. The existing player-credit path records a marine kill once without incorrectly incrementing the player's direct weapon-specific counter. Existing Last Stand gate priority remains unchanged.

## Browser repairs / controls

Press H or the squad command button to toggle follow/hold (defaults to hold at Extraction, matching the source's absence of a movement order). The HUD shows surviving count, command state and distance to the nearest living marine. Follow uses the existing source WPM pathing and gate-aware A* routes, staggered to avoid repeated full-map searches. If a route cannot be found, units do not teleport; the HUD reports a blocked route. They wait outside during a sewer visit. Individual Warcraft RTS selection, portal traversal, original inherited weapon damage/range, and independent marine spellbook casting are not represented.

The browser uses the pre-existing zmar fallback of 45 damage and 500 range, nearest eligible infected and line-of-sight collision; no native damage/armor equivalence is claimed. Marines have visible health bars and an original procedural sprite because the inherited zmar model and its associated dependencies were not supplied. The source book and all media evidence are preserved, not reconstructed from external game resources. No music is added.

## Verification

All previous 56 controlled scenarios plus five squad scenarios are exercised by `test_marines.cjs`. The browser workflow independently rebuilds, runs those regression tests using pinned @napi-rs/canvas, tests five mode startups, offline archive and rank/weather/flare controls, and exercises live squad controls in a temporary Chromium fixture. Previous HTML builds and the active entry points remain untouched.

Still pending: genuine hero level/XP bridge for car/tank ownership gates, tank-factory acquisition and siege attack, individual squad ability selection, multiplayer player-body resurrection, complete inherited asset parity, and a full natural campaign playthrough.
