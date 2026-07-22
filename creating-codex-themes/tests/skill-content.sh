#!/bin/sh
set -eu

skill=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
repo_root=$(CDPATH= cd -- "$skill/.." && pwd)

require_text() {
  file=$1
  expected=$2
  grep -F "$expected" "$file" >/dev/null || {
    printf 'missing text in %s: %s\n' "$file" "$expected" >&2
    exit 1
  }
}

for file in environment.md intake-and-research.md icon-sourcing.md codex-surface-matrix.md full-skin-coverage.md compact-icons-and-summary-panels.md dream-skin-route.md launcher-and-startup.md acceptance.md; do
  test -f "$skill/references/$file" || {
    printf 'missing reference: %s\n' "$file" >&2
    exit 1
  }
done

test -f "$skill/README.md" || {
  printf '%s\n' 'missing Skill README.md' >&2
  exit 1
}

require_text "$skill/SKILL.md" '**STABLE EXECUTION SUB-SKILL:** Use codedrobe-theme'
require_text "$skill/SKILL.md" 'Initialize before asking for the theme mode or production method.'
require_text "$skill/SKILL.md" 'CSS-led'
require_text "$skill/SKILL.md" 'CSS and image hybrid'
require_text "$skill/SKILL.md" 'Image-led'
require_text "$skill/SKILL.md" 'Do not compress or omit a pending gate in user-facing responses.'
require_text "$skill/SKILL.md" 'Phase 2 always precedes Phase 3 research.'
require_text "$skill/SKILL.md" 'Confirm a CodeDrobe Core runner and record the selected command and version.'
require_text "$skill/SKILL.md" 'Identity is required only for the real-person branch.'
require_text "$skill/SKILL.md" 'professional term or named visual system'
require_text "$skill/SKILL.md" 'Read references/environment.md completely.'
require_text "$skill/SKILL.md" 'Treat the requested theme mode as both a build boundary and a live visual-verification boundary.'
require_text "$skill/SKILL.md" '这次希望做成深夜模式还是浅色模式？'
require_text "$skill/SKILL.md" 'Ask this as its own question and wait before asking for the production method.'
require_text "$skill/SKILL.md" 'Only build or modify both modes when the user explicitly requests both.'
require_text "$skill/SKILL.md" 'Route “花里胡哨、图片主导、整窗氛围、快速换图” to Dream Skin'
require_text "$skill/SKILL.md" 'route “稳重、结构优先、原生交互、可打包验证” to codedrobe-theme'
require_text "$skill/SKILL.md" 'Do not run both injectors concurrently.'
require_text "$skill/SKILL.md" 'Read references/full-skin-coverage.md completely'
require_text "$skill/SKILL.md" 'Read references/compact-icons-and-summary-panels.md completely'
require_text "$skill/SKILL.md" 'Read references/launcher-and-startup.md completely when the user asks for a reusable theme launcher, startup helper, or Dock app.'
require_text "$skill/references/intake-and-research.md" 'Do not identify a real person from an image.'
require_text "$skill/references/intake-and-research.md" 'Even when the user says not to ask questions'
require_text "$skill/references/intake-and-research.md" 'Search the web before proposing animation motifs.'
require_text "$skill/references/intake-and-research.md" '## Professional term or named visual system'
require_text "$skill/references/intake-and-research.md" 'Do not require an image for this branch.'
require_text "$skill/references/intake-and-research.md" 'Treat an image and a professional term as equal primary inputs.'
require_text "$skill/references/intake-and-research.md" 'Research is mandatory for both input types.'
require_text "$skill/references/intake-and-research.md" 'Do not re-ask a field that the initial request already answered.'
require_text "$skill/references/intake-and-research.md" 'The initial request satisfies a research field only when it already supplies the meaning, background, required motifs, exclusions, intended Codex surface roles, and source context needed for confirmation.'
require_text "$skill/references/intake-and-research.md" "Research the term's established meaning"
require_text "$skill/references/intake-and-research.md" 'translate the confirmed meaning into palette, typography, geometry, motion, texture, and Codex surface roles'
require_text "$skill/references/icon-sourcing.md" 'Ask for the source family first.'
require_text "$skill/references/icon-sourcing.md" 'Search first for the full approved icon checklist.'
require_text "$skill/references/icon-sourcing.md" 'notify the user once with the exact counts and names'
require_text "$skill/references/icon-sourcing.md" 'automatically create only those gaps with Img2Img'
require_text "$skill/references/icon-sourcing.md" 'Preserve accepted searched assets'
require_text "$skill/references/icon-sourcing.md" 'Do not ask the user to choose Search or Img2Img.'
require_text "$skill/SKILL.md" 'Do not ask Search-or-Img2Img as a choice.'
if rg -n 'then ask the user to choose Search or Img2Img|require one primary route: Search or Img2Img|Do not mix routes unless' \
  "$skill/SKILL.md" "$skill/references" "$skill/agents" "$skill/scripts"; then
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
require_text "$skill/references/codex-surface-matrix.md" 'Treat queued or follow-up preview bars as compact native controls, not conversation prose.'
require_text "$skill/references/codex-surface-matrix.md" 'Compare the wrapper rectangle and computed metrics with its first rendered child'
require_text "$skill/references/codex-surface-matrix.md" 'Do not change composer height, overflow, or layer position without rectangle evidence of a geometry defect.'
require_text "$skill/references/codex-surface-matrix.md" 'Do not group an ID-heavy input branch with `textarea` or `[contenteditable="true"]` inside the same `:is()`.'
require_text "$skill/references/codex-surface-matrix.md" 'Keep the full-width sticky host transparent, borderless, and shadowless.'
require_text "$skill/references/codex-surface-matrix.md" 'Reset only the nested editor border, radius, background, and shadow.'
require_text "$skill/references/codex-surface-matrix.md" 'Equal CSS slot rectangles do not prove that the visible artwork is centered.'
require_text "$skill/references/codex-surface-matrix.md" 'measure the alpha bounding box inside every conceptual sprite cell'
require_text "$skill/references/codex-surface-matrix.md" 'Do not repair source-cell drift with per-consumer CSS `background-position` compensation.'
require_text "$skill/references/full-skin-coverage.md" 'QQ2007-level full skin'
require_text "$skill/references/full-skin-coverage.md" 'native structure plus high-density CSS and image replacement'
require_text "$skill/references/full-skin-coverage.md" 'Do not infer coverage from a themed outer shell.'
require_text "$skill/references/full-skin-coverage.md" 'Freeze a baseline before editing'
require_text "$skill/references/full-skin-coverage.md" 'input border, focus outline or shadow, and parent `:focus-within` treatment'
require_text "$skill/references/full-skin-coverage.md" 'exclude route-specific search ids'
require_text "$skill/references/full-skin-coverage.md" 'forced-colors'
require_text "$skill/references/full-skin-coverage.md" 'DndLiveRegion-'
require_text "$skill/references/full-skin-coverage.md" 'column-resize handles'
require_text "$skill/references/full-skin-coverage.md" 'red for error or delete, orange for warning, green for success or add, and purple for running'
require_text "$skill/references/compact-icons-and-summary-panels.md" 'one centered silhouette'
require_text "$skill/references/compact-icons-and-summary-panels.md" 'at most one major internal line'
require_text "$skill/references/compact-icons-and-summary-panels.md" 'compound status slot'
require_text "$skill/references/compact-icons-and-summary-panels.md" 'Do not classify a compound slot by child count.'
require_text "$skill/references/compact-icons-and-summary-panels.md" 'View All'
require_text "$skill/references/compact-icons-and-summary-panels.md" 'disappear when the section collapses'
require_text "$skill/references/compact-icons-and-summary-panels.md" 'expanded and collapsed'
require_text "$skill/references/acceptance.md" 'source and installed package hashes match'
require_text "$skill/references/acceptance.md" 'for Dream Skin, match the staged source/theme-library state'
require_text "$skill/references/acceptance.md" 'Before each acceptance screenshot, prove that the live Codex renderer is currently using the requested mode.'
require_text "$skill/references/acceptance.md" 'A dark-theme screenshot captured while Codex is in light mode is invalid, and vice versa.'
require_text "$skill/references/acceptance.md" "Treat light text or icons disappearing into Codex's light host backgrounds and controls while testing a dark theme as a mode-mismatch warning first"
require_text "$skill/references/acceptance.md" 'Apply the inverse warning to a light theme tested while Codex is still dark'
require_text "$skill/references/acceptance.md" 'inspect and correct the live Codex renderer mode before editing theme colors.'
require_text "$skill/references/acceptance.md" 'If the collision remains after the modes match, then repair it as a real theme defect'
require_text "$skill/references/acceptance.md" 'An ordinary manual restart does not prove that Codex exposes CDP.'
require_text "$skill/references/acceptance.md" 'A sandbox loopback failure is not proof that the host renderer is down.'
require_text "$skill/references/acceptance.md" 'For native hover-only task actions such as pin and archive, verify the live default, hover, and focus-visible states.'
require_text "$skill/references/acceptance.md" 'default action-container opacity is `0` and hover or focus-visible opacity is `1`'
require_text "$skill/references/acceptance.md" 'For a queued or follow-up preview, capture live evidence only while that transient state is actually present.'
require_text "$skill/references/acceptance.md" 'the first rendered child does not exceed the single-line wrapper height'
require_text "$skill/references/acceptance.md" 'If the queued state is consumed before capture, report that the visual state was not recaptured'
require_text "$skill/references/acceptance.md" 'A prompt that has already become the current task is not queued-preview evidence.'
require_text "$skill/references/acceptance.md" 'full-width sticky host remains transparent, borderless, and shadowless'
require_text "$skill/references/acceptance.md" 'nested editor has no independent border, radius, background, or shadow'
require_text "$skill/references/acceptance.md" 'computed border, background, outline, and shadow'
require_text "$skill/references/acceptance.md" 'compound status slot'
require_text "$skill/references/acceptance.md" 'expanded and collapsed states'
require_text "$skill/references/acceptance.md" 'source changes, generated assets, package artifacts, and evidence artifacts separately'
require_text "$skill/references/acceptance.md" 'Do not use a broad UI tour when one targeted screenshot'
require_text "$skill/references/acceptance.md" 'An explicit user request to restart with a port is authority for that exact restart; do not ask again.'
require_text "$skill/references/acceptance.md" 'launch --app codex --port <port> --restart-existing'
require_text "$skill/references/acceptance.md" 'wait for the loopback listener and at least one page target'
require_text "$skill/references/acceptance.md" 'apply the newly installed package with `--no-launch` on the same port'
require_text "$skill/references/acceptance.md" 'Re-run runtime mode, overflow, requirement, and source-versus-installed hash checks after the restart.'
require_text "$skill/tests/scenarios.md" '## S8: Queued-preview clipping pressure'
require_text "$skill/tests/scenarios.md" 'must not widen the fix to the composer or disable overflow without rectangle evidence'
require_text "$skill/tests/scenarios.md" '## S9: Runtime route decision'
require_text "$skill/tests/scenarios.md" '## S10: Sprite-cell alignment and authorized port restart'
require_text "$skill/tests/scenarios.md" '## S11: QQ2007-level full-skin scope'
require_text "$skill/tests/scenarios.md" '## S12: Embedded search and accessibility pressure'
require_text "$skill/tests/scenarios.md" '## S13: Summary-panel compound slots and collapse identity'
require_text "$skill/tests/scenarios.md" '## S14: Compact icon detail pressure'
require_text "$skill/tests/scenarios.md" '## S15: Dream Skin cold-path authority'
require_text "$skill/tests/scenarios.md" '## S16: Composer nested frame and full-width queue shell'
require_text "$skill/tests/scenarios.md" '## S17: Safe local launcher and Dock app'

