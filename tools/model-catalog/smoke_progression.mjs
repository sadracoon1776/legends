import { chromium } from "playwright";
import { fileURLToPath, pathToFileURL } from "node:url";
import assert from "node:assert/strict";
const gamePath = fileURLToPath(new URL("../../I_Am_Legend_Progression.html", import.meta.url));
const url = pathToFileURL(gamePath).href;
const browser = await chromium.launch({headless:true,args:["--no-sandbox"]});
const modes=["laststand","survival","story","deathmatch","freeroam"];
try {
  for (const mode of modes) {
    const context=await browser.newContext({viewport:{width:1280,height:800},offline:true});
    const page=await context.newPage(), errors=[], external=[];
    page.on("pageerror",e=>errors.push(e.stack||e.message));
    page.on("console",m=>{if(m.type()==="error")errors.push(m.text())});
    page.on("request",r=>{if(/^https?:/.test(r.url()))external.push(r.url())});
    await page.goto(url); await page.locator("#gameMode").selectOption(mode);
    await page.locator("#start").click();
    await page.waitForFunction(()=>!document.querySelector("#hud").classList.contains("hidden"));
    await page.waitForTimeout(200);
    const initial=await page.evaluate(()=>({mode:gameMode,x:player.x,y:player.y,ammo:player.ammo,rank:progressionRank,gold:progressionGold,alive:active&&!dead,walkable:!blocked(player.x,player.y,player.r),lastStandStart:progressionInRect(player,PROGRESSION_LS_START),width:document.querySelector("#world").width,height:document.querySelector("#world").height}));
    assert.equal(initial.mode,mode);assert(initial.alive&&initial.width>0&&initial.height>0&&initial.walkable);
    assert.equal(initial.rank,"Pvt");assert.equal(initial.gold,0);
    if(mode==="laststand")assert(initial.lastStandStart);
    const direction=await page.evaluate(()=>[["w",0,-1],["a",-1,0],["s",0,1],["d",1,0]].find(([_,dx,dy])=>!blocked(player.x+dx*24,player.y+dy*24,player.r))?.[0]);
    assert(direction,"No walkable movement direction at spawn");
    await page.keyboard.down(direction);await page.waitForTimeout(220);await page.keyboard.up(direction);
    const pos=await page.evaluate(()=>({x:player.x,y:player.y}));
    assert(Math.hypot(pos.x-initial.x,pos.y-initial.y)>1,"Keyboard did not move player");
    await page.mouse.move(740,450);await page.mouse.down();
    await page.waitForFunction(before=>player.ammo<before,initial.ammo,{timeout:5000});
    await page.mouse.up();
    await page.keyboard.press("Escape");await page.waitForFunction(()=>paused&&!document.querySelector("#menu").classList.contains("hidden"));
    await page.locator("#start").click();await page.waitForFunction(()=>!paused&&document.querySelector("#menu").classList.contains("hidden"));
    if(mode==="story"){
      await page.keyboard.press("c");
      await page.waitForFunction(()=>!document.querySelector("#archiveOverlay").classList.contains("hidden"));
      await page.waitForFunction(()=>archiveData&&Object.keys(archiveData).length===444,null,{timeout:30000});
      await page.keyboard.press("Escape");
      await page.waitForFunction(()=>document.querySelector("#archiveOverlay").classList.contains("hidden")&&!paused);
    }
    assert.deepEqual(external,[],"Offline game attempted external requests");
    assert.deepEqual(errors,[],"Browser errors");
    console.log("Progression Chromium smoke passed",mode);
    await context.close();
  }
} finally {await browser.close()}
