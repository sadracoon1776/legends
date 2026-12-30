#!/usr/bin/env python3
"""Validate the browser Story slice against the recovered source mission catalog."""
import json
import pathlib
import re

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
runtime, end = json.JSONDecoder().raw_decode(game, start)
unit_marker = "const SOURCE_STORY_UNITS="
unit_start = game.find(unit_marker) + len(unit_marker)
runtime_units, unit_end = json.JSONDecoder().raw_decode(game, unit_start)
source_units = json.loads((ROOT / "story_source_units.json").read_text(encoding="utf-8"))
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
assert "storyMission6ArrivalPinged=false" in game
assert "storyMission6ArrivalPinged=true;storyStage=9" in game
assert "kind:'story-extraction-objective'" in game
assert "M113 ARRIVAL · RADIO STATION" in game
assert "Await the M113 at the radio station" in game
assert "Await the source M113 arrival trigger at Radio_2" in game
mission6 = source_units["mission_6"]
arrival6 = source_units["mission_6_arrival"]
assert mission6["event_region"] == "gg_rct_In_Radio"
assert [(g["count"], g["rawcode"], g["owner_player_slot"]) for g in mission6["spawned_groups"]] == [
    (4, "hmtt", 8), (8, "zmar", 8)
]
assert all(g["spawn_region"] == "gg_rct_Extraction" for g in mission6["spawned_groups"])
assert all(g["target_region"] == "gg_rct_Radio_2" and g["order"] == "attack" for g in mission6["spawned_groups"])
assert arrival6["condition"] == {"entering_unit_rawcode": "hmtt", "owner_not_player_slot": 11}
assert arrival6["survivor_source_refs"] == [
    "gg_unit_nvl2_0019","gg_unit_nvl2_0047","gg_unit_nvl2_0048",
    "gg_unit_nvl2_0049","gg_unit_nvl2_0050","gg_unit_nvl2_0051",
    "gg_unit_nvl2_0052","gg_unit_nvl2_0053","gg_unit_nvl2_0054"
]
assert arrival6["success_branch"]["xp_base"] == 5000
assert arrival6["success_branch"]["remove_survivors"] is True
assert arrival6["success_branch"]["next_trigger"] == "gg_trg_Mission_7"
assert arrival6["no_survivors_branch"]["delay_seconds"] == 40
assert arrival6["no_survivors_branch"]["enable_trigger"] == "gg_trg_Mission_7"
assert arrival6["browser_status"].startswith("Source trigger and both branches catalogued only")
assert runtime["radio2"]["sourceBounds"] == [-13792,1056,-13600,2336]
assert runtime_units == source_units, "Runtime Story unit catalog differs from source catalog"

assert "storyTransitionTimer=10.3" in game
assert "storyStage===2&&sourceStoryInside('robert')" in game
assert "const SOURCE_STORY_UNITS=" in game
assert runtime["school1"]["sourceBounds"] == [2112, -7456, 2240, -7136]
assert runtime["school1"]["x1"] == 18496 and runtime["school1"]["y1"] == 8928
assert runtime["school1"]["x2"] == 18624 and runtime["school1"]["y2"] == 9248
assert runtime["school3"]["sourceBounds"] == [3040, -8224, 3264, -8000]
assert runtime["radioTower"]["sourceBounds"] == [-14496, 2432, -13056, 3584]
assert len(source_units["actors"]["schoolSurvivors"]) == 9
assert all(a["rawcode"] == "nvl2" and a["owner_player_slot"] == 8 for a in source_units["actors"]["schoolSurvivors"])
assert source_units["mission_4"]["hostile_spawn"]["count"] == 12
assert source_units["mission_4"]["hostile_spawn"]["rawcode"] == "nvil"
assert source_units["mission_4"]["hostile_spawn"]["browser_spawn_center"] == [19536, 8272]
assert source_units["mission_4"]["hostile_spawn"]["browser_target_center"] == [18096, 9264]
assert source_units["mission_4"]["enabled_survivor_failure_guard"]["period_seconds"] == 10
assert source_units["mission_4"]["enabled_survivor_failure_guard"]["condition"] == "All nine nvl2 survivor units have UNIT_STATE_LIFE == 0.00."
assert "storyMission4FailureGuardEnabled=true" in game
assert "storyStage===5&&!storyMission4Triggered&&sourceStoryInside('school1')" in game
assert "storyMission4HostileSpawn={...s,sourceEventRecorded:true}" in game
assert "storyRadioPinged=true" in game
assert "storyMission4Complete=true" in game
assert "storyActors=Object.values(SOURCE_STORY_UNITS.actors).flatMap(v=>Array.isArray(v)?v:[v])" in game
assert "sourceRef:a.source_ref" in game
assert runtime_units == source_units, "Runtime Robert/Sam source data differs from source catalog"
assert runtime_units["actors"]["robert"]["source_position"] == [-4988.8, -6029.7]
assert runtime_units["actors"]["dog"]["source_position"] == [-5138.7, -6034.6]
assert runtime_units["mission_2_order"]["browser_target_bounds"] == [10176, 10368, 10496, 10592]
assert "storyActors=Object.values(SOURCE_STORY_UNITS.actors).flatMap" in game
assert "storyOrderTarget={x:rand(r[0],r[2]),y:rand(r[1],r[3])}" in game
assert "for(const a of storyActors)a.orderTarget={...storyOrderTarget}" in game
assert "storyXp+=SOURCE_STORY_UNITS.mission_2_order.source_xp_award" in game
assert "kind:'story-actor'" in game
assert "The source trigger also orders Robert and the dog and awards 200 XP." not in game
assert runtime["school2"]["source"] == "gg_rct_School_2"
assert runtime["school2"]["sourceBounds"] == [1408, -7392, 2016, -6848]
assert runtime["school2"]["x1"] == 17792 and runtime["school2"]["y1"] == 8992
assert runtime["school2"]["x2"] == 18400 and runtime["school2"]["y2"] == 9536
assert runtime_units["mission_3"]["event_time_of_day"] == 6.0
assert runtime_units["mission_3"]["map_start_time_of_day"] == 8.0
assert runtime_units["mission_3"]["browser_event_elapsed_seconds"] == 275
assert runtime_units["mission_3"]["xp_base"] == 500
assert runtime_units["mission_3"]["difficulty_xp_boost"] == {"easy": 0, "medium": 500, "hard": 2000, "legendary": 4000}
assert runtime_units["mission_3"]["source_gate_refs"] == ["DTg5_0576", "DTg7_0810", "DTg7_0577"]
for gate_id in runtime_units["mission_3"]["source_gate_refs"]:
    assert "id:\'" + gate_id + "\'" in game, f"Mission 3 gate placement missing: {gate_id}"
assert "storyExpBoost=({easy:0,medium:500,hard:2000,legendary:4000})" in game
assert "elapsed>=mission.browser_event_elapsed_seconds" in game
assert "storyXp+=mission.xp_base+storyExpBoost" in game
assert "storySchoolPinged=true" in game
assert "if(gate)gate.open=true" in game
assert "robert.invulnerable=true" in game
assert "storyStage=5" in game
assert "const l=loot.find(o=>!o.taken&&o.sourceRawcode==='I00K'&&dist(player,o)<46);if(l&&storyMission8BuildEnabled)" in game
print("Validated Story mode against 16 source triggers, 3 mission rectangles, Robert/Sam placements, shared move order, 200 XP, Mission 3 dawn timing, difficulty XP, gates, and School_2 objective.")

