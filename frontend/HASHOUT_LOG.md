# HASHOUT_LOG · frontend · FormAnything

Living log for the window: the shell, the shared styles, the engine client, the build files and the panes. Source files stay comment-free; what they would have said lives here. Newest entry first.

Current build version: v0.1.0

---

## Ports, proxy and the compiler · 0.1.0 (vite.config.ts, tsconfig.json)

The window serves on 5650 and previews on 5651, both with `host: false` (loopback only) and `strictPort`, so a busy port fails loudly instead of moving the window somewhere the engine and the desktop shell do not expect. `/api` is proxied, WebSocket included, to the engine on `127.0.0.1:8650`, so in the browser the window calls the engine on its own origin, exactly as the packaged app does when the engine serves the built window (form.ext's arrangement). `FORMANYTHING_ENGINE_PORT` moves the proxy target when a second engine runs on another port; nothing else reads it. TypeScript is strict with unused locals, unused parameters and missing returns as errors; `vite.config.ts` is outside the checked set because it reads `process.env` and the window carries no Node types.

---

## Package and pinned versions · 0.1.0 (package.json, package-lock.json)

The window depends on three runtime packages and three build packages, each pinned to the exact version form.ext 0.11.0 uses: `@fontsource/inter` 5.3.0 and `@fontsource/jetbrains-mono` 5.3.0 (OFL-1.1, the family's two faces), `@tauri-apps/api` 2.11.1 (MIT or Apache-2.0, only for the desktop shell's ready call), and for building `vite` 8.3.5 (MIT), `typescript` 7.0.2 (Apache-2.0) and `@tauri-apps/cli` 2.11.4 (MIT or Apache-2.0). form.ext's editor, terminal and test packages are left out: there is no editor in this app, the dock arrives in Phase 4 and no tests are written. `npm install` resolved 22 packages; the lock file is committed so every machine gets the same tree. Among Vite's transitive packages the CSS minifier's platform builds are MPL-2.0, used unedited as in every family app.
