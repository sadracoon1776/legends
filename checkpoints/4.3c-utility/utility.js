// Source-bound Ultra-Violet Light combat. Browser placement chooses a clear site
// inside the recovered mission rectangle, away from the player's own footprint.
const UV_SPEC=__UV_SPEC__;
DEFENSE_ITEMS.I00K=UV_SPEC;
function uvSiteHas(region,ready=false){return storyUVLightStructures.some(o=>o.region===region&&o.hp>0&&(!ready||o.armed))}
function uvConstruct(region){
 if(!storyMission8BuildEnabled||storyUVLightItems<1||!sourceStoryInside(region)||uvSiteHas(region))return false;
 const d=UV_SPEC;let point=null;
 for(const radius of [92,116,144,176,208,240,272,304,336]){
  for(let i=0;i<16;i++){
   const angle=player.angle+i*Math.PI/8,x=player.x+Math.cos(angle)*radius,y=player.y+Math.sin(angle)*radius;
   if(sourceStoryInside(region,x,y)&&defensePositionValid(x,y,d.half,true,region)){point={x,y,angle};break}
  }if(point)break;
 }
 if(!point){toast('UV BUILD SITE BLOCKED · MOVE TO CLEAR GROUND IN THE MARKED REGION');return false}
 if(defenseUnits.filter(o=>o.hp>0).length>=64){toast('DEFENSE LIMIT · DISMANTLE A STRUCTURE');return false}
 storyUVLightItems--;
 const o={id:'defense-'+(++defenseSerial),defense:true,kind:'I00K',rawcode:d.rawcode,region,...point,half:d.half,solid:d.solid,hp:d.hp,maxHp:d.hp,buildRemaining:d.buildTime,attackTimer:0,armed:false,ownerPlayerSlot:0};
 defenseUnits.push(o);storyUVLightStructures.push(o);defenseInvalidate();
 toast('A00Y · UV LIGHT CONSTRUCTION · '+d.buildTime+'s · '+storyUVLightItems+' ITEMS REMAIN');return true;
}
function uvAttack(o,d){
 const target=infected.filter(z=>z.hp>0&&!z.invulnerable&&!z.cinematicOnly&&dist(o,z)<=d.range).sort((a,b)=>dist(o,a)-dist(o,b)).slice(0,10).find(z=>defenseClearShot(o,z));
 if(!target)return false;
 // Trig_light_Actions damage is centered on the attacked unit, not the lamp.
 for(const z of infected)if(z.hp>0&&!z.invulnerable&&!z.cinematicOnly&&dist(target,z)<=d.splashRange)releaseDamageEnemy(z,rand(d.minDamage,d.maxDamage),{player:true});
 o.attackTimer=d.cooldown;o.uvFlash=.23;o.uvTarget={x:target.x,y:target.y};return true;
}
function uvDraw(o,p){
 ctx.save();ctx.fillStyle=o.armed?'rgba(150,230,255,.25)':'rgba(224,185,106,.17)';ctx.beginPath();ctx.arc(p.x,p.y-18,28,0,Math.PI*2);ctx.fill();ctx.fillStyle=o.armed?'#bdeeff':'#72694d';ctx.fillRect(p.x-7,p.y-32,14,28);ctx.fillStyle=o.armed?'#f0fbff':'#c9b078';ctx.fillRect(p.x-11,p.y-34,22,5);ctx.strokeStyle=o.armed?'#8ddcf5':'#c7ad75';ctx.strokeRect(p.x-7,p.y-32,14,28);
 if(o.uvFlash>0&&o.uvTarget){const t=iso(o.uvTarget.x,o.uvTarget.y);ctx.strokeStyle='rgba(175,234,255,.65)';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(p.x,p.y-30);ctx.lineTo(t.x,t.y-10);ctx.stroke();ctx.beginPath();ctx.arc(t.x,t.y-10,9+12*o.uvFlash,0,Math.PI*2);ctx.stroke()}
 ctx.restore();
}
// Source I005 is passive night sight; no placement or numeric inherited bonus
// is present in the recovered map. The optional free-roam pickup and 1.5x
// vignette reach are explicit browser adaptations.
let utilityScope=false;
function utilityReset(){utilityScope=false;utilityRender()}
function utilityRender(){const e=$('utilitySight');if(e)e.textContent=utilityScope?'NIGHT SCOPE · EQUIPPED':'NIGHT SCOPE · NONE'}
function utilityTakeScope(l){if(l.taken||utilityScope)return false;l.taken=true;utilityScope=true;utilityRender();toast('NIGHT VISION SCOPE · PASSIVE NIGHT SIGHT');return true}
function utilityNightRadius(){return {inner:utilityScope?90:45,outer:Math.max(vw,vh)*.58*(utilityScope?1.5:1)}}
function utilitySpawnScope(){
 if(gameMode!=='freeroam'||loot.some(l=>l.sourceRawcode==='I005'))return false;
 for(const r of [144,180,220,260])for(let i=0;i<16;i++){const a=i*Math.PI/8,x=player.x+Math.cos(a)*r,y=player.y+Math.sin(a)*r;
  if(blocked(x,y,player.r)||!releaseRoute(player.x,player.y,x,y,player.r)||loot.some(l=>dist(l,{x,y})<46))continue;
  loot.push({x,y,type:'source-item',sourceRawcode:'I005',sourceName:SOURCE_ITEM_NAMES.I005,taken:false,sourceDrop:'browser-free-roam-scope-placement'});return true;
 }
 return false;
}