assert "if(gameMode==='story'){gates=sourceCreateGateInstances()}" in game
assert "const robert=storyActors.find(a=>a.sourceRef==='gg_unit_nenf_0009')" in game
assert "kind:'story-objective'" in game
assert "SCHOOL DISTRESS CALL" in game
assert "let mins=sourceTimeOfDayMinutes();" in game

assert source_units["mission_5"]["event_region"] == "gg_rct_Radio_Tower"
assert source_units["mission_5"]["survivor_source_refs"] == source_units["mission_4"]["survivor_source_refs"]
assert source_units["mission_5"]["xp_base"] == 2000
assert source_units["mission_5"]["xp_formula"] == "2000 + udg_ExpBoost"
assert source_units["mission_5"]["post_xp_delays_seconds"] == [10, 2]
assert source_units["mission_5"]["followup_trigger"] == "gg_trg_Mission_6"
assert "storyActors.some(a=>SOURCE_STORY_UNITS.mission_5.survivor_source_refs.includes(a.sourceRef)&&a.friendly&&a.alive!==false&&sourceStoryInside('radioTower',a.x,a.y))" in game
assert "storyMission4FailureGuardEnabled=false" in game
assert "storyXp+=SOURCE_STORY_UNITS.mission_5.xp_base+storyExpBoost" in game
assert "storyInRadioPinged=true" in game
assert "story-inradio-objective" in game
assert runtime_units == source_units, "Runtime Story unit catalog differs from source catalog"

assert runtime["extraction"]["sourceBounds"] == [14912, -15840, 15520, -15360]
assert runtime["radio2"]["sourceBounds"] == [-13792, 1056, -13600, 2336]
assert runtime["rect030"]["sourceBounds"] == [13760, -15808, 14848, -15424]
assert runtime["region032"]["sourceBounds"] == [-3168, 5600, -1248, 6592]
assert runtime["region033"]["sourceBounds"] == [-1600, -13248, -864, -12320]
assert runtime["region034"]["sourceBounds"] == [-9856, -4960, -9760, -4768]
assert runtime_units == source_units, "Runtime Story unit catalog differs from source catalog"
assert source_units["mission_6"]["event_region"] == "gg_rct_In_Radio"
assert source_units["mission_6"]["post_entry_delays_seconds"] == [0.3, 10, 0.3, 30, 0.3, 1]
assert [(g["count"], g["rawcode"], g["owner_player_slot"]) for g in source_units["mission_6"]["spawned_groups"]] == [(4, "hmtt", 8), (8, "zmar", 8)]
assert source_units["mission_6"]["spawned_groups"][0]["invulnerable"] is True
assert source_units["mission_6"]["spawned_groups"][0]["browser_target_bounds"] == [2592, 17440, 2784, 18720]
assert source_units["mission_6"]["fog_vision"]["player_slots"] == list(range(8))
assert source_units["mission_6_arrival"]["condition"]["entering_unit_rawcode"] == "hmtt"
assert source_units["mission_6_arrival"]["survivor_condition"].startswith("At least one")
assert source_units["mission_6_arrival"]["success_branch"]["xp_base"] == 5000
assert source_units["mission_6_arrival"]["no_survivors_branch"]["delay_seconds"] == 40
assert "storyMission6Triggered=true" in game
assert "storyMission6Extraction={...SOURCE_STORY_UNITS.mission_6,sourceEventRecorded:true" in game
assert "spawned:false,sourceOrderRecorded:true" in game
assert "storyMission6Phase===1" in game and "storyMission6Phase===2" in game
assert "Mission 6 extraction deployment recorded" in game
assert "function sourceStoryMission6HandleArrival(enteringUnit)" in game
assert "enteringUnit.rawcode!==arrival.condition.entering_unit_rawcode" in game
assert "enteringUnit.ownerPlayerSlot===11" in game
assert "sourceStoryInside('radio2',enteringUnit.x,enteringUnit.y)" in game
assert "remaining=survivors.filter(a=>a.alive!==false&&!a.removed)" in game
assert "if(survivors.length!==arrival.survivor_source_refs.length)" in game
assert "if(!a.removed)things.push({d:a.x+a.y,kind:'story-actor',o:a})" in game
assert "storyXp+=arrival.success_branch.xp_base+storyExpBoost" in game
assert "for(const actor of survivors)actor.removed=true" in game
assert "storyMission6ArrivalState={branch:'all_survivors_lost'" in game
assert "arrival.no_survivors_branch.delay_seconds" in game
assert "storyMission7Enabled=true" in game
assert "storyMission6ArrivalState=null;storyMission7Enabled=false" in game
assert "pendingUntilUnitsAreSimulated:true" in game
assert "Mission 7 is enabled by the resolved Mission 6 survivor branch" not in game
assert "Mission 7 awaits the verified extraction outcome" in game

# The branch evaluator must preserve the source gate: only a non-enemy hmtt
# physically entering Radio_2 can resolve either survivor outcome.
def _mission6_arrival_accepted(rawcode, owner_slot, inside_radio2):
    return rawcode == arrival6["condition"]["entering_unit_rawcode"] and owner_slot != 11 and inside_radio2

assert _mission6_arrival_accepted("hmtt", 8, True)
assert _mission6_arrival_accepted("hmtt", 0, True)
assert not _mission6_arrival_accepted("hmtt", 11, True)
assert not _mission6_arrival_accepted("zmar", 8, True)
assert not _mission6_arrival_accepted("hmtt", 8, False)
assert arrival6["success_branch"]["xp_base"] == 5000
assert arrival6["success_branch"]["delay_after_trigger_enabled_seconds"] == 30
assert arrival6["no_survivors_branch"]["delay_seconds"] == 40
assert len(arrival6["survivor_source_refs"]) == 9
print("Validated Mission 6 radio-entry timing, extraction spawn/order metadata, vision parameters, source-gated arrival resolver, both survivor outcomes, and Mission 7 activation delays.")

# Mission 7: source-authentic 22-target completion gate and objective regions.
assert runtime['region043']['sourceBounds'] == [10112, 2528, 10176, 2688]
assert runtime['rect046']['sourceBounds'] == [9824, 4448, 9920, 4576]
assert runtime['region043']['x1'] == 26496 and runtime['region043']['y1'] == 18912
assert runtime['rect046']['x1'] == 26208 and runtime['rect046']['y1'] == 20832
mission7 = source_units['mission_7']
assert mission7['event_api'] == 'TriggerRegisterTimerEventPeriodic'
assert mission7['condition_check_interval_seconds'] == 5
assert len(mission7['condition_unit_refs']) == 22
assert len(source_units['mission_7_targets']) == 22
assert all(a['rawcode'] == 'emtg' and a['owner_player_slot'] == 11 for a in source_units['mission_7_targets'])
assert [a['source_ref'] for a in source_units['mission_7_targets']] == mission7['condition_unit_refs']
assert mission7['xp_base'] == 9000 and mission7['xp_formula'] == '9000 + udg_ExpBoost'
assert mission7['destructibles_made_vulnerable'] == ['DTg5_1404', 'DTg5_1405']
assert mission7['followup_trigger'] == 'gg_trg_Mission_8'
assert runtime_units == source_units, 'Runtime Story unit catalog differs from source catalog'
print('Validated Mission 7 five-second polling, all 22 emtg source references and placements, XP formula, gate actions, follow-up trigger, and objective/ping regions.')

