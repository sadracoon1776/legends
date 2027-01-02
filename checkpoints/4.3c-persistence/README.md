# 4.3c character persistence checkpoint

Parent: published `I_Am_Legend_Vehicles.html` (exact hash in manifest). Rebuild with `python3 checkpoints/4.3c-persistence/rebuild.py`. The 444-record source archive, including all 108 raw blocks, must remain byte-identical to the parent. The previous HTML candidates and the two active entry points are untouched.

## Recovered behavior and repair

The decoded JASS in raw block 003 contains Savecode_Save, Savecode_Encode, FlagBits, Savecode_Load, Overflow, Trig_Save_Actions, Trig_Load_Copy_Actions and the load cutoff trigger. The seven fields use 72 bits: level 7, strength 8, intelligence 8, agility 8, gold 15, checksum 12 and name hash 14. Fields are MSB first; each character reads six bits in LSB-first order. The ASCII lowercase name hash wraps signed 32-bit arithmetic for 16 rounds per character; the checksum and bounds are source-derived (level 1–100, stats 0–255, gold 0–20,000). Five independent Python vectors and the JS integration tests verify the arithmetic and field order, including original color markup.

The source alphabet has 63 symbols for 64 values. The browser explicitly represents the otherwise missing symbol as ~. Existing complete ordinary codes follow the original format, and shortened codes may be recovered by inserting only that symbol if exactly one checksum/name-valid candidate exists. Repaired codes containing ~ are browser-only extensions. The original name hash and checksums are weak corruption checks, not cryptographic authentication. Native interoperability with a running Warcraft III client has not been verified; supported names are printable ASCII, trimmed and lowercased.

The source load trigger removes player units, creates N008 (No Weapon) at Rect_031, restores level, stats and gold, and is disabled after 140 game seconds. Browser imports validate before replacing the hero; the source spawn is snapped to walkable ground within the rectangle. A loaded hero is unarmed until equipped by a real source weapon pickup, and cannot switch to uncollected weapons. Last Stand intentionally keeps its isolated original start sector and existing starter rifle. Existing world/mission state and elapsed time remain intact during a live load; old owned vehicles, marines, deployable defenses and equipment are removed, while used allocation triggers stay spent. Prior mission XP is excluded from the new hero's progress. Mission-required world structures are not removed. Source agility 15 and growth STR +2, INT +1, AGI +1 are recovered; missing inherited initial STR/INT are explicit browser baselines 20/15. These stats are stored and displayed, not assigned an unproven combat effect.

## Use

Open Character Save / Load in the start or pause menu:

- Enter the original player name and paste a source code (or exact browser profile), then Load Code.
- Before starting, a valid import is queued. In a live game load is permitted while paused before 140 game seconds.
- Save Character exports the source format when gold fits its original cap; otherwise it uses the exact browser profile. Exact Profile always produces the versioned IALB1 portable format, including exact XP and gold up to 1 billion.
- Both save actions explicitly write the current character to one localStorage slot if available. Restore Local reads it. Copy the portable text as a backup; storage is scoped to the browser and file/site origin, and may be unavailable.
- This is a character save, not a world, mission, inventory, or multiplayer snapshot. A fresh game starts a fresh world.

## Verification

The independent source vectors plus 75/75 controlled Node engine scenarios pass, covering all five mode startups, all ten Story missions, existing vehicle/defense/weather/squad systems, seven new persistence scenarios, and every archive record. The published candidate is gated separately by a GitHub Actions Chromium offline smoke, including localStorage across a document reload, actual menu controls, malformed-code rejection, unarmed imported hero and the cutoff. No full human playthrough or native Warcraft III cross-validation is claimed.
