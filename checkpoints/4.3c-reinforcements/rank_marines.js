// Source one-time player-owned z000 allocation. Controls and inherited combat
// defaults are documented browser adaptations; no native assets are fetched.
const MARINE_SPEC=__MARINE_SPEC__;
let rankMarines=[],marineAllocated=false,marineOrder='hold',marineNextPath=0;
function marineReset(){rankMarines=[];marineAllocated=false;marineOrder='hold';marineNextPath=0;marineRender()}
function marineAlive(){return rankMarines.filter(a=>a.alive&&!a.removed)}
function marineSpawnPositions(){
 const b=MARINE_SPEC.extraction, cx=(b[0]+b[2])/2,cy=(b[1]+b[3])/2;
 const cells=[];
 for(let y=Math.ceil((b[1]+16)/32)*32;y<=b[3]-16;y+=32)for(let x=Math.ceil((b[0]+16)/32)*32;x<=b[2]-16;x+=32)if(!blocked(x,y,12))cells.push({x,y});
 cells.sort((a,b)=>Math.hypot(a.x-cx,a.y-cy)-Math.hypot(b.x-cx,b.y-cy)||a.x-b.x||a.y-b.y);
 const chosen=[];
 for(const p of cells)if(chosen.every(q=>dist(p,q)>=32)){chosen.push(p);if(chosen.length===MARINE_SPEC.count)return chosen}
 return null;
}
function marineAllocate(){
 if(marineAllocated||progressionGold<MARINE_SPEC.minimumGold)return false;
 const positions=marineSpawnPositions();if(!positions)throw Error('Source Extraction has insufficient walkable marine positions');
 rankMarines=positions.map((p,i)=>({sourceRef:'rank-z000-'+i,rawcode:'z000',name:'Backup marine '+(i+1),...p,angle:0,ownerPlayerSlot:0,friendly:true,rankMarine:true,hp:MARINE_SPEC.hp,maxHp:MARINE_SPEC.hp,speed:MARINE_SPEC.speed,base:MARINE_SPEC.browserDamage,range:MARINE_SPEC.browserRange,attackDelay:MARINE_SPEC.attackCooldown,attackTimer:0,r:12,alive:true,removed:false,invulnerable:false,orderTarget:null,route:null,routeRetry:0,routeFailed:false,followRefresh:elapsed+i*.75,flash:0}));
 marineAllocated=true;marineRender();toast('CAPTAIN · TWO BACKUP MARINES AT EXTRACTION');return true;
}
function marineToggle(){
 if(!active||paused||dead||!marineAlive().length)return false;
 marineOrder=marineOrder==='hold'?'follow':'hold';
 for(const a of marineAlive()){a.route=null;a.orderTarget=null;a.routeRetry=0;a.routeFailed=false;a.followRefresh=elapsed}
 marineNextPath=elapsed;marineRender();toast('BACKUP MARINES · '+(marineOrder==='follow'?'FOLLOW PLAYER':'HOLD POSITION'));return true;
}
function marineRender(){
 const live=marineAlive(),btn=$('marineCommand');
 if(btn){btn.disabled=!live.length;rewardText('marineCommand',!marineAllocated?'H SQUAD · CAPT':!live.length?'SQUAD LOST':'H SQUAD · '+(marineOrder==='hold'?'FOLLOW':'HOLD'))}
 if(!marineAllocated){rewardText('marineStatus','MARINES · UNLOCK AT CAPT');return}
 let label='MARINES · '+live.length+'/'+MARINE_SPEC.count;
 if(live.length){
  const near=live.reduce((a,b)=>dist(a,player)<dist(b,player)?a:b);
  label+=' · '+(marineOrder==='hold'?'HOLDING':releaseInSewer?'WAITING ABOVE':live.some(a=>a.routeFailed)?'ROUTE BLOCKED':'FOLLOWING')+' · '+Math.round(dist(near,player))+'u';
 }
 rewardText('marineStatus',label);
}
function marineFollow(a,i,dt){
 if(marineOrder!=='follow'||releaseInSewer){a.orderTarget=null;a.route=null;return}
 const angle=player.angle+(i?-.8:.8)+Math.PI,tx=clamp(player.x+Math.cos(angle)*100,16,W-16),ty=clamp(player.y+Math.sin(angle)*100,16,H-16);
 const target={x:tx,y:ty},distance=dist(a,target);
 if(distance<35){a.orderTarget=null;a.route=null;a.routeFailed=false;return}
 // Avoid per-frame full-map A* and synchronize route requests to at most one
 // new full path per .75 s. Do not teleport across blocked/separate components.
 if(elapsed>=a.followRefresh&&(!a.orderTarget||dist(a.orderTarget,target)>224)){
  if(elapsed<marineNextPath&&!a.route)return;
  a.followRefresh=elapsed+4;releaseSetOrder(a,target)
 }
 if(!a.orderTarget)return;
 if(!a.route&&a.routeRetry<=dt){if(elapsed<marineNextPath)return;marineNextPath=elapsed+.75}
 releaseMoveActor(a,dt);
}
function marineClearShot(a,z){
 const d=dist(a,z);if(d<1)return true;
 for(let r=8;r<d;r+=8){const x=a.x+(z.x-a.x)*r/d,y=a.y+(z.y-a.y)*r/d;if(blocked(x,y,2))return false}
 return true;
}
function marineCombat(a,dt){
 a.attackTimer=Math.max(0,a.attackTimer-dt);a.flash=Math.max(0,a.flash-dt);
 if(a.attackTimer>1e-6)return;
 let target=null,best=a.range;
 for(const z of infected){if(z.hp<=0||z.invulnerable||z.cinematicOnly)continue;const d=dist(a,z);if(d<=best&&marineClearShot(a,z)){best=d;target=z}}
 if(!target)return;
 a.angle=Math.atan2(target.y-a.y,target.x-a.x);a.attackTimer=a.attackDelay;a.flash=.10;
 releaseMuzzle('m16',a.x,a.y,a.angle);releaseDamageEnemy(target,a.base,{player:true});releaseEffect('block_027',target.x,target.y,a.angle,.4,true);
}
function marineUpdate(dt){
 marineAllocate();
 for(let i=0;i<rankMarines.length;i++){const a=rankMarines[i];if(!a.alive||a.removed)continue;marineFollow(a,i,dt);marineCombat(a,dt)}
 marineRender();
}
function marineTarget(z,target){
 // Preserve a live Last Stand gate's original priority, and do not override
 // mission allies with distant squad members.
 if(target!==player&&!target.sourceRef)return target;
 let best=target,d=target===player&&player.vehicle?Infinity:dist(z,target);
 for(const a of marineAlive()){const q=dist(z,a);if(q<500&&q<d){best=a;d=q}}
 return best;
}
function marineDraw(a,p){
 ctx.save();ctx.translate(p.x,p.y-6);ctx.rotate(a.angle-Math.PI/4);
 ctx.fillStyle='#172118';ctx.beginPath();ctx.ellipse(0,6,12,6,0,0,7);ctx.fill();
 ctx.fillStyle='#6e895c';ctx.fillRect(-7,-15,14,20);ctx.fillStyle='#aec096';ctx.fillRect(-5,-22,10,8);
 ctx.fillStyle='#303c2d';ctx.fillRect(-3,-12,20,5);if(a.flash>0){ctx.fillStyle='#f6d27a';ctx.fillRect(17,-13,6,7)}
 ctx.restore();ctx.save();ctx.fillStyle='#19221b';ctx.fillRect(p.x-21,p.y-39,42,4);
 ctx.fillStyle='#a9d18e';ctx.fillRect(p.x-21,p.y-39,42*a.hp/a.maxHp,4);ctx.font='10px system-ui';ctx.textAlign='center';ctx.fillStyle='#e8efda';ctx.fillText('MARINE '+(a.sourceRef.endsWith('-0')?'1':'2'),p.x,p.y-44);ctx.restore();
}
