from pathlib import Path
import hashlib,json,re,gzip,base64,tempfile,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
source=ROOT/'I_Am_Legend_Rank_Rewards.html';out=ROOT/'I_Am_Legend_Reinforcements.html'
if not source.exists():subprocess.run(['python3',str(HERE.parent/'4.3c-rank-rewards/rebuild.py')],check=True)
parent_sha='1f854a6e6c1c6f5e003f23747fc1894d3e59c59b06641bc3ca2eb2f28c1de0a8'
assert hashlib.sha256(source.read_bytes()).hexdigest()==parent_sha
s=source.read_text();archive_text=re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1];archive=json.loads(gzip.decompress(base64.b64decode(archive_text)));assert len(archive)==444
raw=base64.b64decode(archive['conversion/raw/block_003.bin']['content']).decode('latin1').replace('\r','\n')
f=lambda n:re.search(r'function '+n+r' takes .*?endfunction',raw,re.S)[0]
def table(name):
 return {o['new_id']:{m['field']:m['value'] for m in o['modifications']} for o in json.loads(archive['source_data/object_data/'+name]['content'])['objects'] if o['new_id']!='\x00'*4}
u,a=table('war3map.w3u.json'),table('war3map.w3a.json')
rank_names=['Capt','Maj','Col','General','General_Copy','General_Copy_Copy']
for rank in rank_names:
 action=f('Trig_'+rank+'_Actions')
 assert "CreateNUnitsAtLoc(udg_NumberCheck[GetConvertedPlayerId(GetTriggerPlayer())],'z000',GetTriggerPlayer(),GetRectCenter(gg_rct_Extraction),bj_UNIT_FACING)" in action
 assert 'set udg_NumberCheck[GetConvertedPlayerId(GetTriggerPlayer())]=0' in action
threshold=lambda r:int(re.search(r'PLAYER_STATE_RESOURCE_GOLD\)>=(\d+)',f('Trig_'+r+'_Conditions'))[1])
count=int(re.search(r'set udg_NumberCheck\[GetForLoopIndexA\(\)\]=(\d+)',f('Trig_Melee_Initialization_Actions'))[1])
box=[float(x)+16384 for x in re.search(r'set gg_rct_Extraction=Rect\(([^\n]+)\)',raw)[1].split(',')]
marine=u['z000'];book=a['A00L']
rank_gates=[{'trigger':'Trig_'+r,'gold':threshold(r)} for r in rank_names]
assert rank_gates[0]['gold']==6000 and count==2 and box==[31296,544,31904,1024]
assert marine['uhpm']==600 and marine['umvs']==300 and abs(marine['ua1c']-.4)<1e-6 and marine['uabi']=='A00L'
assert 'ua1b' not in marine and 'ua1r' not in marine
spec={'rawcode':'z000','ownerPlayerSlot':0,'minimumGold':rank_gates[0]['gold'],'rankTriggers':rank_gates,'count':count,'extraction':box,'hp':marine['uhpm'],'speed':marine['umvs'],'attackCooldown':round(marine['ua1c'],6),'spellbook':marine['uabi'],'spellbookMembers':book['spb1'].split(','),'browserDamage':45,'browserRange':500,'status':'Source count, source gold gate, source owner, source region, HP/speed/cadence. Browser hold/follow, line of sight, damage/range from existing zmar fallback, procedural sprite; inherited rank spellbook and individual marine selection pending.'}
assert spec==json.loads((HERE/'profiles.json').read_text())
def rep(old,new):
 global s
 n=s.count(old);assert n==1,(old[:180],n);s=s.replace(old,new,1)
rep('function rankSupplyReset(){',(HERE/'rank_marines.js').read_text().replace('__MARINE_SPEC__',json.dumps(spec,separators=(',',':')))+'\nfunction rankSupplyReset(){')
rep('rankSupplyReset();rewardReset();player.reload','rankSupplyReset();rewardReset();marineReset();player.reload')
rep('sourcePortalTransition();sourceSewerTransition();','sourcePortalTransition();sourceSewerTransition();marineUpdate(dt);')
rep("const target=defenseTarget(z,releaseChooseEnemyTarget(z,(gameMode==='laststand'?progressionLastStandGate():gateTarget)||player));","const target=defenseTarget(z,marineTarget(z,releaseChooseEnemyTarget(z,(gameMode==='laststand'?progressionLastStandGate():gateTarget)||player)));")
rep("for(const v of vehicles)things.push({d:v.x+v.y,kind:'vehicle',o:v});","for(const v of vehicles)things.push({d:v.x+v.y,kind:'vehicle',o:v});for(const a of marineAlive())things.push({d:a.x+a.y,kind:'rank-marine',o:a});")
rep("else if(t.kind==='defense')defenseDraw(o,p);","else if(t.kind==='rank-marine')marineDraw(o,p);else if(t.kind==='defense')defenseDraw(o,p);")
rep('<span id="rewardPassives">AIM · 1ST LT · CRITICAL · COL</span>','<span id="rewardPassives">AIM · 1ST LT · CRITICAL · COL</span><span id="marineStatus">MARINES · UNLOCK AT CAPT</span><button id="marineCommand" type="button" disabled>H SQUAD · CAPT</button>')
rep("'rewardMotivate','rewardFlares'])","'rewardMotivate','rewardFlares','marineCommand'])")
rep("$('rewardFlares').addEventListener('click',rewardUseFlare);","$('rewardFlares').addEventListener('click',rewardUseFlare);$('marineCommand').addEventListener('click',marineToggle);")
rep("if(k==='l'&&active&&!paused)rewardUseFlare();","if(k==='l'&&active&&!paused)rewardUseFlare();if(k==='h'&&active&&!paused&&!e.repeat)marineToggle();")
assert re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1]==archive_text
manifest=json.loads((HERE/'manifest.json').read_text());assert hashlib.sha256(s.encode()).hexdigest()==manifest['sha256'] and len(s.encode())==manifest['bytes']
out.write_text(s)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'game.js';p.write_text(re.search(r'<script>([\s\S]*?)</script>\s*</body>',s)[1]);subprocess.run(['node','--check',str(p)],check=True)
print(out.name,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
