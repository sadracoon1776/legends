#!/usr/bin/env python3
"""Validate the single-player Death Match respawn adaptation against source trigger records."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
game = (ROOT / "I_Am_Legend.html").read_text(encoding="utf-8")
index = (ROOT / "index.html").read_text(encoding="utf-8")
spec = json.loads((ROOT / "gameplay_source_spec.json").read_text(encoding="utf-8"))

assert game == index, "Death Match validation requires identical browser entrypoints"
assert '<option value="deathmatch">DEATH MATCH · SINGLE PLAYER</option>' in game
assert "let deathmatchRespawnPending=false" in game
assert "function sourceRandomPlayablePoint()" in game
assert "if(!blocked(p.x,p.y,player.r+4))return p" in game
assert "if(gameMode==='deathmatch'){if(deathmatchRespawnPending)return" in game
assert "setTimeout(()=>{const p=sourceRandomPlayablePoint()" in game
assert "deathmatchRespawnPending=false;$('message').classList.add('hidden')" in game
assert "last=performance.now();raf=requestAnimationFrame(loop)},10000)" in game
assert "player.hp=100;player.invuln=2" in game
assert "deathmatchRespawnPending=false;player.hp=100;player.stamina=100" in game
assert "Single-player adaptation · source 10-second hero respawn" in game

triggers = {item["trigger"]: item for item in spec["triggers"]}
respawn = triggers["InitTrig_dm2"]
assert "TriggerRegisterAnyUnitEventBJ" in respawn["events"]
assert "ReviveHeroLoc" in respawn["action_calls"]
assert "GetRandomLocInRect" in respawn["action_calls"]
assert "TriggerSleepAction" in respawn["action_calls"]
kill_feed = triggers["InitTrig_Dm"]
assert "TriggerRegisterAnyUnitEventBJ" in kill_feed["events"]
assert "Trig_Dm_Actions" in kill_feed["actions"]

print("Validated Death Match mode entry, 10-second delayed respawn, random walkable map placement, invulnerability window, and source trigger dependencies.")
