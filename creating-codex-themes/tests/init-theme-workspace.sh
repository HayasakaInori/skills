#!/bin/sh
set -eu

skill_dir=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
temp_root=$(mktemp -d)
trap 'rm -rf "$temp_root"' EXIT HUP INT TERM

skills_dir="$temp_root/skills"
starter="$skills_dir/codedrobe-theme/assets/theme-starter"
project="$temp_root/theme-project"
fake_bin="$temp_root/bin"
mkdir -p "$starter" "$fake_bin"

printf '%s\n' '---' 'name: codedrobe-theme' 'description: Test fixture.' '---' > "$skills_dir/codedrobe-theme/SKILL.md"
printf '%s\n' '{"schemaVersion":1,"id":"starter","displayName":"Starter","targets":{"codex":{"css":"codex.css"},"workbuddy":{"css":"workbuddy.css"}}}' > "$starter/theme.json"
printf '%s\n' 'html.codedrobe-host-codex {}' > "$starter/codex.css"
printf '%s\n' '#!/bin/sh' "printf '%s\\n' '0.6.test'" > "$fake_bin/codedrobe"
chmod +x "$fake_bin/codedrobe"

PATH="$fake_bin:$PATH" CODEX_SKILLS_DIR="$skills_dir" \
  sh "$skill_dir/scripts/init-theme-workspace.sh" \
  "$project" crystal-test --offline

test -d "$project/.git"
for path in assets dist snapshots tests verification references; do
  test -d "$project/$path"
done
test -f "$project/theme.json"
test -f "$project/codex.css"
grep -F 'runner: codedrobe' "$project/verification/environment.md" >/dev/null
grep -F 'version: 0.6.test' "$project/verification/environment.md" >/dev/null
node -e '
const fs = require("fs");
const manifest = JSON.parse(fs.readFileSync(process.argv[1], "utf8"));
if (manifest.id !== "crystal-test") process.exit(1);
if (Object.keys(manifest.targets).join(",") !== "codex") process.exit(1);
' "$project/theme.json"

if PATH="$fake_bin:$PATH" CODEX_SKILLS_DIR="$skills_dir" \
  sh "$skill_dir/scripts/init-theme-workspace.sh" \
  relative/path crystal-test --offline 2>/dev/null; then
  printf '%s\n' 'relative path unexpectedly accepted' >&2
  exit 1
fi

if PATH="$fake_bin:$PATH" CODEX_SKILLS_DIR="$skills_dir" \
  sh "$skill_dir/scripts/init-theme-workspace.sh" \
  "$temp_root/invalid-mode" crystal-test --offine 2>/dev/null; then
  printf '%s\n' 'invalid mode unexpectedly accepted' >&2
  exit 1
fi

no_core_bin="$temp_root/no-core-bin"
mkdir -p "$no_core_bin"
for command_name in dirname git node; do
  ln -s "$(command -v "$command_name")" "$no_core_bin/$command_name"
done
if PATH="$no_core_bin" CODEX_SKILLS_DIR="$skills_dir" \
  /bin/sh "$skill_dir/scripts/init-theme-workspace.sh" \
  "$temp_root/no-core" crystal-test --offline 2>/dev/null; then
  printf '%s\n' 'missing Core runner unexpectedly accepted' >&2
  exit 1
fi

make_reference() {
  reference_dir=$1
  mkdir -p "$reference_dir"
  git -C "$reference_dir" init -b main >/dev/null
  printf '%s\n' seed > "$reference_dir/README.md"
  git -C "$reference_dir" add README.md
  git -C "$reference_dir" -c user.name=Test -c user.email=test@example.invalid \
    commit -m seed >/dev/null
}

codedrobe_source="$temp_root/codedrobe-source"
qq_source="$temp_root/qq-source"
make_reference "$codedrobe_source"
codedrobe_ref=$(git -C "$codedrobe_source" rev-parse HEAD)
printf '%s\n' newer > "$codedrobe_source/newer.txt"
git -C "$codedrobe_source" add newer.txt
git -C "$codedrobe_source" -c user.name=Test -c user.email=test@example.invalid \
  commit -m newer >/dev/null