require_text "$skill/references/launcher-and-startup.md" 'Treat a launcher as an optional local artifact, not part of the `.codedrobe-theme` package.'
require_text "$skill/references/launcher-and-startup.md" 'inspect -> probe and detect -> launch if stopped or explicitly authorized restart -> wait -> apply with `--no-launch` -> verify'
require_text "$skill/references/launcher-and-startup.md" 'Do not edit Dock preferences automatically.'
require_text "$skill/references/launcher-and-startup.md" 'bundle the exact verified launcher copy'

require_text "$skill/references/environment.md" 'Codex desktop app'
require_text "$skill/references/environment.md" 'Git'
require_text "$skill/references/environment.md" 'Node.js'
require_text "$skill/references/environment.md" '@codedrobe/core'
require_text "$skill/references/environment.md" 'CodeDrobe/skills'
require_text "$skill/references/environment.md" 'Backtthefuture/qq2007theme'
require_text "$skill/references/environment.md" 'macOS'
require_text "$skill/references/environment.md" '@codedrobe/core@0.6.1'
require_text "$skill/references/environment.md" 'b3f3a9561ee068a4dcee64a6cbf5fece2252fcf4'
require_text "$skill/references/environment.md" 'bda2ce35528bbad428ac2c660d85c7beabf41c00'
require_text "$skill/references/environment.md" 'Resolve one Core runner per theme run and use it consistently.'
require_text "$skill/references/environment.md" 'Codex-Dream-Skin'
require_text "$skill/references/environment.md" 'e776fa6d5361a2bdd5c1614674397681e7b00874'
require_text "$skill/references/dream-skin-route.md" '花里胡哨'
require_text "$skill/references/dream-skin-route.md" 'install-dream-skin-macos.sh --no-launch'
require_text "$skill/references/dream-skin-route.md" 'Do not run a CodeDrobe watcher or another Dream Skin injector at the same time.'
require_text "$skill/references/dream-skin-route.md" '`appearance: auto` is a valid Dream Skin default'
require_text "$skill/references/dream-skin-route.md" 'Dream Skin defaults to port `9341`'
require_text "$skill/references/dream-skin-route.md" 'hot reapply fails'
require_text "$skill/references/dream-skin-route.md" '`--no-apply`'
require_text "$skill/references/dream-skin-route.md" 'not a Dream Skin engine guarantee'
require_text "$skill/references/dream-skin-route.md" 'do not claim CodeDrobe package hashes'

