import { chromium } from "playwright";
import path from "node:path";
import { readFile } from "node:fs/promises";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const viewerPath = path.join(root, "dist", "index.html");
const bundlePath = path.resolve(root, "..", "..", "I_Am_Legend_Anonymous_Asset_Recovery.zip");
const browser = await chromium.launch({
    headless: true,
    args: [
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--enable-webgl",
        "--enable-unsafe-swiftshader",
        "--use-gl=angle",
        "--use-angle=swiftshader"
    ]
});
try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    const pageErrors = [];
    const consoleErrors = [];
    page.on("pageerror", error => pageErrors.push(error.message));
    page.on("console", message => { if (message.type() === "error") consoleErrors.push(message.text()); });
    await page.goto(pathToFileURL(viewerPath).href);
    await page.locator("#bundle").setInputFiles(bundlePath);
    await page.waitForTimeout(8000);
    const loadState = await page.evaluate(() => ({
        status: document.getElementById("status")?.textContent || "",
        fileCount: document.getElementById("bundle")?.files?.length || 0,
        modelOptions: document.getElementById("model")?.options?.length || 0
    }));
    if (!loadState.status.startsWith("Loaded ")) {
        throw new Error("Viewer did not load a model. State: " + JSON.stringify(loadState) +
            "; page errors: " + pageErrors.join("; "));
    }
    const policeValue = await page.locator("#model").evaluate(select =>
        Array.from(select.options).find(option => option.textContent.includes("Police car"))?.value || null
    );
    if (!policeValue) throw new Error("Police car model was not listed in the recovered model catalog.");
    await page.locator("#model").selectOption(policeValue);
    await page.waitForTimeout(15000);
    const diagnostic = await page.evaluate(() => ({
        status: document.getElementById("status")?.textContent || "",
        model: document.getElementById("model")?.value || "",
        metadata: document.getElementById("metadata")?.textContent || "",
        textureStatus: document.getElementById("texture-status")?.textContent || ""
    }));
    if (!diagnostic.status.includes("Loaded Police car")) {
        throw new Error("Police car model did not finish loading: " + JSON.stringify(diagnostic) +
            "; page errors: " + pageErrors.join("; ") + "; console errors: " + consoleErrors.join("; "));
    }
    await page.waitForTimeout(1000);
    const stats = await page.evaluate(() => {
        const canvas = document.getElementById("canvas");
        const gl = canvas.getContext("webgl2") || canvas.getContext("webgl");
        if (!gl) return { webgl: false };
        gl.finish();
        const pixels = new Uint8Array(canvas.width * canvas.height * 4);
        gl.readPixels(0, 0, canvas.width, canvas.height, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
        let changedPixels = 0;
        for (let i = 0; i < pixels.length; i += 16) {
            if (Math.abs(pixels[i] - 9) > 8 || Math.abs(pixels[i + 1] - 14) > 8 || Math.abs(pixels[i + 2] - 19) > 8) changedPixels++;
        }
        return {
            webgl: true, width: canvas.width, height: canvas.height,
            changedPixels,
            status: document.getElementById("status")?.textContent || "",
            textureStatus: document.getElementById("texture-status")?.textContent || ""
        };
    });
    if (!stats.webgl || stats.changedPixels < 10) {
        throw new Error("The recovered Police car model did not visibly render: " + JSON.stringify(stats) +
            "; page errors: " + pageErrors.join("; "));
    }
    const downloadPromise = page.waitForEvent("download");
    await page.locator("#export-sheet").click();
    const download = await downloadPromise;
    if (!download.suggestedFilename().endsWith("_8dir.png")) {
        throw new Error("Unexpected sprite sheet filename: " + download.suggestedFilename());
    }
    const png = await readFile(await download.path());
    const sheetWidth = png.readUInt32BE(16);
    const sheetHeight = png.readUInt32BE(20);
    if (sheetWidth !== 1280 || sheetHeight < 500 || png.length < 1000) {
        throw new Error("Invalid 8-direction sprite sheet: " + JSON.stringify({ sheetWidth, sheetHeight, bytes: png.length }));
    }
    const transparency = await page.evaluate(() => {
        const sheet = window.__lastSpriteSheet;
        if (!sheet) return null;
        const data = sheet.getContext("2d").getImageData(0, 0, sheet.width, sheet.height).data;
        let transparentPixels = 0, opaquePixels = 0;
        for (let i = 3; i < data.length; i += 4) {
            if (data[i] === 0) transparentPixels++;
            else if (data[i] > 10) opaquePixels++;
        }
        return { width: sheet.width, height: sheet.height, transparentPixels, opaquePixels };
    });
    if (!transparency || transparency.transparentPixels < 1000 || transparency.opaquePixels < 1000) {
        throw new Error("Transparent sprite-sheet pixel check failed: " + JSON.stringify(transparency));
    }
    if (png[25] !== 6) throw new Error("Sprite sheet PNG is not RGBA (color type 6).");
    if (pageErrors.length) throw new Error("Browser runtime errors: " + pageErrors.join("; "));
    console.log("Offline model viewer smoke test passed: " + JSON.stringify(stats));
    await page.close();
} finally {
    await browser.close();
}