# Mission 8: six Parasite deaths, four UV-light pickups, and two build sites.
mission8 = source_units["mission_8"]
assert mission8["event_api"] == "TriggerRegisterUnitEvent(EVENT_UNIT_DEATH)"
assert len(mission8["registered_unit_refs"]) == 6
assert len(mission8["condition_unit_refs"]) == 6
assert len(source_units["mission_8_parasites"]) == 6
assert [u["source_ref"] for u in source_units["mission_8_parasites"]] == [
    "gg_unit_h003_0132", "gg_unit_h003_0134", "gg_unit_h003_0135",
    "gg_unit_h003_0136", "gg_unit_h003_0196", "gg_unit_h003_0197"
]
assert all(u["rawcode"] == "h003" and u["base_rawcode"] == "hpea" and u["owner_player_slot"] == 11 for u in source_units["mission_8_parasites"])
assert mission8["xp_base"] == 10000 and mission8["light_item_count"] == 4
assert mission8["light_item_rawcode"] == "I00K" and mission8["light_item_spawn_region"] == "gg_rct_Region_104"
assert source_units["mission_8_region_entry"]["event_region"] == "gg_rct_Region_104"
assert source_units["mission_8_region_entry"]["ping_regions"] == ["gg_rct_Region_068", "gg_rct_Region_067"]
lights = source_units["mission_8_lights"]
assert lights["spell_ability_rawcode"] == "A00Y"
assert lights["required_regions"] == ["gg_rct_Region_067", "gg_rct_Region_068"]
assert lights["light_unit_rawcode"] == "h00J"
assert lights["xp_base"] == 7000 and lights["destructibles_made_vulnerable"] == ["DTg7_1403"]
for key, source_bounds, browser_bounds in [
    ("region104", [8672, -6240, 8992, -5600], [25056, 10144, 25376, 10784]),
    ("region067", [13760, -928, 14656, 192], [30144, 15456, 31040, 16576]),
    ("region068", [12864, 1664, 13504, 2336], [29248, 18048, 29888, 18720]),
]:
    assert runtime[key]["sourceBounds"] == source_bounds
    assert [runtime[key]["x1"], runtime[key]["y1"], runtime[key]["x2"], runtime[key]["y2"]] == browser_bounds
assert runtime_units == source_units, "Runtime Story unit catalog differs from source catalog"
print("Validated Mission 8 six Parasite death events, all-dead predicate, four I00K pickups, Region_104 transition, A00Y/two-site h00J build condition, XP, gate, and three source regions.")
# Browser runtime: source Parasite roster, I00K pickup transition, two h00J build sites,
# and the delayed 10000/7000 XP progression are represented as a bounded adaptation.
assert "function sourceStorySpawnMission8()" in game
assert "const placements=SOURCE_STORY_UNITS.mission_8.condition_target_placements" in game
assert "sourceSpawn('e001',p.browser_position[0],p.browser_position[1])" in game
assert "z.rawcode='h003';z.r=14;z.sourceRef=p.source_ref;z.storyMission8Target=true" in game
assert "storyMission8Targets.length===6&&storyMission8Targets.every(z=>z.hp<=0)" in game
assert "for(let i=0;i<SOURCE_STORY_UNITS.mission_8.light_item_count;i++)loot.push" in game
assert "storyMission8EntryArmed=true" in game and "sourceStoryInside('region104')" in game
assert "o.sourceRawcode==='I00K'&&dist(player,o)<46" in game
assert "storyUVLightStructures.push({rawcode:'h00J'" in game
assert "sourceStoryInside('region067',o.x,o.y)" in game and "sourceStoryInside('region068',o.x,o.y)" in game
assert "SOURCE_STORY_UNITS.mission_8.xp_base+storyExpBoost" in game
assert "SOURCE_STORY_UNITS.mission_8_lights.xp_base+storyExpBoost" in game
assert "storyMission9Enabled=true;storyStage=13" in game
assert "||z.storyMission8Target" in game, "Active Parasite targets must survive dawn cleanup"
assert "sourceStoryMission8Update(dt);" in game
print("Validated Mission 8 browser runtime: six provisional Parasite actors, four UV items, Region_104 entry, two h00J build sites, XP, and Mission 9 unlock.")


# Mission 9: evolved infected death and Parasite Sludge return.
mission9 = source_units["mission_9"]
assert mission9["event_unit_ref"] == "gg_unit_h006_0137"
assert mission9["event_api"] == "TriggerRegisterUnitEvent(EVENT_UNIT_DEATH)"
assert mission9["xp_base"] == 14000 and mission9["xp_formula"] == "14000 + udg_ExpBoost"
assert mission9["followup_trigger"] == "gg_trg_Mission__9"
target = source_units["mission_9_target"]
assert target["rawcode"] == "h006" and target["base_rawcode"] == "hpea"
assert target["owner_player_slot"] == 11
assert target["source_position"] == [-2069.9, 9260.6]
assert target["browser_position"] == [14314.1, 25644.6]
sample = source_units["mission_9_sample_return"]
assert sample["event_region"] == "gg_rct_Rect_047"
assert sample["item_rawcode"] == "I00A"
assert sample["followup_trigger"] == "gg_trg_Mission___9"
assert "slots 1 through 6" in sample["condition"]
assert runtime["rect047"]["sourceBounds"] == [-5216, -6304, -4896, -6112]
assert [runtime["rect047"]["x1"], runtime["rect047"]["y1"], runtime["rect047"]["x2"], runtime["rect047"]["y2"]] == [11168, 10080, 11488, 10272]
assert runtime["region083"]["sourceBounds"] == [-3040, 9248, -2816, 9888]
assert [runtime["region083"]["x1"], runtime["region083"]["y1"], runtime["region083"]["x2"], runtime["region083"]["y2"]] == [13344, 25632, 13568, 26272]
assert runtime_units == source_units, "Runtime Story unit catalog differs from source catalog"
print("Validated Mission 9 h006 death event, exact target placement/object data, 14000 XP formula, I00A six-slot inventory condition, sample return region, and source geometry.")

