import { chromium } from "playwright";
import { fileURLToPath, pathToFileURL } from "node:url";

const gamePath = fileURLToPath(new URL("../../I_Am_Legend.html", import.meta.url));
const gameUrl = pathToFileURL(gamePath).href;
const browser = await chromium.launch({ headless: true, args: ["--no-sandbox"] });

try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  const pageErrors = [];
  page.on("pageerror", error => pageErrors.push(error.stack || error.message));

  const modes = ["laststand", "survival", "story", "deathmatch", "freeroam"];
  for (const mode of modes) {
    await page.goto(gameUrl);
    await page.waitForSelector("#gameMode");
    await page.locator("#gameMode").selectOption(mode);
    await page.locator("#start").click();
    try {
      await page.waitForFunction(() => !document.querySelector("#hud").classList.contains("hidden"), null, { timeout: 5000 });
    } catch (error) {
      if (pageErrors.length) throw new Error("Browser runtime error in " + mode + ": " + pageErrors.join("; "));
      throw error;
    }
    await page.waitForTimeout(250);

    const result = await page.evaluate(() => ({
      mode: document.querySelector("#gameMode").value,
      title: document.querySelector("#questTitle").textContent,
      canvas: {
        width: document.querySelector("#world").width,
        height: document.querySelector("#world").height
      },
      menuHidden: document.querySelector("#menu").classList.contains("hidden")
    }));

    if (result.mode !== mode || result.canvas.width < 1 || result.canvas.height < 1 || !result.menuHidden) {
      throw new Error("Game mode failed to initialize: " + JSON.stringify(result));
    }
    if (mode === "deathmatch" && !result.title.includes("Death Match")) {
      throw new Error("Death Match objective UI did not initialize: " + JSON.stringify(result));
    }
    if (pageErrors.length) {
      throw new Error("Browser runtime error in " + mode + ": " + pageErrors.join("; "));
    }
    console.log("Browser smoke passed:", mode, result.title, result.canvas.width + "x" + result.canvas.height);
  }

  await page.keyboard.press("Escape");
  await page.waitForFunction(() => !document.querySelector("#menu").classList.contains("hidden"));
  await page.locator("#start").click();
  await page.waitForFunction(() => document.querySelector("#menu").classList.contains("hidden"));
  if (pageErrors.length) throw new Error("Browser runtime errors: " + pageErrors.join("; "));
  console.log("Pause/resume smoke passed.");
} finally {
  await browser.close();
}
