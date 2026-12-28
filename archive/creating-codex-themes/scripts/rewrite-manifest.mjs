import fs from "node:fs";

const [manifestPath, slug] = process.argv.slice(2);
const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
manifest.id = slug;
manifest.displayName = slug;
manifest.targets = { codex: manifest.targets.codex };
manifest.images = {};
fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + "\n");
