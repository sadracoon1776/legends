from pathlib import Path
import hashlib,json,re,gzip,base64,tempfile,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
source=ROOT/'I_Am_Legend_Persistence.html';out=ROOT/'I_Am_Legend_Infected.html'
if not source.exists():subprocess.run(['python3',str(HERE.parent/'4.3c-persistence/rebuild.py')],check=True)
parent_sha='482d10138d1d51d6af1b41d51c475ef9bed3c736c42a2ae4b765832a1d6730ff'
assert hashlib.sha256(source.read_bytes()).hexdigest()==parent_sha
s=source.read_text();archive_text=re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1];archive=json.loads(gzip.decompress(base64.b64decode(archive_text)));assert len(archive)==444
raw=base64.b64decode(archive['conversion/raw/block_003.bin']['content']).decode('latin1').replace('\r','\n')
f=lambda n:re.search(r'function '+n+r' takes .*?endfunction',raw,re.S)[0]
def objects(file):
 return {o['base_id'] if o['new_id']=='\0'*4 else o['new_id']:{m['field']:m['value'] for m in o['modifications']} for o in json.loads(archive['source_data/object_data/'+file]['content'])['objects']}
u=objects('war3map.w3u.json');a=objects('war3map.w3a.json')
def rect(n):return [float(v)+16384 for v in re.search(r'set gg_rct_'+n+r'=Rect\(([^\n]+)\)',raw)[1].split(',')]
def period(n):return float(re.search(r'TriggerRegisterTimerEventPeriodic\(gg_trg_'+n+r',([\d.]+)\)',f('InitTrig_'+n))[1])
# Traverse every nested boolean branch rather than relying on the old u003-only summary.
blink_names=re.findall(r'function (Trig_Jumping_Func\w+) takes nothing returns boolean',raw)
blink_funcs='\n'.join(f(n) for n in blink_names if n.startswith('Trig_Jumping_Func002'))
blink_types=sorted(set(re.findall(r"GetUnitTypeId\(GetFilterUnit\(\)\)=='(\w+)'",blink_funcs)))
blink_refs=sorted(set(re.findall(r'GetFilterUnit\(\)==(gg_unit_\w+)',blink_funcs)))
assert blink_types==['u003','ugho'] and blink_refs==['gg_unit_h006_0137']
assert '1000.00,udg_Point2' in f('Trig_Jumping_Actions') and '"blink",udg_Point2' in f('Trig_Jumping_Func003002')
b=a['AEbl'];assert b['aran']==1000 and b['acdn']==2 and b['amcs']==0 and b['Ebl2']==300
assert all('AEbl' in u[k]['uabi'] for k in ['u003','ugho','h006','u004','u006'])
# Source sewer sequence: original globally periodic timer starts disabled.
assert 'DisableTrigger(gg_trg_Sewer_Spawns)' in f('InitTrig_Sewer_Spawns')
assert 'gg_rct_Sewage_Start' in f('InitTrig_Sewer_Spawn_Start') and 'EnableTrigger(gg_trg_Sewer_Spawns)' in f('Trig_Sewer_Spawn_Start_Actions')
assert 'gg_rct_Rect_042' in f('InitTrig_Sewer_Spawn_Stop') and 'DisableTrigger(gg_trg_Sewer_Spawns)' in f('Trig_Sewer_Spawn_Stop_Actions')
groups=[{'region':r,'rawcode':k,'count':int(n),'box':rect(r)} for r,n,k in re.findall(r"GetRectCenter\(gg_rct_(Rect_\d+)\)\ncall CreateNUnitsAtLoc\((\d+),'(\w+)',Player\(11\)",f('Trig_Sewer_Spawns_Actions'))]
assert [(g['region'],g['rawcode'],g['count']) for g in groups]==[('Rect_041','ugho',5),('Rect_039','nzom',5),('Rect_040','uabo',5)]
assert all('UNIT_TYPE_HERO' in f('Trig_Sewer_Spawns_Func'+n+'002001001002') for n in ['005','011','017'])
assert 'gg_rct_Region_043' in f('Trig_Sewer_Spawn_Stop_Actions')
base={k:{'hp':u[k]['uhpm'],'speed':u[k]['umvs'],'attack':u[k]['ua1b'],'abilities':u[k]['uabi'],'regenType':u[k].get('uhrt')} for k in ['uabo','ugho']}
r=u['u000'];assert r['ua1r']==1000 and r['ua1z']==1000 and r['umh1']==1 and r['uacq']==600 and r['ua1t']=='pierce' and r['ua1b']==100 and r['uhpr']==0
assert u['h006']['uhpr']==200 and u['h006']['uhpm']==50000
# House uses two source rectangles and explicit delayed attack; preserve existing trigger cadence.
houses=[{'counter':'up','origin':rect('Region_103'),'blink':rect('Region_099'),'attack':rect('Region_100')},{'counter':'down','origin':rect('Region_102'),'blink':rect('Region_098'),'attack':rect('Region_101')}]
assert f('Trig_House_Actions').count("CreateNUnitsAtLoc(1,'u006'")==2 and f('Trig_House_Actions').count('TriggerSleepAction(10.00)')==2
day=re.findall(r"GetUnitsOfTypeIdAll\('(\w+)'\)",f('Trig_Day_Actions'));assert day==['nzom','e001','u004','u000','ugho','uabo','u001','u006']
spec={'base':base,'blink':{'period':period('Jumping'),'range':b['aran'],'minRange':b['Ebl2'],'cooldown':b['acdn'],'mana':b['amcs'],'types':blink_types,'refs':blink_refs,'orders':'Source random hero, browser single controlled hero. Min range and collision-safe target ring enforced.'},'sewer':{'period':period('Sewer_Spawns'),'start':rect('Sewage_Start'),'exit':rect('Rect_042'),'return':rect('Region_043'),'groups':groups},'marine':{'rawcode':'u000','hp':r['uhpm'],'speed':r['umvs'],'attack':r['ua1b'],'range':r['ua1r'],'acquire':r['uacq'],'projectileSpeed':r['ua1z'],'homing':bool(r['umh1']),'attackType':r['ua1t'],'missile':r['ua1m'],'browserCooldown':.85,'regen':r['uhpr']},'boss':{'ref':blink_refs[0],'hp':u['h006']['uhpm'],'regen':u['h006']['uhpr'],'regenStatus':'Explicit source health per second; missing inherited regeneration mode, browser always while alive.','abilities':u['h006']['uabi'],'bashChance':a['A00M']['Hbh1'],'bashRequirement':a['A00M']['areq'],'berserkMoveBonus':a['Absk']['bsk1'],'berserkDuration':a['Absk']['adur']},'houses':{'period':period('House'),'attackDelay':10,'branches':houses},'dayCleanup':day,'unresolved':['ACad/Apts/Acn2/AUan inherited spell effects and autocast conditions','h006 bash requirement and inherited effects; berserk activation and attack-speed/damage modifiers','ugho/uabo regeneration rates missing; do not invent','u000 inherited attack cooldown/dice/armor, acquisition/order precedence; browser cooldown retained','Native visual/animation parity; projectile rendering is a browser tracer']}
if '--write-profile' in __import__('sys').argv:(HERE/'profiles.json').write_text(json.dumps(spec,indent=2)+'\n')
assert spec==json.loads((HERE/'profiles.json').read_text())
def rep(old,new):
 global s
 n=s.count(old);assert n==1,(old[:130],n);s=s.replace(old,new,1)
