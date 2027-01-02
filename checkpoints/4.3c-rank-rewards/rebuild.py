from pathlib import Path
import hashlib,json,re,gzip,base64,tempfile,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
source=ROOT/'I_Am_Legend_Rank_Supply.html';out=ROOT/'I_Am_Legend_Rank_Rewards.html'
if not source.exists():subprocess.run(['python3',str(HERE.parent/'4.3c-rank-supply/rebuild.py')],check=True)
assert hashlib.sha256(source.read_bytes()).hexdigest()=='9e0d7a3d255bccf89f324702aa076b11dd3a5e8aafcd3b1461f6fe57ec6d78e5'
s=source.read_text();archive_text=re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1];archive=json.loads(gzip.decompress(base64.b64decode(archive_text)));assert len(archive)==444
raw=base64.b64decode(archive['conversion/raw/block_003.bin']['content']).decode('latin1').replace('\r','\n')
f=lambda n:re.search(r'function '+n+r' takes .*?endfunction',raw,re.S)[0]
table=lambda name:{o['new_id']:{m['field']:m['value'] for m in o['modifications']} for o in json.loads(archive['source_data/object_data/'+name]['content'])['objects'] if o['new_id']!='\x00'*4}
a,t,u=table('war3map.w3a.json'),table('war3map.w3t.json'),table('war3map.w3u.json')
weather=f('Trig_Random_Actions')
interval=float(re.search(r'TriggerRegisterTimerEventPeriodic\(gg_trg_Random,([\d.]+)\)',f('InitTrig_Random'))[1])
assert 'StartTimerBJ(udg_Rain,true,1000.00)' in f('Trig_Melee_Initialization_Actions')
assert "AddWeatherEffectSaveLast(GetPlayableMapRect(),'RAhr')" in weather and 'DisableTrigger(gg_trg_Day)' in weather and 'EnableTrigger(gg_trg_Day)' in weather and 'DisableTrigger(gg_trg_Night)' in weather
assert 'DisableTrigger(gg_trg_Random)' in f('Trig_Mode_Selection_Actions')
warning,duration=map(float,re.findall(r'TriggerSleepAction\(([\d.]+)\)',weather))
groups=[]
for reg,count,rawcode in re.findall(r"set udg_Point2=GetRectCenter\(gg_rct_(\w+)\)\ncall CreateNUnitsAtLoc\((\d+),'(\w+)',Player\(11\),udg_Point2,bj_UNIT_FACING\)",weather):
 box=[float(v)+16384 for v in re.search(r'set gg_rct_'+reg+r'=Rect\(([^\n]+)\)',raw)[1].split(',')]
 groups.append({'region':reg,'count':int(count),'rawcode':rawcode,'box':box})
assert len(groups)==6 and sum(g['count'] for g in groups)==42 and (interval,warning,duration)==(1000,2,90)
def threshold(rank):return int(re.search(r'PLAYER_STATE_RESOURCE_GOLD\)>=(\d+)',f('Trig_'+rank+'_Conditions'))[1])
assert 'TimerDialogDisplayForPlayerBJ(true,udg_Window,GetTriggerPlayer())' in f('Trig_GySgt_Actions')
for n,rawcode in [('GySgt_Copy','h00N'),('GySgt_Copy_Copy','h00O'),('Col','h00P')]:
 assert "'"+rawcode+"'" in f('Trig_'+n+'_Actions')
 assert 'set udg_Skill[GetConvertedPlayerId(GetTriggerPlayer())]=2' in f('Trig_'+n+'_Actions')
assert a['A005']['areq']=='h00N' and a['A00M']['areq']=='h00O' and a['A00N']['areq']=='h00P'
assert a['A00M']['Hbh1']==40 and a['A00N']['Ocr2']==1.5 and a['A005']['acdn']==60
assert a['A010']['anam']=='TRIGSTR_1379' and a['A010']['aran']==1000 and a['A010']['adur']==30 and 'iabi' not in t['I00L']
spec={
 'weather':{'trigger':'Trig_Random','interval':interval,'warning':warning,'duration':duration,'rawcode':'RAhr','disabledMode':'laststand','genericNightAfterStorm':'disabled by source trigger','groups':groups},
 'skills':{
  'forecast':{'minimumGold':threshold('GySgt'),'source':'TimerDialogDisplayForPlayerBJ, udg_Rain'},
  'motivate':{'minimumGold':threshold('GySgt_Copy'),'ability':'A005','requirement':'h00N','cooldown':a['A005']['acdn'],'browserDuration':15,'browserMovementFactor':1.2,'browserAttackFactor':1.2,'status':'source cooldown and rank; missing inherited speed/duration repaired'},
  'deadlyAim':{'minimumGold':threshold('GySgt_Copy_Copy'),'ability':'A00M','requirement':'h00O','sourceHbh1':a['A00M']['Hbh1'],'browserChance':a['A00M']['Hbh1']/100,'browserStun':.75,'sourceRequiredLevelField':a['A00M']['arlv'],'status':'interprets Hbh1 as percent proc; stun duration and extra damage inherited, browser uses .75s and no bonus damage'},
  'critical':{'minimumGold':threshold('Col'),'ability':'A00N','requirement':'h00P','multiplier':a['A00N']['Ocr2'],'browserChance':.15,'sourceRequiredLevelField':a['A00N']['arlv'],'status':'source 1.5 multiplier; chance inherited and unavailable; browser repair 15%'}
 },
 'flare':{'rawcode':'I00L','abilityCandidate':'A010','range':a['A010']['aran'],'duration':a['A010']['adur'],'browserCharges':1,'browserActiveCap':8,'browserGlowRadius':240,'status':'orphan Road Flare ability in source; no explicit I00L linkage or base fgun ability. Provisional browser repair, no damage.'}
}
assert [(k,v['minimumGold']) for k,v in spec['skills'].items()]==[('forecast',3000),('motivate',3900),('deadlyAim',4900),('critical',8500)]
assert spec==json.loads((HERE/'profiles.json').read_text())
def rep(old,new):
 global s
 n=s.count(old);assert n==1,(old[:180],n);s=s.replace(old,new,1)
