// Recovered Warcraft save-code codec and explicitly versioned browser character profiles.
// Original save code is a corruption check, not authentication or encryption.
const SAVE_SPEC=__SAVE_SPEC__;
const SAVE_STORAGE_KEY='ial.4.3c.character.v1';
let profileQueued=null,profileStarted=false,profileLastExport='',profileStoryBaseline=0;
let profileStatAnchor={level:1,...SAVE_SPEC.hero.browserBaseStats},profileUnarmed=false,profileWeaponRestricted=false,profileOwnedWeapons=new Set();
function profileNameNormalize(name){
 const n=String(name??'').trim();if(n.length<1||n.length>48||!/^[\x20-\x7e]+$/.test(n))throw Error('Enter the original player name (1–48 printable ASCII characters).');
 return n.toLowerCase();
}
function profileNameHash(name){
 const n=profileNameNormalize(name);let a=0,b=0;
 for(const c of n){let i=SAVE_SPEC.hashAlphabet.indexOf(c);if(i<0)i=73;
  for(let l=0;l<SAVE_SPEC.hashRounds;l++){a=(b-Math.imul(a,i)+SAVE_SPEC.hashP)|0;b=(a+Math.imul(b,SAVE_SPEC.hashQ)+i)|0}
 }
 if(a===-2147483648)throw Error('This name cannot be represented by the recovered signed hash.');
 return Math.abs(a)%SAVE_SPEC.nameHashMod;
}
function profileChecksum(p,h){
 const {level,str,int,agi,gold}=p;
 const n=(Math.imul(Math.imul(str-level,level),int+gold)+Math.imul(h,gold-int)+Math.imul(int,Math.imul(agi,agi)-level)-Math.imul(gold-int,int))|0;
 if(n===-2147483648)throw Error('Checksum overflow in recovered signed arithmetic.');
 return Math.abs(n)%SAVE_SPEC.checksumMod;
}
function profileValidFields(p,maxGold=SAVE_SPEC.maxGold){
 if(!p||!Number.isSafeInteger(p.level)||p.level<1||p.level>SAVE_SPEC.maxLevel)throw Error('Invalid hero level.');
 for(const k of ['str','int','agi'])if(!Number.isSafeInteger(p[k])||p[k]<0||p[k]>SAVE_SPEC.maxStat)throw Error('Invalid hero stat: '+k);
 if(!Number.isSafeInteger(p.gold)||p.gold<0||p.gold>maxGold)throw Error('Gold outside supported range.');
}
function profileCodeEncode(name,p){
 profileValidFields(p);
 const h=profileNameHash(name),vals=[p.level,p.str,p.int,p.agi,p.gold,profileChecksum(p,h),h],bits=[];
 for(let i=0;i<vals.length;i++)for(let b=SAVE_SPEC.widths[i]-1;b>=0;b--)bits.push((vals[i]>>>b)&1);
 const alphabet=SAVE_SPEC.alphabet+SAVE_SPEC.repairSymbol;let code='';
 for(let o=0;o<bits.length;o+=6){let v=0;for(let i=0;i<6;i++)v|=(bits[o+i]||0)<<i;code+=alphabet[v]}
 return code.slice(0,6)+'-'+code.slice(6);
}
function profileCodeFields(name,code){
 const alphabet=SAVE_SPEC.alphabet+SAVE_SPEC.repairSymbol,bits=[];
 if(code.length!==12)throw Error('Incorrect code length.');
 for(const c of code){const index=alphabet.indexOf(c);if(index<0)throw Error('Invalid code character.');for(let i=0;i<6;i++)bits.push((index>>>i)&1)}
 let k=0;const values=SAVE_SPEC.widths.map(width=>{let v=0;for(let i=0;i<width;i++)v=(v<<1)|bits[k++];return v});
 const [level,str,int,agi,gold,sum,h]=values,p={level,str,int,agi,gold};profileValidFields(p);
 if(h!==profileNameHash(name)||sum!==profileChecksum(p,h))throw Error('Invalid code: player name or checksum does not match.');
 p.xp=heroThreshold(p.level);p.name=profileNameNormalize(name);return p;
}
function profileFillMissing(s,len){
 const out=[];
 function fill(prefix,i){if(prefix.length===len){if(i===s.length)out.push(prefix);return}
  if(s.length-i>len-prefix.length)return;if(i<s.length)fill(prefix+s[i],i+1);
  if(len-prefix.length>s.length-i)fill(prefix+SAVE_SPEC.repairSymbol,i);
 }
 fill('',0);return [...new Set(out)];
}
function profileCodeDecode(name,input){
 const n=profileNameNormalize(name);let s=String(input??'').trim();if(s.length>2048)throw Error('Code is too long.');
 s=s.replace(/^-load\s+/i,'').replace(/\|c(?:ff66ff66|ffffcc00|ff0080ff)([^|]?)\|r/gi,(_,c)=>c||SAVE_SPEC.repairSymbol);
 const alphabet=SAVE_SPEC.alphabet+SAVE_SPEC.repairSymbol,parts=s.split('-');
 if(parts.length>2||!parts.every(p=>[...p].every(c=>alphabet.includes(c))))throw Error('Invalid code characters or separators.');
 const count=parts.join('').length;
 if(count<6||count>12||parts.length===2&&parts.some(p=>p.length>6))throw Error('Invalid save-code length.');
 if(count===12)return {...profileCodeFields(n,parts.join('')),recoveredSymbols:0};
 // Original charset has 63 symbols, so index 63 vanished when printed.
 // Only insert that known missing value, and never accept an ambiguous result.
 const candidates=parts.length===2?profileFillMissing(parts[0],6).flatMap(a=>profileFillMissing(parts[1],6).map(b=>a+b)):profileFillMissing(s,12);
 const matches=new Map();
 for(const c of candidates){try{const p=profileCodeFields(n,c);matches.set(c,p)}catch{}}
 if(matches.size!==1)throw Error(matches.size?'Ambiguous shortened legacy code; use the complete code.':'Invalid code: no checksum-valid legacy reconstruction.');
 return {...matches.values().next().value,recoveredSymbols:12-count};
}
function profileLevelForXp(xp){let level=1;for(let i=2;i<=SAVE_SPEC.maxLevel&&heroThreshold(i)<=xp;i++)level=i;return level}
function profileStats(level=heroLevel()){
 const d=Math.max(0,level-profileStatAnchor.level),g=SAVE_SPEC.hero.growth;
 return {str:Math.min(SAVE_SPEC.maxStat,profileStatAnchor.str+d*g.str),int:Math.min(SAVE_SPEC.maxStat,profileStatAnchor.int+d*g.int),agi:Math.min(SAVE_SPEC.maxStat,profileStatAnchor.agi+d*g.agi)};
}
function profileRenderStats(){const s=profileStats();rewardText('heroStats','STR '+s.str+' · INT '+s.int+' · AGI '+s.agi)}
function profileSnapshot(name){return {name:profileNameNormalize(name),level:heroLevel(),...profileStats(),gold:progressionGold,xp:Math.floor(heroXp())}}
function profileBrowserPayload(p){return [SAVE_SPEC.browserVersion,p.name,p.level,p.str,p.int,p.agi,p.gold,p.xp]}
function profileBrowserHash(p){let h=2166136261;for(const c of JSON.stringify(profileBrowserPayload(p)))h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;return h.toString(16).padStart(8,'0')}
function profileBrowserValidate(p){
 profileValidFields(p,SAVE_SPEC.browserMaxGold);
 if(p.name!==profileNameNormalize(p.name)||!Number.isSafeInteger(p.xp)||p.xp<0||p.xp>heroThreshold(SAVE_SPEC.maxLevel)||profileLevelForXp(p.xp)!==p.level)throw Error('Inconsistent browser character profile.');
}
function profileBrowserEncode(p){profileBrowserValidate(p);return SAVE_SPEC.browserPrefix+JSON.stringify({v:SAVE_SPEC.browserVersion,name:p.name,level:p.level,str:p.str,int:p.int,agi:p.agi,gold:p.gold,xp:p.xp,check:profileBrowserHash(p)})}
function profileBrowserDecode(input,name=null){
 const text=String(input??'').trim();if(text.length>2048||!text.startsWith(SAVE_SPEC.browserPrefix))throw Error('Invalid browser character profile.');
 let p;try{p=JSON.parse(text.slice(SAVE_SPEC.browserPrefix.length))}catch{throw Error('Malformed browser profile.')}
 if(!p||Array.isArray(p)||Object.keys(p).sort().join(',')!=='agi,check,gold,int,level,name,str,v,xp'||p.v!==SAVE_SPEC.browserVersion||typeof p.name!=='string'||typeof p.check!=='string')throw Error('Unsupported browser profile format.');
 profileBrowserValidate(p);if(p.check!==profileBrowserHash(p))throw Error('Browser profile checksum mismatch.');
 if(name!==null&&profileNameNormalize(name)!==p.name)throw Error('Browser profile belongs to another player name.');
 return {name:p.name,level:p.level,str:p.str,int:p.int,agi:p.agi,gold:p.gold,xp:p.xp,recoveredSymbols:0};
}
function profileRead(name,input){const s=String(input??'').trim();return s.startsWith(SAVE_SPEC.browserPrefix)?profileBrowserDecode(s,name):profileCodeDecode(name,s)}
function profileSpawn(){
 const b=gameMode==='laststand'?PROGRESSION_LS_START:SAVE_SPEC.spawnBox,cx=(b[0]+b[2])/2,cy=(b[1]+b[3])/2;
 if(!blocked(cx,cy,player.r))return {x:cx,y:cy};
 let best=null,score=Infinity;
 for(let y=Math.ceil((b[1]+16)/32)*32;y<=b[3]-16;y+=32)for(let x=Math.ceil((b[0]+16)/32)*32;x<=b[2]-16;x+=32){const d=Math.hypot(x-cx,y-cy);if(d<score&&!blocked(x,y,player.r)){best={x,y};score=d}}
 if(!best)throw Error('No walkable source character-load position.');return best;
}
function profileResetInitial(){
 profileStarted=true;profileStoryBaseline=0;profileStatAnchor={level:1,...SAVE_SPEC.hero.browserBaseStats};profileUnarmed=false;profileWeaponRestricted=false;profileOwnedWeapons=new Set();profileRenderStats();
}
function profileApply(p,live=false){
 profileBrowserValidate(p);const pos=profileSpawn(); // Validate fully before changing state.
 if(live){
  // Source removes every player-owned unit. Keep world/mission timers and
  // already-spent marine/vehicle triggers; clear the browser-owned units.
  if(vehicleOwnedRef!==null){const v=vehicles.find(v=>v.sourceRef===vehicleOwnedRef);if(v){v.hp=0;v.destroyed=true;v.locked=true}vehicleOwnedRef=null;vehicleRender()}
  for(const a of rankMarines){a.alive=false;a.removed=true;a.hp=0;a.orderTarget=null;a.route=null}marineRender();
  defenseReset();utilityReset();rankSupplyRevive=0;rankSupplyRender();
  rewardMotivateUntil=0;rewardMotivateReady=0;rewardFlareStock=0;rewardFlares=[];rewardRender();
  // Existing hostile units are unchanged; only the player's old projectiles vanish.
  shots=[];
 }
 heroCombatXp=p.xp;profileStoryBaseline=storyXp;heroLastLevel=p.level;profileStatAnchor={level:p.level,str:p.str,int:p.int,agi:p.agi};
 progressionGold=p.gold;progressionRank=progressionRankAt(p.gold);kills=p.gold;progressionWeaponKills=Object.fromEntries(Object.keys(SOURCE_WEAPONS).map(k=>[k,0]));progressionOtherKills=0;progressionRender();heroRender();
 player.x=pos.x;player.y=pos.y;player.angle=270*Math.PI/180;player.hp=100;player.stamina=100;player.invuln=0;player.vehicle=null;player.reload=0;player.cooldown=0;player.stimpackTimer=0;interior=null;vehicleInside.clear();releaseInSewer=false;sourcePortalCooldown=.75;
 // N008 is No Weapon. Last Stand keeps its existing starter rifle and sector
 // so an imported character does not start outside the isolated defense mode.
 selectedWeapon='m16';profileOwnedWeapons=new Set();profileUnarmed=gameMode!=='laststand';profileWeaponRestricted=profileUnarmed;
 weaponMags=Object.fromEntries(Object.entries(SOURCE_WEAPONS).map(([k,w])=>[k,profileUnarmed?0:w.mag]));
 player.ammo=profileUnarmed?0:weaponSpec().mag;player.reserve=profileUnarmed?0:200;document.querySelectorAll('[data-weapon]').forEach(b=>b.classList.toggle('active',!profileUnarmed&&b.dataset.weapon===selectedWeapon));
 rewardText('weaponLabel',profileUnarmed?'UNARMED · FIND SOURCE WEAPON':weaponSpec().label+' · SOURCE AMMO');rewardText('kills',String(kills));
 keys.clear();mouse.down=false;profileRenderStats();toast('CHARACTER LOADED · LEVEL '+p.level+' · '+p.gold+' GOLD');
}
function profileWeaponSelect(id,fromPickup){
 if(!profileWeaponRestricted)return false;
 if(!SOURCE_WEAPONS[id])return true;
 if(fromPickup&&!profileOwnedWeapons.has(id)){profileOwnedWeapons.add(id);weaponMags[id]=SOURCE_WEAPONS[id].mag}
 if(!profileOwnedWeapons.has(id)){toast('WEAPON NOT COLLECTED');return true}
 if(profileUnarmed){
  profileUnarmed=false;selectedWeapon=id;player.ammo=weaponMags[id];player.reload=0;player.cooldown=0;
  document.querySelectorAll('[data-weapon]').forEach(b=>b.classList.toggle('active',b.dataset.weapon===id));rewardText('weaponLabel',weaponSpec().label+' · SOURCE AMMO');return true;
 }
 return false;
}
function profileLoadAllowed(){return !profileStarted||active&&paused&&!dead&&elapsed<SAVE_SPEC.loadCutoff}
function profileNote(s){rewardText('profileStatus',s)}
function profileMenuRender(){
 const writable=profileStarted&&(active||dead);$('profileSave').disabled=!writable;$('profileExact').disabled=!writable;
 $('profileLoad').disabled=!profileLoadAllowed();$('profileRestore').disabled=!profileLoadAllowed();$('profileClear').disabled=!profileQueued;
}
function profileRequestLoad(p){
 if(!profileLoadAllowed())throw Error('Character loading closes after 140 game seconds. Open a new game to load.');
 profileBrowserValidate(p);
 if(!profileStarted){profileQueued={...p};profileNote('Queued: level '+p.level+' · '+p.gold+' gold. Start the selected mode.');profileMenuRender();return}
 profileApply(p,true);profileNote('Character replaced. World and mission progress were not loaded.');profileMenuRender();
}
function profileSaveAction(exact=false){
 try{
  if(!profileStarted||(!active&&!dead))throw Error('Start a game before saving a character.');
  const p=profileSnapshot($('profileName').value),data=profileBrowserEncode(p);
  let stored=false;try{localStorage.setItem(SAVE_STORAGE_KEY,data);stored=true}catch{}
  profileLastExport=data;
  const original=p.gold<=SAVE_SPEC.maxGold&&!exact;
  $('profileCode').value=original?profileCodeEncode(p.name,p):data;
  profileNote((original?'Source-format code (level only).':'Exact browser character profile.')+' '+(stored?'Saved to local browser slot.':'Local storage unavailable; copy the text for recovery.'));
 }catch(e){profileNote(e.message)}
}
function profileLoadAction(){
 try{const p=profileRead($('profileName').value,$('profileCode').value);profileRequestLoad(p);if(p.recoveredSymbols)profileNote($('profileStatus').textContent+' Recovered '+p.recoveredSymbols+' missing source symbol(s).')}catch(e){profileNote(e.message)}
}
function profileRestoreAction(){
 try{if(!profileLoadAllowed())throw Error('Character loading is closed.');const data=localStorage.getItem(SAVE_STORAGE_KEY);if(!data)throw Error('No local character saved.');
  const p=profileBrowserDecode(data);profileRequestLoad(p);$('profileName').value=p.name;$('profileCode').value=data;
 }catch(e){profileNote(e.message||'Local storage unavailable. Paste a saved code.')}
}
function profileStartQueued(){
 profileResetInitial();const p=profileQueued;profileQueued=null;
 if(p){try{profileApply(p,false);profileNote("Loaded level "+p.level+" · "+p.gold+" gold. Character only; new world.")}catch(e){profileNote(e.message);toast('LOAD FAILED · STARTING NEW CHARACTER')}}
 profileMenuRender();
}
