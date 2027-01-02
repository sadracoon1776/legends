// Source defense object profiles and explicit browser fallbacks; generated from user map object tables.
const DEFENSE_ITEMS=__ITEMS__;
const DEFENSE_DEPLOY_KEYS=['I00H','I008','I00I','I004'];
let defenseStock={},defenseUnits=[],defenseSelected='I00H',defenseRevision=0,defenseSerial=0;
function defenseReset(){defenseStock=Object.fromEntries(Object.keys(DEFENSE_ITEMS).map(k=>[k,0]));defenseUnits=[];defenseSelected='I00H';defenseRevision++;defenseSerial=0;defenseRender()}
function defenseRender(){const d=$('defenseChoice');if(d){d.textContent=DEFENSE_ITEMS[defenseSelected].label+' · '+(defenseStock[defenseSelected]||0);d.title=DEFENSE_DEPLOY_KEYS.map(k=>DEFENSE_ITEMS[k].label+': '+(defenseStock[k]||0)).join(' · ')}const g=$('defenseGrenade');if(g)g.textContent='G  GRENADE · '+(defenseStock.I009||0);const s=$('defenseStim');if(s)s.textContent='X  STIMPACK · '+(defenseStock.I006||0);const b=$('defenseBuild');if(b)b.disabled=(defenseStock[defenseSelected]||0)<=0}
function defenseCycle(){const i=DEFENSE_DEPLOY_KEYS.indexOf(defenseSelected);defenseSelected=DEFENSE_DEPLOY_KEYS[(i+1)%DEFENSE_DEPLOY_KEYS.length];defenseRender();return defenseSelected}
function defenseTake(l){const meta=DEFENSE_ITEMS[l.sourceRawcode];if(!meta||l.taken)return false;const count=Number.isInteger(l.defenseCharges)&&l.defenseCharges>0?l.defenseCharges:meta.charges;defenseStock[l.sourceRawcode]=(defenseStock[l.sourceRawcode]||0)+count;l.taken=true;if(DEFENSE_DEPLOY_KEYS.includes(l.sourceRawcode))defenseSelected=l.sourceRawcode;defenseRender();toast(meta.label.toUpperCase()+' COLLECTED · +'+count+' CHARGE'+(count===1?'':'S'));return true}
function defenseBlocked(x,y,r){return defenseUnits.some(o=>o.hp>0&&o.solid&&Math.abs(x-o.x)<o.half+r&&Math.abs(y-o.y)<o.half+r)}
function defenseInvalidate(){defenseRevision++;releaseRouteCache.clear();releaseNavMasks.clear()}
function defenseDistance(z,o){return Math.hypot(Math.max(0,Math.abs(z.x-o.x)-o.half),Math.max(0,Math.abs(z.y-o.y)-o.half))}
function defensePositionValid(x,y,half,solid){
 if(blocked(x,y,half+2)||x<half||y<half||x>W-half||y>H-half)return false;
 if(Math.hypot(x-player.x,y-player.y)<half+player.r+6)return false;
 if(vehicles.some(v=>!v.destroyed&&Math.hypot(v.x-x,v.y-y)<half+42)||infected.some(z=>z.hp>0&&Math.hypot(z.x-x,z.y-y)<half+z.r+4))return false;
 if(defenseUnits.some(o=>o.hp>0&&Math.hypot(o.x-x,o.y-y)<half+o.half+8))return false;
 if(solid&&gameMode==='story'){
  if(storyActors.some(a=>a.alive&&!a.removed&&Math.hypot(a.x-x,a.y-y)<half+48))return false;
  if(['radioTower','inRadio','radio2','rect047','region055','region056','region057','region067','region068','sewerEntryA','sewerEntryB','sewageEnter','sewerExit'].some(k=>SOURCE_STORY_REGIONS[k]&&sourceStoryInside(k,x,y)))return false;
 }
 if(solid&&SOURCE_STAIR_PORTALS.some(p=>x>=p.bounds[0]-half&&x<=p.bounds[2]+half&&y>=p.bounds[1]-half&&y<=p.bounds[3]+half))return false;
 return true
}
function defenseDeploy(){
 if(!active||paused||dead||player.vehicle)return false;const k=defenseSelected,d=DEFENSE_ITEMS[k];
 if(!DEFENSE_DEPLOY_KEYS.includes(k)||!(defenseStock[k]>0)){toast('NO '+d.label.toUpperCase()+' CHARGES');return false}
 if(defenseUnits.filter(o=>o.hp>0).length>=64){toast('DEFENSE LIMIT · DISMANTLE A STRUCTURE');return false}
 const x=player.x+Math.cos(player.angle)*92,y=player.y+Math.sin(player.angle)*92,half=d.half;
 if(!defensePositionValid(x,y,half,d.solid)){toast('BUILD SITE BLOCKED · AIM AT CLEAR GROUND');return false}
 defenseStock[k]--;const o={id:'defense-'+(++defenseSerial),defense:true,kind:k,rawcode:d.rawcode,x,y,half,solid:d.solid,hp:d.hp,maxHp:d.hp,angle:player.angle,buildRemaining:d.buildTime,attackTimer:0,armed:d.buildTime===0,ownerPlayerSlot:0};defenseUnits.push(o);
 if(o.solid)defenseInvalidate();defenseRender();toast(d.label.toUpperCase()+(o.buildRemaining?' · CONSTRUCTION '+o.buildRemaining+'s':' · DEPLOYED'));return true
}
function defenseRemove(o){if(o.hp<=0)return false;o.hp=0;if(o.solid)defenseInvalidate();return true}
function defenseDismantle(){if(!active||paused||dead||player.vehicle)return false;const o=defenseUnits.filter(o=>o.hp>0&&Math.hypot(player.x-o.x,player.y-o.y)<=105).sort((a,b)=>dist(player,a)-dist(player,b))[0];if(!o){toast('NO OWN DEFENSE WITHIN REACH');return false}defenseRemove(o);toast('DEFENSE DISMANTLED · NO REFUND');return true}
function defenseGrenade(){if(!active||paused||dead||player.vehicle||!(defenseStock.I009>0))return false;defenseStock.I009--;const x=player.x+Math.cos(player.angle)*160,y=player.y+Math.sin(player.angle)*160;releaseEffect('block_044',x,y,0,1.2,true);sourceAreaDamage({x,y},250,150,250,{player:true});defenseRender();toast('GRENADE USED · '+defenseStock.I009+' REMAIN');return true}
function defenseStimpack(){if(!active||paused||dead||player.vehicle||!(defenseStock.I006>0))return false;if(player.stimpackTimer>0){toast('STIMPACK ALREADY ACTIVE');return false}defenseStock.I006--;sourceUseStimpack();defenseRender();return true}
function defenseDamage(z,o){if(o.hp<=0)return;const hit=Math.max(1,releaseRoll(z.sourceAttackBase||25,z.sourceDice||0,z.sourceSides||0));if(hit>=o.hp){defenseRemove(o);releaseEffect('block_044',o.x,o.y,0,.7,true)}else o.hp-=hit}
function defenseTarget(z,other){let target=other,limit=160;for(const o of defenseUnits){if(o.hp<=0||!o.solid)continue;const d=defenseDistance(z,o);if(d<limit){target=o;limit=d}}return target}
function defenseClearShot(o,z){const d=Math.hypot(z.x-o.x,z.y-o.y);if(d<1)return false;const a=Math.atan2(z.y-o.y,z.x-o.x);for(let r=o.half+6;r<d;r+=18){const x=o.x+Math.cos(a)*r,y=o.y+Math.sin(a)*r;if(sourcePathingBlocked(x,y,2)||buildings.some(b=>x>b.x&&x<b.x+b.w&&y>b.y&&y<b.y+b.h)||gates.some(g=>!g.destroyed&&!g.open&&(g.hp===null||g.hp>0)&&Math.abs(x-g.x)<60*g.scale&&Math.abs(y-g.y)<22*g.scale))return false}return true}
function defenseUpdate(dt){
 for(const o of defenseUnits){if(o.hp<=0)continue;const d=DEFENSE_ITEMS[o.kind];if(o.buildRemaining>0){o.buildRemaining=Math.max(0,o.buildRemaining-dt);if(o.buildRemaining===0){o.armed=true;toast(d.label.toUpperCase()+' READY')}else continue}
  if(!o.armed)continue;
  if(o.kind==='I004'){if(infected.some(z=>z.hp>0&&!z.invulnerable&&!z.cinematicOnly&&dist(o,z)<d.triggerRange)){defenseRemove(o);releaseEffect('block_044',o.x,o.y,0,1.2,true);sourceAreaDamage(o,d.blastRange,d.minDamage,d.maxDamage,{player:true});toast('MINE TRIGGERED')}continue}
  o.attackTimer=Math.max(0,o.attackTimer-dt);if(o.attackTimer>0)continue;
  if(o.kind==='I008'){const z=infected.find(z=>z.hp>0&&!z.invulnerable&&!z.cinematicOnly&&defenseDistance(z,o)<=d.attackRange);if(z){releaseDamageEnemy(z,d.damage,{player:true});o.attackTimer=d.cooldown}continue}
  if(o.kind!=='I00I')continue;
  const near=infected.filter(z=>z.hp>0&&!z.invulnerable&&!z.cinematicOnly&&dist(o,z)<=d.range).sort((a,b)=>dist(o,a)-dist(o,b));const z=near.slice(0,10).find(z=>defenseClearShot(o,z));if(!z)continue;
  o.angle=Math.atan2(z.y-o.y,z.x-o.x);const x=o.x+Math.cos(o.angle)*(o.half+5),y=o.y+Math.sin(o.angle)*(o.half+5);if(shots.length<384){shots.push({x,y,originX:x,originY:y,vx:Math.cos(o.angle)*d.projectileSpeed,vy:Math.sin(o.angle)*d.projectileSpeed,life:d.range/d.projectileSpeed,damage:releaseRoll(d.damage,d.dice,d.sides),weapon:'turret',fromDefense:true});releaseEffect('block_027',x,y,o.angle,.5,false)}o.attackTimer=d.cooldown;
 }
 defenseUnits=defenseUnits.filter(o=>o.hp>0)
}
function defenseDraw(o,p){
 const d=DEFENSE_ITEMS[o.kind];if(o.kind==='I004'){ctx.save();ctx.fillStyle='#565f55';ctx.strokeStyle='#8c9c83';ctx.beginPath();ctx.ellipse(p.x,p.y,10,5,0,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.fillStyle=o.armed?'#a8cf87':'#e0b96a';ctx.fillRect(p.x-1,p.y-2,2,2);ctx.restore();return}
 if(o.kind==='I00I'&&releaseDrawSprite('block_072',p,o.angle,90)){}else{
  ctx.save();ctx.translate(p.x,p.y);ctx.fillStyle='#423c2c';ctx.fillRect(-23,-15,46,15);ctx.fillStyle='#736a4d';ctx.fillRect(-22,-21,44,8);ctx.strokeStyle='#a69972';ctx.strokeRect(-22,-21,44,21);if(o.kind==='I008'){ctx.fillStyle='#a8a38c';for(let x=-21;x<22;x+=7){ctx.beginPath();ctx.moveTo(x,-21);ctx.lineTo(x+3,-29);ctx.lineTo(x+6,-21);ctx.fill()}}ctx.restore()
 }
 ctx.save();ctx.fillStyle='#171b17';ctx.fillRect(p.x-20,p.y-42,40,4);ctx.fillStyle=o.buildRemaining?'#e0b96a':'#85b77a';ctx.fillRect(p.x-20,p.y-42,40*o.hp/o.maxHp,4);ctx.font='10px system-ui';ctx.textAlign='center';ctx.fillStyle='#f0edda';ctx.fillText(o.buildRemaining?d.label+' '+Math.ceil(o.buildRemaining)+'s':d.label,p.x,p.y-46);ctx.restore()
}
