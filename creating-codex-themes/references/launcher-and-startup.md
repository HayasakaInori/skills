# Optional Codex theme launcher

Treat a launcher as an optional local artifact, not part of the `.codedrobe-theme` package. Build it only when the user asks for reusable startup, automatic reapplication, a double-clickable helper, or a Dock app. Do not make launcher creation a requirement for an ordinary verified theme.

## Script contract

Resolve one CodeDrobe Core runner and version for the entire invocation. Accept an absolute `.codedrobe-theme` path, an explicit valid loopback CDP port, a one-shot mode, and help. Validate every argument and run `theme inspect` before any Codex control.

Use this lifecycle: inspect -> probe and detect -> launch if stopped or explicitly authorized restart -> wait -> apply with `--no-launch` -> verify -> optional foreground watch.

- If a compatible renderer is ready, do not launch or restart Codex.
- If Codex is stopped, launch it on the selected port and wait for both a loopback listener and a page target.
- If Codex is running without usable CDP, ask immediately before `--restart-existing`; default to no and leave Codex unchanged when consent is absent or declined.
- Apply and watch with `--no-launch` so later stages cannot introduce an implicit restart.
- Keep one injector owner. Never start Dream Skin or another watcher beside the CodeDrobe launcher.
- Print the selected package, port, lifecycle stage, and watcher state, but do not print theme contents or user data.

Use a foreground watcher by default only when the user wants continuous reapplication. Provide a one-shot mode that exits after apply and verify. Explain that stopping the watcher does not necessarily remove an already injected style; use the normal restore path when removal is requested.

## macOS Dock app

When the user requests a Dock-friendly launcher, build a standalone `.app` under a writable staging directory first. The app must bundle the exact verified launcher copy and an `.icns` converted from an already accepted theme icon. Its entrypoint may open the bundled command in Terminal so restart confirmation and watcher lifetime stay visible.

After offline validation, install only to a user-owned application directory such as `~/Applications` with explicit authority. Do not edit Dock preferences automatically. Ask the user to drag the installed app into the Dock; Dock pinning is separate from installing the app.

Do not modify, patch, replace, or re-sign `Codex.app`, `app.asar`, or Codex configuration to create the launcher.

## Verification

Test the launcher with an injectable fake CodeDrobe executable before any live use. Cover ready renderer, stopped Codex, restart declined, restart accepted exactly once, one-shot mode, watcher mode, and invalid input before Core invocation.

Validate shell syntax, executable modes, plist metadata, icon representations, and byte equality between the staged launcher and the bundled copy. Exercise the `.app` entrypoint with a fake `open` command; do not open the real app, start Codex, restart Codex, apply a theme, or edit the Dock during build verification unless the user separately authorizes those live actions.