rep('function rankSupplyReset(){',(HERE/'rank_rewards.js').read_text().replace('__REWARD_SPEC__',json.dumps(spec,separators=(',',':')))+'\nfunction rankSupplyReset(){')
rep('utilityReset();rankSupplyReset();player.reload','utilityReset();rankSupplyReset();rewardReset();player.reload')
rep('elapsed+=dt;rankSupplyUpdate();','elapsed+=dt;rankSupplyUpdate();rewardUpdate();')
rep("else queueSourceNightWave();","else if(!rewardNightSuspended)queueSourceNightWave();")
rep("if(gameMode!=='laststand'&&previousNightState&&!dark){sourceDayCleanup();","if(gameMode!=='laststand'&&previousNightState&&!dark&&rewardDawnAllowed()){sourceDayCleanup();")
rep("player.cooldown=w.delay;const a=player.angle","player.cooldown=w.delay/rewardAttackFactor();const a=player.angle")
rep("weapon:selectedWeapon,shotEvent:{splashApplied:false}","weapon:selectedWeapon,rewardProc:rewardShot(),shotEvent:{splashApplied:false}")
rep("if(z){releaseDamageEnemy(z,s.damage,{player:true,weapon:s.weapon});","if(z){rewardHit(s,z);")
rep("*(player.stimpackTimer>0?1.35:1);if(sprinting)","*(player.stimpackTimer>0?1.35:1)*rewardSpeedFactor();if(sprinting)")
rep("for(const z of infected){if(z.hp<=0||dead)continue;if(z.rawcode==='u006'","for(const z of infected){if(z.hp<=0||dead)continue;if(z.rewardStun>0){z.rewardStun=Math.max(0,z.rewardStun-dt);z.flash=Math.max(0,z.flash-dt);continue}if(z.rawcode==='u006'")
rep("||['I00E','I007','I005','I00G'].includes(l.sourceRawcode);","||['I00E','I007','I005','I00G','I00L'].includes(l.sourceRawcode);")
rep("if(l&&l.type==='source-item'){if(l.sourceRawcode==='I00G')","if(l&&l.type==='source-item'){if(l.sourceRawcode==='I00L'){rewardTakeFlare(l);return}if(l.sourceRawcode==='I00G')")
rep("nearLoot().sourceRawcode==='I00G'?'E — COLLECT REVIVE KIT':","nearLoot().sourceRawcode==='I00G'?'E — COLLECT REVIVE KIT':nearLoot().sourceRawcode==='I00L'?'E — COLLECT FLARE (REPAIR)':")
rep('<span id="rankSupplyRevive">REVIVE KITS · 0 (CO-OP ONLY)</span>','<span id="rankSupplyRevive">REVIVE KITS · 0 (CO-OP ONLY)</span><span id="rewardWeather">WEATHER · UNLOCKS AT GYSGT</span><button id="rewardMotivate" type="button" disabled>M MOTIVATE · 2ND LT</button><button id="rewardFlares" type="button" disabled>L FLARE · 0</button><span id="rewardPassives">AIM · 1ST LT · CRITICAL · COL</span>')
rep("if(k==='x'&&active&&!paused)defenseStimpack();","if(k==='x'&&active&&!paused)defenseStimpack();if(k==='m'&&active&&!paused)rewardMotivate();if(k==='l'&&active&&!paused)rewardUseFlare();")
rep("for(const id of ['defenseChoice','defenseBuild','defenseGrenade','defenseStim'])","for(const id of ['defenseChoice','defenseBuild','defenseGrenade','defenseStim','rewardMotivate','rewardFlares'])")
rep("$('defenseStim').addEventListener('click',defenseStimpack);","$('defenseStim').addEventListener('click',defenseStimpack);$('rewardMotivate').addEventListener('click',rewardMotivate);$('rewardFlares').addEventListener('click',rewardUseFlare);")
rep(" releaseDrawObjective();\n // Screen-space aiming reticle"," rewardDrawAtmosphere();releaseDrawObjective();\n // Screen-space aiming reticle")
# rank dummy skill flag is locked at 2 in source and can prevent later dummies;
# cumulative gold gates repair the source listed reward progression, not a
# claim that Warcraft inherited level requirements were faithfully replicated.
assert re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1]==archive_text
manifest=json.loads((HERE/'manifest.json').read_text());assert hashlib.sha256(s.encode()).hexdigest()==manifest['sha256'] and len(s.encode())==manifest['bytes']
out.write_text(s)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'game.js';p.write_text(re.search(r'<script>([\s\S]*?)</script>\s*</body>',s)[1]);subprocess.run(['node','--check',str(p)],check=True)
print(out.name,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
