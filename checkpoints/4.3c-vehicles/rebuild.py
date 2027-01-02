from pathlib import Path
import hashlib,json,re,gzip,base64,tempfile,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
source=ROOT/'I_Am_Legend_Reinforcements.html';out=ROOT/'I_Am_Legend_Vehicles.html'
if not source.exists():subprocess.run(['python3',str(HERE.parent/'4.3c-reinforcements/rebuild.py')],check=True)
parent_sha='a6d351c9b62f1ed5f790fc2f41c6425bdebeb4bf5e1c67a892df7e0e1aa60865'
assert hashlib.sha256(source.read_bytes()).hexdigest()==parent_sha
s=source.read_text();archive_text=re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1];archive=json.loads(gzip.decompress(base64.b64decode(archive_text)));assert len(archive)==444
raw=base64.b64decode(archive['conversion/raw/block_003.bin']['content']).decode('latin1').replace('\r','\n')
f=lambda n:re.search(r'function '+n+r' takes .*?endfunction',raw,re.S)[0]
misc=json.loads(archive['conversion/data/war3mapMisc.json']['content'])['Misc']
assert (int(misc['MaxHeroLevel']),float(misc['HeroExpRange']),int(misc['GrantNormalXP']))==(100,2800,10)
assert not any('NeedHeroXP' in k for k in misc)
def table(name):
 return {o['new_id']:{m['field']:m['value'] for m in o['modifications']} for o in json.loads(archive['source_data/object_data/'+name]['content'])['objects'] if o['new_id']!='\x00'*4}
u,a=table('war3map.w3u.json'),table('war3map.w3a.json')
placements=[]
for name in ['Car','Car_Copy_2','Car_Copy','Tankk','Tankk_Copy']:
 action=f('Trig_'+name+'_Actions');cond=f('Trig_'+name+'_Conditions')
 assert 'set udg_Car[GetConvertedPlayerId(GetOwningPlayer(GetEnteringUnit()))]=1' in action
 assert 'DestroyTrigger(GetTriggeringTrigger())' in action and '==0' in f('Trig_'+name+'_Func001C')
 ref=re.search(r'SetUnitOwner\((gg_unit_\w+),GetOwningPlayer',action)[1]
 reg=re.search(r'TriggerRegisterEnterRectSimple\(gg_trg_\w+,gg_rct_(\w+)\)',f('InitTrig_'+name))[1]
 box=[float(x)+16384 for x in re.search(r'set gg_rct_'+reg+r'=Rect\(([^\n]+)\)',raw)[1].split(',')]
 m=re.search(r"set "+ref+r"=CreateUnit\(p,'(\w+)',([\d.-]+),([\d.-]+),([\d.-]+)\)",f('CreateNeutralPassive'))
 assert 'Player(PLAYER_NEUTRAL_PASSIVE)' in f('CreateNeutralPassive')
 assert 'TriggerRegisterUnitEvent(gg_trg_Car_Reset,'+ref+',EVENT_UNIT_DEATH)' in f('InitTrig_Car_Reset')
 placements.append({'ref':ref,'trigger':'Trig_'+name,'region':reg,'box':box,'rawcode':m[1],'x':float(m[2])+16384,'y':float(m[3])+16384,'facing':float(m[4]),'level':int(re.search(r'GetHeroLevel\(GetTriggerUnit\(\)\)>=(\d+)',cond)[1]),'gold':int(re.search(r'PLAYER_STATE_RESOURCE_GOLD\)>=(\d+)',cond)[1])})
assert 'set udg_Car[i]=0' in f('InitGlobals') and 'set udg_Car[GetConvertedPlayerId(GetOwningPlayer(GetDyingUnit()))]=0' in f('Trig_Car_Reset_Actions')
assert len(placements)==5 and [(p['level'],p['gold']) for p in placements]==[(10,50)]*3+[(60,7200)]*2
types={}
for rawcode,type_,block in [('o000','humvee','026'),('h00B','tank','073')]:
 d=u[rawcode];model=json.loads(archive['conversion/models/block_'+block+'.json']['content'])
 assert d['umdl'].lower().replace('.mdl','.mdx')==model['resolved_path'].lower()
 types[rawcode]={'type':type_,'hp':d['uhpm'],'speed':d['umvs'],'mana':d['umpm'],'manaRegen':round(d['umpr'],6),'cargoCapacity':d['ucar'],'model':d['umdl'],'sprite':'block_'+block,'textures':model['textures']}
