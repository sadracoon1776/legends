import { chromium } from "playwright";
import { fileURLToPath, pathToFileURL } from "node:url";
import assert from "node:assert/strict";
import {readFile,writeFile,mkdtemp,rm} from "node:fs/promises";
import {tmpdir} from "node:os";
import {join} from "node:path";
const gamePath = fileURLToPath(new URL("../../I_Am_Legend_Vehicles.html", import.meta.url));
const url = pathToFileURL(gamePath).href;
// The game deliberately encloses its mutable state in an IIFE. Use a temporary,
// test-only instrumentation copy for internal assertions and controlled rank/weather fixtures; the published HTML
// remains byte-identical to the verified source checkpoint.
const source=await readFile(gamePath,"utf8");
const marker="makeWorld();updateQuestUI();";
assert.equal(source.split(marker).length,2,"Instrumentation anchor must be unique");
const probe=marker+`globalThis.__legendTestRead=()=>({mode:gameMode,x:player.x,y:player.y,ammo:player.ammo,rank:progressionRank,gold:progressionGold,alive:active&&!dead,walkable:!blocked(player.x,player.y,player.r),lastStandStart:progressionInRect(player,PROGRESSION_LS_START),width:document.querySelector("#world").width,height:document.querySelector("#world").height,direction:[["w",0,-1],["a",-1,0],["s",0,1],["d",1,0]].find(([_,dx,dy])=>!blocked(player.x+dx*24,player.y+dy*24,player.r))?.[0],paused,archiveCount:archiveData?Object.keys(archiveData).length:0,flareStock:rewardFlareStock,activeFlares:rewardFlares.length,motivated:rewardMotivateUntil>elapsed,stormCount:rewardStormCount,stormUnits:infected.filter(z=>z.sourceStormCycle===1000).length,marineCount:marineAlive().length,marineOrder,marineX:rankMarines[0]?.x,marineY:rankMarines[0]?.y,marineSpawnValid:rankMarines.every(a=>progressionInRect(a,MARINE_SPEC.extraction)&&!blocked(a.x,a.y,a.r)),heroLevel:heroLevel(),vehicleCount:vehicles.length,vehicleOwned:vehicleOwnedRef,vehicleType:player.vehicle?.type??null,vehicleFuel:player.vehicle?.fuel??null,vehicleHp:player.vehicle?.hp??null,tankTargetHp:infected.find(z=>z.tankFixtureId==="target")?.hp,tankSplashHp:infected.find(z=>z.tankFixtureId==="splash")?.hp});globalThis.__legendRewardFixture=()=>{progressionGold=8500;progressionRank=progressionRankAt(progressionGold);rewardFlareStock=1;rewardRender()};globalThis.__legendWeatherFixture=()=>{elapsed=1000;rewardWeatherUpdate();rewardRender()};globalThis.__legendMarineFixture=()=>{const a=rankMarines[0];for(let r=240;r<=480;r+=40)for(let i=0;i<16;i++){const th=i*Math.PI/8,x=a.x+r*Math.cos(th),y=a.y+r*Math.sin(th),tx=x+Math.cos(.8+Math.PI)*100,ty=y+Math.sin(.8+Math.PI)*100;if(blocked(x,y,12)||blocked(tx,ty,12))continue;if(releaseRoute(a.x,a.y,tx,ty,12)){player.x=x;player.y=y;player.angle=0;mouse.x=vw/2+100;mouse.y=vh/2+50;return true}}return false};globalThis.__legendVehicleFixture=(step)=>{const v=vehicles.find(v=>v.type==="tank");if(step==="outside"){player.x=16000;player.y=16000;heroCombatXp=heroThreshold(60);heroRender();return}if(step==="locked")heroCombatXp=0;player.x=v.x;player.y=v.y;infected=[];return v.sourceRef};globalThis.__legendDriveFixture=()=>{const v=player.vehicle;for(let i=0;i<32;i++){const a=i*Math.PI/16;if(!blocked(v.x+Math.cos(a)*65,v.y+Math.sin(a)*65,22)){v.angle=a;return true}}return false};globalThis.__legendTankFixture=()=>{const v=player.vehicle;infected=[];for(let r=120;r<=320;r+=40)for(let i=0;i<32;i++){const a=i*Math.PI/16,x=v.x+Math.cos(a)*r,y=v.y+Math.sin(a)*r;if(blocked(x,y,12)||!marineClearShot(v,{x,y}))continue;infected.push({x,y,hp:2000,maxHp:2000,r:12,rawcode:"nzom",speed:0,attack:100,flash:0,sourceAttackBase:25,tankFixtureId:"target"},{x:x+Math.cos(a+Math.PI/2)*150,y:y+Math.sin(a+Math.PI/2)*150,hp:2000,maxHp:2000,r:12,rawcode:"nzom",speed:0,attack:100,flash:0,sourceAttackBase:25,tankFixtureId:"splash"});return{x:vw/2+(x-v.x-y+v.y)*.72*ISO_SCALE,y:vh/2+(x-v.x+y-v.y)*.36*ISO_SCALE}}return null};`;
const tmp=await mkdtemp(join(tmpdir(),"legend-smoke-"));
const probePath=join(tmp,"probe.html");
await writeFile(probePath,source.replace(marker,probe));
const probeURL=pathToFileURL(probePath).href;
const browser = await chromium.launch({headless:true,args:["--no-sandbox"]});
const modes=["laststand","survival","story","deathmatch","freeroam"];
try {
  for (const mode of modes) {
    const context=await browser.newContext({viewport:{width:1280,height:800},offline:true});
    const page=await context.newPage(), errors=[], external=[];
    page.on("pageerror",e=>errors.push(e.stack||e.message));
    page.on("console",m=>{if(m.type()==="error")errors.push(m.text())});
    page.on("request",r=>{if(/^https?:/.test(r.url()))external.push(r.url())});
    // First launch the exact uninstrumented deliverable.
    await page.goto(url); await page.locator("#gameMode").selectOption(mode);
    await page.locator("#start").click();
    await page.waitForFunction(()=>!document.querySelector("#hud").classList.contains("hidden"));
    await page.waitForTimeout(250);
    assert.deepEqual(errors,[],"Unmodified browser build errors");
    await page.goto(probeURL); await page.locator("#gameMode").selectOption(mode);
    await page.locator("#start").click();
    await page.waitForFunction(()=>!document.querySelector("#hud").classList.contains("hidden"));
    await page.waitForTimeout(200);
    const initial=await page.evaluate(()=>globalThis.__legendTestRead());
    assert.equal(initial.mode,mode);assert(initial.alive&&initial.width>0&&initial.height>0&&initial.walkable);
    assert.equal(initial.rank,"Pvt");assert.equal(initial.gold,0);assert.equal(initial.heroLevel,1);assert.equal(initial.vehicleCount,5);
    if(mode==="laststand")assert(initial.lastStandStart);
    const direction=initial.direction;
    assert(direction,"No walkable movement direction at spawn");
    await page.keyboard.down(direction);await page.waitForTimeout(220);await page.keyboard.up(direction);
    const pos=await page.evaluate(()=>globalThis.__legendTestRead());
    assert(Math.hypot(pos.x-initial.x,pos.y-initial.y)>1,"Keyboard did not move player");
    await page.mouse.move(740,450);await page.mouse.down();
    await page.waitForFunction(before=>globalThis.__legendTestRead().ammo<before,initial.ammo,{timeout:5000});
    await page.mouse.up();
    await page.keyboard.press("Escape");await page.waitForFunction(()=>globalThis.__legendTestRead().paused&&!document.querySelector("#menu").classList.contains("hidden"));
    await page.locator("#start").click();await page.waitForFunction(()=>!globalThis.__legendTestRead().paused&&document.querySelector("#menu").classList.contains("hidden"));
    if(mode==="story"){
      await page.keyboard.press("c");
      await page.waitForFunction(()=>!document.querySelector("#archiveOverlay").classList.contains("hidden"));
      await page.waitForFunction(()=>globalThis.__legendTestRead().archiveCount===444,null,{timeout:30000});
      await page.keyboard.press("Escape");
      await page.waitForFunction(()=>document.querySelector("#archiveOverlay").classList.contains("hidden")&&!globalThis.__legendTestRead().paused);
    }
    if(mode==="freeroam"){
      await page.waitForTimeout(400);
      assert.match(await page.locator("#rankSupplyRevive").textContent(),/REVIVE KITS · 0/);assert.match(await page.locator("#utilitySight").textContent(),/NIGHT SCOPE · NONE/);assert(await page.locator("#defenseBuild").isDisabled());
      assert.match(await page.locator("#defenseChoice").textContent(),/Barricade/);
      const ammo=(await page.evaluate(()=>globalThis.__legendTestRead())).ammo;
      await page.locator("#defenseChoice").click();
      assert.match(await page.locator("#defenseChoice").textContent(),/Spiked barricade/);
      await page.waitForTimeout(250);
      assert.equal((await page.evaluate(()=>globalThis.__legendTestRead())).ammo,ammo,"HUD click must not fire rifle");
      await page.keyboard.press("v");
      assert.match(await page.locator("#defenseChoice").textContent(),/Vulcan turret/);
      await page.locator("#defenseGrenade").click();
      assert.match(await page.locator("#defenseGrenade").textContent(),/0/);
      await page.locator("#defenseStim").click();
      assert.match(await page.locator("#defenseStim").textContent(),/0/);
      assert(await page.locator("#defenseBuild").isDisabled());
      assert(await page.locator("#rewardMotivate").isDisabled());
      assert(await page.locator("#rewardFlares").isDisabled());
      assert(await page.locator("#marineCommand").isDisabled());
      assert.match(await page.locator("#rewardWeather").textContent(),/UNLOCKS AT GYSGT/);
      // Controlled fixture in the temporary instrumented file, not the deliverable.
      await page.evaluate(()=>globalThis.__legendRewardFixture());
      await page.waitForFunction(()=>globalThis.__legendTestRead().marineCount===2);
      assert((await page.evaluate(()=>globalThis.__legendTestRead())).marineSpawnValid);
      assert.match(await page.locator("#marineStatus").textContent(),/MARINES · 2\/2 · HOLDING/);
      assert.match(await page.locator("#rewardWeather").textContent(),/RAIN IN/);
      const beforeRewards=(await page.evaluate(()=>globalThis.__legendTestRead())).ammo;
      await page.locator("#rewardMotivate").click();
      await page.waitForFunction(()=>globalThis.__legendTestRead().motivated);
      assert(await page.locator("#rewardMotivate").isDisabled());
      await page.locator("#rewardFlares").click();
      await page.waitForFunction(()=>globalThis.__legendTestRead().activeFlares===1);
      assert(await page.locator("#rewardFlares").isDisabled());
      assert.equal((await page.evaluate(()=>globalThis.__legendTestRead())).ammo,beforeRewards,"Reward buttons must not fire rifle");
      await page.evaluate(()=>globalThis.__legendWeatherFixture());
      await page.waitForFunction(()=>globalThis.__legendTestRead().stormCount===1,null,{timeout:15000});
      assert.equal((await page.evaluate(()=>globalThis.__legendTestRead())).stormUnits,42);
      assert.match(await page.locator("#rewardWeather").textContent(),/STORM/);
      // Controlled local move fixture on the actual source Extraction terrain.
      assert(await page.evaluate(()=>globalThis.__legendMarineFixture()));
      const squadBefore=await page.evaluate(()=>globalThis.__legendTestRead());
      await page.locator("#marineCommand").click();
      await page.waitForFunction(()=>globalThis.__legendTestRead().marineOrder==="follow");
      await page.waitForFunction(before=>{const n=globalThis.__legendTestRead();return Math.hypot(n.marineX-before.marineX,n.marineY-before.marineY)>30},squadBefore,{timeout:15000});
      assert.equal((await page.evaluate(()=>globalThis.__legendTestRead())).ammo,squadBefore.ammo,"Squad HUD must not fire rifle");
      await page.keyboard.press("h");
      await page.waitForFunction(()=>globalThis.__legendTestRead().marineOrder==="hold");
      const held=await page.evaluate(()=>globalThis.__legendTestRead());
      await page.waitForTimeout(250);
      const afterHold=await page.evaluate(()=>globalThis.__legendTestRead());
      assert.equal(afterHold.marineX,held.marineX);assert.equal(afterHold.marineY,held.marineY);
      const tankRef=await page.evaluate(()=>globalThis.__legendVehicleFixture("locked"));
      await page.waitForTimeout(300);await page.keyboard.press("f");assert.equal((await page.evaluate(()=>globalThis.__legendTestRead())).vehicleType,null);
      await page.evaluate(()=>globalThis.__legendVehicleFixture("outside"));await page.waitForTimeout(300);
      assert.match(await page.locator("#heroLevel").textContent(),/LEVEL 60/);
      await page.evaluate(()=>globalThis.__legendVehicleFixture("enter"));
      await page.waitForFunction(ref=>globalThis.__legendTestRead().vehicleOwned===ref,tankRef);
      await page.keyboard.press("f");await page.waitForFunction(()=>globalThis.__legendTestRead().vehicleType==="tank");
      assert.equal((await page.evaluate(()=>globalThis.__legendTestRead())).vehicleHp,2000);
      assert(await page.evaluate(()=>globalThis.__legendDriveFixture()));
      const driveStart=await page.evaluate(()=>globalThis.__legendTestRead());
      await page.keyboard.down("w");await page.waitForTimeout(200);await page.keyboard.up("w");
      const driveEnd=await page.evaluate(()=>globalThis.__legendTestRead());
      assert(Math.hypot(driveEnd.x-driveStart.x,driveEnd.y-driveStart.y)>4);
      const aim=await page.evaluate(()=>globalThis.__legendTankFixture());assert(aim);
      await page.mouse.move(aim.x,aim.y);await page.mouse.down();
      await page.waitForFunction(()=>globalThis.__legendTestRead().tankTargetHp<2000,null,{timeout:5000});await page.mouse.up();
      const hit=await page.evaluate(()=>globalThis.__legendTestRead());
      assert(hit.tankTargetHp>=1325&&hit.tankTargetHp<=1445);assert(hit.tankSplashHp>=1500&&hit.tankSplashHp<=1600);
      assert.match(await page.locator("#vehicleHud").textContent(),/RELOAD/);
      await page.keyboard.press("f");await page.waitForFunction(()=>globalThis.__legendTestRead().vehicleType===null);
    }
    assert.deepEqual(external,[],"Offline game attempted external requests");
    assert.deepEqual(errors,[],"Browser errors");
    console.log("Vehicles Chromium smoke passed",mode);
    await context.close();
  }
} finally {await browser.close();await rm(tmp,{recursive:true,force:true})}
