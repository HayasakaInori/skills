# Dream Skin image-first route

Use this route only when the visual goal is deliberately image-led: “花里胡哨”、整窗氛围、静态装饰、壁纸优先或快速切换多套图片。 The stable route remains `$codedrobe-theme`.

## Source and install boundary

- Official source: `https://github.com/Fei-Away/Codex-Dream-Skin.git` at commit `e776fa6d5361a2bdd5c1614674397681e7b00874`; use a local `Codex-Dream-Skin` checkout under the workspace's reference directory.
- If the checkout is missing, clone the official repository and check out that commit before reading or running its macOS scripts. Do not follow an unpinned default branch for a reproducible run.
- Review the source repository's `macos/SKILL.md`, `macos/README.md`, and the scripts before installation.
- Install with `macos/scripts/install-dream-skin-macos.sh --no-launch` only after confirming the current Codex process is closed. The installer writes `~/.codex/codex-dream-skin-studio`, preserves a config backup, and may create Desktop launchers.
- If Codex is running, stop before installation and ask for explicit close/restart authorization. Never force-close it silently.
- Record the installed Dream Skin version, source commit, CDP port, engine path, theme library path, state path, and backup path.

## Authoring boundary

- Use a UI-free 16:9 wallpaper; never import a full-window screenshot containing Codex chrome, sidebar, cards, buttons, composer, readable text, or watermark.
- Keep native Codex navigation, project controls, task content, composer, menus, scrolling, focus, and hit targets. Decorative layers use `pointer-events: none`.
- Use Dream Skin's image metadata for `appearance`, `focusX`, `focusY`, `safeArea`, and `taskMode`. `appearance: auto` is a valid Dream Skin default and follows native Codex or system appearance rather than artwork brightness. When this workflow already recorded an explicit light or dark request, write that explicit value; use `auto` only when the user asks to follow the host or approves it.
- Scheduled tasks and Plugins at maximum 20% image visibility, independent Pull Requests/Sites visibility, and “100% removes a fading overlay” are personal CodeDrobe-theme conventions, not a Dream Skin engine guarantee. Dream Skin exposes `taskMode` values `auto`, `ambient`, `banner`, and `off`; do not claim per-route percentage controls unless current source and live evidence prove a custom implementation.

## Runtime and acceptance

- Do not run a CodeDrobe watcher or another Dream Skin injector at the same time. Stop and verify ownership before switching routes.
- Dream Skin defaults to port `9341`; do not silently substitute CodeDrobe's usual `9335`. Reuse the saved Dream Skin port or one explicitly approved port consistently.
- Use `customize-theme-macos.sh` or `load-image-theme-macos.sh` to stage a source image, `switch-theme-macos.sh` to select a stored theme, `start-dream-skin-macos.sh` to apply, and `verify-dream-skin-macos.sh` to capture live evidence. When restart authority is absent, stage with `--no-apply` and stop before application.
- A normal switch/load first attempts a verified hot reapply. If hot reapply fails, the current scripts take a cold path through `start-dream-skin-macos.sh --restart-existing`. Check the saved loopback endpoint before invoking that path; if Codex is running and restart was not explicitly authorized, do not let the helper choose the cold path.
- Verify home and a normal task, native sidebar and composer, no horizontal overflow, non-interactive decoration, correct live mode, and the selected image safe area.
- Restore with `restore-dream-skin-macos.sh` using the recorded state. Do not pass `--restart-codex` without explicit authorization.
- Dream Skin produces a local theme library/state rather than a `.codedrobe-theme` package by default. Report that artifact boundary honestly; do not claim CodeDrobe package hashes for a Dream Skin-only run.
