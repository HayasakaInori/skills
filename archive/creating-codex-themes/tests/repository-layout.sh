#!/bin/sh
set -eu

skill_dir=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
repo_root=$(CDPATH= cd -- "$skill_dir/.." && pwd)

grep -F '# HayasakaInori Skills' "$repo_root/README.md" >/dev/null
grep -F 'npx skills add HayasakaInori/skills --list' "$repo_root/README.md" >/dev/null
grep -F 'creating-codex-themes/README.md' "$repo_root/README.md" >/dev/null

test -f "$skill_dir/README.md"
grep -F '# Creating Codex Themes' "$skill_dir/README.md" >/dev/null
grep -F '图片与专业术语是同级入口' "$skill_dir/README.md" >/dev/null

test -d "$skill_dir/tests"
for path in docs evidence; do
  test ! -e "$skill_dir/$path"
  test ! -e "$repo_root/$path"
done

printf '%s\n' 'repository layout ok'
