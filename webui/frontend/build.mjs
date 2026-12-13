import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const src = path.join(here, "src");
const out = path.resolve(here, "../static");
const roots = [path.join(here, "node_modules"), process.env.NODE_TOOLS, "/opt/npm-tools/node_modules"]
  .filter(p => p && fs.existsSync(path.join(p, "esbuild")));
if (!roots.length) {
  console.error("esbuild not found. Run npm install here or set NODE_TOOLS.");
  process.exit(1);
}
const esbuild = createRequire(path.join(roots[0], "x.js"))("esbuild");
const read = name => fs.readFileSync(path.join(src, name), "utf8");

async function emit(name, code, loader) {
  const min = await esbuild.transform(code, { loader, minify: true, legalComments: "none", charset: "utf8" });
  fs.writeFileSync(path.join(out, name), min.code);
  console.log(`${name} ${(min.code.length / 1024).toFixed(1)} KB`);
}

async function build() {
  await emit("app.js", read("app.js"), "js");
  for (const name of ["app.css", "app-glass.css"]) await emit(name, read(name) + "\n" + read("overrides.css"), "css");
}

await build();
if (process.argv.includes("--watch")) {
  let timer;
  fs.watch(src, () => {
    clearTimeout(timer);
    timer = setTimeout(() => build().catch(e => console.error(e.message)), 100);
  });
  console.log("watching…");
}
