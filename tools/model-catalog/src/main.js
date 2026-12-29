import JSZip from "jszip";
import { mat4, vec3, quat } from "gl-matrix";
import { ModelRenderer, parseMDX, decodeBLP, getBLPImageData } from "war3-model";

const el = Object.fromEntries(["bundle","status","bundle-info","model","sequence","play","frame","zoom","team","wire","export","export-sheet","canvas","placeholder","metadata","texture-status"].map(id => [id, document.getElementById(id)]));
const state = {
    zip: null, catalog: [], modelEntries: new Map(), textureEntries: new Map(),
    model: null, sequences: [], renderer: null, gl: null, lastTime: 0,
    cameraTheta: Math.PI / 4, cameraPhi: Math.PI / 4, zoom: 3.5, drag: null, captureBackground: false
};
const modelPrefix = "recovered/named/models/";
const texturePrefix = "recovered/named/textures/";
const clean = value => String(value ?? "").split(String.fromCharCode(0), 1)[0].trim();
const normalize = value => clean(value).replace(/\\/g, "/").replace(/^\/+/, "").toLowerCase();

function status(message, isError = false) {
    el.status.textContent = message;
    el.status.style.color = isError ? "#ff9a91" : "#9eacbb";
}
function initGL() {
    if (state.gl) return state.gl;
    // Keep the rendered frame available for PNG and sprite-sheet readback.
    const gl = el.canvas.getContext("webgl2", { antialias: true, alpha: true, preserveDrawingBuffer: true }) ||
               el.canvas.getContext("webgl", { antialias: true, alpha: true, preserveDrawingBuffer: true });
    if (!gl) throw new Error("WebGL is unavailable in this browser.");
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    state.gl = gl;
    return gl;
}
function addTextureIndex(name, entry) {
    const relative = name.slice(texturePrefix.length);
    state.textureEntries.set(normalize(relative), entry);
    const base = relative.split("/").pop();
    if (!state.textureEntries.has(normalize(base))) state.textureEntries.set(normalize(base), entry);
}
async function loadBundle(file) {
    status("Reading and indexing recovery ZIP…");
    const zip = await JSZip.loadAsync(file);
    const catalogEntry = zip.file("recovered/model_catalog.json");
    if (!catalogEntry) throw new Error("The selected ZIP does not contain recovered/model_catalog.json.");
    const catalog = JSON.parse(await catalogEntry.async("string"));
    state.zip = zip;
    state.catalog = catalog.filter(item => item.parse_status === "ok");
    state.modelEntries.clear();
    state.textureEntries.clear();
    for (const [name, entry] of Object.entries(zip.files)) {
        if (entry.dir) continue;
        if (name.startsWith(modelPrefix) && name.toLowerCase().endsWith(".mdx")) {
            state.modelEntries.set(normalize(name.slice(modelPrefix.length)), entry);
        } else if (name.startsWith(texturePrefix) && name.toLowerCase().endsWith(".blp")) {
            addTextureIndex(name, entry);
        }
    }
    const reportEntry = zip.file("recovered/anonymous_asset_recovery.json");
    if (reportEntry) {
        const report = JSON.parse(await reportEntry.async("string"));
        el["bundle-info"].textContent = report.decoded_anonymous_count + "/" + report.anonymous_block_count + " blocks · " + report.audio_files.length + " WAVE · " + report.textures.length + " BLP";
    }
    el.model.innerHTML = "";
    for (const item of state.catalog) {
        const option = document.createElement("option");
        option.value = item.path;
        option.textContent = (clean(item.internal_name) || item.path) + " — " + item.path;
        el.model.append(option);
    }
    el.model.disabled = state.catalog.length === 0;
    if (!state.catalog.length) throw new Error("No parsed MDX models were found in this recovery ZIP.");
    el.placeholder.hidden = true;
    status("Indexed " + state.catalog.length + " MDX models and " + state.textureEntries.size + " texture lookup keys.");
    await loadModel(state.catalog[0]);
}
function parseTeamColor(hex) {
    const n = Number.parseInt(hex.slice(1), 16);
    return vec3.fromValues(((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255);
}
function textureLookup(imagePath) {
    const exact = state.textureEntries.get(normalize(imagePath));
    if (exact) return exact;
    return state.textureEntries.get(normalize(clean(imagePath).split(/[\\/]/).pop()));
}
async function loadModel(item) {
    status("Loading " + item.path + "…");
    // The upstream renderer cleanup assumes every optional shader program was created.
    // Drop the old instance; the page owns one WebGL context and closes it on exit.
    state.renderer = null;
    const entry = state.modelEntries.get(normalize(item.path));
    if (!entry) throw new Error("Model file not found in ZIP: " + item.path);
    const model = parseMDX(await entry.async("arraybuffer"));
    const sequences = Array.isArray(model.Sequences) ? model.Sequences.filter(sequence => Array.isArray(sequence.Interval) && sequence.Interval.length >= 2) : [];
    state.sequences = sequences;
    model.Sequences = sequences.length ? sequences : [{ Name: "Static", Interval: [0, 1], NonLooping: false, MoveSpeed: 0, Rarity: 0, SyncPoint: 0 }];
    const textures = Array.isArray(model.Textures) ? model.Textures : [];
    model.Textures = textures;
    const fallbackTexturePath = "__iamlegend_missing_white.blp";
    const fallbackTextureId = textures.length;
    textures.push({ Image: fallbackTexturePath, ReplaceableId: 0, Flags: 0 });
    for (const material of model.Materials || []) {
        for (const layer of material.Layers || []) {
            const textureId = layer.TextureID;
            if (typeof textureId !== "number" || !Number.isInteger(textureId) || textureId < 0 || textureId >= fallbackTextureId) {
                layer.TextureID = fallbackTextureId;
            }
        }
    }
    const gl = initGL();
    const renderer = new ModelRenderer(model);
    // war3-model 4.0.1 destroy() visits optional environment shader programs
    // even when they were not created. Skip only absent programs; destroy all
    // initialized programs and buffers normally when switching models.
    const destroyShaderProgramObject = renderer.destroyShaderProgramObject?.bind(renderer);
    if (destroyShaderProgramObject) {
        renderer.destroyShaderProgramObject = program => {
            if (program?.program) destroyShaderProgramObject(program);
        };
    }
    renderer.initGL(gl);
    const missing = [];
    const loaded = [];
    const seen = new Set();
    for (let textureIndex = 0; textureIndex < fallbackTextureId; textureIndex++) {
        const texture = textures[textureIndex];
        const imagePath = clean(texture.Image);
        if (!imagePath) {
            if (!texture.ReplaceableId) texture.Image = fallbackTexturePath;
            continue;
        }
        if (seen.has(imagePath)) continue;
        seen.add(imagePath);
        const textureEntry = textureLookup(imagePath);
        if (!textureEntry) {
            missing.push(imagePath);
            texture.Image = fallbackTexturePath;
            continue;
        }
        try {
            const blp = decodeBLP(await textureEntry.async("arraybuffer"));
            const levels = [];
            for (let level = 0; level < Math.max(1, blp.mipmaps?.length || 1); level++) {
                levels.push(getBLPImageData(blp, level));
            }
            renderer.setTextureImageData(texture.Image, levels);
            loaded.push(imagePath);
        } catch (error) {
            missing.push(imagePath + " (decode: " + clean(error?.message || error) + ")");
            texture.Image = fallbackTexturePath;
        }
    }
    const whitePixel = new ImageData(new Uint8ClampedArray([255, 255, 255, 255]), 1, 1);
    renderer.setTextureImageData(fallbackTexturePath, [whitePixel]);
    renderer.update(0);
    state.model = model;
    state.renderer = renderer;
    renderer.setTeamColor(parseTeamColor(el.team.value));
    el.sequence.innerHTML = "";
    sequences.forEach((sequence, index) => {
        const option = document.createElement("option");
        option.value = String(index);
        option.textContent = clean(sequence.Name) || ("Sequence " + (index + 1));
        el.sequence.append(option);
    });
    el.sequence.disabled = sequences.length === 0;
    el.play.disabled = sequences.length === 0;
    el.play.checked = sequences.length > 0;
    el.frame.disabled = sequences.length === 0;
    if (sequences.length) {
        renderer.setSequence(0);
        setFrameRange(0);
    } else {
        el.frame.min = "0"; el.frame.max = "1"; el.frame.value = "0";
    }
    const className = item.structural_class || "unclassified";
    el.metadata.textContent =
        (clean(item.internal_name) || item.path) + "\n" +
        "Block " + item.block_index + " · " + className + "\n" +
        item.geoset_count + " geosets · " + item.vertex_count.toLocaleString() + " vertices · " + item.triangle_count.toLocaleString() + " triangles\n" +
        item.sequence_count + " sequences · " + item.texture_paths.length + " texture references · " + item.bone_count + " bones";
    el["texture-status"].textContent =
        "Loaded " + loaded.length + "/" + seen.size + " textures.\n" +
        (missing.length ? "Missing/unavailable:\n" + missing.join("\n") : "All referenced imported textures found.");
    el.export.disabled = false;
    el["export-sheet"].disabled = false;
    status("Loaded " + (clean(item.internal_name) || item.path) + ".");
    draw();
}
function setFrameRange(index) {
    const sequence = state.sequences?.[index];
    if (!sequence) return;
    const interval = sequence.Interval || [0, 1];
    el.frame.min = String(interval[0] ?? 0);
    el.frame.max = String(Math.max(interval[0] ?? 0, interval[1] ?? 1));
    el.frame.value = el.frame.min;
}
function cameraQuaternion(cameraPos, target) {
    const projected = vec3.fromValues(cameraPos[0] - target[0], cameraPos[1] - target[1], 0);
    const direction = vec3.subtract(vec3.create(), cameraPos, target);
    if (vec3.length(projected) < 1e-5) vec3.set(projected, 1, 0, 0);
    vec3.normalize(projected, projected);
    vec3.normalize(direction, direction);
    const result = quat.create();
    const vertical = quat.create();
    quat.rotationTo(result, vec3.fromValues(1, 0, 0), projected);
    quat.rotationTo(vertical, projected, direction);
    quat.mul(result, vertical, result);
    return result;
}
function draw() {
    const gl = state.gl;
    if (!gl) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const width = Math.max(1, Math.round(el.canvas.clientWidth * dpr));
    const height = Math.max(1, Math.round(el.canvas.clientHeight * dpr));
    if (el.canvas.width !== width || el.canvas.height !== height) {
        el.canvas.width = width; el.canvas.height = height;
    }
    gl.viewport(0, 0, width, height);
    if (state.captureBackground) gl.clearColor(1, 0, 1, 1);
    else gl.clearColor(0.035, 0.055, 0.075, 1);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    if (!state.renderer || !state.model) return;
    const info = state.model.Info || {};
    const min = info.MinimumExtent || [-50, -50, -50];
    const max = info.MaximumExtent || [50, 50, 50];
    const target = vec3.fromValues((min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2);
    const radius = Number(info.BoundsRadius) || 100;
    const distance = Math.max(10, radius * state.zoom);
    const cameraPos = vec3.fromValues(
        target[0] + Math.cos(state.cameraTheta) * Math.cos(state.cameraPhi) * distance,
        target[1] + Math.cos(state.cameraTheta) * Math.sin(state.cameraPhi) * distance,
        target[2] + Math.sin(state.cameraTheta) * distance
    );
    const view = mat4.create();
    const projection = mat4.create();
    mat4.lookAt(view, cameraPos, target, vec3.fromValues(0, 0, 1));
    mat4.perspective(projection, Math.PI / 4, width / height, 0.1, Math.max(3000, distance * 20));
    state.renderer.setCamera(cameraPos, cameraQuaternion(cameraPos, target));
    state.renderer.setLightPosition(vec3.fromValues(target[0] + distance, target[1] + distance, target[2] + distance * 2));
    state.renderer.setLightColor(vec3.fromValues(1, 1, 1));
    gl.depthMask(true);
    state.renderer.render(view, projection, { levelOfDetail: 0, wireframe: el.wire.checked, env: false, useEnvironmentMap: false });
}
function tick(timestamp) {
    const delta = state.lastTime ? Math.min(timestamp - state.lastTime, 100) : 0;
    state.lastTime = timestamp;
    if (state.renderer && el.play.checked && state.sequences.length) state.renderer.update(delta);
    draw();
    requestAnimationFrame(tick);
}
el.bundle.addEventListener("change", async () => {
    const file = el.bundle.files?.[0];
    if (!file) return;
    try { await loadBundle(file); }
    catch (error) { status(clean(error?.stack || error), true); el.placeholder.hidden = false; el.placeholder.textContent = "Could not load this recovery bundle."; }
});
el.model.addEventListener("change", async () => {
    const item = state.catalog.find(entry => entry.path === el.model.value);
    if (item) {
        try { await loadModel(item); }
        catch (error) { status(clean(error?.stack || error), true); }
    }
});
el.sequence.addEventListener("change", () => {
    const index = Number(el.sequence.value);
    state.renderer?.setSequence(index);
    setFrameRange(index);
});
el.frame.addEventListener("input", () => state.renderer?.setFrame(Number(el.frame.value)));
el.zoom.addEventListener("input", () => { state.zoom = Number(el.zoom.value); draw(); });
el.team.addEventListener("input", () => { state.renderer?.setTeamColor(parseTeamColor(el.team.value)); draw(); });
el.wire.addEventListener("change", draw);
el.export.addEventListener("click", () => {
    if (!state.model) return;
    const anchor = document.createElement("a");
    const item = state.catalog.find(entry => entry.path === el.model.value);
    const safeName = clean(item?.internal_name || "warcraft-model").replace(/[^a-z0-9_-]+/gi, "_");
    anchor.download = safeName + ".png";
    anchor.href = el.canvas.toDataURL("image/png");
    anchor.click();
});

async function captureEightDirectionSheet() {
    if (!state.model || !state.renderer || !state.gl) throw new Error("Load a model before exporting a sprite sheet.");
    const originalPhi = state.cameraPhi;
    const wasPlaying = el.play.checked;
    const frameValue = Number(el.frame.value);
    const cellWidth = 320;
    const cellHeight = Math.max(1, Math.round(cellWidth * el.canvas.height / el.canvas.width));
    const sheet = document.createElement("canvas");
    sheet.width = cellWidth * 4;
    sheet.height = cellHeight * 2;
    const context = sheet.getContext("2d");
    el.play.checked = false;
    if (state.sequences.length) state.renderer.setFrame(frameValue);
    state.captureBackground = true;
    try {
        for (let direction = 0; direction < 8; direction++) {
            state.cameraPhi = originalPhi + direction * Math.PI / 4;
            draw();
            await new Promise(resolve => requestAnimationFrame(resolve));
            state.gl.finish();
            context.drawImage(el.canvas, 0, 0, el.canvas.width, el.canvas.height,
                (direction % 4) * cellWidth, Math.floor(direction / 4) * cellHeight, cellWidth, cellHeight);
        }
    } finally {
        state.captureBackground = false;
        state.cameraPhi = originalPhi;
        if (state.sequences.length) state.renderer.setFrame(frameValue);
        el.play.checked = wasPlaying;
        draw();
    }
    const pixels = context.getImageData(0, 0, sheet.width, sheet.height);
    for (let i = 0; i < pixels.data.length; i += 4) {
        const r = pixels.data[i], g = pixels.data[i + 1], b = pixels.data[i + 2];
        if (r > 240 && g < 15 && b > 240) pixels.data[i + 3] = 0;
    }
    context.putImageData(pixels, 0, 0);
    window.__lastSpriteSheet = sheet;
    return sheet;
}
el["export-sheet"].addEventListener("click", async () => {
    try {
        const sheet = await captureEightDirectionSheet();
        const blob = await new Promise(resolve => sheet.toBlob(resolve, "image/png"));
        if (!blob) throw new Error("Browser could not encode the sprite sheet as PNG.");
        const item = state.catalog.find(entry => entry.path === el.model.value);
        const safeName = clean(item?.internal_name || "warcraft-model").replace(/[^a-z0-9_-]+/gi, "_");
        const url = URL.createObjectURL(blob);
        const anchor = document.createElement("a");
        anchor.download = safeName + "_8dir.png";
        anchor.href = url;
        anchor.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (error) {
        status(clean(error?.stack || error), true);
    }
});

el.canvas.addEventListener("pointerdown", event => {
    state.drag = { x: event.clientX, y: event.clientY };
    el.canvas.setPointerCapture(event.pointerId);
});
el.canvas.addEventListener("pointermove", event => {
    if (!state.drag) return;
    const dx = event.clientX - state.drag.x;
    const dy = event.clientY - state.drag.y;
    state.drag = { x: event.clientX, y: event.clientY };
    state.cameraPhi += dx * 0.01;
    state.cameraTheta = Math.max(0.12, Math.min(1.48, state.cameraTheta - dy * 0.01));
    draw();
});
el.canvas.addEventListener("pointerup", () => { state.drag = null; });
el.canvas.addEventListener("pointercancel", () => { state.drag = null; });
el.canvas.addEventListener("wheel", event => {
    event.preventDefault();
    state.zoom = Math.max(1.5, Math.min(8, state.zoom + Math.sign(event.deltaY) * 0.15));
    el.zoom.value = String(state.zoom);
    draw();
}, { passive: false });
window.addEventListener("resize", draw);
requestAnimationFrame(tick);
