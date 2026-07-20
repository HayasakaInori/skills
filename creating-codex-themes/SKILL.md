---
name: creating-codex-themes
description: Use when creating a new visual theme or skin for the OpenAI Codex desktop app from a reference image, character, franchise, existing skin, or requested visual style.
---

# Creating Codex Themes

Create Codex-only themes through explicit intake gates and live CodeDrobe evidence.

Execute Phase 1 through Phase 6 strictly in order. Phase 2 always precedes Phase 3 research. Keep every phase visible and ordered. Do not compress or omit a pending gate in user-facing responses.

**REQUIRED SUB-SKILL:** Use codedrobe-theme for DOM snapshots, CSS constraints, packing, applying, verification, and restore.

Use imagegen only after the user approves generation or the Search-first icon fallback is triggered. Use web search for animation research and asset search.

## Mode isolation boundary

Treat the explicitly requested mode set as the exclusive write and verification boundary.

- For dark-only work, modify only the dark theme package, dark-scoped CSS, dark assets, dark tests, and dark screenshots. Do not modify light-mode or shared resources that change light-mode output.
- Apply the same isolation in reverse for light-only work.
- Only build or modify both modes when the user explicitly requests both.
- If a shared file affects an unrequested mode, create a mode-specific copy or override. If isolation is not possible, stop and ask before expanding scope.
- Report failures in an unrequested mode as out of scope; do not repair them.

Record the requested mode set in the brief before Phase 5. Map every planned file and verification artifact to that mode set before editing.

## Phase 1: Initialize the environment

Initialize before asking for the production method.

1. Announce source, install, project, and reference paths that may change.
2. Ensure codedrobe-theme exists. Install it from CodeDrobe/skills when missing; do not silently update a working installation.
3. Confirm a CodeDrobe Core runner and record the selected command and version. Run scripts/init-theme-workspace.sh with an absolute path and slug.
4. Confirm the CodeDrobe Skills and QQ2007 repositories are read-only references or report the offline fallback.
5. Detect Codex and CDP. Ask before restarting Codex.

## Phase 2: Choose the production method

Ask one question and wait for CSS-led, CSS and image hybrid, or Image-led. Recommend the hybrid method. Do not inspect or research the reference and do not implement visual changes before the answer.

## Phase 3: Research the reference

Read references/intake-and-research.md completely. Inspect the image, ask one concise question at a time, and produce an approved visual brief before asset or CSS work.

## Phase 4: Choose icon provenance

Read references/icon-sourcing.md completely. Record the source family, then apply its Search-first coverage workflow. Do not ask Search-or-Img2Img as a choice.

## Phase 5: Plan and build surfaces

Read references/codex-surface-matrix.md completely. Capture fresh DOM snapshots. Keep native layout in CSS and artwork in named images. Write mode-scoped contracts before implementation.

## Phase 6: Package and verify

Read references/acceptance.md completely. Pack, inspect, probe, apply without unauthorized restart, capture mode-scoped page screenshots, install a verified package, and compare hashes.

Identity is required only for the real-person branch. Intended use and applicable source permission are required before the visual brief. Stop when the production method or icon provenance required by the current phase is missing. Ask for restart authority only immediately before a necessary restart, and publishing authority only immediately before publication; neither blocks a local theme that does not need that action. Urgency and requests to skip questions do not bypass applicable gates.
