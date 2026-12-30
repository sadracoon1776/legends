import { chromium } from "playwright";
import JSZip from "jszip";
import { createHash } from "node:crypto";
import { mkdir, readFile, unlink, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(root, "..", "..");
const viewerPath = path.join(root, "dist", "index.html");
const bundlePath = path.join(repoRoot, "I_Am_Legend_Anonymous_Asset_Recovery.zip");
const outputDir = path.join(repoRoot, "assets", "models");
const spritesDir = path.join(outputDir, "spritesheets");

const zip = await JSZip.loadAsync(await readFile(bundlePath));
const catalogEntry = zip.file("recovered/model_catalog.json");
if (!catalogEntry) throw new Error("Recovery bundle is missing recovered/model_catalog.json.");
const catalog = JSON.parse(await catalogEntry.async("string"));
const worldGeometry = catalog.filter(item =>
    item.parse_status === "ok" &&
    ["static_geometry", "animated_geometry"].includes(item.structural_class) &&
    item.vertex_count > 0 && item.triangle_count > 0
);
// LoadingScreen is a UI backdrop, not a world-space model. Its source texture
// is not recovered, so its four-vertex plane cannot produce a meaningful sprite.
const models = worldGeometry.filter(item => item.path.toLowerCase() !== "loadingscreen.mdx");
const excluded = catalog.filter(item => !models.includes(item)).map(item => ({
    source_path: item.path,
    source_block_index: item.block_index,
    internal_name: item.internal_name,
    structural_class: item.structural_class,
    reason: item.path.toLowerCase() === "loadingscreen.mdx"
        ? "UI loading-screen model; not a world-space asset, and its source texture is unresolved. Preserved in the original model catalog."
        : "Non-world geometry or non-geometric effect asset; preserved in the original model catalog for effect-specific conversion."
}));
if (!models.length) throw new Error("No parsed world geometry models are available for sprite conversion.");

await mkdir(spritesDir, { recursive: true });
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
const manifest = {
    schema: "iamlegend.mdx-sprite-conversion.v1",
    source_bundle: path.basename(bundlePath),
    method: "war3-model WebGL render, eight azimuths, fixed source animation frame, magenta-keyed transparent PNG",
    cell_layout: "4 columns × 2 rows",
    excluded,
    models: []
};
try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 }, acceptDownloads: true });
    const pageErrors = [];
    page.on("pageerror", error => pageErrors.push(error.stack || error.message));
    await page.goto(pathToFileURL(viewerPath).href);
    await page.locator("#bundle").setInputFiles(bundlePath);
    await page.waitForFunction(() => (document.getElementById("status")?.textContent || "").startsWith("Loaded "), null, { timeout: 120000 });

    for (const item of models) {
        await page.locator("#model").selectOption(item.path);
        await page.waitForFunction(({ modelPath }) => {
            const select = document.getElementById("model");
            const status = document.getElementById("status")?.textContent || "";
            return select?.value === modelPath && status.startsWith("Loaded ");
        }, { modelPath: item.path }, { timeout: 120000 });
        await page.waitForTimeout(250);
        const state = await page.evaluate(() => ({
            metadata: document.getElementById("metadata")?.textContent || "",
            textureStatus: document.getElementById("texture-status")?.textContent || "",
            width: document.getElementById("canvas")?.width || 0,
            height: document.getElementById("canvas")?.height || 0
        }));
        const downloadPromise = page.waitForEvent("download");
        await page.locator("#export-sheet").click();
        const download = await downloadPromise;
        const safeName = "block_" + String(item.block_index).padStart(3, "0") + "_" +
            String(item.internal_name || path.basename(item.path, path.extname(item.path)))
                .replace(/[^a-z0-9_-]+/gi, "_");
        const relative = path.posix.join("assets/models/spritesheets", safeName + "_8dir.png");
        const destination = path.join(repoRoot, relative);
        await download.saveAs(destination);
        const png = await readFile(destination);
        if (png.length < 1000 || png.toString("hex", 0, 8) !== "89504e470d0a1a0a") {
            throw new Error("Invalid PNG generated for " + item.path);
        }
        const width = png.readUInt32BE(16);
        const height = png.readUInt32BE(20);
        if (width !== 1280 || height < 400 || png[25] !== 6) {
            throw new Error("Unexpected sprite-sheet dimensions/format for " + item.path +
                ": " + JSON.stringify({ width, height, colorType: png[25] }));
        }
        const pixelCheck = await page.evaluate(() => {
            const sheet = window.__lastSpriteSheet;
            if (!sheet) return null;
            const data = sheet.getContext("2d").getImageData(0, 0, sheet.width, sheet.height).data;
            let transparent = 0, opaque = 0;
            for (let i = 3; i < data.length; i += 4) {
                if (data[i] === 0) transparent++;
                else if (data[i] > 10) opaque++;
            }
            return { transparent, opaque };
        });
        if (!pixelCheck || pixelCheck.transparent < 1000) {
            throw new Error("Sprite transparency check failed for " + item.path +
                ": " + JSON.stringify(pixelCheck));
        }
        if (pixelCheck.opaque < 100) {
            await unlink(destination);
            manifest.excluded.push({
                source_path: item.path,
                source_block_index: item.block_index,
                internal_name: item.internal_name,
                structural_class: item.structural_class,
                reason: "Eight-direction render contains fewer than 100 visible pixels; source model is retained for effect-specific conversion.",
                opaque_pixels: pixelCheck.opaque
            });
            console.log("Preserved without world sprite (insufficient visible geometry): " + item.path);
            continue;
        }
        manifest.models.push({
            source_path: item.path,
            source_block_index: item.block_index,
            source_sha256: item.sha256,
            internal_name: item.internal_name,
            structural_class: item.structural_class,
            vertices: item.vertex_count,
            triangles: item.triangle_count,
            texture_paths: item.texture_paths,
            sprite_sheet: relative,
            sprite_sha256: createHash("sha256").update(png).digest("hex"),
            width, height,
            transparent_pixels: pixelCheck.transparent,
            opaque_pixels: pixelCheck.opaque,
            texture_diagnostics: state.textureStatus
        });
        console.log("Converted " + item.path + " -> " + relative);
    }
    if (pageErrors.length) throw new Error("Viewer runtime errors: " + pageErrors.join("; "));
    await writeFile(path.join(outputDir, "manifest.json"), JSON.stringify(manifest, null, 2) + "\n");
    console.log("Converted " + manifest.models.length + " parsed MDX geometry models into verified eight-direction PNG sheets.");
    await page.close();
} finally {
    await browser.close();
}