def function_replace(name,new):
 global s
 start=s.index('function '+name+'(');end=s.index('\nfunction ',start+1)
 # Every replaced function is followed directly by another function or a known marker.
 s=s[:start]+new+'\n'+s[end+1:]
# Install runtime before existing infected profiles; all references are used only after initialization.
rep('const INFECTED_STATS={',(HERE/'infected_runtime.js').read_text().replace('__INFECTED_SPEC__',json.dumps(spec,separators=(',',':')))+'\nconst INFECTED_STATS={ugho:{hp:'+str(base['ugho']['hp'])+',speed:'+str(base['ugho']['speed'])+',attack:'+str(base['ugho']['attack'])+'},uabo:{hp:'+str(base['uabo']['hp'])+',speed:'+str(base['uabo']['speed'])+',attack:'+str(base['uabo']['attack'])+'},')
rep('u000:{hp:750,speed:300,attack:100}', 'u000:{hp:750,speed:300,attack:100,range:INFECTED_SPEC.marine.range,cooldown:INFECTED_SPEC.marine.browserCooldown}')
rep('const SURVIVAL_FALLBACK={uabo:{hp:1175,speed:270,attack:36},ugho:{hp:340,speed:270,attack:13}};', 'const SURVIVAL_FALLBACK={}; // Map overrides now recovered for both formerly provisional types.')
# Keep original survival collision sizes; use the same explicit attack-range/cadence metadata.
rep('sourceAttackReferenceAverage:exact?null:st.attack,rawcode,attack:', 'sourceAttackReferenceAverage:exact?null:st.attack,sourceRange:st.range||0,sourceAttackCooldown:st.cooldown||.85,sourceDice:st.dice||0,sourceSides:st.sides||0,rawcode,attack:')
# Replace blink function while preserving surrounding Last Stand definitions.
start=s.index('function sourceInfectedBlink(){');end=s.index('function spawnLastStandWave(){',start);s=s[:start]+'function sourceInfectedBlink(){return infectedBlinkPulse()}\n'+s[end:]
start=s.index('function sourceHouseSpawn(){');end=s.index('function sourceSpawnGroup(',start);s=s[:start]+'function sourceHouseSpawn(){return infectedHouseSpawn()}\n'+s[end:]
rep("releaseInSewer=false;toast('SEWER EXIT · STREET LEVEL');","releaseInSewer=false;infectedSewerEnabled=false;toast('SEWER EXIT · STREET LEVEL');")
rep("sourceSewerTransition();heroRender();","sourceSewerTransition();infectedSewerUpdate();heroRender();")
rep('infectedBlinkClock=25;nightSpawnClock=60;', 'infectedBlinkClock=25;infectedReset();nightSpawnClock=60;')
rep('infectedBlinkClock=25}\n const gateTarget=', 'infectedBlinkClock=INFECTED_SPEC.blink.period}\n infectedRouteBudget=2;infectedProjectileUpdate(dt);\n const gateTarget=')
rep('if(z.hp<=0||dead)continue;if(z.rewardStun>0)', 'if(z.hp<=0||dead)continue;infectedRegenerate(z,dt);if(z.rewardStun>0)')
rep('let a=Math.atan2(target.y-z.y,target.x-z.x),sp=z.speed*(dark?1.42:1);','let a=Math.atan2(target.y-z.y,target.x-z.x),sp=z.speed*(dark?1.42:1);if(z.rawcode===INFECTED_SPEC.marine.rawcode){infectedMarineUpdate(z,target,dt,sp);continue}if(z.sewerSpawn&&infectedSewerMove(z,target,dt,sp))continue;')
rep('releaseDrawFx();ctx.restore();','releaseDrawFx();infectedDrawProjectiles();ctx.restore();')
# Remove projectiles directed at the old hero/owned units when live character replaced, but not hostile world units.
rep('shots=[];\n }\n heroCombatXp=p.xp;', 'shots=[];infectedProjectiles=[];infectedSewerEnabled=false;\n }\n heroCombatXp=p.xp;')
assert re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1]==archive_text
manifest={'filename':out.name,'parent_sha256':parent_sha,'sha256':hashlib.sha256(s.encode()).hexdigest(),'bytes':len(s.encode()),'archived_source_blocks':108,'archived_records':444}
if '--write-manifest' in __import__('sys').argv:(HERE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
assert manifest==json.loads((HERE/'manifest.json').read_text())
out.write_text(s)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'game.js';p.write_text(re.search(r'<script>([\s\S]*?)</script>\s*</body>',s)[1]);subprocess.run(['node','--check',str(p)],check=True)
print(out.name,out.stat().st_size,manifest['sha256'])