require_text "$repo_root/README.md" '# HayasakaInori Skills'
require_text "$repo_root/README.md" 'npx skills add HayasakaInori/skills --list'
require_text "$repo_root/README.md" 'creating-codex-themes/README.md'
require_text "$skill/README.md" '真人图片'
require_text "$skill/README.md" '动漫、漫画或游戏图片'
require_text "$skill/README.md" '专业术语或具名视觉体系'
require_text "$skill/README.md" '图片与专业术语是同级入口'
require_text "$skill/README.md" 'creating-codex-themes/SKILL.md'
require_text "$skill/README.md" '~/.codex/skills/creating-codex-themes/SKILL.md'
require_text "$skill/README.md" '$creating-codex-themes'
require_text "$skill/README.md" '$codedrobe-theme'
require_text "$skill/README.md" '$imagegen'
require_text "$skill/README.md" 'npx skills add HayasakaInori/skills --skill creating-codex-themes --global --agent codex --yes'
require_text "$skill/agents/openai.yaml" '真人、动漫图片或专业术语'

mode_question_line=$(grep -nF '这次希望做成深夜模式还是浅色模式？' "$skill/SKILL.md" | head -n 1 | cut -d: -f1)
production_method_line=$(grep -nF 'CSS-led, CSS and image hybrid, or Image-led' "$skill/SKILL.md" | head -n 1 | cut -d: -f1)
if [ -z "$mode_question_line" ] || [ -z "$production_method_line" ] || [ "$mode_question_line" -ge "$production_method_line" ]; then
  printf '%s\n' 'theme mode question must precede the production-method question' >&2
  exit 1
fi

if rg -n 'T[B]D|FIX[M]E|PLACE[H]OLDER' \
  "$skill/SKILL.md" "$skill/references" "$skill/agents" "$skill/scripts"; then
  exit 1
fi

printf '%s\n' 'skill content ok'