retry_project="$temp_root/retry-project"
if PATH="$fake_bin:$PATH" CODEX_SKILLS_DIR="$skills_dir" \
  CODEDROBE_SKILLS_REPO_URL="file://$codedrobe_source" \
  CODEDROBE_SKILLS_REF="$codedrobe_ref" \
  QQ2007_REPO_URL="file://$temp_root/missing-source" \
  sh "$skill_dir/scripts/init-theme-workspace.sh" \
  "$retry_project" retry-test 2>/dev/null; then
  printf '%s\n' 'failed reference clone unexpectedly succeeded' >&2
  exit 1
fi
test ! -e "$retry_project/theme.json"
test ! -e "$retry_project/codex.css"
test ! -e "$retry_project/.git"

make_reference "$qq_source"
qq_ref=$(git -C "$qq_source" rev-parse HEAD)
printf '%s\n' newer > "$qq_source/newer.txt"
git -C "$qq_source" add newer.txt
git -C "$qq_source" -c user.name=Test -c user.email=test@example.invalid \
  commit -m newer >/dev/null
PATH="$fake_bin:$PATH" CODEX_SKILLS_DIR="$skills_dir" \
  CODEDROBE_SKILLS_REPO_URL="file://$codedrobe_source" \
  CODEDROBE_SKILLS_REF="$codedrobe_ref" \
  QQ2007_REPO_URL="file://$qq_source" \
  QQ2007_REF="$qq_ref" \
  sh "$skill_dir/scripts/init-theme-workspace.sh" \
  "$retry_project" retry-test >/dev/null
test -f "$retry_project/theme.json"
test "$(git -C "$retry_project/references/codedrobe-skills" rev-parse HEAD)" = "$codedrobe_ref"
test "$(git -C "$retry_project/references/qq2007theme" rev-parse HEAD)" = "$qq_ref"

dirty_project="$temp_root/dirty-project"
mkdir -p "$dirty_project/references"
git clone -q "file://$codedrobe_source" "$dirty_project/references/codedrobe-skills"
git clone -q "file://$qq_source" "$dirty_project/references/qq2007theme"
printf '%s\n' staged > "$dirty_project/references/codedrobe-skills/README.md"
git -C "$dirty_project/references/codedrobe-skills" add README.md
printf '%s\n' dirty > "$dirty_project/references/codedrobe-skills/untracked.txt"
if PATH="$fake_bin:$PATH" CODEX_SKILLS_DIR="$skills_dir" \
  CODEDROBE_SKILLS_REPO_URL="file://$codedrobe_source" \
  CODEDROBE_SKILLS_REF="$codedrobe_ref" \
  QQ2007_REPO_URL="file://$qq_source" \
  QQ2007_REF="$qq_ref" \
  sh "$skill_dir/scripts/init-theme-workspace.sh" \
  "$dirty_project" dirty-test --offline 2>/dev/null; then
  printf '%s\n' 'dirty reference unexpectedly accepted' >&2
  exit 1
fi

mismatch_project="$temp_root/mismatch-project"
mkdir -p "$mismatch_project/references"
git clone -q "file://$qq_source" "$mismatch_project/references/codedrobe-skills"
git clone -q "file://$qq_source" "$mismatch_project/references/qq2007theme"
if PATH="$fake_bin:$PATH" CODEX_SKILLS_DIR="$skills_dir" \
  CODEDROBE_SKILLS_REPO_URL="file://$codedrobe_source" \
  CODEDROBE_SKILLS_REF="$codedrobe_ref" \
  QQ2007_REPO_URL="file://$qq_source" \
  QQ2007_REF="$qq_ref" \
  sh "$skill_dir/scripts/init-theme-workspace.sh" \
  "$mismatch_project" mismatch-test --offline 2>/dev/null; then
  printf '%s\n' 'mismatched reference remote unexpectedly accepted' >&2
  exit 1
fi

printf '%s\n' 'workspace initializer ok'