assert types['o000']['hp']==1000 and types['h00B']['hp']==2000
tank=u['h00B'];act=f('Trig_Tank_Actions');radius=float(re.search(r'GetUnitsInRangeOfLocMatching\(([\d.]+),',act)[1]);low,high=map(float,re.search(r'GetRandomReal\(([\d.]+),([\d.]+)\)',f('Trig_Tank_Func002002')).groups())
excluded=sorted(map(int,re.findall(r'GetOwningPlayer\(GetFilterUnit\(\)\)!=Player\((\d+)\)', '\n'.join(m[0] for m in re.finditer(r'function Trig_Tank_Func001002003\w* takes .*?endfunction',raw,re.S)))))
assert excluded==list(range(8)) and (radius,low,high)==(400,400,500) and 'EVENT_PLAYER_UNIT_ATTACKED' in f('InitTrig_Tank')
spec={'hero':{'maxLevel':int(misc['MaxHeroLevel']),'expRange':float(misc['HeroExpRange']),'grantNormalXp':int(misc['GrantNormalXP']),'browserInitialLevelCost':50,'browserIncrement':20,'status':'Source cap/range/GrantNormalXP field; no native level-cost/normal-unit XP formula or inherited enemy unit levels; flat 10 XP per qualifying nearby kill plus existing source Story award; escalating original browser curve.'},'placements':placements,'types':types,'tank':{'range':tank['ua1r'],'cooldown':tank['ua1c'],'baseDamage':tank['ua1b'],'dice':tank['ua1d'],'sides':tank['ua1s'],'radius':radius,'minSplash':low,'maxSplash':high,'excludedPlayerSlots':excluded,'status':'Source damage dice/cadence/range and target-centred attack-event area; browser aiming ray/hitscan and no inherited armor or missile timing.'},'engineAbility':{'rawcode':'A002','manaCost':a['A002']['amcs'],'Eim1':a['A002']['Eim1'],'Eim2':a['A002']['Eim2'],'Eim3':a['A002']['Eim3'],'status':'Source Engine On / Four Wheel Drive. Browser automatic moving fuel drain, native toggled buff/ram damage and cargo not implemented.'},'browserFuelPerSecond':1}
assert spec==json.loads((HERE/'profiles.json').read_text())
def rep(old,new):
 global s
 n=s.count(old);assert n==1,(old[:180],n);s=s.replace(old,new,1)
rep('function rankSupplyReset(){',(HERE/'hero_vehicles.js').read_text().replace('__VEHICLE_SPEC__',json.dumps(spec,separators=(',',':')))+'\nfunction rankSupplyReset(){')
old=re.search(r" vehicles=\[\{x:14552[^\n]+",s)[0];rep(old,' vehicles=[]; // exact source vehicles are created after mode-specific gates at start')
rep('utilitySpawnScope();active=true;paused=false;','heroReset();vehicleReset();utilitySpawnScope();active=true;paused=false;')
rep('function progressionCredit(z,credit){if(!credit?.player)return;kills++;','function progressionCredit(z,credit){if(!credit?.player)return;heroGainKill(z,credit);kills++;')
rep("if(!v){toast('No vehicle nearby');return}if(v.fuel<=0)","if(!v){toast('No vehicle nearby');return}if(v.ownerPlayerSlot!==0||v.locked){toast(vehiclePrompt(v));return}if(v.fuel<=0)")
rep('v.destroyed=true;releaseEffect','v.destroyed=true;vehicleRelease(v);releaseEffect')
old=re.search(r" if\(player.vehicle\)\{let v=player.vehicle;let throttle=.*?\}\}else\{let speed=",s)[0];rep(old,' if(player.vehicle){vehicleDrive(player.vehicle,dt)}else{let speed=')
rep('sourcePortalTransition();sourceSewerTransition();marineUpdate(dt);','sourcePortalTransition();sourceSewerTransition();heroRender();vehicleAcquisitionUpdate();vehicleFuelUpdate(dt);marineUpdate(dt);')
rep("const target=defenseTarget(z,marineTarget(z,releaseChooseEnemyTarget(z,(gameMode==='laststand'?progressionLastStandGate():gateTarget)||player)));","const target=defenseTarget(z,vehicleTarget(z,marineTarget(z,releaseChooseEnemyTarget(z,(gameMode==='laststand'?progressionLastStandGate():gateTarget)||player))));")
rep("else if(target.sourceRef)releaseDamageActor(target,releaseRoll(z.sourceAttackBase||25,z.sourceDice||0,z.sourceSides||0));","else if(target.sourceVehicle)progressionVehicleDamage(target,Math.max(1,releaseRoll(z.sourceAttackBase||25,z.sourceDice||0,z.sourceSides||0)*.2));else if(target.sourceRef)releaseDamageActor(target,releaseRoll(z.sourceAttackBase||25,z.sourceDice||0,z.sourceSides||0));")
rep("function fire(){if(player.vehicle||player.cooldown>0||player.reload>0)return;","function fire(){if(player.vehicle){vehicleTankFire();return}if(player.cooldown>0||player.reload>0)return;")
rep("else if(nearVehicle())text='F — ENTER '+nearVehicle().type.toUpperCase();","else if(nearVehicle())text=vehiclePrompt(nearVehicle());")
rep("player.vehicle?`FUEL ${Math.floor(player.vehicle.fuel)}% · HP ${Math.floor(player.vehicle.hp)}%`:'ON FOOT'","vehicleHudText()")
rep("function drawVehicle(v){const p=iso(v.x,v.y);ctx.save();","function drawVehicle(v){const p=iso(v.x,v.y);if(v.sourceVehicle&&vehicleDrawSource(v,p))return;ctx.save();")
rep("for(const v of vehicles)things.push({d:v.x+v.y,kind:'vehicle',o:v});","for(const v of vehicles)if(!v.destroyed)things.push({d:v.x+v.y,kind:'vehicle',o:v});")
rep('<span id="sourceRankNext">50 to Pfc</span>','<span id="sourceRankNext">50 to Pfc</span><span id="heroLevel">LEVEL 1 · 0 XP / 50</span><span id="vehicleOwnership">VEHICLES · LV 10/50 GOLD · TANK LV 60/7200</span>')
assert re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1]==archive_text
manifest=json.loads((HERE/'manifest.json').read_text());assert hashlib.sha256(s.encode()).hexdigest()==manifest['sha256'] and len(s.encode())==manifest['bytes']
out.write_text(s)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'game.js';p.write_text(re.search(r'<script>([\s\S]*?)</script>\s*</body>',s)[1]);subprocess.run(['node','--check',str(p)],check=True)
print(out.name,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
