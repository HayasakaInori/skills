#!/bin/sh
set -eu

skill_dir=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)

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

codex_home=${CODEX_HOME:-"$HOME/.codex"}
validator=${SKILL_VALIDATOR:-"$codex_home/skills/.system/skill-creator/scripts/quick_validate.py"}
test -f "$validator"
python3 "$validator" "$skill_dir"
grep -F 'display_name: "创建 Codex 主题"' "$skill_dir/agents/openai.yaml" >/dev/null
grep -F '$creating-codex-themes' "$skill_dir/agents/openai.yaml" >/dev/null
printf '%s\n' 'skill structure ok'
