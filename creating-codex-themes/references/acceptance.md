# Acceptance

Require fresh evidence for:

- approved visual brief;
- theme source and Codex-scoped CSS;
- named image assets;
- asset provenance and generation prompts;
- contract and switcher tests;
- packed theme and installed local copy;
- screenshots for every changed surface;
- CodeDrobe inspect, probe, apply, and verify;
- no missing required nodes and no horizontal overflow;
- source and installed package hashes match for `codedrobe-theme`; for Dream Skin, match the staged source/theme-library state and report that no `.codedrobe-theme` package exists.
- Every manifest-bound sprite passes per-cell alpha-bbox center, margin, small-size preview, and no-bleed checks from `codex-surface-matrix.md`; equal live CSS slot rectangles alone are insufficient evidence;
- selected mode matches the manifest base theme, CSS, assets, tests, screenshots, package, and installed copy;
- Before each acceptance screenshot, prove that the live Codex renderer is currently using the requested mode. Record both the manifest `baseTheme.mode` and live renderer evidence;
- A dark-theme screenshot captured while Codex is in light mode is invalid, and vice versa. Never reuse, rename, or relabel an opposite-mode screenshot;
- Treat light text or icons disappearing into Codex's light host backgrounds and controls while testing a dark theme as a mode-mismatch warning first, not automatically as a dark-theme color defect;
- Apply the inverse warning to a light theme tested while Codex is still dark: dark text or icons can disappear into dark host backgrounds and controls;
- When either warning appears, inspect and correct the live Codex renderer mode before editing theme colors. The screenshot remains invalid until the renderer matches the requested mode. If the collision remains after the modes match, then repair it as a real theme defect and recapture the screenshot;
- An ordinary manual restart does not prove that Codex exposes CDP. `codedrobe probe` does not launch the app. If Codex runs without the selected loopback port, ask immediately before using `codedrobe launch --app codex --port <port> --restart-existing`;
- An explicit user request to restart with a port is authority for that exact restart; do not ask again. It does not authorize a different port, injector, profile, publication, or unrelated app control;
- Before an authorized restart, preserve the currently installed package as a recoverable rollback and finish packing and static checks;
- Use the runner selected during initialization for `launch --app codex --port <port> --restart-existing`, then wait for the loopback listener and at least one page target before treating the restart as successful;
- Install the rebuilt package only after the listener is ready, then apply the newly installed package with `--no-launch` on the same port. A successful launch alone does not prove that the new package is active;
- Re-run runtime mode, overflow, requirement, and source-versus-installed hash checks after the restart. Record the listener/PID evidence, active theme id and version, renderer mode classes or computed color scheme, a targeted screenshot of the changed surface, and the rollback path;
- A sandbox loopback failure is not proof that the host renderer is down. Confirm the host listener or process arguments, then run probe, apply, and verify from a context that can reach host loopback;
- For native hover-only task actions such as pin and archive, verify the live default, hover, and focus-visible states. Static CSS, package inspection, and one screenshot are insufficient by themselves. Confirm that default action-container opacity is `0` and hover or focus-visible opacity is `1`, using live computed styles or equivalent pointer and keyboard evidence.
- For a queued or follow-up preview, capture live evidence only while that transient state is actually present. Compare the wrapper and first rendered child rectangles and computed line heights; confirm that the first rendered child does not exceed the single-line wrapper height, ordinary conversation prose keeps its intended line height, and composer geometry and overflow remain unchanged.
- If the queued state is consumed before capture, report that the visual state was not recaptured. Do not manufacture a queued item or substitute an earlier or unrelated screenshot as fresh acceptance evidence; an archived DOM snapshot may support diagnosis but not current visual acceptance.
- A prompt that has already become the current task is not queued-preview evidence. To reproduce the native queue, capture a second prompt sent while another task is still processing; do not substitute a normal Composer snapshot.
- For nested Composer frames, verify that `.composer-surface-chrome` remains the single painted shell and that the nested editor has no independent border, radius, background, or shadow. Record the computed styles for both layers and confirm that focus remains visible without a geometry shift.
- For a queued-preview surface, confirm that the full-width sticky host remains transparent, borderless, and shadowless while only the measured compact child receives the theme surface. Recheck the normal Composer rectangle and overflow after the queued item is consumed.

For a QQ2007-level full skin, add route-level acceptance for every ledger entry in `full-skin-coverage.md`. Check internal headers, bodies, controls, transient states, and page states; a themed shell does not pass an unthemed body. Verify semantic colors and inspect broad selectors for DnD live regions, resize handles, and native input leakage.

For embedded search and command fields, record live computed border, background, outline, and shadow for both the control and its focus-within parent. Confirm the default control is integrated rather than independently boxed, focus causes no size shift, duplicate rings are absent, and the forced-colors keyboard focus remains visible.

For output/summary panels, verify full internal surface coverage, an independent View All icon, fixed single-icon slots, and a content-width compound status slot with no overlap. Toggle each affected section and confirm the same semantic icon and alignment in expanded and collapsed states.

When reporting “how much changed,” freeze a baseline and count source changes, generated assets, package artifacts, and evidence artifacts separately. Distinguish changed, added, and deleted files; do not turn a dirty worktree or generated evidence directory into an unsupported UI-coverage count. Report contract counts and route/surface coverage independently from file counts.

Prefer the smallest live evidence set that proves the changed behavior. Do not use a broad UI tour when one targeted screenshot plus DOM rectangles and computed styles proves an asset-only or single-component repair. Full-route work still requires one targeted capture per changed route or state family.

Do not restart Codex or publish a theme without separate explicit approval.
