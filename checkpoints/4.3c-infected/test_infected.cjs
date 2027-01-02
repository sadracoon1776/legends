/* Headless engine regression: real Canvas raster, simulated DOM and WebAudio calls.
   Does not claim an actual browser test. */
const fs=require('fs'),vm=require('vm'),assert=require('assert'),zlib=require('zlib'),crypto=require('crypto');
const {createCanvas,Image}=require('@napi-rs/canvas');
const path=require('path');
const root=path.resolve(__dirname,'../..');
const candidate=path.join(root,'I_Am_Legend_Infected.html');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const templates=new Map();
function prepare(file,storage=new Map()){
 let template=templates.get(file);
 if(!template){
  const html=fs.readFileSync(file,'utf8'),scripts=[...html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)];
  const archiveText=scripts.find(m=>m[1].includes('consolidated-source-archive'))[2].trim();
  template={html,scripts,archiveText,data:JSON.parse(zlib.gunzipSync(Buffer.from(archiveText,'base64'))),aux:scripts.filter(m=>!m[1].includes('application/octet-stream')&&m[1]!=='').map(m=>new vm.Script(m[2]))};
  templates.set(file,template);
 }
 const {html,scripts,archiveText,data}=template;
 const ids=new Map();const wins={};const shots=[];let playCalls=0;let currentTime=0;const timers=[];
 class Elem{
  constructor(tag='div',id=''){this.tagName=tag;this.id=id;this.style={};this.dataset={};this.children=[];this._listeners={};this.textContent='';this._html='';this.value='';this._classes=new Set();this.classList={add:(...xs)=>xs.forEach(x=>this._classes.add(x)),remove:(...xs)=>xs.forEach(x=>this._classes.delete(x)),contains:x=>this._classes.has(x),toggle:(x,state)=>{const on=state===undefined?!this._classes.has(x):state;on?this._classes.add(x):this._classes.delete(x);return on}};if(tag==='canvas')this.canvas=createCanvas(1280,800)}
  set width(v){if(this.canvas)this.canvas.width=v;this._width=v}get width(){return this.canvas?.width??this._width}set height(v){if(this.canvas)this.canvas.height=v;this._height=v}get height(){return this.canvas?.height??this._height}
  getContext(t){return this.canvas.getContext(t)}set innerHTML(x){this._html=x;this.children=[]}get innerHTML(){return this._html}append(...xs){this.children.push(...xs)}setAttribute(k,v){this[k]=v}querySelector(t){return get(this.id+':'+t)}querySelectorAll(){return []}addEventListener(k,v){(this._listeners[k]??=[]).push(v)}emit(k,e={}){for(const f of this._listeners[k]||[])f(e)}pause(){}
 }
 for(const m of html.matchAll(/<([a-zA-Z]+)[^<>]*?\bid="([^"]+)"[^<>]*>/g)){
  const e=new Elem(m[1],m[2]);const cls=m[0].match(/\bclass="([^"]*)"/);if(cls)e.classList.add(...cls[1].split(/\s+/));ids.set(m[2],e)
 }
 function get(id){if(!ids.has(id))ids.set(id,new Elem('div',id));return ids.get(id)}
 const weaponEls=[...html.matchAll(/data-weapon="([^"]+)"/g)].slice(0,7).map(m=>{let e=new Elem('button');e.dataset.weapon=m[1];return e});
 const document={getElementById:get,querySelector:s=>get(s.replace(/^#/,'')),querySelectorAll:s=>s==='[data-weapon]'?weaponEls:[],createElement:tag=>new Elem(tag)};
 get('gameMode').value='laststand';get('difficulty').value='easy';get('consolidated-source-archive').textContent=archiveText;
 class BrowserImage extends Image{set src(x){super.src=typeof x==='string'&&x.startsWith('data:')?Buffer.from(x.split(',')[1],'base64'):x}get src(){return super.src}}
 class FakeAudioContext{constructor(){this.state='running';this.destination={}}resume(){this.state='running';return Promise.resolve()}createGain(){return{gain:{value:0},connect(){}}}decodeAudioData(buf){const b=Buffer.from(buf);assert.equal(b.toString('ascii',0,4),'RIFF');return Promise.resolve({length:b.length})}createBufferSource(){return {connect(){},disconnect(){},start(){playCalls++},stop(){this.onended?.()}}}}
 let seed=23125;const math=Object.create(Math);math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
 const ctx=vm.createContext({console,document,Image:BrowserImage,Math:math,innerWidth:1280,innerHeight:800,devicePixelRatio:1,atob,btoa,TextDecoder,TextEncoder,Uint8Array,DataView,Blob,Response,DecompressionStream,AudioContext:FakeAudioContext,performance:{now:()=>currentTime},requestAnimationFrame:()=>1,cancelAnimationFrame(){},setTimeout(f,ms){timers.push({f,ms});return timers.length},clearTimeout(){},addEventListener:(k,f)=>(wins[k]??=[]).push(f)});
 ctx.window=ctx;ctx.globalThis=ctx;ctx.localStorage={getItem:k=>{if(!storage)throw Error('Storage blocked');return storage.get(k)??null},setItem:(k,v)=>{if(!storage)throw Error('Storage blocked');storage.set(k,String(v))}};
 const game=scripts.find(m=>m[1]==='')[2];
 for(const script of template.aux)script.runInContext(ctx)
 assert(game.includes('makeWorld();updateQuestUI();'));
 const candidateMode=file===candidate;
 const exposed=`globalThis.__engine={sourceInfectedBlink,sourceHouseSpawn,infectedSewerUpdate,infectedSewerMove,infectedMarineUpdate,infectedProjectileUpdate,infectedClearRay,infectedRegenerate,infectedState:()=>({spec:INFECTED_SPEC,enabled:infectedSewerEnabled,next:infectedSewerNext,waves:infectedSewerWaves,projectiles:infectedProjectiles}),setBlinkClock:n=>{infectedBlinkClock=n},setStairs:(up,down)=>{sourceUpStairs=up;sourceDownStairs=down},setRouteBudget:n=>{infectedRouteBudget=n},profileCodeEncode,profileCodeDecode,profileNameHash,profileChecksum,profileBrowserEncode,profileBrowserDecode,profileSnapshot,profileStats,profileRead,profileRequestLoad,profileSaveAction,profileLoadAction,profileRestoreAction,profileState:()=>({queued:profileQueued,started:profileStarted,unarmed:profileUnarmed,restricted:profileWeaponRestricted,ownedWeapons:[...profileOwnedWeapons],baseline:profileStoryBaseline,storageKey:SAVE_STORAGE_KEY,spec:SAVE_SPEC}),setStoryXp:n=>{storyXp=n;heroRender()},heroLevel,heroXp,heroThreshold,heroRender,vehicleClaim,vehicleAcquisitionUpdate,vehicleDrive,vehicleTarget,vehicleTankFire,tankAimTarget,vehicleState:()=>({spec:VEHICLE_SPEC,owned:vehicleOwnedRef}),heroState:()=>({combatXp:heroCombatXp}),setHeroCombatXp:v=>{heroCombatXp=v;heroRender()},setTankAim:(dx,dy)=>{mouse.x=vw/2+(dx-dy)*.72*ISO_SCALE;mouse.y=vh/2+(dx+dy)*.36*ISO_SCALE},marineAllocate,marineUpdate,marineToggle,marineCombat,marineTarget,marineClearShot,marineState:()=>({spec:MARINE_SPEC,allocated:marineAllocated,units:rankMarines,order:marineOrder}),setGold:n=>{progressionGold=n;progressionRank=progressionRankAt(n);progressionRender()},rewardUpdate,rewardWeatherUpdate,rewardMotivate,rewardSpeedFactor,rewardAttackFactor,rewardShot,rewardHit,rewardTakeFlare,rewardUseFlare,rewardForecast,rewardDawnAllowed,rewardRankReady,rewardState:()=>({spec:REWARD_SPEC,storm:rewardStorm,next:rewardRainNext,nightSuspended:rewardNightSuspended,stormCount:rewardStormCount,motivateUntil:rewardMotivateUntil,motivateReady:rewardMotivateReady,flareStock:rewardFlareStock,flares:rewardFlares}),rankSupplyUpdate,rankSupplyTakeRevive,rankSupplyState:()=>({next:{...rankSupplyNext},revive:rankSupplyRevive,profiles:RANK_SUPPLY}),progressionCredit,uvSiteHas,uvConstruct,uvAttack,utilityTakeScope,utilityNightRadius,utilityScope:()=>utilityScope,defenseTake,defenseDeploy,defenseCycle,defenseDismantle,defenseUpdate,defenseDamage,defensePositionValid,defenseBlocked,defenseGrenade,defenseStimpack,defenseClearShot,defenseTarget,defenseState:()=>({stock:{...defenseStock},selected:defenseSelected,units:defenseUnits,revision:defenseRevision,profiles:DEFENSE_ITEMS}),setDefenseSelected:v=>{defenseSelected=v},progressionRankAt,progressionInRect,progressionLastStandGate,progressionGateAttack,progressionVehicleDamage,progressionVehicleExit,sourceAreaDamage,sourceSpawnPeriodicDrops,sourceSurvivalSpawn,spawnLastStandWave,spawnSurvivalWave,spawnNextSurvivalGroup,sourceDayCleanup,openJournal,closeJournal,gameOver,vehicleToggle,sourceRandomPlayablePoint,isNight,progressionState:()=>({gold:progressionGold,rank:progressionRank,weaponKills:{...progressionWeaponKills},other:progressionOtherKills,spawnRepairs:progressionSpawnRepairs,dropClock:sourcePeriodicDropClock,day:lastStandDay,waveClock:lastStandWaveClock,survivalPhase,survivalSpawnQueue:survivalSpawnQueue.length,respawnPending:deathmatchRespawnPending}),lsStart:PROGRESSION_LS_START,lsDrop:PROGRESSION_LS_DROPS_RECT,lsBatch:PROGRESSION_LS_DROPS,setDay:v=>{lastStandDay=v},setSurvivalElapsed:v=>{survivalElapsed=v},setDropClock:v=>{sourcePeriodicDropClock=v},vehicles:()=>vehicles,setDead:()=>{dead=true;active=false},start,update,draw,fire,reload,weaponSpec,selectWeapon,togglePause,keys,mouse,player,source:SOURCE,archiveOpen,loadArchive,showArchiveFile,releaseCloseArchive,releaseRoute,releaseSetOrder,releaseMoveActor,releaseSnap,releaseGridPoint,releaseRegionCenter,releaseStoryActorsUpdate,releaseDamageEnemy,releaseDamageActor,releaseEffect,releaseFxUpdate,releaseSetFx,releaseProjectileStep,sourceStoryUpdate,sourceStoryInside,sourceSewerTransition,sourcePortalTransition,sourceSpawn,sourcePathingBlocked,blocked,interact,sourceDropClip,sourceStoryMission10ChooseEnding,releaseStoryObjective,updateQuestUI,source:SOURCE,regions:SOURCE_STORY_REGIONS,sourceUnits:SOURCE_STORY_UNITS,sourceWeapon:SOURCE_WEAPONS,conversionPlay,conversionUnlock,getState:()=>({active,paused,dead,gameMode,elapsed,selectedWeapon,kills,ammo:player.ammo,reserve:player.reserve,x:player.x,y:player.y,hp:player.hp,stamina:player.stamina,reload:player.reload,shotCount:shots.length,storyStage,storyXp,storyMission4Complete,storyMission5Triggered,storyMission6Phase,storyMission6ArrivalState,storyMission7Complete,storyMission8Complete,storyUVLightItems,storyMission8BuildComplete,storyMission9SludgeReturned,storyMission9DnaReturned,storyMission9CurePhase,storyMission10Unlocked,storyMission10Phase,storyMission10EndingPhase,storyMission10EndDialog,storyMission10Followup,releaseDefeatReason,storyPreventDisabled,storyPreventCopyDisabled,storyPreventCopy2Disabled,particles:releaseParticles.length,beams:releaseBeams.length}),actors:()=>storyActors,infected:()=>infected,loot:()=>loot,gates:()=>gates,shots:()=>shots,mission7:()=>storyMission7Targets,mission8:()=>storyMission8Targets,mission9:()=>storyMission9Target,dna:()=>storyMission9Destructible,lights:()=>storyUVLightStructures,setTime:v=>elapsed=v,clearInfected:()=>{infected=[]},resetCooldown:()=>{sourcePortalCooldown=0},setHP:v=>player.hp=v};`;

 // Compile the identical immutable candidate once; each scenario still uses a fresh VM and DOM.
 if(!template.compiled){new vm.Script(game);const instrumented=game.replace('makeWorld();updateQuestUI();','makeWorld();updateQuestUI();'+exposed);template.compiled=new vm.Script(instrumented)}
 template.compiled.runInContext(ctx,{timeout:30000});
 return {get,ctx,engine:ctx.__engine,timers,archive:data,playCalls:()=>playCalls,canvas:get('world').canvas};
}
const results={test_type:'Node VM, native Canvas raster, simulated DOM/audio. Controlled scenario fixtures, not a real browser playthrough.',checks:[],modes:{}};
function ok(name,detail){results.checks.push({name,detail});console.log('PASS',name,detail??'')}
function tickStory(e,seconds,dt=.5){for(let n=0;n<Math.ceil(seconds/dt);n++){e.sourceStoryUpdate(dt);e.releaseStoryActorsUpdate(dt);if(e.getState().dead)break}}
function point(e,k){const c=e.releaseRegionCenter(k),i=e.releaseSnap(c.x,c.y,12,24,k);assert(i!==null,'walkable region '+k);return e.releaseGridPoint(i)}
function place(e,k,{path=true}={}){const p=point(e,k);if(path){const r=e.releaseRoute(e.player.x,e.player.y,p.x,p.y,12,k);assert(r&&r.length,'route from '+[e.player.x,e.player.y]+' to '+k);assert(r.every(p=>!e.blocked(p.x,p.y,12)));}e.player.x=p.x;e.player.y=p.y;return p}
function goto(e,x,y,max=12){const i=e.releaseSnap(x,y,12,max);assert(i!==null,'walkable point');const p=e.releaseGridPoint(i),r=e.releaseRoute(e.player.x,e.player.y,p.x,p.y,12);assert(r,'route to point '+x+','+y);e.player.x=p.x;e.player.y=p.y;return p}
async function main(){
 {
 const t=prepare(candidate),e=t.engine;t.get('gameMode').value='freeroam';e.start();e.update(.25);e.clearInfected();
 const spec=e.infectedState().spec;
 assert.equal(spec.base.uabo.hp,400);assert.equal(spec.base.uabo.speed,325);assert.equal(spec.base.uabo.attack,50);assert.equal(spec.base.ugho.hp,400);assert.equal(spec.base.ugho.speed,300);assert.equal(spec.base.ugho.attack,35);
 for(const [id,hp,speed,atk] of [['uabo',400,325,50],['ugho',400,300,35]]){e.sourceSpawn(id,e.player.x+100,e.player.y);e.sourceSurvivalSpawn(id,e.player.x-100,e.player.y);for(const z of e.infected().slice(-2)){assert.equal(z.hp,hp);assert.equal(z.sourceSpeed,speed);assert.equal(z.sourceAttackBase,atk);assert(!z.provisionalStats)}}
 ok('base infected stats across both spawn paths','exact uabo and ugho base modifications independently asserted');
 e.clearInfected();
 function radial(d,offset=0){for(let i=0;i<32;i++){const a=(offset+i)*Math.PI/16,p={x:e.player.x+Math.cos(a)*d,y:e.player.y+Math.sin(a)*d};if(!e.blocked(p.x,p.y,16)&&!e.infected().some(z=>Math.hypot(z.x-p.x,z.y-p.y)<38))return p}throw Error('No walkable radial fixture '+d)}
 function spawn(k,d,offset=0){const p=radial(d,offset);e.sourceSpawn(k,p.x,p.y);return e.infected().at(-1)}
 const jumper=spawn('u003',450,0),ghoul=spawn('ugho',520,4),boss=spawn('h006',620,8);boss.sourceRef=spec.boss.ref;boss.storyMission9Target=true;
 const notOrdered=spawn('u004',500,12),wrongBoss=spawn('h006',660,16),close=spawn('u003',180,20),far=spawn('ugho',1250,24),stun=spawn('ugho',650,28);stun.rewardStun=20;
 const dead=spawn('u003',720,6);dead.hp=0;
 const unchanged=[notOrdered,wrongBoss,close,far,stun,dead].map(z=>({z,x:z.x,y:z.y}));
 e.setTime(25);assert.equal(e.sourceInfectedBlink(),3);
 for(const z of [jumper,ghoul,boss]){assert(Math.hypot(z.x-e.player.x,z.y-e.player.y)<=112);assert(!e.blocked(z.x,z.y,z.r));assert.equal(z.infectedBlinkReady,27)}
 for(const q of unchanged){assert.equal(q.z.x,q.x);assert.equal(q.z.y,q.y)}
 const p=radial(500,12);jumper.x=p.x;jumper.y=p.y;e.setTime(26);assert.equal(e.sourceInfectedBlink(),0);e.setTime(27);assert.equal(e.sourceInfectedBlink(),1);
 e.clearInfected();const pulse=spawn('ugho',500);e.player.invuln=20;e.setBlinkClock(.01);e.update(.02);assert(pulse.infectedBlinkReady>e.getState().elapsed,JSON.stringify({pulse,state:e.getState(),player:e.player}));
 ok('full source infected blink trigger','u003, ugho, exact named boss only; 300–1000 range, 2s cooldown, 25s trigger, safe landing and stun/death rejection');
 }
 {
 const t=prepare(candidate),e=t.engine;t.get('gameMode').value='freeroam';e.start();e.update(.25);e.clearInfected();const s=e.infectedState().spec.sewer;
 e.setTime(60);assert.equal(e.infectedSewerUpdate(),0);assert.equal(e.infectedState().next,120);
 place(e,'sewerEntryA',{path:false});e.resetCooldown();e.sourceSewerTransition();assert(e.sourceStoryInside('sewageEnter'));assert(!e.infectedState().enabled);
 let start=null;for(let yy=s.start[1]+16;yy<s.start[3];yy+=32)for(let xx=s.start[0]+16;xx<s.start[2];xx+=32)if(!e.blocked(xx,yy,12))start={x:xx,y:yy};assert(start,'walkable Sewage_Start');Object.assign(e.player,start);
 e.setTime(119.8);assert.equal(e.infectedSewerUpdate(),0);assert(e.infectedState().enabled);e.player.invuln=20;e.update(.21);
 assert.equal(e.infectedState().waves,1);assert.equal(e.infected().filter(z=>z.sewerWave===1).length,15);
 for(const g of s.groups){const units=e.infected().filter(z=>z.sewerSpawn===g.region);assert.equal(units.length,5);for(const z of units){assert.equal(z.rawcode,g.rawcode);assert(e.progressionInRect(z,g.box));assert(!e.blocked(z.x,z.y,z.r))}}
 assert.equal(e.infectedSewerUpdate(),0);
 const sewerUnits=e.infected().filter(z=>z.sewerWave===1);const before=sewerUnits.map(z=>[z.x,z.y]);for(let i=0;i<6;i++)e.update(.1);assert(sewerUnits.some((z,i)=>Math.hypot(z.x-before[i][0],z.y-before[i][1])>1),'sewer enemies follow their attack route');assert(sewerUnits.every(z=>!e.blocked(z.x,z.y,z.r)));
 place(e,'sewerExit',{path:false});e.resetCooldown();e.sourceSewerTransition();assert(e.sourceStoryInside('region043'));assert(!e.infectedState().enabled);
 e.setTime(180);assert.equal(e.infectedSewerUpdate(),0);assert.equal(e.infectedState().waves,1);
 ok('source sewer lifecycle','separate enable rectangle, 60s global ticks, 5+5+5 exact source spawn regions, real movement and exit disable');
 }
 {
 const t=prepare(candidate),e=t.engine;t.get('gameMode').value='freeroam';e.start();e.update(.25);e.clearInfected();
 const spec=e.infectedState().spec;e.setStairs(1,1);e.setTime(150);assert(e.isNight());assert.equal(e.sourceHouseSpawn(),2);
 const zs=e.infected();assert.equal(zs.length,2);
 for(let i=0;i<2;i++){const z=zs[i],d=spec.houses.branches[i];assert.equal(z.rawcode,'u006');assert(!z.houseBlinkFailed,'source house blink must have a walkable destination');assert(e.progressionInRect(z,d.blink));assert(!e.blocked(z.x,z.y,z.r));assert.equal(z.houseOrderDelay,10);assert(e.progressionInRect({x:z.houseOrderX,y:z.houseOrderY},d.attack));assert(!e.blocked(z.houseOrderX,z.houseOrderY,z.r))}
 e.setStairs(0,0);assert.equal(e.sourceHouseSpawn(),0);
 ok('house infected blink repair','both original stair branches land on walkable source cells and retain delayed attack order');
 }
 {
 const t=prepare(candidate),e=t.engine;t.get('gameMode').value='freeroam';e.start();e.update(.25);e.clearInfected();
 let open=null,blocked=null;
 for(let r=320;r<=800;r+=40)for(let i=0;i<64;i++){const a=i*Math.PI/32,p={x:e.player.x+Math.cos(a)*r,y:e.player.y+Math.sin(a)*r,r:12};if(e.blocked(p.x,p.y,12))continue;if(e.infectedClearRay(p,e.player))open??=p;else blocked??=p}
 assert(open&&blocked,'real open and obstructed firing lanes');
 e.sourceSpawn('u000',open.x,open.y);const z=e.infected().at(-1);assert.equal(z.sourceRange,1000);assert.equal(z.sourceAttackBase,100);z.speed=0;z.attack=0;
 const hp=e.player.hp;e.update(.02);assert.equal(e.infectedState().projectiles.length,1);assert.equal(e.player.hp,hp,'projectile not instantaneous');e.draw();assert(t.canvas.toBuffer('image/png').length>1000);
 const d=Math.hypot(z.x-e.player.x,z.y-e.player.y);for(let i=0;i<Math.ceil(d/1000/.025)+1;i++)e.update(.025);
 assert.equal(e.player.hp,hp-20);assert.equal(e.infectedState().projectiles.length,0);assert(z.attack>0);
 e.clearInfected();e.sourceSpawn('u000',blocked.x,blocked.y);const b=e.infected().at(-1);b.speed=0;b.attack=0;e.infectedMarineUpdate(b,e.player,.02,0);assert.equal(e.infectedState().projectiles.length,0);
 ok('infected marine ranged missile','source 1000 range, 100 base damage and 1000 speed; actual delayed hit, wall obstruction and tracer render');
 }
 {
 const t=prepare(candidate),e=t.engine;t.get('gameMode').value='freeroam';e.start();e.update(.25);e.clearInfected();e.sourceSpawn('h006',e.player.x+600,e.player.y);const z=e.infected().at(-1);z.speed=0;z.hp=49000;
 e.update(.5);assert.equal(z.hp,49100);z.hp=49990;e.infectedRegenerate(z,1);assert.equal(z.hp,50000);z.hp=0;e.infectedRegenerate(z,1);assert.equal(z.hp,0);
 ok('evolved infected source regeneration','200 HP per second in live update, capped at 50,000 HP; no resurrection');
 }

 const plain=x=>JSON.parse(JSON.stringify(x));
 const vectors=JSON.parse(fs.readFileSync(path.join(__dirname,'../4.3c-persistence/source_vectors.json'),'utf8'));
 {
 const t=prepare(candidate),e=t.engine;
 for(const v of vectors){
  assert.equal(e.profileNameHash(v.name),v.hash);
  assert.equal(e.profileChecksum(v,v.hash),v.checksum);
  assert.equal(e.profileCodeEncode(v.name,v),v.code);
  const p=e.profileCodeDecode(v.name,v.code);for(const k of ['level','str','int','agi','gold'])assert.equal(p[k],v[k]);
  assert.equal(p.xp,e.heroThreshold(v.level));assert.equal(p.name,v.name.toLowerCase());
  const c=[...v.code].map((s,i)=>s==='-'?s:'|cff66ff66'+(s==='~'?'':s)+'|r').join('');
  assert.equal(e.profileCodeDecode(v.name,'-load '+c).level,v.level);
 }
 ok('source save codec','five independently calculated signed-hash, checksum, byte-order and colored legacy vectors');
 const v=vectors.find(v=>v.code.split('~').length===2);const missing=v.code.replaceAll('~','');
 const decoded=e.profileCodeDecode(v.name,missing);assert.equal(decoded.recoveredSymbols,1);assert.equal(decoded.gold,v.gold);
 assert.throws(()=>e.profileCodeDecode('Wrong Name',v.code),/Invalid code/);
 const first=vectors[0];const corrupted=first.code.replace(/.$/,first.code.endsWith('a')?'b':'a');
 assert.throws(()=>e.profileCodeDecode(first.name,corrupted),/Invalid code/);
 assert.throws(()=>e.profileCodeDecode(first.name,'abcdef'),/Invalid code/);
 assert.throws(()=>e.profileCodeEncode(first.name,{...first,gold:20001}),/Gold/);
 assert.throws(()=>e.profileCodeEncode(first.name,{...first,level:0}),/level/);
 t.get('profileName').value=first.name;t.get('profileCode').value='invalid';e.profileLoadAction();assert.equal(e.profileState().queued,null);
 ok('legacy truncated symbol and validation','uniquely recovered missing index 63; rejects wrong name, invalid checksum and malformed ranges');
 const p={name:'mochi',level:60,str:138,int:74,agi:74,gold:20250,xp:e.heroThreshold(60)+123};
 const data=e.profileBrowserEncode(p);const round=e.profileBrowserDecode(data,'MOCHI');for(const k of Object.keys(p))assert.equal(round[k],p[k]);
 assert.throws(()=>e.profileBrowserDecode(data.replace('20250','20251')),/checksum/);
 assert.throws(()=>e.profileBrowserDecode(data,'NotMochi'),/another player/);
 assert.throws(()=>e.profileBrowserDecode(data.replace(/}$/,',"extra":1}')),/format/);
 assert.throws(()=>e.profileBrowserEncode({...p,xp:0}),/Inconsistent/);
 ok('versioned exact character profile','exact XP, gold above source cap, name binding and corruption checks');
 }
 {
 const t=prepare(candidate),e=t.engine,v=vectors[3];t.get('gameMode').value='freeroam';t.get('profileName').value=v.name;t.get('profileCode').value=v.code;e.profileLoadAction();
 assert.equal(e.profileState().queued.level,v.level);assert(!e.getState().active);e.start();
 assert.equal(e.heroLevel(),v.level);assert.equal(e.progressionState().gold,v.gold);assert.equal(e.heroXp(),e.heroThreshold(v.level));assert.deepEqual(plain(e.profileStats()),{str:v.str,int:v.int,agi:v.agi});
 assert(e.progressionInRect(e.player,e.profileState().spec.spawnBox));assert(!e.blocked(e.player.x,e.player.y,12));assert(e.profileState().unarmed);assert.equal(e.player.ammo,0);assert.equal(e.player.reserve,0);
 e.fire();assert.equal(e.shots().length,0);e.selectWeapon('shotgun');assert(e.profileState().unarmed);
 const spec=Object.entries(e.sourceWeapon).find(([k,w])=>k==='shotgun');assert(spec);
 for(const l of e.loot())if(Math.hypot(l.x-e.player.x,l.y-e.player.y)<80)l.taken=true;
 e.loot().push({x:e.player.x,y:e.player.y,type:'source-item',sourceRawcode:'I002',sourceName:'Shotgun',taken:false});e.interact();
 assert(!e.profileState().unarmed,JSON.stringify(e.profileState()));assert(e.profileState().ownedWeapons.includes('shotgun'));assert(e.player.ammo>0);
 e.selectWeapon('m16');assert.equal(e.getState().selectedWeapon,'shotgun');e.player.cooldown=0;e.fire();assert(e.shots().length>0);
 e.setHeroCombatXp(e.heroThreshold(v.level+1));assert.deepEqual(plain(e.profileStats()),{str:v.str+2,int:v.int+1,agi:v.agi+1});
 ok('queued imported character','source spawn, unarmed actual pickup unlock, no free weapon selection, stat growth');
 }
 {
 const storage=new Map(),a=prepare(candidate,storage),e=a.engine;a.get('gameMode').value='freeroam';e.start();e.setHeroCombatXp(e.heroThreshold(60)+123);e.setGold(20250);a.get('profileName').value='MochiTest';e.profileSaveAction(false);
 const data=a.get('profileCode').value;assert(data.startsWith('IALB1:'));assert.equal(storage.get(e.profileState().storageKey),data);assert.match(a.get('profileStatus').textContent,/Saved to local browser slot/);
 const b=prepare(candidate,storage),f=b.engine;b.get('gameMode').value='laststand';f.profileRestoreAction();assert.equal(f.profileState().queued.xp,e.heroXp());assert.equal(b.get('profileName').value,'mochitest');f.start();assert.equal(f.heroLevel(),60);assert.equal(f.heroXp(),e.heroXp());assert.equal(f.progressionState().gold,20250);assert(f.progressionInRect(f.player,f.lsStart));assert(!f.profileState().unarmed&&f.player.ammo>0);
 e.setGold(100);e.profileSaveAction(false);assert.match(a.get('profileCode').value,/^.{6}-.{6}$/);e.profileSaveAction(true);assert(a.get('profileCode').value.startsWith('IALB1:'));
 ok('local character persistence','fresh VM session, exact XP and high gold, Last Stand sector and starter rifle preserved');
 const c=prepare(candidate,null),g=c.engine;g.start();c.get('profileName').value='MochiTest';g.profileSaveAction(true);assert(c.get('profileCode').value.startsWith('IALB1:'));assert.match(c.get('profileStatus').textContent,/Local storage unavailable/);
 ok('storage unavailable fallback','portable exact code still produced');
 }
 {
 const t=prepare(candidate),e=t.engine;t.get('gameMode').value='freeroam';e.start();e.setHeroCombatXp(e.heroThreshold(60));e.setGold(8500);
 const car=e.vehicles().find(v=>v.type==='humvee');assert(car);e.player.x=car.x;e.player.y=car.y;assert(e.vehicleClaim(car));assert(e.marineAllocate());assert(e.marineState().units.length===2);
 e.setStoryXp(200);e.setTime(139);e.togglePause();assert(e.getState().paused);
 const v=vectors[3],p=e.profileCodeDecode(v.name,v.code);e.profileRequestLoad(p);
 assert.equal(e.vehicleState().owned,null);assert(car.destroyed);assert(e.marineState().allocated);assert(e.marineState().units.every(a=>!a.alive&&a.removed));assert.equal(e.heroXp(),p.xp);assert.equal(e.profileState().baseline,200);assert.equal(e.getState().elapsed,139);assert.equal(e.getState().storyXp,200);
 e.setStoryXp(223);assert.equal(e.heroXp(),p.xp+23);
 e.setTime(140);const old=e.heroXp();assert.throws(()=>e.profileRequestLoad(p),/140 game seconds/);assert.equal(e.heroXp(),old);
 ok('live source load cutoff and replacement','139s replacement removes old owned units, preserves elapsed and excludes old mission XP; 140s rejects');
 }

 for(const mode of ['laststand','survival','story','deathmatch','freeroam']){
  const t=prepare(candidate),e=t.engine;t.get('gameMode').value=mode;e.start();
  assert.equal(e.source.terrain.length,66049);assert.equal(e.source.objects.length,6063);
  for(let i=0;i<20;i++)e.update(.03);e.draw();assert(t.canvas.toBuffer('image/png').length>1000);
  const initial=e.getState();assert(initial.active&&!initial.dead);results.modes[mode]={startup_update_draw:true,ammo:initial.ammo,health:initial.hp};
  e.keys.add('w');for(let i=0;i<10;i++)e.update(.03);e.keys.delete('w');
  e.player.cooldown=0;e.fire();assert(e.getState().ammo<initial.ammo);e.reload();if(e.player.reserve>=e.weaponSpec().cost){for(let i=0;i<43;i++)e.update(.03);assert.equal(e.player.ammo,e.weaponSpec().mag);}
  ok('mode '+mode,'startup, input, firing, drawing');
 }

 {
 // Source-bound Last Stand spawn, drops, wave composition and gate progression.
 const ls=prepare(candidate),l=ls.engine;ls.get('gameMode').value='laststand';l.start();
 assert(l.progressionInRect(l.player,l.lsStart));assert(!l.blocked(l.player.x,l.player.y,12));assert.equal(l.player.reserve,200);assert.equal(l.progressionState().dropClock,180);ok('last stand original sector','Hum_Start; 200 reserve');
 const pre=l.loot().length;l.setDropClock(.01);l.update(.02);const batch=l.loot().slice(pre);assert.equal(batch.length,22);assert.equal(batch.filter(z=>z.sourceRawcode==='I00C').length,6);assert(batch.every(z=>l.progressionInRect(z,l.lsDrop)&&!l.blocked(z.x,z.y,12)&&z.sourceDrop==='Trig_Ls_Drops'));assert(l.progressionState().dropClock>179);ok('last stand supply trigger','22 reachable items every 180 s');
 l.clearInfected();l.spawnLastStandWave();assert.equal(l.infected().length,36);assert(l.infected().every(z=>z.rawcode==='nzom'&&!l.blocked(z.x,z.y,z.r)));ok('last stand initial wave','36 live, walkable source spawns');
 for(const [day,count] of [[2,36],[4,30],[5,30],[7,30],[9,30],[10,27],[13,28],[16,22]]){l.setDay(day);l.clearInfected();l.spawnLastStandWave();assert.equal(l.infected().length,count,'day '+day)}ok('last stand all 8 later wave tiers','source roster counts match');
 let gate=l.progressionLastStandGate();assert.equal(gate.id,'B002_6876');gate.hp=.1;l.progressionGateAttack({sourceAttackBase:25},gate);assert(gate.destroyed&&gate.open);assert.equal(l.progressionLastStandGate().id,'B002_6877');let gate2=l.progressionLastStandGate();gate2.hp=.1;l.progressionGateAttack({sourceAttackBase:25},gate2);assert.equal(l.progressionLastStandGate(),null);ok('last stand destroyed-gate retarget','primary → remaining gate → player');
 l.clearInfected();l.sourceSpawn('nzom',l.player.x,l.player.y);l.setTime(300.20);assert(l.isNight());l.player.invuln=10;l.update(.03);assert(!l.isNight());assert(l.infected().length>0,'source day disabled in last stand');ok('last stand day cleanup disabled');
 // Connected actual shot path; no fixture kills for the final rank promotion.
 const ct=prepare(candidate),c=ct.engine;ct.get('gameMode').value='freeroam';c.start();c.clearInfected();
 let lane;for(let a=0;a<Math.PI*2;a+=Math.PI/16){let p={x:c.player.x+Math.cos(a)*160,y:c.player.y+Math.sin(a)*160};if(Array.from({length:16},(_,i)=>i*10+10).every(d=>!c.blocked(c.player.x+Math.cos(a)*d,c.player.y+Math.sin(a)*d,12))){lane={...p,a};break}}assert(lane,'clear firing lane');
 for(let i=0;i<49;i++){const z={rawcode:'nzom',hp:1,x:lane.x,y:lane.y};assert(c.releaseDamageEnemy(z,5,{player:true,weapon:'m16'}));assert(!c.releaseDamageEnemy(z,5,{player:true,weapon:'m16'}))}
 assert.equal(c.progressionState().gold,49);assert.equal(c.progressionState().rank,'Pvt');
 c.sourceSpawn('nzom',lane.x,lane.y);const target=c.infected().at(-1);target.hp=100;target.speed=0;c.player.angle=lane.a;c.player.cooldown=0;const ammo0=c.player.ammo;c.fire();assert.equal(c.player.ammo,ammo0-1);
 for(let i=0;i<12;i++)c.update(.025);assert(target.hp<=0,'real rifle projectile did not hit');assert.equal(c.progressionState().gold,50);assert.equal(c.progressionState().rank,'Pfc');assert.equal(c.progressionState().weaponKills.m16,50);ok('actual shot and source rank promotion','rifle projectile defeats infected and reaches Pfc');
 for(const [n,name] of [[0,'Pvt'],[100,'LCpl'],[200,'Cpl'],[500,'Sgt'],[1000,'SSgt'],[1500,'MSgt'],[2200,'SgtMaj'],[3000,'GySgt'],[3900,'2nd Lt'],[4900,'1st Lt'],[6000,'Capt'],[7200,'Maj'],[8500,'Col'],[9999,'Col'],[10000,'General'],[15000,'Gen. of Army'],[20000,'Legendary']])assert.equal(c.progressionRankAt(n),name);ok('all rank thresholds','17 source rank names');
 const z={hp:1,rawcode:'nzom',x:lane.x,y:lane.y};c.releaseDamageEnemy(z,5,{player:false});assert.equal(c.progressionState().gold,50);const boss={hp:1,rawcode:'h006',x:lane.x,y:lane.y};c.releaseDamageEnemy(boss,5,{player:true,weapon:'sniper'});assert.equal(c.progressionState().gold,50);assert.equal(c.progressionState().weaponKills.sniper,1);ok('kill attribution and gold whitelist','ally kills not credited, source boss excluded from rank');
 c.clearInfected();c.sourceSpawn('nzom',lane.x,lane.y);c.sourceSpawn('nzom',lane.x+6,lane.y+6);for(const z of c.infected()){z.hp=50;z.speed=0}c.sourceAreaDamage(lane,250,100,100,{player:true,weapon:'shotgun'});assert.equal(c.progressionState().weaponKills.shotgun,2);assert.equal(c.progressionState().gold,52);ok('splash attribution','two victims credited once each');
 c.clearInfected();c.sourceSpawn('uabo',lane.x,lane.y);c.sourceSpawn('ugho',lane.x,lane.y);assert.equal(c.infected().length,2);assert(c.infected().every(z=>!z.provisionalStats&&z.hp===400));ok('recovered enemy object overrides','uabo and ugho both have source 400 HP and exact source speed and base attack');
 // Actual vehicle-target attack inflicts damage, then safe exit.
 c.clearInfected();const v=c.vehicles()[0];c.setHeroCombatXp(c.heroThreshold(10));c.setGold(50);c.player.x=v.x;c.player.y=v.y;c.vehicleAcquisitionUpdate();c.vehicleToggle();assert.equal(c.player.vehicle,v);v.hp=1;c.sourceSpawn('nzom',lane.x,lane.y);const attacker=c.infected().at(-1);attacker.x=v.x+20;attacker.y=v.y;attacker.attack=0;attacker.speed=0;c.update(.03);assert(v.destroyed);assert.equal(c.player.vehicle,null);assert(!c.blocked(c.player.x,c.player.y,12));ok('vehicle destruction / safe exit','actual infected attack and walkable dismount');
 c.clearInfected();c.keys.add('w');c.mouse.down=true;c.openJournal();assert(c.getState().paused&&!c.keys.size&&!c.mouse.down);c.closeJournal();assert(!c.getState().paused);ok('journal input isolation');
 const dm=prepare(candidate),d=dm.engine;dm.get('gameMode').value='deathmatch';d.start();d.keys.add('w');d.mouse.down=true;d.setDead();d.gameOver();assert(d.progressionState().respawnPending);assert(!d.keys.size&&!d.mouse.down);assert.equal(dm.timers.length,1);assert.equal(dm.timers[0].ms,10000);d.gameOver();assert.equal(dm.timers.length,1);dm.timers[0].f();assert(d.getState().active&&!d.getState().dead);assert.equal(d.player.hp,100);assert(!d.blocked(d.player.x,d.player.y,16));ok('deathmatch source ten-second respawn','single scheduled revive; valid location');
 const su=prepare(candidate),u=su.engine;su.get('gameMode').value='survival';u.start();u.clearInfected();u.spawnSurvivalWave();for(let i=0;i<6;i++)u.spawnNextSurvivalGroup();assert.equal(u.infected().length,66);assert(u.infected().every(z=>!u.blocked(z.x,z.y,z.r)));ok('survival initial full wave','66 units and reachable spawn cells');
 u.clearInfected();u.setTime(859.99);u.setSurvivalElapsed(859.99);u.update(.02);u.clearInfected();assert.equal(u.progressionState().survivalPhase,4);u.spawnSurvivalWave();for(let i=0;i<6;i++)u.spawnNextSurvivalGroup();assert.equal(u.infected().length,40);ok('survival level 4','40 units at 860 seconds on easy');
 }

 {
 const dtest=prepare(candidate),d=dtest.engine;dtest.get('gameMode').value='freeroam';d.start();d.clearInfected();
 const p=d.defenseState().profiles;
 const scope=d.loot().find(l=>l.sourceRawcode==='I005'&&l.sourceDrop==='browser-free-roam-scope-placement');assert(scope,'reachable free-roam scope repair');const beforeSight=d.utilityNightRadius();goto(d,scope.x,scope.y);for(const l of d.loot())if(l!==scope&&Math.hypot(l.x-d.player.x,l.y-d.player.y)<46)l.taken=true;d.interact();assert(scope.taken&&d.utilityScope());assert.equal(d.utilityNightRadius().outer,beforeSight.outer*1.5);assert(!d.utilityTakeScope(scope));d.setTime(200);d.draw();assert(dtest.canvas.toBuffer('image/png').length>1000);ok('night vision scope','passive carried equipment, free-roam repair pickup, increased night visibility');

 function pick(k){for(const l of d.loot())if(Math.hypot(l.x-d.player.x,l.y-d.player.y)<50)l.taken=true;const l={x:d.player.x,y:d.player.y,type:'source-item',sourceRawcode:k,taken:false};d.loot().push(l);d.interact();assert(l.taken,'interact pickup '+k);return d.defenseState().stock[k]}
 function site(k){d.setDefenseSelected(k);const meta=p[k];const ox=d.player.x,oy=d.player.y;
 for(let r=0;r<=384;r+=32)for(let j=0;j<16;j++){let a=j*Math.PI/8,x=ox+Math.cos(a)*r,y=oy+Math.sin(a)*r;if(d.blocked(x,y,d.player.r))continue;d.player.x=x;d.player.y=y;
 for(let i=0;i<16;i++){let a=i*Math.PI/8;if(d.defensePositionValid(x+92*Math.cos(a),y+92*Math.sin(a),meta.half,meta.solid)){d.player.angle=a;return}}}
 throw Error('no deployment site '+k)}
 assert.equal(pick('I00H'),5);site('I00H');let rev=d.defenseState().revision;assert(d.defenseDeploy());let o=d.defenseState().units.at(-1);
 assert.equal(o.hp,350);assert.equal(o.buildRemaining,7);assert.equal(d.defenseState().stock.I00H,4);assert(d.blocked(o.x,o.y,12));assert(d.defenseState().revision>rev);assert(!d.defenseDeploy());assert.equal(d.defenseState().stock.I00H,4);d.defenseUpdate(7);assert(o.armed);assert(d.defenseDismantle());assert(!d.defenseBlocked(o.x,o.y,12));assert.equal(d.defenseState().stock.I00H,4);ok('barricade','source charges, health, construction, collision, rejection and dismantle');
 assert.equal(pick('I008'),5);site('I008');assert(d.defenseDeploy());o=d.defenseState().units.at(-1);assert.equal(o.buildRemaining,12);assert.equal(o.hp,350);
 d.defenseUpdate(12);assert(o.armed);let enemy={x:o.x+o.half+10,y:o.y,hp:50,maxHp:50,r:12,rawcode:'nzom',sourceAttackBase:25};d.infected().push(enemy);d.defenseUpdate(1);assert.equal(enemy.hp,42);assert.equal(d.defenseTarget(enemy,d.player),o);d.defenseDamage(enemy,o);assert.equal(o.hp,325);for(let i=0;i<13;i++)d.defenseDamage(enemy,o);assert(!d.defenseBlocked(o.x,o.y,12));d.clearInfected();ok('spiked barricade','source health and build time, fallback damage, enemy target/destruction');
 assert.equal(pick('I00I'),1);site('I00I');assert(d.defenseDeploy());o=d.defenseState().units.at(-1);assert.equal(o.hp,300);assert.equal(o.buildRemaining,12);assert.equal(p.I00I.damage,75);assert.equal(p.I00I.dice,9);assert.equal(p.I00I.sides,9);d.defenseUpdate(12);
 let target=null;for(let a=0;a<Math.PI*2;a+=Math.PI/12){let z={x:o.x+180*Math.cos(a),y:o.y+180*Math.sin(a)};if(!d.blocked(z.x,z.y,12)&&d.defenseClearShot(o,z)){target=z;break}}assert(target,'turret clear target');
 enemy={...target,hp:50,maxHp:50,r:12,rawcode:'nzom',sourceAttackBase:25};d.infected().push(enemy);let shots=d.shots().length;d.defenseUpdate(.1);assert.equal(d.shots().length,shots+1);let shot=d.shots().at(-1);assert(shot.fromDefense&&shot.damage>=84&&shot.damage<=156);assert.equal(Math.round(Math.hypot(shot.vx,shot.vy)),1000);const gold=d.progressionState().gold,other=d.progressionState().other;for(let i=0;i<40&&shot.life>0;i++)d.releaseProjectileStep(shot,.025);assert.equal(enemy.hp,0,'turret projectile killed target');assert.equal(d.progressionState().gold,gold+1);assert.equal(d.progressionState().other,other+1);d.clearInfected();d.draw();assert(dtest.canvas.toBuffer('image/png').length>1000);ok('vulcan turret','source HP, build time, dice, range, projectile and rendering');
 assert.equal(pick('I004'),1);site('I004');assert(d.defenseDeploy());o=d.defenseState().units.at(-1);assert(!d.defenseBlocked(o.x,o.y,12));d.defenseUpdate(1);assert(o.armed);enemy={x:o.x,y:o.y,hp:500,maxHp:500,r:12,rawcode:'nzom'};d.infected().push(enemy);d.defenseUpdate(.1);assert(o.hp===0);assert(enemy.hp>=250&&enemy.hp<=350);d.clearInfected();ok('mine','fallback arming, trigger and blast; charge consumed');
 assert.equal(pick('I009'),3);assert(d.defenseGrenade());assert.equal(d.defenseState().stock.I009,2);assert.equal(pick('I006'),2);assert(d.defenseStimpack());assert.equal(d.player.stimpackTimer,15);assert(!d.defenseStimpack());assert.equal(d.defenseState().stock.I006,1);ok('grenade and stimpack','source charge counts and duration; active stim not consumed twice');
 }
 {
 const t=prepare(candidate),e=t.engine;t.get('gameMode').value='freeroam';e.start();e.clearInfected();
 const rankLoot=()=>e.loot().filter(l=>e.rankSupplyState().profiles.some(d=>d.trigger===l.sourceDrop));
 function gold(n){while(e.progressionState().gold<n)e.progressionCredit({rawcode:'nzom'},{player:true})}
 function at(n){e.setTime(n);e.rankSupplyUpdate()}
 function count(k){return rankLoot().filter(l=>l.sourceDrop===k).length}
 gold(199);at(100);assert.equal(rankLoot().length,0);gold(200);at(199.99);assert.equal(rankLoot().length,0);at(200);assert.equal(count('Trig_Drops_Copy'),5);at(200);assert.equal(count('Trig_Drops_Copy'),5);assert(rankLoot().every(l=>!e.blocked(l.x,l.y,12)&&l.sourceRawcode==='I008'));ok('rank supply Cpl','source 200 gold; five spike kits each 100s; no backfill or duplicate');
 gold(500);at(300);assert.equal(count('Trig_Drops_Copy'),10);assert.equal(count('Trig_Drops'),3);ok('rank supply Sgt','source 500 gold; 3 ammo drop kits every 100s');
 gold(1000);at(360);assert.equal(count('Trig_Revive_Drops'),1);assert.equal(count('Trig_Turret_Drops'),0);let revive=rankLoot().find(l=>l.sourceRawcode==='I00G');e.player.x=revive.x;e.player.y=revive.y;for(const l of e.loot())if(l!==revive&&Math.hypot(l.x-revive.x,l.y-revive.y)<46)l.taken=true;e.interact();assert(revive.taken);assert.equal(e.rankSupplyState().revive,1);assert(!e.rankSupplyTakeRevive(revive));ok('rank supply SSgt','source 1000 gold; revive kit every 120s, collected but no fake solo resurrection');
 gold(1500);at(400);assert.equal(count('Trig_Drops_Copy'),15);assert.equal(count('Trig_Drops'),6);assert.equal(count('Trig_Turret_Drops'),0);at(480);assert.equal(count('Trig_Turret_Drops'),1);assert.equal(count('Trig_Revive_Drops'),2);assert(rankLoot().every(l=>!e.blocked(l.x,l.y,12)));ok('rank supply MSgt','source 1500 gold; turret each 120s alongside other unlocked supply triggers');
 }
 {
 const t=prepare(candidate),e=t.engine;t.get('gameMode').value='freeroam';e.start();e.clearInfected();
 const spec=e.rewardState().spec;
 function gold(n){while(e.progressionState().gold<n)e.progressionCredit({rawcode:'nzom'},{player:true})}
 assert(!e.rewardMotivate());assert(!e.rewardRankReady('forecast'));assert.match(e.rewardForecast(),/UNLOCKS/);assert.deepEqual(JSON.parse(JSON.stringify(e.rewardShot())),{stun:false,critical:false});
 gold(2999);assert(!e.rewardRankReady('forecast'));gold(3000);assert(e.rewardRankReady('forecast'));e.setTime(999);assert.match(e.rewardForecast(),/RAIN IN · 1s/);e.setTime(1000);e.rewardWeatherUpdate();assert(e.rewardState().storm&&!e.rewardState().storm.spawned);assert(e.rewardDawnAllowed());assert.equal(e.infected().length,0);e.setTime(1001.99);e.rewardWeatherUpdate();assert.equal(e.infected().length,0);
 e.setTime(1002);e.rewardWeatherUpdate();assert.equal(e.infected().length,42);assert(!e.rewardDawnAllowed());assert.equal(e.rewardState().stormCount,1);
 for(const g of spec.weather.groups){let units=e.infected().filter(z=>z.sourceStormGroup===g.region);assert.equal(units.length,g.count);assert(units.every(z=>z.rawcode===g.rawcode&&e.progressionInRect(z,g.box)&&!e.blocked(z.x,z.y,z.r)))}
 e.rewardWeatherUpdate();assert.equal(e.infected().length,42,'no duplicate storm');e.draw();assert(t.canvas.toBuffer('image/png').length>1000);e.setTime(1091.99);e.rewardWeatherUpdate();assert(e.rewardState().storm);e.setTime(1092);e.rewardWeatherUpdate();assert(!e.rewardState().storm&&e.rewardState().nightSuspended&&e.rewardDawnAllowed());assert.equal(e.infected().length,42,'no invented end-of-storm enemy deletion');assert.equal(e.rewardState().next,2000);e.clearInfected();ok('source storm and forecast','GySgt unlock; 1000 s interval, 2 s warning, 42 units in exact six source rectangles, 90 s combat, day/night trigger flags');
 const ls=prepare(candidate),l=ls.engine;ls.get('gameMode').value='laststand';l.start();l.clearInfected();l.setTime(1002);l.rewardWeatherUpdate();assert(!l.rewardState().storm&&l.infected().length===0);ok('Last Stand excludes storm','source mode trigger disables random storm');
 e.setTime(1100);gold(3899);assert(!e.rewardMotivate());gold(3900);assert(e.rewardMotivate());assert.equal(e.rewardState().motivateUntil,1115);assert.equal(e.rewardState().motivateReady,1160);assert(!e.rewardMotivate());assert.equal(e.rewardSpeedFactor(),1.2);assert.equal(e.rewardAttackFactor(),1.2);e.player.cooldown=0;e.player.reload=0;e.fire();assert(Math.abs(e.player.cooldown-e.weaponSpec().delay/1.2)<1e-8);e.setTime(1115);assert.equal(e.rewardSpeedFactor(),1);assert(!e.rewardMotivate());e.setTime(1160);assert(e.rewardMotivate());ok('rank Motivate','3900 gold, source 60s cooldown, explicit duration/speed repair, real firing delay');
 gold(4899);assert(!e.rewardRankReady('deadlyAim'));gold(4900);let stuns=0;for(let i=0;i<4000;i++){let p=e.rewardShot();if(p.stun)stuns++;assert(!p.critical)}assert(stuns>1400&&stuns<1800,'40-percent proc fixture');
 gold(8499);assert(!e.rewardRankReady('critical'));gold(8500);let crits=0;for(let i=0;i<4000;i++)if(e.rewardShot().critical)crits++;assert(crits>480&&crits<720,'15-percent repaired chance');
 // Real projectile stepping with deterministic proc fixture, against a live enemy.
 let target=null;for(let k=0;k<24;k++){let a=k*Math.PI/12;let x=e.player.x+100*Math.cos(a),y=e.player.y+100*Math.sin(a);if(!e.blocked(x,y,12)&&e.defenseClearShot({x:e.player.x,y:e.player.y,half:12},{x,y})){target={x,y,a};break}}assert(target,'clear player shot lane');
 const z={x:target.x,y:target.y,r:12,hp:500,maxHp:500,rawcode:'nzom',speed:0,attack:1,sourceAttackBase:25};e.infected().push(z);
 const shot={x:e.player.x+17*Math.cos(target.a),y:e.player.y+17*Math.sin(target.a),originX:e.player.x,originY:e.player.y,vx:1000*Math.cos(target.a),vy:1000*Math.sin(target.a),life:1,damage:100,weapon:'m16',rewardProc:{critical:true,stun:true}};
 for(let i=0;i<40&&shot.life>0;i++)e.releaseProjectileStep(shot,.025);assert.equal(z.hp,350);assert.equal(z.rewardStun,.75);const hp=e.player.hp,xy=[z.x,z.y];e.update(.05);assert(z.rewardStun<.75&&z.rewardStun>0);assert.equal(e.player.hp,hp);assert.deepEqual([z.x,z.y],xy);e.clearInfected();ok('Deadly Aim and Critical Strike','source rank gates; measured 40% interpreted and 15% repaired proc probabilities; live projectile 1.5x damage and timed stun');
 const flare={x:e.player.x,y:e.player.y,type:'source-item',sourceRawcode:'I00L',taken:false};for(const l of e.loot())if(Math.hypot(l.x-e.player.x,l.y-e.player.y)<46)l.taken=true;e.loot().push(flare);e.interact();assert(flare.taken);assert.equal(e.rewardState().flareStock,1);e.mouse.x=10000;e.mouse.y=5000;assert(e.rewardUseFlare());const f=e.rewardState().flares[0];assert(Math.hypot(f.x-e.player.x,f.y-e.player.y)<=1000.001);assert.equal(f.expiresAt,e.getState().elapsed+30);assert(!e.rewardUseFlare());assert.equal(e.rewardState().flareStock,0);e.draw();assert(t.canvas.toBuffer('image/png').length>1000);e.setTime(f.expiresAt);e.rewardUpdate();assert.equal(e.rewardState().flares.length,0);ok('orphan Road Flare repair','I00L collectible, source candidate 1000 range and 30 seconds; visual-only provisional flare expires and cannot duplicate charges');
 }
 {
 const t=prepare(candidate),e=t.engine;t.get('gameMode').value='freeroam';e.start();e.clearInfected();e.setTime(2);e.update(.02);e.clearInfected();
 const spec=e.vehicleState().spec;assert.equal(e.heroLevel(),1);assert.equal(e.heroXp(),0);assert.equal(e.heroThreshold(2),50);
 const startingGold=e.progressionState().gold;
 function killAt(x,y){const z={x,y,hp:1,rawcode:'nzom'};assert(e.releaseDamageEnemy(z,1,{player:true}));assert(!e.releaseDamageEnemy(z,1,{player:true}))}
 for(let i=0;i<5;i++)killAt(e.player.x+20,e.player.y);
 assert.equal(e.heroXp(),50);assert.equal(e.heroLevel(),2);killAt(e.player.x+spec.hero.expRange+1,e.player.y);assert.equal(e.heroXp(),50);assert.equal(e.progressionState().gold,startingGold+6);
 e.setHeroCombatXp(e.heroThreshold(100)+10000);assert.equal(e.heroLevel(),100);assert.equal(e.heroXp(),e.heroThreshold(100));e.setHeroCombatXp(0);
 ok('hero experience bridge','real nearby qualifying deaths grant 10 repaired XP, distant kill only gold, no duplicate XP, source level cap 100');
 const vs=e.vehicles();assert.equal(vs.length,5);assert.equal(vs.filter(v=>v.sourceRawcode==='o000').length,3);assert.equal(vs.filter(v=>v.sourceRawcode==='h00B').length,2);
 for(const v of vs){const p=spec.placements.find(p=>p.ref===v.sourceRef),d=spec.types[v.sourceRawcode];assert(v.locked&&!v.claimed&&v.ownerPlayerSlot===15&&v.hp===d.hp&&v.speed===d.speed&&v.maxFuel===d.mana);assert(e.progressionInRect(v,p.box)&&!e.blocked(v.x,v.y,v.r));assert.deepEqual(JSON.parse(JSON.stringify(v.sourcePosition)),{x:p.x,y:p.y})}
 const car=vs[0],tank=vs.find(v=>v.type==='tank'),tank2=vs.filter(v=>v.type==='tank')[1];
 function depart(){e.player.x=16000;e.player.y=16000;e.vehicleAcquisitionUpdate()}
 function approach(v){e.player.x=v.x;e.player.y=v.y;e.vehicleAcquisitionUpdate()}
 e.setGold(49);e.setHeroCombatXp(e.heroThreshold(10));approach(car);assert.equal(e.vehicleState().owned,null);e.vehicleToggle();assert(!e.player.vehicle);
 e.setGold(50);e.setHeroCombatXp(e.heroThreshold(9));depart();approach(car);assert(car.locked);
 e.setHeroCombatXp(e.heroThreshold(10));e.vehicleAcquisitionUpdate();assert(car.locked,'source enter rect, not a continuous unlock');
 depart();approach(car);assert(!car.locked&&car.claimed&&car.ownerPlayerSlot===0);assert.equal(e.vehicleState().owned,car.sourceRef);assert.equal(e.progressionState().gold,50);e.vehicleToggle();assert.equal(e.player.vehicle,car);
 ok('exact source vehicle acquisition','all 3 Humvees/2 tanks from JASS, neutral ownership, both level and gold gate, actual entry, gold not spent');
 // Drive on an actual clear source lane with source speed, fuel accounting and exit.
 let direction=null;for(let i=0;i<32;i++){let a=i*Math.PI/16;if(!e.blocked(car.x+Math.cos(a)*45,car.y+Math.sin(a)*45,22)){direction=a;break}}
 assert(direction!==null);car.angle=direction;const old={x:car.x,y:car.y},fuel=car.fuel;e.keys.add('w');e.vehicleDrive(car,.1);e.keys.delete('w');
 assert(Math.abs(Math.hypot(car.x-old.x,car.y-old.y)-45)<.00001);assert(car.fuel<fuel);assert.equal(e.player.x,car.x);e.vehicleToggle();assert(!e.player.vehicle&&!e.blocked(e.player.x,e.player.y,12));e.draw();
 ok('Humvee driving and dismount','450 source speed, fuel pool/consumption, walkable exit and source-derived sprite');
 e.setGold(7200);e.setHeroCombatXp(e.heroThreshold(60));depart();approach(tank);assert(tank.locked&&e.vehicleState().owned===car.sourceRef);
 // Parked owned vehicle is a real attackable unit; destroying it frees the one slot.
 depart();const attacker={x:car.x,y:car.y,hp:500,maxHp:500,rawcode:'nzom',r:12,speed:0,attack:0,sourceAttackBase:25,sourceDice:0,sourceSides:0,sourceAttackCooldown:1,sourceRange:80};
 e.infected().push(attacker);assert.equal(e.vehicleTarget(attacker,e.player),car);const before=car.hp;e.update(.02);assert(car.hp<before);car.hp=1;attacker.attack=0;e.update(.02);assert(car.destroyed&&e.vehicleState().owned===null);e.clearInfected();depart();approach(car);assert(car.destroyed&&e.vehicleState().owned===null);
 e.setGold(7199);depart();approach(tank);assert(tank.locked);e.setGold(7200);e.setHeroCombatXp(e.heroThreshold(59));depart();approach(tank);assert(tank.locked);e.setHeroCombatXp(e.heroThreshold(60));depart();approach(tank);assert(!tank.locked&&tank.hp===2000);assert.equal(e.vehicleState().owned,tank.sourceRef);e.vehicleToggle();assert.equal(e.player.vehicle,tank);
 ok('source shared vehicle slot and death reset','parked car attacked and destroyed, permanent destruction, tank dual gate, one active owned vehicle');
 // Source tank event centered on an actual aimed enemy and per-vehicle cadence.
 let lane=null;for(let r=120;r<=320&&!lane;r+=40)for(let i=0;i<32;i++){let a=i*Math.PI/16,x=tank.x+Math.cos(a)*r,y=tank.y+Math.sin(a)*r;if(!e.blocked(x,y,12)&&e.marineClearShot(tank,{x,y})){lane={x,y,a};break}}
 assert(lane,'actual clear tank target lane');const target={x:lane.x,y:lane.y,hp:2000,maxHp:2000,r:12,rawcode:'nzom',sourceAttackBase:25};const side=(d,slot,hp)=>({x:lane.x+Math.cos(lane.a+Math.PI/2)*d,y:lane.y+Math.sin(lane.a+Math.PI/2)*d,hp,maxHp:hp,r:12,rawcode:'nzom',ownerPlayerSlot:slot,sourceAttackBase:25});
 const splash=side(150,11,2000),ally=side(90,0,2000),ally7=side(110,7,2000),neutral=side(-160,8,2000),far=side(401,11,2000);
 e.infected().push(target,splash,ally,ally7,neutral,far);e.setTankAim(lane.x-tank.x,lane.y-tank.y);assert.equal(e.tankAimTarget(tank),target);const gold=e.progressionState().gold;
 assert(e.vehicleTankFire());assert(2000-target.hp>=555&&2000-target.hp<=675);assert(2000-splash.hp>=400&&2000-splash.hp<=500);assert(2000-neutral.hp>=400&&2000-neutral.hp<=500);assert.equal(ally.hp,2000);assert.equal(ally7.hp,2000);assert.equal(far.hp,2000);assert(!e.vehicleTankFire());let ready=tank.tankReadyAt,after=target.hp;e.setTime(ready-.01);assert(!e.vehicleTankFire());assert.equal(target.hp,after);
 e.setTime(ready);target.hp=1;splash.hp=1;assert(e.vehicleTankFire());assert.equal(target.hp,0);assert.equal(splash.hp,0);assert(e.progressionState().gold>=gold+2);e.draw();assert(t.canvas.toBuffer('image/png').length>1000);e.clearInfected();
 ok('tank siege event and cooldown','real mouse aim, source 1000 range, 400 radius and 400–500 splash plus 150+5d5 direct, excludes slots 0/7, four-second cadence, counted kills');
 e.progressionVehicleDamage(tank,9999);assert(tank.destroyed&&!e.player.vehicle&&e.vehicleState().owned===null);depart();approach(tank2);assert(tank2.claimed&&e.vehicleState().owned===tank2.sourceRef);assert(tank.destroyed&&car.destroyed);
 ok('second tank and ownership recovery','destroyed tank releases slot, remaining original tank claimable, no respawn');
 }

 {
 const t=prepare(candidate),e=t.engine;t.get('gameMode').value='freeroam';e.start();e.clearInfected();
 let spec=e.marineState().spec;assert.equal(spec.count,2);
 e.setGold(5999);assert(!e.marineAllocate());assert.equal(e.marineState().units.length,0);assert(!e.marineToggle());
 e.progressionCredit({rawcode:'nzom'},{player:true});e.update(.02);
 let units=e.marineState().units;assert.equal(units.length,2);assert(e.marineState().allocated);
 assert(units.every(a=>a.ownerPlayerSlot===0&&a.rawcode==='z000'&&a.hp===600&&a.speed===300&&a.attackDelay===.4&&e.progressionInRect(a,spec.extraction)&&!e.blocked(a.x,a.y,a.r)));
 assert(Math.hypot(units[0].x-units[1].x,units[0].y-units[1].y)>=32);assert.equal(e.actors().filter(a=>a.rawcode==='z000').length,0);
 assert.match(t.get('marineStatus').textContent,/2\/2.*HOLDING/);
 e.setGold(20000);assert(!e.marineAllocate());assert.equal(e.marineState().units.length,2);
 ok('Captain reinforcement allocation','source 6000 gold, 2 distinct walkable z000 at Extraction; later ranks do not duplicate; HP 600/speed 300/cadence .4s');
 const a=units[0];let lane=null;
 for(let r=100;r<=320&&!lane;r+=32)for(let i=0;i<16;i++){let th=i*Math.PI/8,x=a.x+Math.cos(th)*r,y=a.y+Math.sin(th)*r;let b={x,y};if(!e.blocked(x,y,12)&&e.marineClearShot(a,b)){lane={x,y};break}}
 assert(lane,'marine has a clear target lane');
 let enemy={...lane,hp:100,maxHp:100,r:12,rawcode:'nzom',speed:0,attack:5,sourceAttackBase:25,sourceRange:48};e.infected().push(enemy);
 let gold=e.progressionState().gold,other=e.progressionState().other;
 e.marineCombat(a,.01);assert.equal(enemy.hp,55);e.marineCombat(a,.39);assert.equal(enemy.hp,55);e.marineCombat(a,.011);assert.equal(enemy.hp,10);e.marineCombat(a,.4);assert.equal(enemy.hp,0);assert.equal(e.progressionState().gold,gold+1);assert.equal(e.progressionState().other,other+1);
 e.marineCombat(a,.4);assert.equal(e.progressionState().gold,gold+1);e.clearInfected();
 const walls=[];for(let i=0;i<32;i++){let th=i*Math.PI/16;for(let r=60;r<450;r+=24){let q={x:a.x+r*Math.cos(th),y:a.y+r*Math.sin(th)};if(!e.blocked(q.x,q.y,12)&&!e.marineClearShot(a,q)){walls.push(q);break}}}
 if(walls.length){let behind={...walls[0],hp:100,maxHp:100,r:12,rawcode:'nzom'};e.infected().push(behind);e.marineCombat(a,1);assert.equal(behind.hp,100);e.clearInfected()}
 else {assert(!e.marineClearShot(a,{x:a.x-500,y:a.y-500})||!e.marineClearShot(a,{x:a.x+500,y:a.y+500}),'source obstacles checked');}
 ok('marine combat and rank credit','real source cadence, bounded range/line-of-sight, fallback 45 damage, one player-owned kill credit');
 // Local, reachable route fixture in the actual Extraction terrain.
 let dest=null;
 for(let r=240;r<=480&&!dest;r+=40)for(let i=0;i<16;i++){
  let th=i*Math.PI/8,x=a.x+r*Math.cos(th),y=a.y+r*Math.sin(th);
  if(e.blocked(x,y,12))continue;let tx=x+Math.cos(.8+Math.PI)*100,ty=y+Math.sin(.8+Math.PI)*100;
  if(e.blocked(tx,ty,12))continue;const path=e.releaseRoute(a.x,a.y,tx,ty,12);if(path){dest={x,y,tx,ty};break}
 }
 assert(dest,'reachable follow fixture');Object.assign(e.player,{x:dest.x,y:dest.y,angle:0});
 const before={x:a.x,y:a.y};assert(e.marineToggle());assert.equal(e.marineState().order,'follow');
 const distance0=Math.hypot(before.x-dest.tx,before.y-dest.ty);
 for(let i=0;i<90;i++){e.setTime(1+i*.05);e.marineUpdate(.05);assert(!e.blocked(a.x,a.y,a.r))}
 assert(Math.hypot(a.x-before.x,a.y-before.y)>60);assert(Math.hypot(a.x-dest.tx,a.y-dest.ty)<distance0*.5);
 assert(e.marineToggle());let held={x:a.x,y:a.y};for(let i=0;i<10;i++){e.setTime(6+i*.05);e.marineUpdate(.05)}assert.deepEqual({x:a.x,y:a.y},held);assert.equal(e.marineState().order,'hold');e.draw();assert(t.canvas.toBuffer('image/png').length>1000);
 ok('marine follow and hold','real A* movement on source pathing, no teleport, hold clears route, drawn live squad');
 // Enemies can damage and kill the actual owned unit; no mission actor contamination or replacement.
 e.player.x=a.x-1500;e.player.y=a.y+1500;e.update(.02);e.clearInfected();a.attackTimer=10;units[1].attackTimer=10;
 const attacker={x:a.x,y:a.y,r:12,hp:500,maxHp:500,rawcode:'nzom',speed:0,attack:0,sourceAttackBase:25,sourceDice:0,sourceSides:0,sourceAttackCooldown:1,sourceRange:80};
 e.infected().push(attacker);assert.equal(e.marineTarget(attacker,e.player),a);const hp=a.hp;e.update(.02);assert(a.hp<hp,JSON.stringify({hp:a.hp,initial:hp,attacker,live:e.infected().includes(attacker),target:e.marineTarget(attacker,e.player).sourceRef,mode:e.getState().gameMode,dead:e.getState().dead}));a.hp=1;attacker.attack=0;e.update(.02);assert(!a.alive&&a.hp===0);e.clearInfected();e.releaseDamageActor(units[1],10000);e.marineUpdate(.02);assert.equal(e.marineState().units.filter(a=>a.alive).length,0);assert(!e.marineToggle());assert(!e.marineAllocate());assert.match(t.get('marineStatus').textContent,/0\/2/);
 ok('marine death and depletion','infected target actual marine, damage and permanent loss, no duplicate replacements');
 // Rank jump fixture in another mode; Last Stand gate priority must survive intact.
 const ls=prepare(candidate),l=ls.engine;ls.get('gameMode').value='laststand';l.start();l.clearInfected();l.setGold(8500);l.marineUpdate(.02);assert.equal(l.marineState().units.length,2);let gate=l.progressionLastStandGate(),m=l.marineState().units[0];assert(gate);assert.equal(l.marineTarget(m,gate),gate);
 assert.equal(l.marineState().order,'hold');assert.equal(l.marineState().units.every(a=>a.alive),true);
 ok('marine cross-mode rank jump','higher rank grants same one-time allocation in Last Stand, source gate targeting unchanged');
 }

 // Gameplay unit checks on local story instance.
 const t=prepare(candidate),e=t.engine;t.get('gameMode').value='story';e.start();e.clearInfected();
 assert.equal(e.sourceWeapon.sniper.damage,400);assert.equal(e.sourceWeapon.sniper.delay,3.75);assert.equal(e.sourceWeapon.sniper.range,2000);assert.equal(e.sourceWeapon.sniper.speed,5000);
 const ammo=e.loot().find(a=>a.sourceRawcode==='I00C'&&!e.sourcePathingBlocked(a.x,a.y,12));assert(ammo);e.player.x=ammo.x;e.player.y=ammo.y;const before=e.player.reserve;e.interact();assert.equal(e.player.reserve,before+50);assert(ammo.taken);ok('story ammo pickup',50);
 e.player.reserve=100;e.sourceDropClip();const clip=e.loot().at(-1);assert.equal(clip.amount,50);assert.equal(e.player.reserve,50);e.interact();assert.equal(e.player.reserve,100);ok('drop/pickup conservation',50);
 e.player.ammo=1;e.reload();assert(e.player.reload>0);e.selectWeapon('shotgun');assert.equal(e.player.reload,0);ok('reload target switch', 'cancelled without consuming reserve');
 // Source direction and source placements both verified by real production collision function.
 const t2=prepare(candidate),g=t2.engine;t2.get('gameMode').value='story';g.start();g.clearInfected();
 assert.equal(g.actors().length,11);assert(g.actors().every(a=>!g.sourcePathingBlocked(a.x,a.y,0)));
 for(const p of g.sourceUnits.mission_8.condition_target_placements)assert(!g.sourcePathingBlocked(...p.browser_position,0));ok('source axis orientation','11/11 actors, 6/6 Parasites');
 place(g,'dropZone');tickStory(g,.5);assert.equal(g.getState().storyStage,1);tickStory(g,11);assert.equal(g.getState().storyStage,2);ok('mission 1');
 place(g,'robert');tickStory(g,.5);assert.equal(g.getState().storyStage,3);const robert=g.actors().find(a=>a.rawcode==='nenf'),dog=g.actors().find(a=>a.rawcode==='ndog');const init=[robert.x,robert.y,dog.x,dog.y];tickStory(g,15);assert.notDeepEqual([robert.x,robert.y,dog.x,dog.y],init);assert.equal(robert.maxHp,5000);assert.equal(dog.maxHp,500);ok('mission 2','Robert & Sam moved; source HP 5000 / 500');
 g.setTime(276);tickStory(g,210);assert.equal(g.getState().storyStage,5);assert(g.getState().storyPreventDisabled);ok('mission 3','dawn and school gate progression');
 place(g,'school1');tickStory(g,.5);assert.equal(g.getState().storyStage,6);tickStory(g,35);assert(g.getState().storyMission4Complete);assert.equal(g.infected().filter(z=>z.storyMission4Hostile).length,12);ok('mission 4','12 actual nvil units, transferred survivors, gate progression');
 // Escort advances only after a source actor physically walks into Radio_Tower.
 for(let i=0;i<2400&&!g.getState().storyMission5Triggered;i++)tickStory(g,.5);
 assert(g.getState().storyMission5Triggered,'survivor route failure '+JSON.stringify(g.actors().filter(a=>a.rawcode==='nvl2').map(a=>({x:a.x,y:a.y,routeFailed:a.routeFailed,routeIndex:a.routeIndex,routeLength:a.route?.length}))));
 assert(g.actors().some(a=>a.rawcode==='nvl2'&&g.sourceStoryInside('radioTower',a.x,a.y)));tickStory(g,15);assert([7,8].includes(g.getState().storyStage));ok('mission 5','physical survivor arrival');
 place(g,'inRadio');tickStory(g,45);assert.equal(g.getState().storyStage,9);assert.equal(g.actors().filter(a=>a.convoy).length,12);
 const conv=g.actors().filter(a=>a.convoy);assert.equal(conv.filter(a=>a.rawcode==='hmtt').length,4);assert.equal(conv.filter(a=>a.rawcode==='zmar').length,8);
 for(let i=0;i<2400&&!g.getState().storyMission6ArrivalState;i++)tickStory(g,.5);
 assert(g.getState().storyMission6ArrivalState,'actual M113 arrival failed '+JSON.stringify(conv.map(a=>({x:a.x,y:a.y,routeFailed:a.routeFailed,routeIndex:a.routeIndex,routeLength:a.route?.length}))));
 assert.equal(g.getState().storyMission6ArrivalState.branch,'survivors_remaining');tickStory(g,35);assert.equal(g.getState().storyStage,10);ok('mission 6','4 M113 + 8 marines, actual APC arrival, survivor removal');
 assert.equal(g.mission7().length,22);for(const z of g.mission7())g.releaseDamageEnemy(z,z.hp);tickStory(g,30);assert.equal(g.getState().storyStage,11);assert(g.getState().storyPreventCopyDisabled);ok('mission 7','22 source target references, barrier disabled');
 assert.equal(g.mission8().length,6);assert(g.mission8().every(z=>z.maxHp===5000&&z.speed===0&&z.sourceRange===750));for(const z of g.mission8())g.releaseDamageEnemy(z,z.hp);tickStory(g,30);
 place(g,'region104');tickStory(g,.5);assert.equal(g.getState().storyStage,12);
 const p=g.loot().find(l=>!l.taken&&l.storyMission8Pickup);assert(p);g.player.x=p.x;g.player.y=p.y;g.interact();g.interact();assert.equal(g.getState().storyUVLightItems,2);
 // Source sewer portal connects separate WPM components. Validate actual original entry and exit regions.
 place(g,'sewerEntryA');g.resetCooldown();g.sourceSewerTransition();assert(g.sourceStoryInside('sewageEnter'));ok('sewer entry','source portal reaches UV-light component');
 place(g,'region067');g.interact();place(g,'region068');g.interact();assert.equal(g.lights().length,2);assert(g.lights().every(o=>o.hp===400&&o.buildRemaining===7&&!o.armed&&g.blocked(o.x,o.y,12)));g.defenseUpdate(6.5);g.sourceStoryUpdate(.1);assert(!g.getState().storyMission8BuildComplete);g.defenseUpdate(.5);assert(g.lights().every(o=>o.armed&&o.buildRemaining===0));tickStory(g,30);assert.equal(g.getState().storyStage,13);assert(g.getState().storyPreventCopy2Disabled);ok('mission 8','six source Parasites, pick-up four UV items, both source sites powered after 7s construction');
 const lamp=g.lights()[0];g.clearInfected();let aim=null;for(let i=0;i<24;i++){const a=i*Math.PI/12,px=lamp.x+190*Math.cos(a),py=lamp.y+190*Math.sin(a);if(!g.blocked(px,py,12)&&g.defenseClearShot(lamp,{x:px,y:py})){aim={x:px,y:py,a};break}}assert(aim,'UV light clear target');const z0={x:aim.x,y:aim.y,r:12,hp:500,maxHp:500,rawcode:'nzom'},z1={x:aim.x+100*Math.cos(aim.a),y:aim.y+100*Math.sin(aim.a),r:12,hp:500,maxHp:500,rawcode:'nzom'},z2={x:aim.x+500*Math.cos(aim.a),y:aim.y+500*Math.sin(aim.a),r:12,hp:500,maxHp:500,rawcode:'nzom'};g.infected().push(z0,z1,z2);g.defenseUpdate(.05);assert(z0.hp>=250&&z0.hp<=300);assert(z1.hp>=250&&z1.hp<=300);assert.equal(z2.hp,500);const afterUV=z0.hp;g.defenseUpdate(.2);assert.equal(z0.hp,afterUV,'source one-second cooldown');g.clearInfected();g.draw();assert(t2.canvas.toBuffer('image/png').length>1000);ok('source UV light attack','400 range, target-centred 350 radius and source 200–250 damage, 1s attack cadence');

 place(g,'sewerExit');g.resetCooldown();g.sourceSewerTransition();assert(g.sourceStoryInside('region043'));ok('sewer exit','returned to main component');
 const target=g.mission9();assert(target&&target.maxHp===50000&&target.sourceRange===150);g.releaseDamageEnemy(target,target.hp);tickStory(g,25);
 goto(g,target.x,target.y);assert(Math.hypot(g.player.x-target.x,g.player.y-target.y)<46);g.interact();place(g,'rect047');tickStory(g,.5);assert(g.getState().storyMission9SludgeReturned);
 const dna=g.dna();goto(g,dna.x,dna.y);assert(Math.hypot(g.player.x-dna.x,g.player.y-dna.y)<46);tickStory(g,.5);g.interact();g.interact();assert(g.loot().find(l=>l.storyMission9Drop&&l.sourceRawcode==='I00D')?.taken,'DNA pickup');place(g,'rect047');tickStory(g,.5);assert(g.getState().storyMission9DnaReturned);tickStory(g,315);assert.equal(g.getState().storyStage,14);assert(g.getState().storyMission10Unlocked);assert.equal(g.getState().storyMission10Phase,2);ok('mission 9','50000 HP source boss, two distinct samples, cure timer, final stage safe');
 tickStory(g,60);place(g,'region055');tickStory(g,.5);tickStory(g,3);assert(g.getState().storyMission10Followup.completed);tickStory(g,45);assert(g.getState().storyMission10EndDialog?.open);assert(g.sourceStoryMission10ChooseEnding('yes'));assert(g.sourceStoryInside('region055'));ok('mission 10','final path, ending choice, return to city');assert(g.getState().storyXp>0);assert.equal(g.heroXp(),Math.min(g.heroThreshold(100),g.getState().storyXp+g.heroState().combatXp));ok('mission XP level bridge','existing source mission award ledger contributes once to hero level progression');
 g.releaseEffect('block_023',g.player.x,g.player.y);assert(g.getState().particles>0&&g.getState().particles<=420);g.draw();assert(t2.canvas.toBuffer('image/png').length>1000);g.releaseFxUpdate(20);assert.equal(g.getState().particles,0);g.releaseSetFx(false);g.releaseEffect('block_023',g.player.x,g.player.y);assert.equal(g.getState().particles,0);ok('source effect runtime','bounded and expires, VFX toggle');
 const data=await g.loadArchive();assert.equal(Object.keys(data).length,444);const parentHtml=fs.readFileSync(path.join(root,'I_Am_Legend_Persistence.html'),'utf8');const parentData=JSON.parse(zlib.gunzipSync(Buffer.from(parentHtml.match(/<script id="consolidated-source-archive" type="application\/octet-stream">([^<]+)<\/script>/)[1],'base64')));assert.equal(Object.keys(parentData).length,444);for(const [k,v] of Object.entries(parentData))assert(JSON.stringify(data[k])===JSON.stringify(v),'archive entry '+k);assert(data['release/effect_profiles.json']);t2.get('conversionSound').emit('click');assert.equal(t2.get('conversionSound')['aria-pressed'],'false');ok('offline archive','444 source and conversion entries');const prior=fs.readFileSync(path.join(root,'I_Am_Legend_Persistence.html'),'utf8');assert.equal(prior.match(/<script id="consolidated-source-archive" type="application\/octet-stream">([^<]+)<\/script>/)[1],fs.readFileSync(candidate,'utf8').match(/<script id="consolidated-source-archive" type="application\/octet-stream">([^<]+)<\/script>/)[1]);ok('archive payload byte identical','444 entries, inherited 108 raw hashes unchanged');
 results.status='PASS_HEADLESS_SCENARIO';results.candidate_sha256=sha(fs.readFileSync(candidate));fs.writeFileSync(path.join(process.env.LEGENDS_TEST_REPORT || require('os').tmpdir(),'legend-infected-results.json'),JSON.stringify(results,null,2)+'\n');
}
main().catch(e=>{results.status='FAIL';results.error=String(e.stack||e);fs.writeFileSync(path.join(process.env.LEGENDS_TEST_REPORT || require('os').tmpdir(),'legend-infected-results.json'),JSON.stringify(results,null,2)+'\n');console.error(e);process.exitCode=1});