# Mission 9 cure handoff and Mission 10 timer expiry.
cure = source_units["mission_9_cure_handoff"]
assert cure["item"]["rawcode"] == "I00D" and cure["item"]["base_rawcode"] == "ratc"
assert cure["condition"].endswith("slots 1 through 6.")
assert cure["cure_timer_seconds"] == 300 and cure["time_of_day"] == 18
assert cure["robert_destination_region"] == "gg_rct_Region_050"
assert cure["gate_closed"] == "DTg3_2747" and cure["next_trigger"] == "gg_trg_Mission_10"
mission10 = source_units["mission_10"]
assert mission10["event_api"] == "TriggerRegisterTimerExpireEventBJ"
assert mission10["event_timer"] == "udg_CureTimer"
assert mission10["zombie_spawn"] == {"rawcode":"nzom","owner_player_slot":11,"count":12,"region":"gg_rct_Region_052","invulnerable":True,"attack_target":"DTg3_2747"}
assert mission10["destroyed_unit_rawcodes"] == ["h002","h00A","h00B","h008","o000"]
assert mission10["dummy_units"]["rawcode"] == "h007" and mission10["dummy_units"]["count"] == 3
assert mission10["followup_trigger"] == "gg_trg_Untitled_Trigger_003"
for key, source_bounds, browser_bounds in [
    ("region050",[-5152,-5216,-4992,-5056],[11232,11168,11392,11328]),
    ("region051",[-5472,-4928,-5184,-4672],[10912,11456,11200,11712]),
    ("region052",[-5312,-5952,-4896,-5632],[11072,10432,11488,10752]),
    ("region053",[-5408,-4064,-5184,-3840],[10976,12320,11200,12544]),
    ("region055",[64,14976,928,15328],[16448,31360,17312,31712]),
    ("region056",[14400,9792,14784,9984],[30784,26176,31168,26368]),
    ("region057",[14336,12160,14816,12576],[30720,28544,31200,28960]),
    ("region103",[-13792,-14208,-13440,-13888],[2592,2176,2944,2496]),
]:
    assert runtime[key]["sourceBounds"] == source_bounds
    assert [runtime[key]["x1"],runtime[key]["y1"],runtime[key]["x2"],runtime[key]["y2"]] == browser_bounds
assert runtime_units == source_units, "Runtime Story unit catalog differs from source catalog"
print("Validated I00D six-slot cure handoff, 300-second cure timer, Mission 10 timer-expiry branches and source unit/gate actions, and eight source regions.")

# Post-Mission 10 story ending and player choice.
ending = source_units["story_ending"]
assert [t["trigger"] for t in ending["source_triggers"]] == ["gg_trg_Untitled_Trigger_003","gg_trg_Untitled_Trigger_004","gg_trg_Selection"]
assert ending["source_triggers"][0]["initial_state"] == "disabled"
assert ending["source_triggers"][0]["source_gate"]["rawcode"] == "LTe1"
assert ending["source_triggers"][1]["xp"]["base"] if "xp" in ending["source_triggers"][1] else ending["xp"]["base"] == 30000
assert ending["xp"]["base"] == 30000 and ending["xp"]["eligible_owner"] == "not Player(11)"
assert ending["ending_text"]["TRIGSTR_939"] == "Would You Like to Go Back To The City?"
assert ending["ending_text"]["TRIGSTR_940"] == "Yes" and ending["ending_text"]["TRIGSTR_941"] == "No"
selection = ending["source_triggers"][2]["actions"]
assert "Move every hero unit in playable map to center of Region_055" in selection["yes"]
assert selection["no"][-1] == "No additional action"
assert runtime["region055"]["source"] == "gg_rct_Region_055"
assert runtime["region056"]["source"] == "gg_rct_Region_056"
assert runtime["region057"]["source"] == "gg_rct_Region_057"
assert runtime_units == source_units, "Runtime Story unit catalog differs from source catalog"
print("Validated post-Mission 10 hero transition, end briefing, exact ending strings, XP award scope, and Yes/No dialog branches.")


# Story support audit: mode entry, mission-linked waves/barriers, and world traversal.
support = source_units["campaign_support"]
entry = support["story_mode_entry"]
assert entry["selected_button_variable"] == "udg_Story"
assert entry["mission_intro_trigger"]["trigger"] == "gg_trg_Mission_1"
assert "ConditionalTriggerExecute from the Story branch" in entry["mission_intro_trigger"]["event_registration"]
assert [r["key"] for r in regions["regions"]][-25:] == [
    "elevator1","elevator2","elevator3","sewageStart","sewageEnter",
    "sewerEntryA","sewerEntryB","sewerSpawnA","sewerSpawnB","sewerSpawnC","sewerExit",
    "region085","region086","region087","region088","region094","region095","region096","region097",
    "zombiesSpawn1","church","streetCorner","zombieSpawn2","inBuilding","zombieSpawn3"
]
for record in regions["regions"][-25:]:
    key = record["key"]
    assert key in runtime and runtime[key]["source"] == record["jass_id"]
    assert runtime[key]["sourceBounds"] == record["source_bounds"]
    assert [runtime[key]["x1"],runtime[key]["y1"],runtime[key]["x2"],runtime[key]["y2"]] == record["browser_bounds"]
waves = {w["trigger"]:w for w in support["campaign_wave_triggers"]}
assert set(waves) == {"gg_trg_Lvl_2","gg_trg_Lvl_3","gg_trg_Lvl_4"}
assert [g["rawcode"] for g in waves["gg_trg_Lvl_2"]["spawn_groups"]] == ["nzom","uabo","ugho","nzom","ugho","ugho"]
assert [g["rawcode"] for g in waves["gg_trg_Lvl_3"]["spawn_groups"]] == ["uabo","u004","e001","u004","uabo","ugho"]
assert [g["rawcode"] for g in waves["gg_trg_Lvl_4"]["spawn_groups"]] == ["u000","u000","e001","e001","u004","uabo"]
assert all(w["initial_state"] == "disabled" and w["event"] == "Periodic timer every 60 seconds" for w in waves.values())
assert [b["disabled_by"] for b in support["progression_barriers"]] == [
    "Mission 3 success (Trig_Mission_3_Actions).",
    "Mission 7 success (Trig_Mission_7_Actions).",
    "Mission 8 UV-light success (Trig_Mission_8New_Actions)."
]
assert [b["event_regions"] for b in support["progression_barriers"]] == [
    ["gg_rct_Region_085","gg_rct_Region_086","gg_rct_Region_087"],
    ["gg_rct_Region_095","gg_rct_Region_096"],
    ["gg_rct_Region_083"]
]
assert all(b["condition"] == "Entering unit is a hero." for b in support["progression_barriers"])
assert [b["action"] for b in support["progression_barriers"]] == [
    "Move entering hero to the center of gg_rct_Region_088.",
    "Move entering hero to the center of gg_rct_Region_097.",
    "Move entering hero to the center of gg_rct_Region_094."
]
assert "function sourceStoryApplyBarrier(dt)" in game
assert "storyPreventCopyDisabled=false,storyPreventCopy2Disabled=false,storyBarrierCooldown=0" in game
assert "{enabled:!storyPreventDisabled,regions:['region085','region086','region087'],destination:'region088'}" in game
assert "{enabled:!storyPreventCopyDisabled,regions:['region095','region096'],destination:'region097'}" in game
assert "{enabled:!storyPreventCopy2Disabled,regions:['region083'],destination:'region094'}" in game
assert "if(sourceStoryApplyBarrier(dt))return" in game
assert "storyBarrierCooldown=0.75" in game
assert "function sourceSewerTransition()" in game
assert "sourceStoryInside('sewerEntryA')||sourceStoryInside('sewerEntryB')" in game
assert "const r=SOURCE_STORY_REGIONS.sewageEnter" in game
assert "const r=SOURCE_STORY_REGIONS.region043" in game
assert "sourceSewerTransition();" in game
assert "player.vehicle.x=player.x;player.vehicle.y=player.y" in game
assert runtime["sewerEntryA"]["sourceBounds"] == [10272,2752,10336,2848]
assert runtime["sewerEntryB"]["sourceBounds"] == [10272,2336,10336,2400]
assert runtime["sewageEnter"]["sourceBounds"] == [13280,6208,13568,6464]
assert runtime["sewerExit"]["sourceBounds"] == [13408,6656,13632,6848]
assert runtime["region043"]["sourceBounds"] == [10112,2528,10176,2688]

