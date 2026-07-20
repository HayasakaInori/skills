#!/bin/sh
set -eu

repo_root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
skill_dir="$repo_root/creating-codex-themes"

for path in \
  "$skill_dir/SKILL.md" \
  "$skill_dir/agents/openai.yaml" \
  "$skill_dir/scripts" \
  "$skill_dir/references"
do
  if [ ! -e "$path" ]; then
    printf 'missing: %s\n' "$path" >&2
    exit 1
  fi
done

python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py "$skill_dir"
grep -F 'display_name: "创建 Codex 主题"' "$skill_dir/agents/openai.yaml" >/dev/null
grep -F '$creating-codex-themes' "$skill_dir/agents/openai.yaml" >/dev/null
printf '%s\n' 'skill structure ok'
