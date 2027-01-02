from pathlib import Path
import hashlib,json,re,gzip,base64,subprocess,tempfile
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
source=ROOT/'I_Am_Legend_Defense.html'
out=ROOT/'I_Am_Legend_Utility.html'
if not source.exists():subprocess.run(['python3',str(HERE.parent/'4.3c-defense/rebuild.py')],check=True)
assert hashlib.sha256(source.read_bytes()).hexdigest()=='83063608ef12b19af62ff580bd40f25319b49219a8ab98e872a04ac8dc7c1f8c'
s=source.read_text()
archive_text=re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1]
archive=json.loads(gzip.decompress(base64.b64decode(archive_text)));assert len(archive)==444
def table(name):
 return {o['new_id']:{m['field']:m['value'] for m in o['modifications']} for o in json.loads(archive['source_data/object_data/'+name]['content'])['objects']}
u,t,a=table('war3map.w3u.json'),table('war3map.w3t.json'),table('war3map.w3a.json')
assert t['I00K']['iabi']=='A00Y' and a['A00Y']['Ibl1']=='h00J'
# Independently read exact recovered source trigger, not an inferred effect.
raw=base64.b64decode(archive['conversion/raw/block_003.bin']['content']).decode('latin1')
raw=raw.replace('\r','\n')
f=lambda n:re.search(r'function '+n+r' takes .*?endfunction',raw,re.S)[0]
assert "'h00J'" in f('Trig_light_Conditions')
radius=float(re.search(r'GetUnitsInRangeOfLocMatching\(([\d.]+),GetUnitLoc\(GetAttackedUnitBJ\(\)\)',f('Trig_light_Actions'))[1])
lo,hi=map(float,re.search(r'GetRandomReal\(([\d.]+),([\d.]+)\)',f('Trig_light_Func002002')) .groups())
profile={'label':'Ultra-Violet Light','rawcode':'h00J','ability':'A00Y','charges':1,'chargeSource':'one placement per story item, inherited base charge not recovered','hp':u['h00J']['uhpm'],'buildTime':u['h00J']['ubld'],'solid':True,'half':32,'pathing':u['h00J']['upat'],'range':u['h00J']['ua1r'],'cooldown':u['h00J']['ua1c'],'splashRange':radius,'minDamage':lo,'maxDamage':hi,'sourceTrigger':'Trig_light_Actions'}
assert profile['hp']==400 and profile['buildTime']==7 and profile['range']==400 and (radius,lo,hi)==(350,200,250)
assert t['I005']['unam']=='TRIGSTR_669' and t['I005']['utub']=='TRIGSTR_670'
profiles={'uv':profile,'scope':{'rawcode':'I005','base':'tels','sourceDescription':'TRIGSTR_670','status':'source passive carried night vision; browser 1.5x night gradient reach and optional free-roam-only pickup; no original placement or exact inherited numeric bonus recovered'}}
assert profiles==json.loads((HERE/'profiles.json').read_text())
def rep(old,new):
 global s
 n=s.count(old);assert n==1,(old[:180],n);s=s.replace(old,new,1)
