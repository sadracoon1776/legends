from pathlib import Path
import hashlib,json,re,base64,gzip,subprocess,tempfile
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
source=ROOT/'I_Am_Legend_Progression.html'
out=ROOT/'I_Am_Legend_Defense.html'
if not source.exists(): subprocess.run(['python3',str(HERE.parent/'4.3c-progression/rebuild.py')],check=True)
assert hashlib.sha256(source.read_bytes()).hexdigest()=='805feabb9fc084e75ea6b9ec194513345088f6d3049284b6443a9a17ec77733f'
archive=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',source.read_text())[1])))
assert len(archive)==444
def table(name):
 return {o['new_id']:{m['field']:m['value'] for m in o['modifications']} for o in json.loads(archive['source_data/object_data/'+name]['content'])['objects']}
u=table('war3map.w3u.json');t=table('war3map.w3t.json');a=table('war3map.w3a.json')
profiles={}
for item,ability,unit,label in [('I00H','A00J','h002','Barricade'),('I008','A003','h008','Spiked barricade'),('I00I','A00K','h00A','Vulcan turret')]:
 assert t[item]['iabi']==ability and a[ability]['Ibl1']==unit
 charges=t[item].get('iuse',1);profiles[item]={'label':label,'ability':ability,'rawcode':unit,'charges':charges,'chargeSource':'explicit iuse' if 'iuse' in t[item] else 'browser fallback: inherited tfar charge not recovered','hp':u[unit]['uhpm'],'buildTime':u[unit]['ubld'],'solid':True,'half':32,'pathing':u[unit]['upat']}
 if item=='I00I':profiles[item].update(damage=u[unit]['ua1b'],dice=u[unit]['ua1d'],sides=u[unit]['ua1s'],range=u[unit]['ua1r'],projectileSpeed=u[unit]['ua1z'],sourceCooldown=u[unit]['ua1c'],cooldown=.075,sprite='block_072')
 if item=='I008':profiles[item].update(damage=8,attackRange=24,cooldown=1,damageStatus='Original browser repair: source attack enabled but inherited damage/cooldown/range unavailable')
profiles['I004']={'label':'Land mine','rawcode':'browser-mine','charges':1,'chargeSource':'browser fallback; source inherited gobm charges/effect not present','hp':1,'buildTime':1,'solid':False,'half':8,'triggerRange':60,'blastRange':180,'minDamage':150,'maxDamage':250,'status':'original browser approximation using prior grenade damage range, not recovered source values'}
profiles['I009']={'label':'Grenade','charges':t['I009']['iuse'],'ability':t['I009']['iabi'],'status':'source charges, prior browser area effect retained; base AHfs effect not recovered'}
profiles['I006']={'label':'Stimpack','charges':t['I006']['iuse'],'ability':t['I006']['iabi'],'status':'source charges and 15-second duration; prior browser speed multiplier retained'}
assert profiles['I00H']['charges']==profiles['I008']['charges']==5 and profiles['I009']['charges']==3 and profiles['I006']['charges']==2
assert profiles==json.loads((HERE/'profiles.json').read_text())
s=source.read_text()
def rep(old,new):
 global s
 n=s.count(old);assert n==1,(old[:200],n);s=s.replace(old,new,1)
