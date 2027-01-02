// Decoded JASS/object-table profiles. Browser adaptations are explicit and bounded.
const INFECTED_SPEC=__INFECTED_SPEC__;
let infectedSewerEnabled=false,infectedSewerNext=60,infectedSewerWaves=0,infectedRouteBudget=0,infectedProjectiles=[];
function infectedReset(){infectedSewerEnabled=false;infectedSewerNext=INFECTED_SPEC.sewer.period;infectedSewerWaves=0;infectedProjectiles=[];infectedRouteBudget=0}
function infectedLive(z){return z&&z.hp>0&&!z.cinematicOnly&&!z.removed}
function infectedClearPosition(p,r,skip=null){return !blocked(p.x,p.y,r)&&dist(p,player)>=r+player.r+4&&!infected.some(z=>z!==skip&&infectedLive(z)&&dist(p,z)<r+z.r+4)}
function infectedBlinkPulse(){
 const b=INFECTED_SPEC.blink;let count=0;
 for(const z of infected){
  if(!infectedLive(z)||z.rewardStun>0||z.houseOrderDelay>0||elapsed<(z.infectedBlinkReady||0)||!(b.types.includes(z.rawcode)||b.refs.includes(z.sourceRef)))continue;
  const d=dist(z,player);if(d<b.minRange||d>b.range)continue;
  const base=Math.atan2(z.y-player.y,z.x-player.x);let landing=null;
  for(let radius=player.r+z.r+8;radius<=112&&!landing;radius+=12)for(let step=0;step<24;step++){
   const a=base+step*Math.PI/12,p={x:player.x+Math.cos(a)*radius,y:player.y+Math.sin(a)*radius};
   if(dist(p,z)<=b.range&&infectedClearPosition(p,z.r,z)){landing=p;break}
  }
  if(!landing)continue;
  z.x=landing.x;z.y=landing.y;z.infectedBlinkReady=elapsed+b.cooldown;z.flash=.22;count++;
 }
 return count;
}
function infectedRectPoint(box,r,origin=null,skip=null,min=0,max=Infinity){
 const cx=(box[0]+box[2])/2,cy=(box[1]+box[3])/2;let candidates=[];
 for(let y=Math.ceil((box[1]+r-16)/32)*32+16;y<=box[3]-r;y+=32)for(let x=Math.ceil((box[0]+r-16)/32)*32+16;x<=box[2]-r;x+=32){
  const p={x,y};if(origin&&(dist(p,origin)<min||dist(p,origin)>max))continue;
  if(infectedClearPosition(p,r,skip))candidates.push(p);
 }
 candidates.sort((a,b)=>Math.hypot(a.x-cx,a.y-cy)-Math.hypot(b.x-cx,b.y-cy));return candidates[0]||null;
}
function infectedHouseSpawn(){
 const b=INFECTED_SPEC.blink,h=INFECTED_SPEC.houses;let n=0;
 for(const d of h.branches){
  if((d.counter==='up'?sourceUpStairs:sourceDownStairs)<1)continue;
  const origin=infectedRectPoint(d.origin,12)||progressionRandomWalkable(d.origin,12);if(!origin)throw Error('Source house spawn has no walkable origin');
  sourceSpawn('u006',origin.x,origin.y);const z=infected.at(-1);
  const landing=infectedRectPoint(d.blink,z.r,z,z,b.minRange,b.range);
  if(landing){z.x=landing.x;z.y=landing.y;z.infectedBlinkReady=elapsed+b.cooldown;z.flash=.22}else z.houseBlinkFailed=true;
  const target=progressionRandomWalkable(d.attack,z.r);z.houseOrderDelay=h.attackDelay;z.houseOrderX=target?target.x:null;z.houseOrderY=target?target.y:null;
  if(!target)z.houseOrderDelay=undefined;
  n++;
 }
 return n;
}
function infectedSewerSpawn(){
 const s=INFECTED_SPEC.sewer;let n=0;
 for(const g of s.groups)for(let i=0;i<g.count;i++){
  const p=infectedRectPoint(g.box,12);
  // Native Warcraft may auto-overlap at the center under heavy pressure. Keep
  // source rectangle and exact count, using a walkable overlap only if saturated.
  const spot=p||progressionRandomWalkable(g.box,12);
  if(!spot)throw Error('Source sewer spawn has no walkable cell: '+g.region);
  sourceSpawn(g.rawcode,spot.x,spot.y);const z=infected.at(-1);
  z.sewerSpawn=g.region;z.sewerWave=infectedSewerWaves+1;
  z.sewerOrder={x:player.x,y:player.y};z.sewerRoute=null;z.sewerRouteRetry=0;z.sewerRouteIndex=0;n++;
 }
 infectedSewerWaves++;return n;
}
function infectedSewerUpdate(){
 const s=INFECTED_SPEC.sewer;
 if(progressionInRect(player,s.start))infectedSewerEnabled=true;
 if(elapsed+1e-8<infectedSewerNext)return 0;
 // The original timer is global rather than relative to entry. Disabled ticks
 // do not accumulate waves, even when loading a character or skipping time.
 infectedSewerNext=(Math.floor((elapsed+1e-8)/s.period)+1)*s.period;
 return infectedSewerEnabled?infectedSewerSpawn():0;
}
function infectedSewerMove(z,target,dt,sp){
 if(dist(z,target)<Math.max(z.sourceRange||0,z.r+(target.r||12)+18))return false;
 if(infectedClearRay(z,target)){z.sewerRoute=null;return false}
 if(z.sewerRoute&&z.sewerRouteGoal&&dist(target,z.sewerRouteGoal)>250){z.sewerRoute=null;z.sewerRouteRetry=elapsed+2}
 if(!z.sewerRoute&&elapsed>=(z.sewerRouteRetry||0)&&infectedRouteBudget>0){
  infectedRouteBudget--;z.sewerRoute=releaseRoute(z.x,z.y,target.x,target.y,z.r);z.sewerRouteIndex=0;z.sewerRouteGoal={x:target.x,y:target.y};
  z.sewerRouteRetry=elapsed+6;
 }
 if(!z.sewerRoute)return false;
 const p=z.sewerRoute[z.sewerRouteIndex];if(!p){z.sewerRoute=null;return false}
 const d=dist(z,p);if(d<2){z.sewerRouteIndex++;return true}
 const step=Math.min(d,sp*dt),ox=z.x,oy=z.y;move(z,(p.x-z.x)/d*step,(p.y-z.y)/d*step);
 if(Math.hypot(z.x-ox,z.y-oy)<.05){z.sewerRoute=null;z.sewerRouteRetry=elapsed+3}
 z.flash=Math.max(0,z.flash-dt);return true;
}
function infectedRegenerate(z,dt){
 if(z.rawcode!== 'h006'||!infectedLive(z)||!Number.isFinite(z.maxHp))return;
 z.hp=Math.min(z.maxHp,z.hp+INFECTED_SPEC.boss.regen*dt);
}
function infectedEndpointRadius(q){return q.defense?(q.half||32)+4:q.id&&!q.sourceRef?Math.hypot(60*(q.scale||1),22*(q.scale||1))+4:(q.r||12)+3}
function infectedClearRay(p,q){
 const d=dist(p,q),end=infectedEndpointRadius(q);if(d<=end)return true;
 for(let r=8;r<d-end;r+=8){const x=p.x+(q.x-p.x)*r/d,y=p.y+(q.y-p.y)*r/d;if(blocked(x,y,2))return false}
 return true;
}
function infectedTargetValid(q){return q===player?!dead&&active:q&&!q.destroyed&&!q.removed&&q.alive!==false&&(q.hp===null||q.hp>0)}
function infectedMarineUpdate(z,target,dt,sp){
 const m=INFECTED_SPEC.marine,d=dist(z,target);z.attack-=dt;z.flash=Math.max(0,z.flash-dt);
 if(infectedTargetValid(target)&&d<=m.range&&infectedClearRay(z,target)){
  // Ordered attack targets may be outside acquisition radius; the source attack
  // range governs firing. Preserve existing target priority across game modes.
  if(z.attack<=0&&infectedProjectiles.length<256){
   const a=Math.atan2(target.y-z.y,target.x-z.x);
   infectedProjectiles.push({x:z.x,y:z.y,px:z.x,py:z.y,target,damage:z.sourceAttackBase,life:2.5,source:z.rawcode});
   z.attack=m.browserCooldown;z.flash=.12;releaseMuzzle('minigun',z.x,z.y,a);
  }
  return;
 }
 if(z.sewerSpawn&&infectedSewerMove(z,target,dt,sp))return;
 const a=Math.atan2(target.y-z.y,target.x-z.x),ox=z.x,oy=z.y;
 move(z,Math.cos(a)*sp*dt,Math.sin(a)*sp*dt);if(z.x===ox&&z.y===oy)move(z,Math.cos(a+1)*sp*dt,Math.sin(a+1)*sp*dt);
}
function infectedProjectileHit(s){
 const q=s.target;if(!infectedTargetValid(q))return;
 if(q===player){
  if(player.vehicle)progressionVehicleDamage(player.vehicle,Math.max(1,s.damage*.2));
  else if(player.invuln<=0){player.hp=Math.max(0,player.hp-Math.max(1,s.damage*.2));player.invuln=.6;toast('INFECTED MARINE · RANGED HIT');if(player.hp<=0){dead=true;active=false}}
 }else if(q.defense)defenseDamage({sourceAttackBase:s.damage},q);
 else if(q.sourceVehicle)progressionVehicleDamage(q,Math.max(1,s.damage*.2));
 else if(q.sourceRef)releaseDamageActor(q,s.damage);
 else if(!q.invulnerable)progressionGateAttack({sourceAttackBase:s.damage},q);
 releaseEffect('block_027',q.x,q.y,0,.4,true);
}
function infectedProjectileUpdate(dt){
 const speed=INFECTED_SPEC.marine.projectileSpeed;
 for(const s of infectedProjectiles){
  if(s.life<=0||!infectedTargetValid(s.target)){s.life=0;continue}
  s.life-=dt;const q=s.target,d=dist(s,q),end=infectedEndpointRadius(q);
  s.px=s.x;s.py=s.y;
  const travel=Math.min(Math.max(0,d-end),speed*dt),steps=Math.max(1,Math.ceil(travel/8));
  for(let i=0;i<steps&&s.life>0;i++){if(d>0){s.x+=(q.x-s.px)/d*travel/steps;s.y+=(q.y-s.py)/d*travel/steps}if(dist(s,q)>end&&blocked(s.x,s.y,2)){s.life=0;break}}
  if(s.life>0&&dist(s,q)<=end+.01){infectedProjectileHit(s);s.life=0}
 }
 infectedProjectiles=infectedProjectiles.filter(s=>s.life>0);
}
function infectedDrawProjectiles(){
 if(!releaseFxEnabled)return;
 ctx.save();ctx.strokeStyle='#efbb72';ctx.lineWidth=2;
 for(const s of infectedProjectiles){if(dist(s,player)>2800)continue;const a=iso(s.px,s.py),b=iso(s.x,s.y);ctx.beginPath();ctx.moveTo(a.x,a.y-8);ctx.lineTo(b.x,b.y-8);ctx.stroke()}
 ctx.restore();
}
