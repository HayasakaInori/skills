#!/bin/sh
set -eu

repo_root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
skill="$repo_root/creating-codex-themes"

require_text() {
  file=$1
  expected=$2
  grep -F "$expected" "$file" >/dev/null || {
    printf 'missing text in %s: %s\n' "$file" "$expected" >&2
    exit 1
  }
}

for file in intake-and-research.md icon-sourcing.md codex-surface-matrix.md acceptance.md; do
  test -f "$skill/references/$file" || {
    printf 'missing reference: %s\n' "$file" >&2
    exit 1
  }
done

require_text "$skill/SKILL.md" '**REQUIRED SUB-SKILL:** Use codedrobe-theme'
require_text "$skill/SKILL.md" 'Initialize before asking for the production method.'
require_text "$skill/SKILL.md" 'CSS-led'
require_text "$skill/SKILL.md" 'CSS and image hybrid'
require_text "$skill/SKILL.md" 'Image-led'
require_text "$skill/references/intake-and-research.md" 'Do not identify a real person from an image.'
require_text "$skill/references/intake-and-research.md" 'Search the web before proposing animation motifs.'
require_text "$skill/references/icon-sourcing.md" 'Ask for the source family first.'
require_text "$skill/references/icon-sourcing.md" 'Search or Img2Img'
require_text "$skill/references/codex-surface-matrix.md" 'maximum 20% image visibility'
require_text "$skill/references/codex-surface-matrix.md" 'Remove the fading overlay for 100% visibility.'
require_text "$skill/references/acceptance.md" 'source and installed package hashes match'

if rg -n 'T[B]D|FIX[M]E|PLACE[H]OLDER' "$skill"; then
  exit 1
fi

printf '%s\n' 'skill content ok'
