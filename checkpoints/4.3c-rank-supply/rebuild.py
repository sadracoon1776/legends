from pathlib import Path
import hashlib,json,re,gzip,base64,tempfile,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
source=ROOT/'I_Am_Legend_Utility.html';out=ROOT/'I_Am_Legend_Rank_Supply.html'
if not source.exists():subprocess.run(['python3',str(HERE.parent/'4.3c-utility/rebuild.py')],check=True)
assert hashlib.sha256(source.read_bytes()).hexdigest()=='69b6fa68796cadc0071b03772da0aa972d68aef25c864954bc4daaddb8563062'
s=source.read_text();archive_text=re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1];archive=json.loads(gzip.decompress(base64.b64decode(archive_text)));assert len(archive)==444
raw=base64.b64decode(archive['conversion/raw/block_003.bin']['content']).decode('latin1').replace('\r','\n')
f=lambda n:re.search(r'function '+n+r' takes .*?endfunction',raw,re.S)[0]
profiles=[]
for rank,n,item in [('Cpl','Drops_Copy','I008'),('Sgt','Drops','I00E'),('SSgt','Revive_Drops','I00G'),('MSgt','Turret_Drops','I00I')]:
 trigger='Trig_'+n
 assert 'EnableTrigger(gg_trg_'+n+')' in f('Trig_'+rank+'_Actions')
 threshold=int(re.search(r'PLAYER_STATE_RESOURCE_GOLD\)>=(\d+)',f('Trig_'+rank+'_Conditions'))[1])
 initializer=f('InitTrig_'+n)
 assert 'DisableTrigger(gg_trg_'+n+')' in initializer
 interval=float(re.search(r'TriggerRegisterTimerEventPeriodic\(gg_trg_'+n+r',([\d.]+)\)',initializer)[1])
 actions=f(trigger+'_Actions');drops=re.findall(r"CreateItemLoc\('([A-Za-z0-9]+)',udg_Point2\)",actions)
 assert drops and set(drops)=={item} and actions.count('GetRandomLocInRect(GetPlayableMapRect())')==len(drops)
 profiles.append({'trigger':trigger,'unlockRank':rank,'minimumGold':threshold,'rawcode':item,'count':len(drops),'interval':interval})
assert [(x['minimumGold'],x['count'],x['interval']) for x in profiles]==[(200,5,100),(500,3,100),(1000,1,120),(1500,1,120)]
assert "'A00G'" in f('Trig_Revive_Conditions') and "'N000'" in f('Trig_Revive_Conditions')
assert profiles==json.loads((HERE/'profiles.json').read_text())
def rep(old,new):
 global s
 n=s.count(old);assert n==1,(old[:180],n);s=s.replace(old,new,1)
rep('function utilityReset(){',(HERE/'rank_supply.js').read_text().replace('__RANK_SUPPLY__',json.dumps(profiles,separators=(',',':')))+'\nfunction utilityReset(){')
rep('defenseReset();utilityReset();player.reload','defenseReset();utilityReset();rankSupplyReset();player.reload')
rep('elapsed+=dt;sourcePeriodicDropClock-=dt;','elapsed+=dt;rankSupplyUpdate();sourcePeriodicDropClock-=dt;')
rep("||['I00E','I007','I005'].includes(l.sourceRawcode);","||['I00E','I007','I005','I00G'].includes(l.sourceRawcode);")
rep("if(l&&l.type==='source-item'){if(l.sourceRawcode==='I005')","if(l&&l.type==='source-item'){if(l.sourceRawcode==='I00G'){rankSupplyTakeRevive(l);return}if(l.sourceRawcode==='I005')")
rep("nearLoot().sourceRawcode==='I005'?'E — EQUIP NIGHT VISION SCOPE':","nearLoot().sourceRawcode==='I005'?'E — EQUIP NIGHT VISION SCOPE':nearLoot().sourceRawcode==='I00G'?'E — COLLECT REVIVE KIT':")
rep('<span id="utilitySight">NIGHT SCOPE · NONE</span>','<span id="utilitySight">NIGHT SCOPE · NONE</span><span id="rankSupplyRevive">REVIVE KITS · 0 (CO-OP ONLY)</span>')
assert re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1]==archive_text
manifest=json.loads((HERE/'manifest.json').read_text());assert hashlib.sha256(s.encode()).hexdigest()==manifest['sha256'] and len(s.encode())==manifest['bytes']
out.write_text(s)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'game.js';p.write_text(re.search(r'<script>([\s\S]*?)</script>\s*</body>',s)[1]);subprocess.run(['node','--check',str(p)],check=True)
print(out.name,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
