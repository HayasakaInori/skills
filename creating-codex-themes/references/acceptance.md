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
- source and installed package hashes match.
- selected mode matches the manifest base theme, CSS, assets, tests, screenshots, package, and installed copy;
- Before each acceptance screenshot, prove that the live Codex renderer is currently using the requested mode. Record both the manifest `baseTheme.mode` and live renderer evidence;
- A dark-theme screenshot captured while Codex is in light mode is invalid, and vice versa. Never reuse, rename, or relabel an opposite-mode screenshot;
- Treat light text or icons disappearing into Codex's light host backgrounds and controls while testing a dark theme as a mode-mismatch warning first, not automatically as a dark-theme color defect;
- Apply the inverse warning to a light theme tested while Codex is still dark: dark text or icons can disappear into dark host backgrounds and controls;
- When either warning appears, inspect and correct the live Codex renderer mode before editing theme colors. The screenshot remains invalid until the renderer matches the requested mode. If the collision remains after the modes match, then repair it as a real theme defect and recapture the screenshot.

Do not restart Codex or publish a theme without separate explicit approval.
