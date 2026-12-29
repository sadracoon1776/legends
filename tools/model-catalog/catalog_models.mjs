#!/usr/bin/env node
import { createHash } from "node:crypto";
import { promises as fs } from "node:fs";
import path from "node:path";
import { parseMDX } from "war3-model";

const [modelsRootArg, indexArg, jsonOutArg, csvOutArg] = process.argv.slice(2);
if (!modelsRootArg || !indexArg || !jsonOutArg || !csvOutArg) {
    throw new Error("usage: catalog_models.mjs <models-dir> <named-model-index.json> <output.json> <output.csv>");
}
const modelsRoot = path.resolve(modelsRootArg);
const index = JSON.parse(await fs.readFile(indexArg, "utf8"));
const blockByPath = new Map(index.map(item => [item.path.replace(/\\/g, "/"), item.block_index]));

async function walk(dir) {
    const entries = await fs.readdir(dir, { withFileTypes: true });
    const result = [];
    for (const entry of entries) {
        const full = path.join(dir, entry.name);
        if (entry.isDirectory()) result.push(...await walk(full));
        else if (entry.isFile() && entry.name.toLowerCase().endsWith(".mdx")) result.push(full);
    }
    return result;
}
const cleanString = value => typeof value === "string" ? value.split(String.fromCharCode(0), 1)[0].trim() : value;
const files = (await walk(modelsRoot)).sort();
const catalog = [];
for (const file of files) {
    const relative = path.relative(modelsRoot, file).split(path.sep).join("/");
    const buffer = await fs.readFile(file);
    const arrayBuffer = buffer.buffer.slice(buffer.byteOffset, buffer.byteOffset + buffer.byteLength);
    const record = {
        path: relative,
        block_index: blockByPath.get(relative) ?? null,
        sha256: createHash("sha256").update(buffer).digest("hex"),
        parse_status: "error"
    };
    try {
        const model = parseMDX(arrayBuffer);
        const geosets = model.Geosets || [];
        const sequences = (model.Sequences || []).map(sequence => ({
            name: cleanString(sequence.Name),
            start: sequence.Interval?.[0] ?? null,
            end: sequence.Interval?.[1] ?? null,
            non_looping: Boolean(sequence.NonLooping),
            move_speed: sequence.MoveSpeed ?? 0
        }));
        record.parse_status = "ok";
        record.internal_name = cleanString(model.Info?.Name || "");
        record.version = model.Version;
        record.sequence_count = sequences.length;
        record.sequences = sequences;
        record.geoset_count = geosets.length;
        record.vertex_count = geosets.reduce((sum, geoset) => sum + Math.floor((geoset.Vertices?.length || 0) / 3), 0);
        record.triangle_count = geosets.reduce((sum, geoset) => sum + Math.floor((geoset.Faces?.length || 0) / 3), 0);
        record.material_count = (model.Materials || []).length;
        record.texture_paths = [...new Set((model.Textures || []).map(texture => cleanString(texture.Image)).filter(Boolean))];
        record.bone_count = (model.Bones || []).length;
        record.attachment_count = (model.Attachments || []).length;
        record.particle_emitter_count = (model.ParticleEmitters || []).length + (model.ParticleEmitters2 || []).length;
        record.structural_class = geosets.length === 0 && record.particle_emitter_count > 0 ? "particle_effect" : geosets.length === 0 ? "non_geometry" : sequences.length === 0 ? "static_geometry" : "animated_geometry";
        record.camera_count = (model.Cameras || []).length;
        record.ribbon_emitter_count = (model.RibbonEmitters || []).length;
    } catch (error) {
        record.error = String(error?.stack || error);
    }
    catalog.push(record);
}
await fs.writeFile(jsonOutArg, JSON.stringify(catalog, null, 2) + "\n");
const fields = ["path","block_index","sha256","parse_status","internal_name","version","sequence_count","geoset_count","vertex_count","triangle_count","material_count","bone_count","attachment_count","particle_emitter_count","camera_count","ribbon_emitter_count","structural_class","texture_paths","error"];
const quote = value => {
    const text = Array.isArray(value) ? JSON.stringify(value) : value == null ? "" : String(value);
    return '"' + text.replace(/"/g, '""') + '"';
};
const rows = [fields.join(",")];
for (const item of catalog) rows.push(fields.map(field => quote(item[field])).join(","));
await fs.writeFile(csvOutArg, rows.join("\n") + "\n");
console.log("Parsed " + catalog.filter(item => item.parse_status === "ok").length + "/" + catalog.length + " recovered MDX models.");