code=(HERE/'utility.js').read_text().replace('__UV_SPEC__',json.dumps(profile,separators=(',',':')))
rep('function defenseReset(){',code+'\nfunction defenseReset(){')
rep('function defensePositionValid(x,y,half,solid){','function defensePositionValid(x,y,half,solid,missionSite=null){')
rep("].some(k=>SOURCE_STORY_REGIONS[k]&&sourceStoryInside(k,x,y)))", "].some(k=>k!==missionSite&&SOURCE_STORY_REGIONS[k]&&sourceStoryInside(k,x,y)))")
# Check the same collision geometry used by projectile stepping, with conservative
# ray samples and padded terrain/gates so a narrow obstacle cannot be skipped.
rep('for(let r=o.half+6;r<d;r+=18){','for(let r=o.half+5;r<d;r+=4){')
rep('if(sourcePathingBlocked(x,y,2)||buildings.some(b=>x>b.x&&x<b.x+b.w&&y>b.y&&y<b.y+b.h)||gates.some(g=>!g.destroyed&&!g.open&&(g.hp===null||g.hp>0)&&Math.abs(x-g.x)<60*g.scale&&Math.abs(y-g.y)<22*g.scale))return false','if(sourcePathingBlocked(x,y,4)||buildings.some(b=>x>b.x-2&&x<b.x+b.w+2&&y>b.y-2&&y<b.y+b.h+2)||gates.some(g=>!g.destroyed&&!g.open&&(g.hp===null||g.hp>0)&&Math.abs(x-g.x)<60*g.scale+4&&Math.abs(y-g.y)<22*g.scale+4))return false')
rep("if(o.kind==='I008'){const z=infected.find", "if(o.kind==='I00K'){uvAttack(o,d);continue}\n  if(o.kind==='I008'){const z=infected.find")
rep("for(const o of defenseUnits){if(o.hp<=0)continue;const d=DEFENSE_ITEMS[o.kind];","for(const o of defenseUnits){if(o.hp<=0)continue;o.uvFlash=Math.max(0,(o.uvFlash||0)-dt);const d=DEFENSE_ITEMS[o.kind];")
rep("if(o.kind==='I00I'&&releaseDrawSprite", "if(o.kind==='I00K'){uvDraw(o,p)}else if(o.kind==='I00I'&&releaseDrawSprite")
rep("const has067=storyUVLightStructures.some(o=>sourceStoryInside('region067',o.x,o.y));","const has067=uvSiteHas('region067',true);")
rep("const has068=storyUVLightStructures.some(o=>sourceStoryInside('region068',o.x,o.y));","const has068=uvSiteHas('region068',true);")
rep("!storyUVLightStructures.some(o=>sourceStoryInside(sourceStoryInside('region067')?'region067':'region068',o.x,o.y))","!uvSiteHas(sourceStoryInside('region067')?'region067':'region068')")
rep("if(storyUVLightStructures.some(o=>sourceStoryInside(region,o.x,o.y))){toast('UV LIGHT ALREADY BUILT AT THIS SITE');return}storyUVLightItems--;storyUVLightStructures.push({rawcode:'h00J',x:player.x,y:player.y,region});toast('A00Y · UV LIGHT CONSTRUCTED · '+storyUVLightItems+' ITEMS REMAIN');return","if(uvSiteHas(region)){toast('UV LIGHT ALREADY BUILT OR UNDER CONSTRUCTION AT THIS SITE');return}uvConstruct(region);return")
rep("if(gameMode==='story')for(const o of storyUVLightStructures)things.push({d:o.x+o.y,kind:'uv-light',o});","")
rep("!storyUVLightStructures.some(o=>o.region==='region067')","!uvSiteHas('region067',true)")
rep("!storyUVLightStructures.some(o=>o.region==='region068')","!uvSiteHas('region068',true)")
# Scope passive pickup; no original gameplay drop table modified.
rep("||['I00E','I007'].includes(l.sourceRawcode);","||['I00E','I007','I005'].includes(l.sourceRawcode);")
rep("if(l&&l.type==='source-item'){if(DEFENSE_ITEMS[l.sourceRawcode])","if(l&&l.type==='source-item'){if(l.sourceRawcode==='I005'){if(!utilityTakeScope(l))toast('NIGHT VISION SCOPE ALREADY EQUIPPED');return}if(l.sourceRawcode==='I00K'){toast('UV LIGHT · STORY MISSION CONSTRUCTION ITEM');return}if(DEFENSE_ITEMS[l.sourceRawcode])")
rep("nearLoot().sourceRawcode==='I00E'?'E — DEPLOY AMMO DROP':","nearLoot().sourceRawcode==='I00E'?'E — DEPLOY AMMO DROP':nearLoot().sourceRawcode==='I005'?'E — EQUIP NIGHT VISION SCOPE':")
rep("progressionReset();defenseReset();player.reload","progressionReset();defenseReset();utilityReset();player.reload")
rep("}active=true;paused=false;dead=false;last=performance.now();$('menu')","}utilitySpawnScope();active=true;paused=false;dead=false;last=performance.now();$('menu')")
rep('<span>V cycle · U dismantle</span></section>','<span>V cycle · U dismantle</span><span id="utilitySight">NIGHT SCOPE · NONE</span></section>')
rep('const g=ctx.createRadialGradient(vw/2,vh/2,45,vw/2,vh/2,Math.max(vw,vh)*.58);','const sight=utilityNightRadius(),g=ctx.createRadialGradient(vw/2,vh/2,sight.inner,vw/2,vh/2,sight.outer);')
assert re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1]==archive_text
manifest=json.loads((HERE/'manifest.json').read_text());assert hashlib.sha256(s.encode()).hexdigest()==manifest['sha256'] and len(s.encode())==manifest['bytes']
out.write_text(s)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'game.js';p.write_text(re.search(r'<script>([\s\S]*?)</script>\s*</body>',s)[1]);subprocess.run(['node','--check',str(p)],check=True)
print(out.name,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
