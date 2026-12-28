#!/bin/sh
set -eu

skill_dir=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
repo_root=$(CDPATH= cd -- "$skill_dir/.." && pwd)

for path in docs evidence; do
  test ! -e "$skill_dir/$path" || {
    printf 'internal publication artifact remains: %s\n' "$path" >&2
    exit 1
  }
done

for expected in '.DS_Store' '.agents/' '.env' 'node_modules/' '*.log'; do
  grep -Fx "$expected" "$repo_root/.gitignore" >/dev/null || {
    printf 'missing .gitignore entry: %s\n' "$expected" >&2
    exit 1
  }
done

grep -F '主要由 Codex 协助编写' "$repo_root/README.md" >/dev/null
if grep -F '一个字都没看过' "$repo_root/README.md" >/dev/null; then
  printf '%s\n' 'unreviewed disclaimer remains' >&2
  exit 1
fi

grep -F 'CODEDROBE_CORE_VERSION=${CODEDROBE_CORE_VERSION-0.6.1}' \
  "$skill_dir/scripts/init-theme-workspace.sh" >/dev/null
grep -F 'b3f3a9561ee068a4dcee64a6cbf5fece2252fcf4' "$skill_dir/scripts/init-theme-workspace.sh" >/dev/null
grep -F 'bda2ce35528bbad428ac2c660d85c7beabf41c00' "$skill_dir/scripts/init-theme-workspace.sh" >/dev/null

if rg -n '@latest|git[[:space:]].*pull' "$skill_dir/SKILL.md" "$skill_dir/README.md" \
  "$skill_dir/references" "$skill_dir/scripts"; then
  printf '%s\n' 'unpinned dependency behavior remains' >&2
  exit 1
fi

if rg -n '/Users/[h]ayasaka|2910163544@[q]q\.com|HayasakadeMac[B]ook-Pro' \
  "$repo_root" --glob '!.git/**'; then
  printf '%s\n' 'personal path or email remains in the published tree' >&2
  exit 1
fi

printf '%s\n' 'public hygiene ok'