code=(HERE/'defense.js').read_text().replace('__ITEMS__',json.dumps(profiles,separators=(',',':')))
# Runtime helpers initialized before makeWorld, which calls collision.
rep('function releaseDamageEnemy(z,dmg,credit=null){',code+'\nfunction releaseDamageEnemy(z,dmg,credit=null){')
# Collision helpers are called early during execution only after main runtime initialized
rep('function blocked(x,y,r){return sourcePathingBlocked(x,y,r)||buildings.some','function blocked(x,y,r){return sourcePathingBlocked(x,y,r)||defenseBlocked(x,y,r)||buildings.some')
rep('for(const b of buildings)paint(b.x,b.y,b.x+b.w,b.y+b.h);','for(const b of buildings)paint(b.x,b.y,b.x+b.w,b.y+b.h);for(const o of defenseUnits)if(o.hp>0&&o.solid)paint(o.x-o.half,o.y-o.half,o.x+o.half,o.y+o.half);')
rep("map(g=>g.id).join(',');const cacheKey","map(g=>g.id).join(',')+'/d'+defenseRevision;const cacheKey")
# Visible controls in HUD's existing sourceKills styling, keyboard equivalents.
rep('<span>Source destructible B002 · 2,000 HP each.</span></div></section>', '<span>Source destructible B002 · 2,000 HP each.</span></div></section><section class="defensePanel"><small>DEFENSE / SUPPLIES</small><button id="defenseChoice" type="button" title="Cycle defenses · V">Barricade · 0</button><button id="defenseBuild" type="button" title="Build selected defense · B" disabled>B BUILD</button><button id="defenseGrenade" type="button">G GRENADE · 0</button><button id="defenseStim" type="button">X STIMPACK · 0</button><span>V cycle · U dismantle</span></section>')
rep('</style>','.defensePanel{position:fixed;right:15px;bottom:104px;width:175px;padding:9px;background:#09110eeb;border:1px solid #64735c;box-shadow:0 5px 22px #0008;pointer-events:auto;display:grid;gap:5px;z-index:4}.defensePanel small{font-size:9px;letter-spacing:.12em;color:#c6d4a8}.defensePanel span{font-size:9px;color:#aab6a7}.defensePanel button{background:#18231b;color:#e6e9df;border:1px solid #596652;padding:5px 8px;font:600 11px system-ui;cursor:pointer;pointer-events:auto}.defensePanel button:disabled{opacity:.55;cursor:not-allowed}@media(max-width:650px){.defensePanel{right:6px;bottom:104px;width:140px;padding:6px}.defensePanel button{font-size:10px;padding:4px}}</style>')
rep("progressionReset();player.reload=0","progressionReset();defenseReset();player.reload=0")
rep("||['I00E','I006','I007','I009'].includes(l.sourceRawcode);","||!!DEFENSE_ITEMS[l.sourceRawcode]||['I00E','I007'].includes(l.sourceRawcode);")
rep("if(l&&l.type==='source-item'){const weapon=SOURCE_WEAPON_PICKUPS[l.sourceRawcode];","if(l&&l.type==='source-item'){if(DEFENSE_ITEMS[l.sourceRawcode]){defenseTake(l);return}const weapon=SOURCE_WEAPON_PICKUPS[l.sourceRawcode];")
# Legacy immediate use paths removed rather than leaving duplicate actions.
rep("if(l.sourceRawcode==='I006'){l.taken=true;sourceUseStimpack();return}","")
rep("if(l.sourceRawcode==='I009'){l.taken=true;const x=player.x+Math.cos(player.angle)*160,y=player.y+Math.sin(player.angle)*160;releaseEffect('block_044',x,y,0,1.2,true);sourceAreaDamage({x,y},250,150,250);toast('GRENADE USED · AREA DAMAGE');return}","")
rep("nearLoot().type==='source-item'?(SOURCE_WEAPON_PICKUPS", "nearLoot().type==='source-item'?(DEFENSE_ITEMS[nearLoot().sourceRawcode]?'E — COLLECT '+DEFENSE_ITEMS[nearLoot().sourceRawcode].label.toUpperCase():SOURCE_WEAPON_PICKUPS")
# use exact existing actor update + enemy combat pipeline
rep("sourceStoryUpdate(dt);releaseStoryActorsUpdate(dt);sourcePortalCooldown", "sourceStoryUpdate(dt);releaseStoryActorsUpdate(dt);defenseUpdate(dt);sourcePortalCooldown")
rep("const target=releaseChooseEnemyTarget(z,(gameMode==='laststand'?progressionLastStandGate():gateTarget)||player);","const target=defenseTarget(z,releaseChooseEnemyTarget(z,(gameMode==='laststand'?progressionLastStandGate():gateTarget)||player));")
rep("(target!==player&&!target.sourceRef?progressionGateDistance(z,target):dist(z,target))", "(target.defense?defenseDistance(z,target):target!==player&&!target.sourceRef?progressionGateDistance(z,target):dist(z,target))")
rep("if(target.sourceRef)releaseDamageActor(target,releaseRoll", "if(target.defense)defenseDamage(z,target);else if(target.sourceRef)releaseDamageActor(target,releaseRoll")
rep("if(gate){if(!gate.invulnerable){","if(gate){if(!gate.invulnerable&&!s.fromDefense){")
# explicit new drawing entries depth-sorted with source actors.
rep("const things=[];for(const g of gates)","const things=[];for(const o of defenseUnits)if(o.hp>0)things.push({d:o.x+o.y,kind:'defense',o});for(const g of gates)")
rep("else if(t.kind==='building')drawBuilding(o);","else if(t.kind==='defense')defenseDraw(o,p);else if(t.kind==='building')drawBuilding(o);")
rep("if(k==='f'&&active&&!paused)vehicleToggle();","if(k==='f'&&active&&!paused)vehicleToggle();if(k==='v'&&active&&!paused)defenseCycle();if(k==='b'&&active&&!paused)defenseDeploy();if(k==='u'&&active&&!paused)defenseDismantle();if(k==='g'&&active&&!paused)defenseGrenade();if(k==='x'&&active&&!paused)defenseStimpack();")
rep("$('start').addEventListener('click',()=>{", "for(const id of ['defenseChoice','defenseBuild','defenseGrenade','defenseStim'])$(id).addEventListener('mousedown',e=>e.stopPropagation());$('defenseChoice').addEventListener('click',()=>{if(active&&!paused)defenseCycle()});$('defenseBuild').addEventListener('click',defenseDeploy);$('defenseGrenade').addEventListener('click',defenseGrenade);$('defenseStim').addEventListener('click',defenseStimpack);$('start').addEventListener('click',()=>{")
assert re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1]==re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',source.read_text())[1]
manifest=json.loads((HERE/'manifest.json').read_text())
assert hashlib.sha256(s.encode()).hexdigest()==manifest['sha256']
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'game.js';p.write_text(re.search(r'<script>([\s\S]*?)</script>\s*</body>',s)[1]);subprocess.run(['node','--check',str(p)],check=True)
out.write_text(s)
print(out.name,out.stat().st_size,manifest['sha256'])