assert support["sewer_system"]["periodic_spawns"]["interval_seconds"] == 60
assert sum(g["count"] for g in support["sewer_system"]["periodic_spawns"]["spawn_groups"]) == 15
assert len(support["elevators"]) == 3
assert support["global_ui_trigger"]["classification"].startswith("Global UI")
assert runtime_units == source_units, "Runtime Story unit catalog differs from source catalog"
print("Validated Story-mode entry caller, three campaign night-wave tiers, three progression barriers, 25 support regions, sewer transit/spawn controls, elevators, and Story multiboard scope.")


expected_source_lines = {
    "elevator1":3205,"elevator2":3206,"elevator3":3207,
    "sewageStart":3232,"sewageEnter":3233,"sewerEntryA":3234,"sewerEntryB":3235,
    "sewerSpawnA":3236,"sewerSpawnB":3237,"sewerSpawnC":3238,"sewerExit":3239,
    "region085":3281,"region086":3282,"region087":3283,"region088":3284,
    "region094":3290,"region095":3291,"region096":3292,"region097":3293,
    "zombiesSpawn1":3200,"church":3203,"streetCorner":3202,"zombieSpawn2":3201,
    "inBuilding":3215,"zombieSpawn3":3216
}
for record in regions["regions"][-25:]:
    assert record["jass_line"] == expected_source_lines[record["key"]], f"Source line mismatch for {record['key']}"


# Campaign night-wave object data and difficulty multiplier audit.
support = source_units["campaign_support"]
difficulty = support["difficulty_selector"]
assert [(m["name"],m["mode_x"],m["exp_boost"]) for m in difficulty["modes"]] == [
    ("Easy",1,0),("Medium",1,500),("Hard",2,2000),("Legendary",2,4000)
]
profiles = {p["rawcode"]:p for p in support["campaign_wave_unit_profiles"]}
assert set(profiles) == {"nzom","uabo","ugho","u000","u004","e001"}
assert profiles["nzom"]["fields"]["hit_points"] == 350
assert profiles["nzom"]["fields"]["movement_speed"] == 350
assert profiles["nzom"]["fields"]["attack_1_damage_base"] == 25
assert profiles["u000"]["base_rawcode"] == "uabo"
assert (profiles["u000"]["fields"]["hit_points"],profiles["u000"]["fields"]["movement_speed"],profiles["u000"]["fields"]["attack_1_damage_base"]) == (750,300,100)
assert profiles["u004"]["base_rawcode"] == "ugho"
assert (profiles["u004"]["fields"]["hit_points"],profiles["u004"]["fields"]["movement_speed"],profiles["u004"]["fields"]["attack_1_damage_base"],profiles["u004"]["fields"]["model_scale"]) == (900,400,70,2.0)
assert profiles["e001"]["base_rawcode"] == "emtg"
assert (profiles["e001"]["fields"]["hit_points"],profiles["e001"]["fields"]["movement_speed"],profiles["e001"]["fields"]["attack_1_damage_base"]) == (2000,300,150)
assert profiles["uabo"]["resolution_status"] == "map-local-appearance-overrides; inherited-combat-fields-unresolved"
assert profiles["ugho"]["resolution_status"] == "map-local-name-override; inherited-combat-fields-unresolved"
counts = {x["trigger"]:x["counts_by_difficulty"] for x in support["wave_count_calculations"]["tiers"]}
assert counts["gg_trg_Lvl_2"] == {"Easy":30,"Medium":30,"Hard":60,"Legendary":60}
assert counts["gg_trg_Lvl_3"] == {"Easy":66,"Medium":66,"Hard":66,"Legendary":66}
assert counts["gg_trg_Lvl_4"] == {"Easy":40,"Medium":40,"Hard":50,"Legendary":50}


# Inherited base-unit object overrides and source jump ability linkage.
base_profiles = {p["rawcode"]: p for p in support["campaign_wave_unit_profiles"]}
assert base_profiles["uabo"]["table"] == "original"
assert base_profiles["uabo"]["map_local_modifications"] == {
    "unam": "Infected Human",
    "umdl": "units\\critters\\VillagerMan\\VillagerMan.mdl"
}
assert base_profiles["uabo"]["resolution_status"] == "map-local-appearance-overrides; inherited-combat-fields-unresolved"
assert base_profiles["ugho"]["table"] == "original"
assert base_profiles["ugho"]["map_local_modifications"] == {"unam": "Infected Human"}
assert base_profiles["ugho"]["resolution_status"] == "map-local-name-override; inherited-combat-fields-unresolved"
assert base_profiles["u000"]["base_rawcode"] == "uabo"
assert base_profiles["u004"]["base_rawcode"] == "ugho"
assert not ({"hit_points","movement_speed","attack_1_damage_base"} & set(base_profiles["uabo"]["fields"]))
assert not ({"hit_points","movement_speed","attack_1_damage_base"} & set(base_profiles["ugho"]["fields"]))
jump = support["jump_ability_system"]
assert jump["ability"]["rawcode"] == "AEbl"
assert jump["ability"]["map_local_modifications"] == {"asat": ""}
assert jump["assigned_unit_rawcodes"] == ["u003","u004","u006"]
assert jump["spell_event_trigger"]["accepted_ability_rawcodes"] == ["AEbl","A00I","AHfs"]
assert jump["ae_bl_branch"]["jump_parameters"]["speed_units_per_0_02_second"] == 11
assert jump["ae_bl_branch"]["jump_parameters"]["jump_height_multiplier_of_distance"] == 0.4
assert jump["ae_bl_branch"]["jump_parameters"]["collusion_flag"] is False
assert jump["ae_bl_branch"]["movement_system"]["tick_interval_seconds"] == 0.02
assert jump["periodic_infected_link"]["interval_seconds"] == 25
assert jump["periodic_infected_link"]["order"] == "blink"
assert "inferred" in jump["periodic_infected_link"]["source_status"]
assert runtime_units == source_units, "Runtime Story unit catalog differs from source catalog"
print("Validated uabo/ugho map-local overrides, unresolved inherited fields, AEbl jump-system parameters, and the inferred 25-second order-to-spell link.")


# Version-qualified external reference baselines for inherited Warcraft units.
base_context = support["base_game_reference_context"]
assert base_context["source_map_info"] == {
    "file_format_version": 25,
    "editor_version": 1069,
    "map_save_count": 6059,
    "format_family": "The Frozen Throne",
    "game_version_fields_present": False,
    "interpretation": "W3I format 25 predates the format-28 game-version fields. This identifies the TFT map format but does not pin the exact Warcraft III client patch or base MPQ build."
}
external = {p["rawcode"]: p for p in base_context["profiles"]}
assert set(external) == {"uabo","ugho"}
assert external["uabo"]["reference_baseline"]["hit_points"] == 1175
assert external["uabo"]["reference_baseline"]["movement_speed"] == 270
assert external["uabo"]["reference_baseline"]["attack_damage_average"] == 36
assert external["uabo"]["reference_baseline"]["attack_cooldown_seconds"] == 1.9
assert external["ugho"]["reference_baseline"]["hit_points"] == 340
assert external["ugho"]["reference_baseline"]["movement_speed"] == 270
assert external["ugho"]["reference_baseline"]["attack_damage_average"] == 13
assert external["ugho"]["reference_baseline"]["attack_cooldown_seconds"] == 1.3
assert all(p["status"] == "external-reference-baseline; not verified against the exact map runtime MPQ" for p in external.values())
assert "not treated as map-extracted" in base_context["use_policy"]
assert runtime_units == source_units, "Runtime Story unit catalog differs from source catalog"
print("Validated TFT-format metadata and externally sourced, explicitly unverified Abomination/Ghoul base-reference profiles.")


