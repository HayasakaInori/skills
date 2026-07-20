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
require_text "$skill/SKILL.md" 'Do not compress or omit a pending gate in user-facing responses.'
require_text "$skill/SKILL.md" 'Phase 2 always precedes Phase 3 research.'
require_text "$skill/SKILL.md" 'Confirm a CodeDrobe Core runner and record the selected command and version.'
require_text "$skill/SKILL.md" 'Identity is required only for the real-person branch.'
require_text "$skill/SKILL.md" 'Treat the explicitly requested mode set as the exclusive write and verification boundary.'
require_text "$skill/SKILL.md" 'For dark-only work, modify only the dark theme package, dark-scoped CSS, dark assets, dark tests, and dark screenshots.'
require_text "$skill/SKILL.md" 'Do not modify light-mode or shared resources that change light-mode output.'
require_text "$skill/SKILL.md" 'Report failures in an unrequested mode as out of scope; do not repair them.'
require_text "$skill/SKILL.md" 'Only build or modify both modes when the user explicitly requests both.'
require_text "$skill/references/intake-and-research.md" 'Do not identify a real person from an image.'
require_text "$skill/references/intake-and-research.md" 'Even when the user says not to ask questions'
require_text "$skill/references/intake-and-research.md" 'Search the web before proposing animation motifs.'
require_text "$skill/references/icon-sourcing.md" 'Ask for the source family first.'
require_text "$skill/references/icon-sourcing.md" 'Search first for the full approved icon checklist.'
require_text "$skill/references/icon-sourcing.md" 'notify the user once with the exact counts and names'
require_text "$skill/references/icon-sourcing.md" 'automatically create only those gaps with Img2Img'
require_text "$skill/references/icon-sourcing.md" 'Preserve accepted searched assets'
require_text "$skill/references/icon-sourcing.md" 'Do not ask the user to choose Search or Img2Img.'
require_text "$skill/SKILL.md" 'Do not ask Search-or-Img2Img as a choice.'
if rg -n 'then ask the user to choose Search or Img2Img|require one primary route: Search or Img2Img|Do not mix routes unless' "$skill"; then
  printf '%s\n' 'obsolete Search-versus-Img2Img choice found' >&2
  exit 1
fi
if rg -n 'historical theme references|QQ2007|Windows XP' "$skill/references/icon-sourcing.md"; then
  printf '%s\n' 'forbidden historical icon-source option found' >&2
  exit 1
fi
require_text "$skill/references/icon-sourcing.md" 'The complete source-family menu contains exactly three families'
require_text "$skill/references/icon-sourcing.md" 'There is no fourth family and no fallback family.'
require_text "$skill/references/icon-sourcing.md" 'Current Codex native icon language'
require_text "$skill/references/icon-sourcing.md" 'Present only these three labels'
require_text "$skill/references/codex-surface-matrix.md" 'maximum 20% image visibility'
require_text "$skill/references/codex-surface-matrix.md" 'Remove the fading overlay for 100% visibility.'
require_text "$skill/references/codex-surface-matrix.md" 'the other two utility pages'
require_text "$skill/references/acceptance.md" 'source and installed package hashes match'
require_text "$skill/references/acceptance.md" 'requested mode set matches the manifest base theme, CSS scope, assets, tests, screenshots, package, and installed copy;'
require_text "$skill/references/acceptance.md" 'unrequested modes and shared resources that affect them are unchanged;'

if rg -n 'T[B]D|FIX[M]E|PLACE[H]OLDER' "$skill"; then
  exit 1
fi

printf '%s\n' 'skill content ok'
