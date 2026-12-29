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
assert "The source trigger also orders Robert and the dog and awards 200 XP." in game
assert "if(gameMode==='story'){toast('Story objectives advance when you enter the original mission regions.');return}" in game
print("Validated Story mode against 16 source triggers and 2 exact JASS region rectangles.")
