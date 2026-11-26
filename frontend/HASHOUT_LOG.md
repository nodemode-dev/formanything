# HASHOUT_LOG · frontend · FormAnything

Living log for the window: the shell, the shared styles, the engine client, the build files and the panes. Source files stay comment-free; what they would have said lives here. Newest entry first.

Current build version: v0.1.0

---

## Package and pinned versions · 0.1.0 (package.json, package-lock.json)

The window depends on three runtime packages and three build packages, each pinned to the exact version form.ext 0.11.0 uses: `@fontsource/inter` 5.3.0 and `@fontsource/jetbrains-mono` 5.3.0 (OFL-1.1, the family's two faces), `@tauri-apps/api` 2.11.1 (MIT or Apache-2.0, only for the desktop shell's ready call), and for building `vite` 8.3.5 (MIT), `typescript` 7.0.2 (Apache-2.0) and `@tauri-apps/cli` 2.11.4 (MIT or Apache-2.0). form.ext's editor, terminal and test packages are left out: there is no editor in this app, the dock arrives in Phase 4 and no tests are written. `npm install` resolved 22 packages; the lock file is committed so every machine gets the same tree. Among Vite's transitive packages the CSS minifier's platform builds are MPL-2.0, used unedited as in every family app.
