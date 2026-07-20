# Environment

Use the Codex desktop app. The bundled initializer is POSIX `sh` and is currently validated on macOS; do not claim Windows validation without a separate run.

Require:

- `Git` for the theme project and read-only reference repositories;
- `Node.js` with npm/npx;
- the `codedrobe-theme` Skill from `CodeDrobe/skills`;
- CodeDrobe Core through a global `codedrobe` command or `npx --yes @codedrobe/core@latest`;
- network access for first-time installation, fictional-work or professional-term research, and asset search.

Use `imagegen` only for approved image generation or missing-only Img2Img icon fallback. It is not required for a CSS-only theme.

Run `scripts/init-theme-workspace.sh` with an absolute project path and lowercase hyphenated slug. The script records the selected Core runner and version, creates the Codex-only starter, and clones `CodeDrobe/skills` plus `Backtthefuture/qq2007theme` as read-only structural references. Do not copy their branded media into a new theme unless usage rights and the approved brief permit it.

The default Codex CDP port is normally `9335`, but use the detected or explicitly selected port consistently. A normal app restart does not add the debugging port. `codedrobe probe` only inspects an existing renderer. If Codex is already running without CDP, request restart authority immediately before using CodeDrobe's `--restart-existing` flow.

When a sandboxed command cannot reach `127.0.0.1`, do not infer that the host port is absent. Check the host listener or process arguments and repeat probe, apply, and verify from a host-loopback-capable context.