# Source Story night-wave scheduler and time-of-day parity.
night_base = support["night_base_trigger"]
assert night_base["trigger"] == "gg_trg_Night" and night_base["initial_state"] == "enabled"
assert night_base["timer_interval_seconds"] == 60
assert night_base["time_condition"] == "GetTimeOfDay() >= 18.00 or GetTimeOfDay() <= 6.00"
assert [g["rawcode"] for g in night_base["spawn_groups"]] == ["nzom"] * 6
assert all(g["count"] == "6 * udg_ModeX" for g in night_base["spawn_groups"])
assert night_base["group_delays_after_spawn_seconds"] == [1,1,0,1,1,5]
assert support["campaign_wave_scheduler"]["timer_interval_seconds"] == 60
assert [x["tier"] for x in support["campaign_wave_scheduler"]["progression"]] == [0,2,3,4]
wave_delays = {w["trigger"]: w["group_delays_after_spawn_seconds"] for w in support["campaign_wave_triggers"]}
assert wave_delays["gg_trg_Lvl_2"] == [1,1,1,1,1,0]
assert wave_delays["gg_trg_Lvl_3"] == [1,1,1,1,1,0]
assert wave_delays["gg_trg_Lvl_4"] == [1,1,1,1,1,1]
assert all(w["timer_interval_seconds"] == 60 for w in support["campaign_wave_triggers"])
assert "function sourceTimeOfDayMinutes()" in game
assert "return minutes>=1080||minutes<=360" in game
assert "function sourceStorySetCampaignWaveTier(tier)" in game
assert "function queueStoryCampaignWave(tier)" in game
assert "function spawnNextStoryCampaignWaveGroup()" in game
assert "sourceStorySetCampaignWaveTier(2)" in game
assert "storyCampaignWaveTier>=2" in game
assert "sourceSurvivalSpawnGroup(group.rawcode,group.count,group.x,group.y,34)" in game
assert "const SURVIVAL_FALLBACK={uabo:{hp:1175,speed:270,attack:36},ugho:{hp:340,speed:270,attack:13}}" in game
assert "sourceAttackReferenceAverage:exact?null:st.attack" in game
assert "provisionalStats:!exact" in game

def _game_minutes(start_hour, elapsed_seconds):
    return int(start_hour * 60 + elapsed_seconds * 4.8) % 1440

def _night_at(minutes):
    return minutes >= 18 * 60 or minutes <= 6 * 60

assert not _night_at(_game_minutes(8, 0))       # Story starts at 08:00.
assert _night_at(_game_minutes(8, 125))         # Story reaches 18:00.
assert _night_at(_game_minutes(8, 275))         # 06:00 boundary is inclusive in source condition.
assert not _night_at(_game_minutes(8, 276))     # Daylight resumes after 06:00.
assert _night_at(_game_minutes(6, 0))           # Non-Story start is 06:00.
assert _night_at(_game_minutes(6, 150))         # Non-Story reaches 18:00.
assert runtime_units == source_units, "Runtime Story unit catalog differs from source catalog"
print("Validated Story 08:00 clock, source 18:00–06:00 night window, initial Night trigger, Mission 3 transition to Lvl_2, 60-second tier timer, and six-group campaign wave queue.")

# Mission 7 source roster: distinguish its 22 all-dead gate references from every
# additional emtg created by CreateUnitsForPlayer11.
mission7 = source_units["mission_7"]
assert mission7["source_unit_placements_lines"] == [2931, 2966]
assert mission7["source_function_lines"] == [2925, 3146]
assert mission7["total_emtg_created_in_function"] == 38
targets7 = mission7["condition_target_placements"]
extras7 = mission7["additional_unreferenced_placements"]
assert len(targets7) == 22 and len(extras7) == 16
assert [item["source_ref"] for item in targets7] == mission7["condition_unit_refs"]
assert all(item["rawcode"] == "emtg" and item["owner_player_slot"] == 11 for item in targets7 + extras7)
assert all(item["source_ref"] is None for item in extras7)
jass_lines = (ROOT / "war3map.j").read_text(encoding="utf-8").splitlines()
jass_start = next(i for i, line in enumerate(jass_lines) if "function CreateUnitsForPlayer11 takes" in line)
jass_end = next(i for i in range(jass_start + 1, len(jass_lines)) if jass_lines[i].strip() == "endfunction")
jass_function = jass_lines[jass_start:jass_end + 1]
assert "local player p=Player(11)" in jass_function
pattern7 = re.compile(r"set (gg_unit_emtg_\d+|u)=CreateUnit\(p,'emtg',(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)\)")
parsed7 = []
for offset, line in enumerate(jass_function, start=jass_start + 1):
    match = pattern7.search(line)
    if match:
        x, y, facing = map(float, match.groups()[1:])
        parsed7.append({"source_ref": None if match.group(1) == "u" else match.group(1), "source_position": [x, y], "browser_position": [round(x + 16384, 1), round(y + 16384, 1)], "facing_degrees": facing, "source_line": offset})
assert len(parsed7) == 38
parsed_by_ref7 = {item["source_ref"]: item for item in parsed7 if item["source_ref"] is not None}
parsed_extras7 = [item for item in parsed7 if item["source_ref"] is None]
assert set(parsed_by_ref7) == set(mission7["condition_unit_refs"])
for expected in targets7:
    actual = parsed_by_ref7[expected["source_ref"]]
    assert actual == {key: expected[key] for key in ("source_ref", "source_position", "browser_position", "facing_degrees", "source_line")}
for actual, expected in zip(parsed_extras7, extras7):
    assert actual == {key: expected[key] for key in ("source_ref", "source_position", "browser_position", "facing_degrees", "source_line")}
print("Validated all 38 Player(11) emtg placements: 22 Mission 7 gate targets plus 16 additional unreferenced units.")

# Mission 8/9 named infected positions are parsed from the same Player(11) creation function.
pattern89 = re.compile(r"set (gg_unit_h003_\d+|gg_unit_h006_\d+)=CreateUnit\(p,'(h003|h006)',(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)\)")
parsed89 = []
for offset, line in enumerate(jass_function, start=jass_start + 1):
    match = pattern89.search(line)
    if match:
        x, y, facing = map(float, match.groups()[2:])
        parsed89.append({"source_ref": match.group(1), "rawcode": match.group(2), "owner_player_slot": 11, "source_position": [x, y], "browser_position": [round(x + 16384, 1), round(y + 16384, 1)], "facing_degrees": facing, "source_line": offset})
