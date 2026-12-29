import { build } from "esbuild";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const result = await build({
    entryPoints: [path.join(root, "src/main.js")],
    bundle: true,
    platform: "browser",
    format: "iife",
    target: ["es2020"],
    minify: true,
    legalComments: "none",
    write: false
});
const css = await readFile(path.join(root, "src/style.css"), "utf8");
let html = await readFile(path.join(root, "preview.html"), "utf8");
const cssTag = /<link\\s+rel="stylesheet"\\s+href="\\.\\/src\\/style\\.css"\\s*>/i;
const scriptTag = /<script\\s+type="module"\\s+src="\\.\\/src\\/main\\.js"><\\/script>/i;
if (!cssTag.test(html) || !scriptTag.test(html)) {
    throw new Error("Expected source CSS/script tags were not found before inlining.");
}
html = html.replace(cssTag, "<style>\\n" + css + "\\n</style>");
html = html.replace(scriptTag, "<script>\\n" + result.outputFiles[0].text + "\\n</script>");
if (cssTag.test(html) || scriptTag.test(html)) {
    throw new Error("Could not inline all viewer asset tags into the standalone HTML.");
}
const output = path.join(root, "dist");
await mkdir(output, { recursive: true });
await writeFile(path.join(output, "index.html"), html);
console.log("Built standalone offline MDX model viewer.");
