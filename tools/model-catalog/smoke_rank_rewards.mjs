import { chromium } from "playwright";
import { fileURLToPath, pathToFileURL } from "node:url";
import assert from "node:assert/strict";
import {readFile,writeFile,mkdtemp,rm} from "node:fs/promises";
import {tmpdir} from "node:os";
import {join} from "node:path";
const gamePath = fileURLToPath(new URL("../../I_Am_Legend_Rank_Rewards.html", import.meta.url));
const url = pathToFileURL(gamePath).href;
// The game deliberately encloses its mutable state in an IIFE. Use a temporary,
// test-only instrumentation copy for internal assertions and controlled rank/weather fixtures; the published HTML
// remains byte-identical to the verified source checkpoint.
const source=await readFile(gamePath,"utf8");
const marker="makeWorld();updateQuestUI();";
assert.equal(source.split(marker).length,2,"Instrumentation anchor must be unique");
const probe=marker+`globalThis.__legendTestRead=()=>({mode:gameMode,x:player.x,y:player.y,ammo:player.ammo,rank:progressionRank,gold:progressionGold,alive:active&&!dead,walkable:!blocked(player.x,player.y,player.r),lastStandStart:progressionInRect(player,PROGRESSION_LS_START),width:document.querySelector("#world").width,height:document.querySelector("#world").height,direction:[["w",0,-1],["a",-1,0],["s",0,1],["d",1,0]].find(([_,dx,dy])=>!blocked(player.x+dx*24,player.y+dy*24,player.r))?.[0],paused,archiveCount:archiveData?Object.keys(archiveData).length:0,flareStock:rewardFlareStock,activeFlares:rewardFlares.length,motivated:rewardMotivateUntil>elapsed,stormCount:rewardStormCount,stormUnits:infected.filter(z=>z.sourceStormCycle===1000).length});globalThis.__legendRewardFixture=()=>{progressionGold=8500;progressionRank=progressionRankAt(progressionGold);rewardFlareStock=1;rewardRender()};globalThis.__legendWeatherFixture=()=>{elapsed=1000;rewardWeatherUpdate();rewardRender()};`;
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
    assert.equal(initial.rank,"Pvt");assert.equal(initial.gold,0);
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
      assert.match(await page.locator("#rewardWeather").textContent(),/UNLOCKS AT GYSGT/);
      // Controlled fixture in the temporary instrumented file, not the deliverable.
      await page.evaluate(()=>globalThis.__legendRewardFixture());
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
    }
    assert.deepEqual(external,[],"Offline game attempted external requests");
    assert.deepEqual(errors,[],"Browser errors");
    console.log("Rank rewards Chromium smoke passed",mode);
    await context.close();
  }
} finally {await browser.close();await rm(tmp,{recursive:true,force:true})}
