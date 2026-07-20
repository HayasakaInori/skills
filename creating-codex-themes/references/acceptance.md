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
- When either warning appears, inspect and correct the live Codex renderer mode before editing theme colors. The screenshot remains invalid until the renderer matches the requested mode. If the collision remains after the modes match, then repair it as a real theme defect and recapture the screenshot;
- An ordinary manual restart does not prove that Codex exposes CDP. `codedrobe probe` does not launch the app. If Codex runs without the selected loopback port, ask immediately before using `codedrobe launch --app codex --port <port> --restart-existing`;
- A sandbox loopback failure is not proof that the host renderer is down. Confirm the host listener or process arguments, then run probe, apply, and verify from a context that can reach host loopback;
- For native hover-only task actions such as pin and archive, verify the live default, hover, and focus-visible states. Static CSS, package inspection, and one screenshot are insufficient by themselves. Confirm that default action-container opacity is `0` and hover or focus-visible opacity is `1`, using live computed styles or equivalent pointer and keyboard evidence.

Do not restart Codex or publish a theme without separate explicit approval.
