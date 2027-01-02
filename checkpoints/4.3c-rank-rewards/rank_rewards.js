// Source-weather trigger and rank rewards from the preserved JASS/object tables.
// Browser repairs for inherited ability values and orphan flare linkage are
// explicitly recorded in REWARD_SPEC. No Warcraft native media is fetched.
const REWARD_SPEC=__REWARD_SPEC__;
let rewardRainNext=REWARD_SPEC.weather.interval,rewardStorm=null,rewardNightSuspended=false,rewardStormCount=0,rewardMotivateUntil=0,rewardMotivateReady=0,rewardFlareStock=0,rewardFlares=[];
SOURCE_ITEM_NAMES.I00L='Road flare (browser repair)';
function rewardReset(){
 rewardRainNext=REWARD_SPEC.weather.interval;rewardStorm=null;rewardNightSuspended=false;rewardStormCount=0;rewardMotivateUntil=0;rewardMotivateReady=0;rewardFlareStock=0;rewardFlares=[];rewardRender()
}
function rewardText(id,text){const e=$(id);if(e&&e.textContent!==text)e.textContent=text}
function rewardRankReady(name){return progressionGold>=REWARD_SPEC.skills[name].minimumGold}
function rewardWeatherEnabled(){return gameMode!=='laststand'}
function rewardForecast(){
 if(!rewardRankReady('forecast'))return 'WEATHER · UNLOCKS AT GYSGT';
 if(!rewardWeatherEnabled())return 'WEATHER · RAIN DISABLED IN LAST STAND';
 if(rewardStorm)return rewardStorm.spawned?'STORM · '+Math.max(0,Math.ceil(rewardStorm.end-elapsed))+'s':'STORM · WARNING';
 return 'RAIN IN · '+Math.max(0,Math.ceil(rewardRainNext-elapsed))+'s'
}
function rewardRender(){
 rewardText('rewardWeather',rewardForecast());
 rewardText('rewardMotivate',rewardMotivateUntil>elapsed?'M MOTIVATE · '+Math.ceil(rewardMotivateUntil-elapsed)+'s':!rewardRankReady('motivate')?'M MOTIVATE · 2ND LT':rewardMotivateReady>elapsed?'M MOTIVATE · '+Math.ceil(rewardMotivateReady-elapsed)+'s':'M MOTIVATE · READY');
 const b=$('rewardMotivate');if(b)b.disabled=!rewardRankReady('motivate')||rewardMotivateReady>elapsed;
 rewardText('rewardFlares','L FLARE · '+rewardFlareStock);const f=$('rewardFlares');if(f)f.disabled=rewardFlareStock<1;
 rewardText('rewardPassives',[rewardRankReady('deadlyAim')?'AIM ✓':'AIM · 1ST LT',rewardRankReady('critical')?'CRITICAL ✓':'CRITICAL · COL'].join(' · '));
}
function rewardWeatherUpdate(){
 const w=REWARD_SPEC.weather;
 if(!rewardWeatherEnabled())return;
 if(!rewardStorm&&elapsed>=rewardRainNext){
  // Real frames are <= .04s. Skip any completely expired historical storms
  // if a controlled test jumps time instead of replaying them in one frame.
  const start=Math.floor(elapsed/w.interval)*w.interval;
  rewardRainNext=start+w.interval;
  if(elapsed<start+w.warning+w.duration){rewardStorm={start,spawnAt:start+w.warning,end:start+w.warning+w.duration,spawned:false};toast('STORM WARNING · INFECTED SURGE IN '+w.warning+'s')}
 }
 if(!rewardStorm)return;
 if(!rewardStorm.spawned&&elapsed>=rewardStorm.spawnAt&&elapsed<rewardStorm.end){
  for(const g of w.groups)for(let i=0;i<g.count;i++){
   const p=progressionRandomWalkable(g.box,12);
   if(!p)throw Error('Source storm region has no walkable cell: '+g.region);
   const before=infected.length;sourceSpawn(g.rawcode,p.x,p.y);
   if(infected.length!==before+1)throw Error('Source storm unit profile missing: '+g.rawcode);
   infected.at(-1).sourceStormGroup=g.region;infected.at(-1).sourceStormCycle=rewardStorm.start;
  }
  rewardStorm.spawned=true;rewardStormCount++;toast('STORM · '+w.groups.reduce((sum,g)=>sum+g.count,0)+' INFECTED RELEASED')
 }
 if(elapsed>=rewardStorm.end){rewardStorm=null;rewardNightSuspended=true;toast('STORM PASSED · DAYBREAK CLEANUP ENABLED')}
}
function rewardDawnAllowed(){return !(rewardStorm&&rewardStorm.spawned)}
function rewardMotivate(){
 if(!active||paused||dead||player.vehicle||!rewardRankReady('motivate')||elapsed<rewardMotivateReady)return false;
 const p=REWARD_SPEC.skills.motivate;rewardMotivateUntil=elapsed+p.browserDuration;rewardMotivateReady=elapsed+p.cooldown;rewardRender();toast('MOTIVATE · '+p.browserDuration+'s');return true
}
function rewardSpeedFactor(){return rewardMotivateUntil>elapsed?REWARD_SPEC.skills.motivate.browserMovementFactor:1}
function rewardAttackFactor(){return rewardMotivateUntil>elapsed?REWARD_SPEC.skills.motivate.browserAttackFactor:1}
function rewardShot(){
 const p=REWARD_SPEC.skills;return {stun:rewardRankReady('deadlyAim')&&Math.random()<p.deadlyAim.browserChance,critical:rewardRankReady('critical')&&Math.random()<p.critical.browserChance}
}
function rewardHit(s,z){
 const proc=s.rewardProc;
 const damage=proc?.critical?s.damage*REWARD_SPEC.skills.critical.multiplier:s.damage;
 const killed=releaseDamageEnemy(z,damage,{player:true,weapon:s.weapon});
 if(!killed&&proc?.stun&&z.hp>0&&!z.invulnerable&&!z.cinematicOnly)z.rewardStun=Math.max(z.rewardStun||0,REWARD_SPEC.skills.deadlyAim.browserStun);
 return killed
}
function rewardTakeFlare(l){if(!l||l.taken)return false;l.taken=true;rewardFlareStock+=REWARD_SPEC.flare.browserCharges;rewardRender();toast('ROAD FLARE COLLECTED · BROWSER REPAIR');return true}
function rewardUseFlare(){
 if(!active||paused||dead||player.vehicle||rewardFlareStock<1)return false;
 const d=REWARD_SPEC.flare;if(rewardFlares.length>=d.browserActiveCap){toast('FLARE LIMIT · WAIT FOR ONE TO EXPIRE');return false}
 const sx=(mouse.x-vw/2)/ISO_SCALE,sy=(mouse.y-vh/2)/ISO_SCALE,wx=sx/1.44+sy/.72,wy=sy/.72-sx/1.44,dist=Math.hypot(wx,wy),r=Math.min(d.range,dist),a=dist>0?Math.atan2(wy,wx):player.angle;
 const x=clamp(player.x+Math.cos(a)*r,2,W-2),y=clamp(player.y+Math.sin(a)*r,2,H-2);
 rewardFlares.push({x,y,expiresAt:elapsed+d.duration});rewardFlareStock--;rewardRender();toast('ROAD FLARE · '+d.duration+'s');return true
}
function rewardUpdate(){rewardWeatherUpdate();rewardFlares=rewardFlares.filter(f=>f.expiresAt>elapsed);rewardRender()}
function rewardDrawAtmosphere(){
 // Screen-space light is a browser visibility approximation. It does not
 // invent a native fog-of-war or Warcraft stock texture.
 const focus=player.vehicle||player,fp=iso(focus.x,focus.y);
 for(const f of rewardFlares){
  const p=iso(f.x,f.y),x=vw/2+(p.x-fp.x)*ISO_SCALE,y=vh/2+(p.y-fp.y)*ISO_SCALE,rad=REWARD_SPEC.flare.browserGlowRadius*ISO_SCALE;
  if(x+rad<0||x-rad>vw||y+rad<0||y-rad>vh)continue;
  ctx.save();ctx.globalCompositeOperation='screen';const light=ctx.createRadialGradient(x,y,2,x,y,rad);light.addColorStop(0,'rgba(255,183,95,.58)');light.addColorStop(.45,'rgba(235,111,46,.16)');light.addColorStop(1,'rgba(235,111,46,0)');ctx.fillStyle=light;ctx.fillRect(x-rad,y-rad,2*rad,2*rad);ctx.restore();
  ctx.save();ctx.fillStyle='#ffd98d';ctx.beginPath();ctx.arc(x,y,3,0,Math.PI*2);ctx.fill();ctx.restore()
 }
 if(!rewardStorm)return;
 ctx.save();ctx.fillStyle='rgba(32,53,65,.12)';ctx.fillRect(0,0,vw,vh);ctx.lineWidth=1;ctx.strokeStyle='rgba(181,215,232,.37)';ctx.beginPath();
 for(let i=0;i<88;i++){const x=((i*173+elapsed*160)%(vw+60))-30,y=((i*89+elapsed*590)%(vh+80))-40;ctx.moveTo(x,y);ctx.lineTo(x-10,y+28)}
 ctx.stroke();ctx.restore()
}
