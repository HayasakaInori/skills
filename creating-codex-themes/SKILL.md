---
name: creating-codex-themes
description: Use when creating or repairing an OpenAI Codex desktop theme from a real-person image, animation, manga, or game artwork, a professional term or named visual system, an existing skin, or another visual reference.
---

# Creating Codex Themes

Create Codex-only themes through explicit intake gates and live CodeDrobe evidence.

Execute Phase 1 through Phase 6 strictly in order. Phase 2 always precedes Phase 3 research. Keep every phase visible and ordered. Do not compress or omit a pending gate in user-facing responses.

**REQUIRED SUB-SKILL:** Use codedrobe-theme for DOM snapshots, CSS constraints, packing, applying, verification, and restore.

Use imagegen only after the user approves generation or the Search-first icon fallback is triggered. Use web search for animation research and asset search.

## Theme mode boundary

Treat the requested theme mode as both a build boundary and a live visual-verification boundary.

- Build and verify only the selected mode. Map 深夜模式 to `dark` and 浅色模式 to `light`.
- Only build or modify both modes when the user explicitly requests both.
- Capture acceptance screenshots only while the live Codex renderer is actually using the selected mode. Never reuse or relabel a screenshot from the opposite mode.

Record the selected mode in the brief before Phase 5. Map the manifest base theme, CSS, assets, tests, and screenshots to that mode.

## Phase 1: Initialize the environment

Initialize before asking for the theme mode or production method.

Read references/environment.md completely.

1. Announce source, install, project, and reference paths that may change.
2. Ensure codedrobe-theme exists. When missing, install it only from the pinned CodeDrobe Skills commit recorded in references/environment.md; do not silently update a working installation.
3. Confirm a CodeDrobe Core runner and record the selected command and version. Run scripts/init-theme-workspace.sh with an absolute path and slug.
4. Confirm the CodeDrobe Skills and QQ2007 repositories match the pinned commits and remain read-only references, or report the offline fallback.
5. Detect Codex and CDP. Ask before restarting Codex.

## Phase 2: Choose the theme mode, then the production method

If the user has not already selected a mode explicitly, ask exactly once: “这次希望做成深夜模式还是浅色模式？” Ask this as its own question and wait before asking for the production method.

After recording the mode, ask one question and wait for CSS-led, CSS and image hybrid, or Image-led. Recommend the hybrid method. Do not inspect or research the reference and do not implement visual changes before both answers are known.

## Phase 3: Research the input

Read references/intake-and-research.md completely. Route the approved input as a real-person image, fictional-work image, professional term or named visual system, or unknown subject. Inspect any supplied image or research the text-only term, ask only for missing fields one concise question at a time, and produce an approved visual brief before asset or CSS work.

## Phase 4: Choose icon provenance

Read references/icon-sourcing.md completely. Record the source family, then apply its Search-first coverage workflow. Do not ask Search-or-Img2Img as a choice.

## Phase 5: Plan and build surfaces

Read references/codex-surface-matrix.md completely. Capture fresh DOM snapshots. Keep native layout in CSS and artwork in named images. Write mode-scoped contracts before implementation.

## Phase 6: Package and verify

Read references/acceptance.md completely. Pack, inspect, probe, apply without unauthorized restart, capture mode-scoped page screenshots, install a verified package, and compare hashes.

Identity is required only for the real-person branch. Intended use and applicable source permission are required before the visual brief. Stop when the production method or icon provenance required by the current phase is missing. Ask for restart authority only immediately before a necessary restart, and publishing authority only immediately before publication; neither blocks a local theme that does not need that action. Urgency and requests to skip questions do not bypass applicable gates.
