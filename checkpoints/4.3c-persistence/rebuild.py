from pathlib import Path
import hashlib,json,re,gzip,base64,tempfile,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
source=ROOT/'I_Am_Legend_Vehicles.html';out=ROOT/'I_Am_Legend_Persistence.html'
if not source.exists():subprocess.run(['python3',str(HERE.parent/'4.3c-vehicles/rebuild.py')],check=True)
parent_sha='6d0cb4ba4c828be406d07733549afdaa8f73a6e3e8871ebebb12bf0adbc744c0'
assert hashlib.sha256(source.read_bytes()).hexdigest()==parent_sha
s=source.read_text();archive_text=re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1];archive=json.loads(gzip.decompress(base64.b64decode(archive_text)));assert len(archive)==444
raw=base64.b64decode(archive['conversion/raw/block_003.bin']['content']).decode('latin1').replace('\r','\n')
f=lambda n:re.search(r'function '+n+r' takes .*?endfunction',raw,re.S)[0]
save=f('Trig_Save_Actions');load=f('Trig_Load_Copy_Actions');overflow=f('Overflow')
alphabet=re.search(r'set udg_charSet="([^"]+)"',raw)[1]
ha=re.search(r'local string charSet="([^"]+)"',overflow)[1]
hp=int(re.search(r'local integer p=(0x\w+)',overflow)[1],16);hq=int(re.search(r'local integer q=(0x\w+)',overflow)[1],16)
rounds=int(re.search(r'exitwhen l>(\d+)',overflow)[1])
fields=[(name,int(mx)) for name,mx in re.findall(r'call Savecode_Save\((\w+),(\d+)\)',save)]
assert fields==[('level',100),('str',255),('int',255),('agi',255),('gold',20000),('crappychecksum',4095),('namehash',16383)]
assert sum(v.bit_length() for _,v in fields)==72 and len(alphabet)==63 and '~' not in alphabet
assert 'udg_powers[i]*udg_bits[count+i]' in f('Savecode_Encode') and 'ModuloInteger(count,36)' in f('Savecode_Encode') and 'udg_bits[bitIndex+d]=1' in f('FlagBits') and 'udg_bits[bitIndex+bitsRequired]' in f('Savecode_Load')
assert 'set udg_passA=udg_passB-udg_passA*i+p' in overflow and 'set udg_passB=udg_passA+udg_passB*q+i' in overflow
assert '(str-level)*level*(int+gold)+namehash*(gold-int)+int*(agi*agi-level)-(gold-int)*int' in save
assert 'namehash=ModuloInteger(namehash,16384)' in save and 'crappychecksum=ModuloInteger(crappychecksum,4096)' in save
assert 'call DisableTrigger(gg_trg_Load_Copy)' in f('Trig_Load_Turn_Off_Actions')
cutoff=float(re.search(r'TriggerRegisterTimerEventSingle\(gg_trg_Load_Turn_Off,([\d.]+)\)',f('InitTrig_Load_Turn_Off'))[1])
assert cutoff==140 and 'CreateNUnitsAtLoc(1,\'N008\',GetTriggerPlayer(),udg_Point2,270.00)' in load and 'GetRectCenter(gg_rct_Rect_031)' in load and 'RemoveUnit(GetEnumUnit())' in f('Trig_Load_Copy_Func034002')
box=[float(x)+16384 for x in re.search(r'set gg_rct_Rect_031=Rect\(([^\n]+)\)',raw)[1].split(',')]
u={o['new_id']:{m['field']:m['value'] for m in o['modifications']} for o in json.loads(archive['source_data/object_data/war3map.w3u.json']['content'])['objects'] if o['new_id']!='\x00'*4}
h=u['N008'];assert h['uagi']==15 and h['ustp']==2 and h['uagp']==1 and h['uinp']==1 and 'ustr' not in h and 'uint' not in h
spec={'alphabet':alphabet,'repairSymbol':'~','hashAlphabet':ha,'hashP':hp,'hashQ':hq,'hashRounds':rounds,'nameHashMod':16384,'checksumMod':4096,'fields':[dict(name=n,max=v) for n,v in fields],'widths':[v.bit_length() for _,v in fields],'maxLevel':100,'maxStat':255,'maxGold':20000,'loadCutoff':cutoff,'spawnBox':box,'sourceHero':'N008','hero':{'browserBaseStats':{'str':20,'int':15,'agi':h['uagi']},'growth':{'str':int(h['ustp']),'int':int(h['uinp']),'agi':int(h['uagp'])},'status':'Source N008 agility/growth fields; inherited base strength/intelligence missing, explicit browser baselines 20/15; stats saved and displayed, no invented combat modifier.'},'browserVersion':1,'browserPrefix':'IALB1:','browserMaxGold':1000000000,'status':'Exact source field bit order, ASCII name hash with signed 32-bit wrapping, checksum, 140-second load gate. 63-symbol source alphabet repaired by ~ for index 63; missing legacy symbols recoverable only with unique validation. Browser profile preserves exact XP and higher gold; character-only, not world or inventory.'}
assert spec==json.loads((HERE/'profiles.json').read_text())
def rep(old,new):
 global s
 n=s.count(old);assert n==1,(old[:180],n);s=s.replace(old,new,1)
