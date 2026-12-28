# Environment

Use the Codex desktop app. The bundled initializer is POSIX `sh` and is currently validated on macOS; do not claim Windows validation without a separate run.

Require:

- `Git` for the theme project and read-only reference repositories;
- `Node.js` with npm/npx;
- the `codedrobe-theme` Skill from `CodeDrobe/skills` commit `b3f3a9561ee068a4dcee64a6cbf5fece2252fcf4`;
- CodeDrobe Core through a global `codedrobe` command or `npx --yes @codedrobe/core@0.6.1`;
- Dream Skin route source checkout (`Codex-Dream-Skin`), pinned to `e776fa6d5361a2bdd5c1614674397681e7b00874`, with the macOS engine installed at `~/.codex/codex-dream-skin-studio` only after the user authorizes closing a running Codex for its installer;
- network access for first-time installation, fictional-work or professional-term research, and asset search.

Resolve one Core runner per theme run and use it consistently. If the bare
`codedrobe` command is unavailable, use
`npx --yes @codedrobe/core@0.6.1` for initialization checks, launch, pack,
inspect, probe, apply, verify, snapshots, and restore; do not switch between an
unverified global binary and the pinned runner midway through acceptance.

Use `imagegen` only for approved image generation or missing-only Img2Img icon fallback. It is not required for a CSS-only theme.

Dream Skin is an alternate image-first runtime, not a replacement for the stable `codedrobe-theme` sub-skill. Read `references/dream-skin-route.md` and the cloned repository's `macos/SKILL.md` before using it.

Run `scripts/init-theme-workspace.sh` with an absolute project path and lowercase hyphenated slug. The script records the selected Core runner and version, creates the Codex-only starter, and checks out `CodeDrobe/skills` at `b3f3a9561ee068a4dcee64a6cbf5fece2252fcf4` plus `Backtthefuture/qq2007theme` at `bda2ce35528bbad428ac2c660d85c7beabf41c00` as detached, read-only structural references. Neither repository is bundled here, and both currently lack a declared upstream LICENSE. Do not copy their code or branded media into a new theme unless the applicable rights and approved brief permit it.

The default Codex CDP port is normally `9335`, but use the detected or explicitly selected port consistently. A normal app restart does not add the debugging port. `codedrobe probe` only inspects an existing renderer. If Codex is already running without CDP, request restart authority immediately before using CodeDrobe's `--restart-existing` flow.

When a sandboxed command cannot reach `127.0.0.1`, do not infer that the host port is absent. Check the host listener or process arguments and repeat probe, apply, and verify from a host-loopback-capable context.
