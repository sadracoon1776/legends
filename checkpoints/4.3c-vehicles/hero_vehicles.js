// Source-bound hero XP and neutral vehicle allocation.
// Missing native XP tables, fuel activation and targeting mechanics are explicit browser adaptations.
const VEHICLE_SPEC=__VEHICLE_SPEC__;
let heroCombatXp=0,heroLastLevel=1,vehicleOwnedRef=null,vehicleInside=new Set();
function heroThreshold(level){const n=clamp(Math.floor(level),1,VEHICLE_SPEC.hero.maxLevel)-1;return VEHICLE_SPEC.hero.browserInitialLevelCost*n+VEHICLE_SPEC.hero.browserIncrement*n*(n-1)/2}
function heroXp(){return Math.min(heroThreshold(VEHICLE_SPEC.hero.maxLevel),Math.max(0,heroCombatXp+storyXp))}
function heroLevel(){let lo=1,hi=VEHICLE_SPEC.hero.maxLevel;const xp=heroXp();while(lo<hi){const mid=Math.ceil((lo+hi)/2);if(heroThreshold(mid)<=xp)lo=mid;else hi=mid-1}return lo}
function heroReset(){heroCombatXp=0;heroLastLevel=1;storyXp=0;heroRender()}
function heroGainKill(z,credit){
 if(!credit?.player||!PROGRESSION_GOLD_TYPES.has(z.rawcode)||!Number.isFinite(z.x)||!Number.isFinite(z.y)||dist(z,player)>VEHICLE_SPEC.hero.expRange)return;
 heroCombatXp=Math.min(heroThreshold(VEHICLE_SPEC.hero.maxLevel),heroCombatXp+VEHICLE_SPEC.hero.grantNormalXp);
}
function heroRender(){
 const lv=heroLevel(),xp=heroXp(),max=VEHICLE_SPEC.hero.maxLevel;
 rewardText('heroLevel','LEVEL '+lv+' · '+Math.floor(xp)+' XP'+(lv===max?' · MAX':' / '+heroThreshold(lv+1)));
 if(lv>heroLastLevel){heroLastLevel=lv;toast('HERO LEVEL '+lv)}
}
function vehicleSpawnPoint(p){
 const b=p.box;if(!blocked(p.x,p.y,22))return {x:p.x,y:p.y};
 let best=null,score=Infinity;
 for(let y=Math.ceil((b[1]+22)/32)*32;y<=b[3]-22;y+=32)for(let x=Math.ceil((b[0]+22)/32)*32;x<=b[2]-22;x+=32){
  const d=Math.hypot(x-p.x,y-p.y);if(d<score&&!blocked(x,y,22)){best={x,y};score=d}
 }
 if(!best)throw Error('No walkable source vehicle position: '+p.ref);
 return best;
}
function vehicleReset(){
 vehicleOwnedRef=null;vehicleInside=new Set();
 vehicles=VEHICLE_SPEC.placements.map(p=>{
  const d=VEHICLE_SPEC.types[p.rawcode],pos=vehicleSpawnPoint(p);
  return {...pos,sourcePosition:{x:p.x,y:p.y},sourceRef:p.ref,sourceRawcode:p.rawcode,sourceVehicle:true,sourceTrigger:p.trigger,sourceRegion:p.region,sourceBox:p.box,ownerPlayerSlot:15,locked:true,claimed:false,destroyed:false,angle:p.facing*Math.PI/180,turretAngle:p.facing*Math.PI/180,w:p.rawcode==='h00B'?84:76,h:p.rawcode==='h00B'?44:35,r:22,type:d.type,color:p.rawcode==='h00B'?'#56644a':'#75694f',fuel:100,maxFuel:d.mana,hp:d.hp,maxHp:d.hp,speed:d.speed,tankReadyAt:0};
 });vehicleRender();
}
function vehicleRequirement(v){const p=VEHICLE_SPEC.placements.find(p=>p.ref===v.sourceRef);return p}
function vehicleClaim(v){
 if(!v||!v.sourceVehicle||v.destroyed||v.claimed||vehicleOwnedRef!==null||player.vehicle)return false;
 const p=vehicleRequirement(v);if(!p||!progressionInRect(player,p.box)||progressionGold<p.gold||heroLevel()<p.level)return false;
 v.claimed=true;v.locked=false;v.ownerPlayerSlot=0;vehicleOwnedRef=v.sourceRef;vehicleRender();toast(v.type.toUpperCase()+' OWNED · F TO DRIVE');return true;
}
function vehicleAcquisitionUpdate(){
 const now=new Set();
 for(const v of vehicles){if(v.destroyed||!progressionInRect(player,v.sourceBox))continue;now.add(v.sourceRef);
  if(!vehicleInside.has(v.sourceRef)&&!v.claimed&&!player.vehicle){
   const p=vehicleRequirement(v);
   if(!vehicleClaim(v)&&vehicleOwnedRef===null)toast(v.type.toUpperCase()+' REQUIRES LEVEL '+p.level+' AND '+p.gold+' GOLD');
   else if(vehicleOwnedRef!==v.sourceRef)toast('ONE OWNED VEHICLE AT A TIME');
  }
 }
 vehicleInside=now;
}
function vehicleRelease(v){
 if(v.sourceVehicle&&vehicleOwnedRef===v.sourceRef){vehicleOwnedRef=null;vehicleRender();toast('OWNED VEHICLE DESTROYED · SLOT AVAILABLE')}
}
function vehicleRender(){
 const owned=vehicles.find(v=>v.sourceRef===vehicleOwnedRef&&!v.destroyed);
 rewardText('vehicleOwnership',owned?'OWNED · '+owned.type.toUpperCase():'VEHICLES · LV 10/50 GOLD · TANK LV 60/7200');
}
function vehicleFuelUpdate(dt){for(const v of vehicles)if(!v.destroyed&&v.sourceVehicle&&v!==player.vehicle)v.fuel=Math.min(100,v.fuel+VEHICLE_SPEC.types[v.sourceRawcode].manaRegen*100/v.maxFuel*dt)}
function vehicleDrive(v,dt){
 const throttle=(keys.has('w')?1:0)-(keys.has('s')?1:0),steer=(keys.has('d')?1:0)-(keys.has('a')?1:0);
 v.angle+=steer*2.05*dt*(.4+Math.abs(throttle)*.6);
 if(v.sourceRawcode==='h00B')v.turretAngle=vehicleAimAngle();
 const d=VEHICLE_SPEC.types[v.sourceRawcode],speed=throttle*v.speed;
 // Browser automatic engine: source mana pool and regeneration; moving drain
 // interpreted as one fuel unit per second, not a reconstructed AEim buff.
 if(v.fuel>0&&throttle){
  const nx=clamp(v.x+Math.cos(v.angle)*speed*dt,35,W-35),ny=clamp(v.y+Math.sin(v.angle)*speed*dt,35,H-35);
  if(!blocked(nx,ny,v.r)){v.x=nx;v.y=ny;v.fuel=Math.max(0,v.fuel-VEHICLE_SPEC.browserFuelPerSecond*100/v.maxFuel*dt)}
  else{progressionVehicleDamage(v,5*dt);toast('VEHICLE COLLISION')}
 }else if(!throttle)v.fuel=Math.min(100,v.fuel+d.manaRegen*100/v.maxFuel*dt);
 if(player.vehicle===v){player.x=v.x;player.y=v.y;player.angle=v.angle;if(mouse.down&&v.sourceRawcode==='h00B')vehicleTankFire()}
}
function vehicleAimAngle(){const sx=(mouse.x-vw/2)/ISO_SCALE,sy=(mouse.y-vh/2)/ISO_SCALE;return Math.atan2(sy/.72-sx/1.44,sx/1.44+sy/.72)}
function vehicleEnemySlot(z){return Number.isInteger(z.ownerPlayerSlot)?z.ownerPlayerSlot:11}
function tankEligible(z){const o=vehicleEnemySlot(z);return z.hp>0&&!z.invulnerable&&!z.cinematicOnly&&(o<0||o>7)}
function tankAimTarget(v){
 const a=vehicleAimAngle(),ux=Math.cos(a),uy=Math.sin(a),range=VEHICLE_SPEC.tank.range;
 let best=null,bestD=Infinity;
 for(const z of infected){if(!tankEligible(z))continue;
  const dx=z.x-v.x,dy=z.y-v.y,forward=dx*ux+dy*uy,side=Math.abs(dx*uy-dy*ux),d=Math.hypot(dx,dy);
  if(forward<=0||d>range||side>Math.max(24,z.r||12)||forward>=bestD||!marineClearShot(v,z))continue;
  best=z;bestD=forward;
 }return best;
}
function vehicleTankFire(){
 const v=player.vehicle,t=VEHICLE_SPEC.tank;
 if(!active||paused||dead||!v||v.sourceRawcode!=='h00B'||v.destroyed||v.ownerPlayerSlot!==0||elapsed<v.tankReadyAt)return false;
 const target=tankAimTarget(v);if(!target)return false;
 v.tankReadyAt=elapsed+t.cooldown;v.turretAngle=vehicleAimAngle();
 const center={x:target.x,y:target.y};
 releaseEffect('block_027',v.x,v.y,v.turretAngle,1,true);releaseEffect('block_023',center.x,center.y,0,1.5,true);
 // Source EVENT_PLAYER_UNIT_ATTACKED: target-centred splash first, then direct roll.
 // All represented non-player units in range are eligible. Player-owned squad
 // and structures are excluded, as the recovered source excludes slots 0..7.
 for(const z of infected)if(tankEligible(z)&&dist(z,center)<=t.radius)releaseDamageEnemy(z,rand(t.minSplash,t.maxSplash),{player:true});
 if(gameMode==='story')for(const a of storyActors)if(a.alive&&!a.removed&&!a.invulnerable&&vehicleEnemySlot(a)>7&&dist(a,center)<=t.radius)releaseDamageActor(a,rand(t.minSplash,t.maxSplash));
 for(const a of vehicles)if(a!==v&&!a.destroyed&&a.ownerPlayerSlot>7&&dist(a,center)<=t.radius)progressionVehicleDamage(a,rand(t.minSplash,t.maxSplash));
 if(target.hp>0)releaseDamageEnemy(target,releaseRoll(t.baseDamage,t.dice,t.sides),{player:true});
 toast('TANK · SIEGE ROUND');return true;
}
function vehicleTarget(z,target){
 if(target!==player&&!target.sourceRef)return target;
 const v=vehicles.find(v=>v.sourceRef===vehicleOwnedRef&&!v.destroyed&&v!==player.vehicle);
 if(!v)return target;const q=dist(z,v),d=target===player&&player.vehicle?Infinity:dist(z,target);
 return q<500&&q<d?v:target;
}
function vehiclePrompt(v){
 if(v.ownerPlayerSlot===0)return 'F — ENTER '+v.type.toUpperCase();
 const p=vehicleRequirement(v);return v.claimed?'VEHICLE UNAVAILABLE':vehicleOwnedRef?'ONE VEHICLE OWNED':v.type.toUpperCase()+' · LV '+p.level+' + '+p.gold+' GOLD';
}
function vehicleHudText(){
 const v=player.vehicle;if(!v)return 'ON FOOT';
 let text=v.type.toUpperCase()+' · HP '+Math.ceil(v.hp)+'/'+v.maxHp+' · FUEL '+Math.floor(v.fuel*v.maxFuel/100)+'/'+v.maxFuel;
 if(v.sourceRawcode==='h00B')text+=' · '+(elapsed<v.tankReadyAt?'RELOAD '+Math.ceil(v.tankReadyAt-elapsed)+'s':'CANNON READY');return text;
}
function vehicleDrawSource(v,p){
 if(v.destroyed)return true;
 if(v.sourceRawcode==='o000'&&releaseDrawSprite('block_026',p,v.angle,115)){}
 else if(v.sourceRawcode==='h00B'){
  // The recovered tank sprite lacks its stock textures and consists of planes.
  // Use an original readable procedural hull while preserving the source model.
  ctx.save();ctx.translate(p.x,p.y-5);ctx.rotate(v.angle-Math.PI/4);
  ctx.fillStyle='#172019';ctx.fillRect(-41,-21,82,42);ctx.fillStyle='#394737';ctx.fillRect(-34,-15,68,30);
  ctx.fillStyle='#67734d';ctx.fillRect(-31,-13,62,26);ctx.fillStyle='#262d25';for(let x=-33;x<36;x+=10){ctx.fillRect(x,-22,7,6);ctx.fillRect(x,16,7,6)}ctx.restore();
  ctx.save();ctx.translate(p.x,p.y-15);ctx.rotate(v.turretAngle-Math.PI/4);ctx.fillStyle='#414e36';ctx.fillRect(-15,-10,30,20);ctx.fillStyle='#7d855e';ctx.fillRect(-13,-8,24,16);ctx.fillStyle='#3d4738';ctx.fillRect(8,-3,47,6);ctx.restore();
 }else return false;
 ctx.save();ctx.fillStyle='#151b16';ctx.fillRect(p.x-24,p.y-49,48,4);ctx.fillStyle=v.ownerPlayerSlot===0?'#a9d18e':'#c5b375';ctx.fillRect(p.x-24,p.y-49,48*v.hp/v.maxHp,4);
 ctx.font='bold 10px system-ui';ctx.textAlign='center';ctx.fillStyle='#e6e7cd';ctx.fillText(v.type.toUpperCase()+(v.ownerPlayerSlot===0?' · OWNED':' · LOCKED'),p.x,p.y-54);ctx.restore();return true;
}