rep('function rankSupplyReset(){',(HERE/'character_save.js').read_text().replace('__SAVE_SPEC__',json.dumps(spec,separators=(',',':')))+'\nfunction rankSupplyReset(){')
rep('heroCombatXp+storyXp))','heroCombatXp+storyXp-profileStoryBaseline))')
rep('function heroReset(){heroCombatXp=0;heroLastLevel=1;storyXp=0;heroRender()}','function heroReset(){heroCombatXp=0;heroLastLevel=1;storyXp=0;profileStoryBaseline=0;heroRender()}')
rep("if(lv>heroLastLevel){heroLastLevel=lv;toast('HERO LEVEL '+lv)}","if(lv>heroLastLevel){heroLastLevel=lv;toast('HERO LEVEL '+lv)}profileRenderStats()")
rep('function selectWeapon(id){if(!SOURCE_WEAPONS[id]||player.vehicle||id===selectedWeapon)return;','function selectWeapon(id,fromPickup=false){if(!SOURCE_WEAPONS[id]||player.vehicle)return;if(profileWeaponSelect(id,fromPickup)||id===selectedWeapon)return;')
rep('l.taken=true;selectWeapon(weapon);','l.taken=true;selectWeapon(weapon,true);')
rep('function reload(){const w=weaponSpec();','function reload(){if(profileUnarmed){toast(\'UNARMED · FIND SOURCE WEAPON\');return}const w=weaponSpec();')
rep('function fire(){if(player.vehicle){vehicleTankFire();return}if(player.cooldown','function fire(){if(player.vehicle){vehicleTankFire();return}if(profileUnarmed)return;if(player.cooldown')
rep("player.vehicle?'VEHICLE STATUS':weaponSpec().label+' · SOURCE AMMO'","player.vehicle?'VEHICLE STATUS':profileUnarmed?'UNARMED · FIND SOURCE WEAPON':weaponSpec().label+' · SOURCE AMMO'")
rep('heroReset();vehicleReset();utilitySpawnScope();active=true;paused=false;dead=false;','heroReset();vehicleReset();utilitySpawnScope();active=true;paused=false;dead=false;profileStartQueued();')
rep("$('start').textContent='RESUME'}else","$('start').textContent='RESUME';profileMenuRender()}else")
rep("$('start').textContent='RESTART';$('start').onclick","$('start').textContent='RESTART';profileMenuRender();$('start').onclick")
rep('<span id="heroLevel">LEVEL 1 · 0 XP / 50</span>','<span id="heroLevel">LEVEL 1 · 0 XP / 50</span><span id="heroStats">STR 20 · INT 15 · AGI 15</span>')
rep('<button id="start">ENTER THE CITY</button>','''<button id="start">ENTER THE CITY</button><details id="profilePanel" class="profilePanel"><summary>CHARACTER SAVE / LOAD</summary><label for="profileName">PLAYER NAME (original name for old codes)</label><input id="profileName" type="text" value="Player" maxlength="48" autocomplete="off"><label for="profileCode">SAVE CODE OR BROWSER PROFILE</label><textarea id="profileCode" rows="3" maxlength="2048" spellcheck="false" placeholder="Paste a save code"></textarea><div class="profileButtons"><button type="button" id="profileSave" disabled>SAVE CHARACTER</button><button type="button" id="profileExact" disabled>EXACT PROFILE</button><button type="button" id="profileLoad">LOAD CODE</button><button type="button" id="profileRestore">RESTORE LOCAL</button><button type="button" id="profileClear" disabled>CLEAR QUEUED</button></div><p class="profileHint">Character only. Loading replaces the character and owned units; mission/world progress is not saved. Load before 140 game seconds.</p><p id="profileStatus" role="status" aria-live="polite">Save a character or paste a code before starting.</p></details>''')
rep('.sheet h2{font-size:26px;letter-spacing:.12em}', '''.sheet h2{font-size:26px;letter-spacing:.12em}
#menu .sheet{max-height:calc(100vh - 40px);max-height:calc(100dvh - 40px);overflow-y:auto;box-sizing:border-box}
.profilePanel{margin:12px 0;text-align:left;border:1px solid #63705d;padding:10px;color:#d7dec3;font-size:11px}
.profilePanel summary{cursor:pointer;letter-spacing:.08em;font-weight:700}
.profilePanel label{display:block;margin:10px 0 4px;font-size:10px}
.profilePanel input,.profilePanel textarea{box-sizing:border-box;width:100%;background:#101810;border:1px solid #586751;color:#e6edd5;padding:7px;font:12px system-ui}
.profilePanel textarea{resize:vertical;overflow-wrap:anywhere}
.profileButtons{display:flex;flex-wrap:wrap;gap:5px;margin:8px 0}
.profileButtons button{color:#e6edd5;background:#18231b;border:1px solid #65745c;padding:6px;cursor:pointer;font:600 10px system-ui}
.profileButtons button:disabled{opacity:.45;cursor:not-allowed}
.profileHint,#profileStatus{font-size:10px;line-height:1.4;margin:6px 0;white-space:normal;overflow-wrap:anywhere}
#profileStatus{color:#d8c88c}''')
rep("$('start').addEventListener('click',()=>{if(active&&paused)togglePause();else if(!active)start()});","$('profileSave').addEventListener('click',()=>profileSaveAction(false));$('profileExact').addEventListener('click',()=>profileSaveAction(true));$('profileLoad').addEventListener('click',profileLoadAction);$('profileRestore').addEventListener('click',profileRestoreAction);$('profileClear').addEventListener('click',()=>{profileQueued=null;profileNote('Queued character cleared.');profileMenuRender()});$('start').addEventListener('click',()=>{if(active&&paused)togglePause();else if(!active)start()});")
assert re.search(r'<script id="consolidated-source-archive" type="application/octet-stream">([^<]+)</script>',s)[1]==archive_text
manifest=json.loads((HERE/'manifest.json').read_text());assert hashlib.sha256(s.encode()).hexdigest()==manifest['sha256'] and len(s.encode())==manifest['bytes']
out.write_text(s)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'game.js';p.write_text(re.search(r'<script>([\s\S]*?)</script>\s*</body>',s)[1]);subprocess.run(['node','--check',str(p)],check=True)
print(out.name,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
