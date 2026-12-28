---
name: creating-codex-themes
description: Use when creating or repairing an OpenAI Codex desktop theme from a real-person image, animation, manga, or game artwork, a professional term or named visual system, an existing skin, or another visual reference.
---

# Creating Codex Themes

Create Codex-only themes through explicit intake gates and live CodeDrobe evidence.

Execute Phase 1 through Phase 6 strictly in order. Phase 2 always precedes Phase 3 research. Keep every phase visible and ordered. Do not compress or omit a pending gate in user-facing responses.

**STABLE EXECUTION SUB-SKILL:** Use codedrobe-theme for the steady route: DOM snapshots, semantic CSS constraints, `.codedrobe-theme` packing, probe, apply, verification, and restore. Use Dream Skin only through the route below for an image-first theme.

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

## Phase 2: Choose the theme mode, execution route, then the production method

If the user has not already selected a mode explicitly, ask exactly once: “这次希望做成深夜模式还是浅色模式？” Ask this as its own question and wait before asking for the production method.

After recording the mode, read references/dream-skin-route.md and choose the execution route from the user's visual goal. Route “花里胡哨、图片主导、整窗氛围、快速换图” to Dream Skin; route “稳重、结构优先、原生交互、可打包验证” to codedrobe-theme. Route QQ2007-level coverage, full-component skinning, or dense semantic icon replacement to codedrobe-theme even when the design also uses large artwork. If the goal is ambiguous, ask one route question and wait. Do not run both injectors concurrently.

After recording the route, ask one question and wait for CSS-led, CSS and image hybrid, or Image-led. Recommend the hybrid method. Do not inspect or research the reference and do not implement visual changes before both route and production-method answers are known.

## Phase 3: Research the input

Read references/intake-and-research.md completely. Route the approved input as a real-person image, fictional-work image, professional term or named visual system, or unknown subject. Inspect any supplied image or research the text-only term, ask only for missing fields one concise question at a time, and produce an approved visual brief before asset or CSS work.

## Phase 4: Choose icon provenance

Read references/icon-sourcing.md completely. Record the source family, then apply its Search-first coverage workflow. Do not ask Search-or-Img2Img as a choice.

## Phase 5: Plan and build surfaces

Read references/codex-surface-matrix.md completely. Read references/full-skin-coverage.md completely for QQ2007-level coverage, full-route customization, search/input styling, or broad selector work. Read references/compact-icons-and-summary-panels.md completely for output/summary panels, View All, section expand/collapse identity, or icons consumed at `18px` or `22px`.

For codedrobe-theme, capture fresh DOM snapshots and keep native layout in CSS with artwork in named images. For multi-cell sprites, validate the non-transparent artwork inside every source cell; equal DOM slot rectangles are not visual-alignment proof. If built-in generation retains board-wide optical spacing, preserve the generated artwork and use deterministic layout-only cell re-centering instead of per-consumer CSS compensation. For Dream Skin, follow references/dream-skin-route.md and use its native-control and image-safe-area contracts. Write mode-scoped contracts before implementation.

## Phase 6: Package and verify

Read references/acceptance.md completely. Follow the selected route's package/install/verify path, capture mode-scoped page screenshots, and compare source with installed state. For codedrobe-theme this means pack → inspect → probe → apply → verify; for Dream Skin it means stage/switch → verify → restore without running a competing injector. When the user explicitly requests a port-bearing restart, treat that as authority for that exact restart, use the selected port consistently through launch and post-restart apply/verify, and do not ask again.

Read references/launcher-and-startup.md completely when the user asks for a reusable theme launcher, startup helper, or Dock app. Treat that launcher as an optional post-package artifact; it does not expand restart, application-control, or Dock authority.

Identity is required only for the real-person branch. Intended use and applicable source permission are required before the visual brief. Stop when the production method or icon provenance required by the current phase is missing. Ask for restart authority only immediately before a necessary restart, and publishing authority only immediately before publication; neither blocks a local theme that does not need that action. Urgency and requests to skip questions do not bypass applicable gates.
