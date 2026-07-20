#!/bin/sh
set -eu

repo_root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
temp_root=$(mktemp -d)
trap 'rm -rf "$temp_root"' EXIT HUP INT TERM

skills_dir="$temp_root/skills"
starter="$skills_dir/codedrobe-theme/assets/theme-starter"
project="$temp_root/theme-project"
mkdir -p "$starter"

printf '%s\n' '---' 'name: codedrobe-theme' 'description: Test fixture.' '---' > "$skills_dir/codedrobe-theme/SKILL.md"
printf '%s\n' '{"schemaVersion":1,"id":"starter","displayName":"Starter","targets":{"codex":{"css":"codex.css"},"workbuddy":{"css":"workbuddy.css"}}}' > "$starter/theme.json"
printf '%s\n' 'html.codedrobe-host-codex {}' > "$starter/codex.css"

CODEX_SKILLS_DIR="$skills_dir" \
  sh "$repo_root/creating-codex-themes/scripts/init-theme-workspace.sh" \
  "$project" crystal-test --offline

test -d "$project/.git"
for path in assets dist snapshots tests verification references; do
  test -d "$project/$path"
done
test -f "$project/theme.json"
test -f "$project/codex.css"
node -e '
const fs = require("fs");
const manifest = JSON.parse(fs.readFileSync(process.argv[1], "utf8"));
if (manifest.id !== "crystal-test") process.exit(1);
if (Object.keys(manifest.targets).join(",") !== "codex") process.exit(1);
' "$project/theme.json"

if CODEX_SKILLS_DIR="$skills_dir" \
  sh "$repo_root/creating-codex-themes/scripts/init-theme-workspace.sh" \
  relative/path crystal-test --offline 2>/dev/null; then
  printf '%s\n' 'relative path unexpectedly accepted' >&2
  exit 1
fi

printf '%s\n' 'workspace initializer ok'