assert len(parsed89) == 7
parsed89_by_ref = {item["source_ref"]: item for item in parsed89}
mission8 = source_units["mission_8"]
mission9 = source_units["mission_9"]
assert mission8["source_unit_placements_lines"] == [2969, 3012]
assert mission9["source_unit_placements_lines"] == [2973, 2973]
assert len(mission8["condition_target_placements"]) == 6
assert set(parsed89_by_ref) == set(mission8["condition_unit_refs"] + [mission9["event_unit_ref"]])
for expected in mission8["condition_target_placements"] + [mission9["event_target_placement"]]:
    actual = parsed89_by_ref[expected["source_ref"]]
    assert actual == {key: expected[key] for key in ("source_ref", "rawcode", "owner_player_slot", "source_position", "browser_position", "facing_degrees", "source_line")}
assert all(item["rawcode"] == "h003" for item in mission8["condition_target_placements"])
assert mission9["event_target_placement"]["rawcode"] == "h006"
print("Validated six Mission 8 h003 placements and the Mission 9 h006 placement against JASS.")

# Cross-check the late-campaign catalog against the original JASS trigger bodies.
def source_function(name):
    marker = f"function {name} takes"
    start = next(i for i, line in enumerate(jass_lines) if line.startswith(marker))
    end = next(i for i in range(start + 1, len(jass_lines)) if jass_lines[i].strip() == "endfunction")
    return "\n".join(jass_lines[start:end + 1])

mission7_condition_jass = source_function("Trig_Mission_7_Func037C")
mission7_jass_refs = re.findall(r"GetUnitStateSwap\(UNIT_STATE_LIFE,(gg_unit_emtg_\d+)\)==0\.00", mission7_condition_jass)
assert mission7_jass_refs == mission7["condition_unit_refs"], "Mission 7 all-dead JASS predicate differs from the 22-handle catalog"
mission8_condition_jass = source_function("Trig_Mission_8_Conditions")
mission8_jass_refs = re.findall(r"GetUnitStateSwap\(UNIT_STATE_LIFE,(gg_unit_h003_\d+)\)==0\.00", mission8_condition_jass)
assert mission8_jass_refs == mission8["condition_unit_refs"], "Mission 8 all-dead JASS predicate differs from the six-handle catalog"
mission8_lights_condition_jass = source_function("Trig_Mission_8New_Conditions")
assert "GetSpellAbilityId()=='A00Y'" in mission8_lights_condition_jass
assert "CountUnitsInGroup(GetUnitsInRectMatching(gg_rct_Region_067" in source_function("Trig_Mission_8New_Func034C")
assert "CountUnitsInGroup(GetUnitsInRectMatching(gg_rct_Region_068" in source_function("Trig_Mission_8New_Func034C")
mission8_lights_actions_jass = source_function("Trig_Mission_8New_Actions")
assert "AddHeroXPSwapped((7000+udg_ExpBoost)" in source_function("Trig_Mission_8New_Func015002")
assert "SetDestructableInvulnerableBJ(gg_dest_DTg7_1403,false)" in mission8_lights_actions_jass
assert "GetRectCenter(gg_rct_Region_083)" in mission8_lights_actions_jass
mission9_init_jass = source_function("InitTrig_Mission_9")
assert "TriggerRegisterUnitEvent(gg_trg_Mission_9,gg_unit_h006_0137,EVENT_UNIT_DEATH)" in mission9_init_jass
sample_condition_jass = source_function("Trig_Mission__9_Func013C")
sample_jass_slots = re.findall(r"GetItemTypeId\(UnitItemInSlotBJ\(GetEnteringUnit\(\),(\d+)\)\)=='I00A'", sample_condition_jass)
assert sample_jass_slots == ["1", "2", "3", "4", "5", "6"]
assert "RemoveItem(GetItemOfTypeFromUnitBJ(GetEnteringUnit(),'I00A'))" in source_function("Trig_Mission__9_Actions")
cure_condition_jass = source_function("Trig_Mission___9_Func024C")
cure_jass_slots = re.findall(r"GetItemTypeId\(UnitItemInSlotBJ\(GetEnteringUnit\(\),(\d+)\)\)=='I00D'", cure_condition_jass)
assert cure_jass_slots == ["1", "2", "3", "4", "5", "6"]
cure_actions_jass = source_function("Trig_Mission___9_Actions")
assert "StartTimerBJ(udg_CureTimer,false,300.00)" in cure_actions_jass
assert "SetTimeOfDay(18.00)" in cure_actions_jass
assert "SetUnitPositionLocFacingBJ(gg_unit_nenf_0009,udg_Point2,90.00)" in cure_actions_jass
assert "ModifyGateBJ(bj_GATEOPERATION_CLOSE,gg_dest_DTg3_2747)" in cure_actions_jass
mission10_condition_jass = source_function("Trig_Mission_10_Func002C")
assert "GetUnitStateSwap(UNIT_STATE_LIFE,gg_unit_nenf_0009)>0.00" in mission10_condition_jass
mission10_init_jass = source_function("InitTrig_Mission_10")
assert "TriggerRegisterTimerExpireEventBJ(gg_trg_Mission_10,udg_CureTimer)" in mission10_init_jass
mission10_actions_jass = source_function("Trig_Mission_10_Actions")
assert "SetUnitInvulnerable(GetEnumUnit(),true)" in source_function("Trig_Mission_10_Func002Func009002")
for required in [
    "CreateNUnitsAtLoc(12,'nzom',Player(11)",
    "ModifyGateBJ(bj_GATEOPERATION_CLOSE,gg_dest_DTg3_2747)",
    "CreateNUnitsAtLoc(1,'h007',Player(8)",
    "ModifyGateBJ(bj_GATEOPERATION_DESTROY,gg_dest_DTg3_2747)",
    "EnableTrigger(gg_trg_Untitled_Trigger_003)",
    "CustomDefeatBJ(Player(0),\"TRIGSTR_782\")",
    "CustomDefeatBJ(Player(7),\"TRIGSTR_789\")",
]:
    assert required in mission10_actions_jass, f"Mission 10 JASS action missing: {required}"
print("Cross-checked Mission 7–10 death predicates, UV-light build condition, sample inventory slots, cure timer, and both Mission 10 branches against original JASS.")

# Mission 7 now instantiates the complete source emtg roster and tracks only the
# 22 named handles used by the original five-second completion predicate.
assert mission7["total_emtg_created_in_function"] == 38
assert len(mission7["condition_target_placements"]) == 22
assert len(mission7["additional_unreferenced_placements"]) == 16
assert "function sourceStorySpawnMission7()" in game
assert "if(targets.length!==22||extras.length!==16)" in game
assert "sourceSpawn('e001',placement.browser_position[0],placement.browser_position[1])" in game
assert "storyMission7Targets.every(z=>z.hp<=0)" in game
assert "storyMission7PollTimer=5" in game
assert "||z.storyMission7Target" in game, "Dawn cleanup must not silently erase active named Mission 7 targets"
assert "storyMission8Enabled=true;storyStage=11" in game
assert "sourceStorySetCampaignWaveTier(3)" in game
print("Validated Mission 7 runtime deployment: 38 source placements, 22 tracked handles, five-second all-dead polling, target survival through dawn cleanup, XP/mission progression.")

assert "if(!state||storyMission7Started)return" in game
assert "storyMission7Started=true;\n storyMission7Enabled=true;" in game


