# HASHOUT_LOG · src-tauri · FormAnything

Living log for the desktop shell (Tauri 2). Source files stay comment-free; what they would have said lives here, newest entry first.

Current build version: v0.1.0

---

## The crate and its build step · 0.1.0 (Cargo.toml, build.rs)

The crate is `formanything` 0.1.0, GPL-3.0-only, with the same dependencies as form.ext 0.11.0's shell: Tauri 2 with `devtools` and `macos-private-api` (the transparent splash needs it; it matters only for the Mac App Store), the shell, dialog and single-instance plugins, `regex` (reading the engine's two start-up lines), `serde_json`, `windows-sys` on Windows (the job object that ends the engine with the shell) and `objc2` with `objc2-app-kit` on macOS (splash corners, the hidden first frame, the traffic lights). The release profile is form.ext's: one codegen unit, LTO, size-optimised, abort on panic, symbols kept for crash reports.

The code lives in a library target, `formanything_lib`, and `main.rs` only calls its `run()`, as Tauri 2's own layout does; the library is `rlib` only, since there is no mobile build. `build.rs` declares the three app commands (`app_ready`, `engine_url`, `set_window_title`) so Tauri generates their `allow-*` permissions, which `capabilities/default.json` grants.

No `Cargo.lock` is written by hand; the first `cargo` run that resolves the graph makes it, and it is committed then. No `rust-toolchain.toml`, since form.ext has none; stable Rust at or above `rust-version` builds it.
