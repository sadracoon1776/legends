#!/usr/bin/env python3
"""Validate the browser Story slice against the recovered source mission catalog."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
game = (ROOT / "I_Am_Legend.html").read_text(encoding="utf-8")
index = (ROOT / "index.html").read_text(encoding="utf-8")
catalog = json.loads((ROOT / "mission_trigger_catalog.json").read_text(encoding="utf-8"))
regions = json.loads((ROOT / "story_source_regions.json").read_text(encoding="utf-8"))

assert game == index, "Story validation requires identical browser entrypoints"
marker = "const SOURCE_STORY_REGIONS="
start = game.find(marker)
assert start >= 0, "Runtime Story region catalog missing"
start += len(marker)
end = game.find(";", start)
assert end >= 0, "Runtime Story region catalog terminator missing"
runtime = json.loads(game[start:end])
assert len(catalog["triggers"]) == 16, "Expected all 16 source Story trigger records"

by_name = {item["trigger"]: item for item in catalog["triggers"]}
assert by_name["InitTrig_Mission__1"]["event_registrations"][0]["source_refs"] == ["gg_rct_Drop_Zone"]
assert by_name["InitTrig_Mission_2"]["event_registrations"][0]["source_refs"] == ["gg_rct_Robert"]
assert set(by_name["InitTrig_Mission_2"]["source_unit_refs"]) == {"gg_unit_nenf_0009", "gg_unit_ndog_0016"}

for record in regions["regions"]:
    key = record["key"]
    assert key in runtime, f"Runtime region missing: {key}"
    item = runtime[key]
    assert item["source"] == record["jass_id"]
    assert item["sourceBounds"] == record["source_bounds"]
    assert [item["x1"], item["y1"], item["x2"], item["y2"]] == record["browser_bounds"]
    sx1, sy1, sx2, sy2 = record["source_bounds"]
    bx1, by1, bx2, by2 = record["browser_bounds"]
    ox, oy = regions["coordinate_transform"]["browser_offset"]
    assert [sx1 + ox, sy1 + oy, sx2 + ox, sy2 + oy] == [bx1, by1, bx2, by2]

assert '<option value="story">STORY · ORIGINAL CAMPAIGN</option>' in game
assert "function sourceStoryInside(region,x=player.x,y=player.y)" in game
assert "function sourceStoryUpdate(dt)" in game
assert "sourceStoryUpdate(dt);" in game
assert "storyTransitionTimer=10.3" in game
assert "storyStage===2&&sourceStoryInside('robert')" in game
assert "const SOURCE_STORY_UNITS=" in game
unit_marker = "const SOURCE_STORY_UNITS="
unit_start = game.find(unit_marker) + len(unit_marker)
unit_end = game.find(";", unit_start)
runtime_units = json.loads(game[unit_start:unit_end])
source_units = json.loads((ROOT / "story_source_units.json").read_text(encoding="utf-8"))
assert runtime_units == source_units, "Runtime Robert/Sam source data differs from source catalog"
assert runtime_units["actors"]["robert"]["source_position"] == [-4988.8, -6029.7]
assert runtime_units["actors"]["dog"]["source_position"] == [-5138.7, -6034.6]
assert runtime_units["mission_2_order"]["browser_target_bounds"] == [10176, 10368, 10496, 10592]
assert "storyActors=Object.values(SOURCE_STORY_UNITS.actors)" in game
assert "storyOrderTarget={x:rand(r[0],r[2]),y:rand(r[1],r[3])}" in game
assert "for(const a of storyActors)a.orderTarget={...storyOrderTarget}" in game
assert "storyXp+=SOURCE_STORY_UNITS.mission_2_order.source_xp_award" in game
assert "kind:'story-actor'" in game
assert "The source trigger also orders Robert and the dog and awards 200 XP." not in game
assert "if(gameMode==='story'){toast('Story objectives advance when you enter the original mission regions.');return}" in game
print("Validated Story mode against 16 source triggers, 2 mission rectangles, Robert/Sam placements, move-order target, and 200 XP ledger.")