# Mission 9 browser conversion: source item drops, independent six-slot checks, and cure timer.
mission9 = source_units["mission_9"]
assert mission9["event_unit_ref"] == "gg_unit_h006_0137"
assert mission9["event_target_placement"]["rawcode"] == "h006"
assert mission9["event_target_placement"]["browser_position"] == [14314.1, 25644.6]
assert mission9["xp_base"] == 14000
assert mission9["objective_region"] == "gg_rct_Rect_047"
assert "function sourceStorySpawnMission9()" in game
assert "z.rawcode='h006'" in game
assert "storyMission9Target.hp<=0&&!storyMission9SludgeDropped" in game
assert "sourceRawcode:'I00A'" in game
assert "storyMission9Destructible={x:14944,y:25376,destroyed:false}" in game
assert "sourceRawcode:'I00D'" in game
assert "storyMission9Inventory.length>=6" in game
assert "sourceStoryMission9InventoryHas('I00A')" in game
assert "sourceStoryMission9InventoryHas('I00D')" in game
assert "storyMission9SludgeReturned&&!storyMission9DnaReturned" in game
assert "storyMission9XpAwarded=true" in game
assert "storyMission9DeathTimer=10.3" in game
assert "SOURCE_STORY_UNITS.mission_9.xp_base+storyExpBoost" in game
assert "storyMission9CureTimer=10.3" in game
assert "storyMission9CureRemaining=300" in game
assert "storyMission10Unlocked=true;storyMission10Phase=1;storyMission10Timer=0;storyStage=15" in game
assert "sourceStoryMission9Update(dt);" in game
assert "CURE TIMER · '+Math.ceil(storyMission9CureRemaining)" in game
print("Validated Mission 9 browser sequence: h006 death -> I00A, DTes destruction -> I00D, independent six-slot sample checks at Rect_047, 10.3-second source transition, 300-second cure, and Mission 10 unlock.")


# Mission 10 cure-expiry conversion: preserve the source alive/dead branch and
# explicitly record source-confirmed placements without claiming unsupported
# Warcraft camera, dialogue, unit combat, or follow-up-trigger simulation.
mission10 = source_units["mission_10"]
assert mission10["event_api"] == "TriggerRegisterTimerExpireEventBJ"
assert mission10["event_timer"] == "udg_CureTimer"
assert "Robert nenf_0009 has UNIT_STATE_LIFE > 0.00" in mission10["condition"]
assert mission10["zombie_spawn"] == {
    "rawcode": "nzom", "owner_player_slot": 11, "count": 12,
    "region": "gg_rct_Region_052", "invulnerable": True,
    "attack_target": "DTg3_2747"
}
assert mission10["destroyed_unit_rawcodes"] == ["h002", "h00A", "h00B", "h008", "o000"]
assert mission10["player_unit_relocation"]["owner_player_slots"] == list(range(8))
assert mission10["player_unit_relocation"]["destination_region"] == "gg_rct_Region_103"
assert mission10["other_unit_relocation"]["rawcode"] == "N000"
assert mission10["other_unit_relocation"]["destination_region"] == "gg_rct_Region_053"
assert mission10["robert"]["destination_region"] == "gg_rct_Region_052"
assert mission10["gates_closed"] == ["DTg3_2747", "DTg5_0001"]
assert mission10["gate_destroyed"] == "DTg3_2747"
assert mission10["dummy_units"]["rawcode"] == "h007"
assert mission10["dummy_units"]["regions"] == ["gg_rct_Region_050", "gg_rct_Region_052", "gg_rct_Region_051"]
assert mission10["followup_trigger"] == "gg_trg_Untitled_Trigger_003"
assert mission10["followup_ping_region"] == "gg_rct_Region_055"
assert mission10["followup_ping_seconds"] == 20
assert "storyMission10Phase=1;storyMission10Timer=0;storyStage=15" in game
assert "function sourceStoryMission10Update(dt)" in game
assert "storyMission10Failure=true;storyMission10Phase=3" in game
assert "storyMission10ZombieRecords=Array.from({length:12}" in game
assert "storyMission10DummyRecords=[region050,region052,region051]" in game
assert "storyMission10Followup={trigger:'gg_trg_Untitled_Trigger_003'" in game
assert "sourceStoryMission10Update(dt);" in game
assert "Final sequence staged · source cinematic pending" in game
assert "rendered:false" in game
print("Validated Mission 10 timer-expiry branch, 12 invulnerable zombie source placements, player/Robert/N000 relocation targets, gate operations, three h007 dummy placements, and explicitly unimplemented cinematic/follow-up behavior.")


# Post-Mission 10 hero-entry trigger (gg_trg_Untitled_Trigger_003).
post_mission_10 = next(t for t in source_units["story_ending"]["source_triggers"] if t["trigger"] == "gg_trg_Untitled_Trigger_003")
assert post_mission_10["trigger"] == "gg_trg_Untitled_Trigger_003"
assert post_mission_10["initial_state"] == "disabled"
assert post_mission_10["event"] == "Any unit enters Region_055"
assert post_mission_10["condition"] == "Entering unit is a hero"
assert "Move entering hero to center of Region_056" in post_mission_10["actions"]
assert "Camera_009" in post_mission_10["actions"][1]
assert "LTe1_2280" in post_mission_10["actions"][2]
assert "Wait 2 seconds" in post_mission_10["actions"][3]
assert "Region_057" in post_mission_10["actions"][4]
assert "sourceStoryMission10FollowupUpdate(dt)" in game
assert "heroEntryRegion:'gg_rct_Region_055'" in game
assert "teleportRegion:'gg_rct_Region_056'" in game
assert "moveOrderRegion:'gg_rct_Region_057'" in game
assert "enableTimer:58.3" in game
assert "f.timer=2;f.heroEntered=true;f.teleported=true" in game
assert "f.phase=2;f.moveOrderIssued=true;f.completed=true" in game
print("Validated the disabled hero-entry trigger, Region_055 entry, Region_056 teleport, Camera_009/gate-open references, 2-second wait, and Region_057 move order.")


# Post-Mission 10 ending trigger and Player(0) selection dialog.
ending_triggers = source_units["story_ending"]["source_triggers"]
ending_success = next(t for t in ending_triggers if t["trigger"] == "gg_trg_Untitled_Trigger_004")
ending_choice = next(t for t in ending_triggers if t["trigger"] == "gg_trg_Selection")
assert ending_success["event"] == "Any unit enters Region_057"
assert ending_success["condition"] == "Entering unit is a hero"
assert ending_success["actions"][0] == "Disable this trigger"
assert any("30000 + udg_ExpBoost" in action for action in ending_success["actions"])
assert ending_success["actions"][-1] == "Destroy this trigger"
assert ending_choice["event"] == "Dialog button clicked on udg_End"
assert ending_choice["actions"]["yes"][1] == "Disable gg_trg_Untitled_Trigger_003"
assert "storyMission10EndingPhase=1;storyMission10EndingTimer=5.3" in game
assert "SOURCE_STORY_UNITS.story_ending.xp.base+storyExpBoost" in game
assert "TRIGSTR_801 · ROBERT NEVILLE IS A HERO" in game
assert "TRIGSTR_802 · AND THIS IS HIS LEGEND" in game
assert "TRIGSTR_803 · STORY MODE COMPLETE" in game
assert "sourceStoryMission10ChooseEnding(k==='y'?'yes':'no')" in game
assert "storyMission10Followup.heroReturnRegion='gg_rct_Region_055'" in game
print("Validated Mission 10 final hero-entry success, 30,000+boost XP award, closing text sequence, and Player(0) Yes/No ending branches.")
