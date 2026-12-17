# Desktop shell

The desktop shell is a Tauri 2 program in Rust. It shows a splash, starts the frozen engine as a sidecar, opens the window on the engine's address, and adds what a browser cannot: the macOS menu bar, FormAnything's own title bar on Windows and Linux, the Linux applications-menu entry, the interface size before the first paint, and ending the engine with the shell. The work is all in the engine and the window.

## Layout

| Path | What lives there |
| --- | --- |
| `src-tauri/src/main.rs`, `src-tauri/src/lib.rs` | the entry, engine start and stop, the main window, exit |
| `src-tauri/src/engine_start.rs` | waiting for the engine, failures, the error dialog's text, the engine log's path |
| `src-tauri/src/packaged.rs` | where the engine is in an installed app; the installed program's `cli` and `mcp` |
| `src-tauri/src/reveal.rs` | the splash and showing the window when it is ready |
| `src-tauri/src/titlebar.rs` | the own title bar on Windows and Linux, and Linux's "Use the desktop's titlebar" |
| `src-tauri/src/traffic_lights.rs` | the macOS window buttons in the title row |
| `src-tauri/src/ui_scale.rs` | the interface size, applied before the window paints |
| `src-tauri/src/desktop_entry.rs` | the Linux AppImage's applications-menu entry |
| `src-tauri/src/system_wayland.rs` | the system Wayland library on Linux, when it fits |
| `src-tauri/src/win_job.rs` | the Windows job object that ends the engine with the shell |
| `src-tauri/tauri.conf.json` | name, version, identifier, the splash window, the sidecar, the bundle |
| `src-tauri/capabilities/` | the window's permissions for the engine's and the Vite window's origins |
| `src-tauri/build.rs` | the app commands and their generated permissions |
| `src-tauri/entitlements.plist` | hardened-runtime exceptions for the frozen engine on macOS |
| `src-tauri/binaries/` | where the freeze step writes the engine sidecar (the file itself is not committed) |
| `setup/freeze_backend`, `setup/desktop_build`, `setup/desktop_dev` | freezing the engine with PyInstaller, the release build, and the desktop window from source |

## How it works

`./build_app` (or `./formanything desktop build`) builds the window, freezes the engine with the kit, the skill packs and the manual inside it, and runs `tauri build`. At start the shell shows the splash, starts the sidecar on the port it had last time (so the window's stored state, keyed by origin, carries over), waits for it, and opens the window on the engine. A second start on the same data folder hands over to the running copy and exits; a start with another `FORMANYTHING_HOME` opens its own window and engine. When the engine cannot start (a data folder that cannot be written, one another copy holds, or the engine missing), a dialog says what to do.

On macOS the menus are the Mac's own, built from the window's menu list; the in-window menu row is never shown. On Windows and Linux the window draws the title bar, with the menus, the project's name and the window buttons.

## The contract

1. The shell holds no state; it starts, shows and stops. New behaviour belongs in the engine or the window.
2. A new app command is added to `build.rs` and the capability file as well as to the code, or the window's call is refused.
3. The engine always ends with the shell, on every system (the job object on Windows).
4. Source files carry no comments; the reasoning is in `src-tauri/HASHOUT_LOG.md`.

## Gotchas

- Only the Linux desktop build has been made and run. Nothing was run on macOS or Windows, and the Linux packages are unsigned until formcompiler signs a release.
- A first desktop build on a computer with no earlier Rust output takes long (about 44 minutes was measured for v0.7.0 on Linux).
- `cargo check --locked` in CI refuses a `Cargo.lock` that disagrees with `Cargo.toml`, so the release bump moves both.

## Related

[[Architecture]] · [[Manual-Building]] · [[Releasing]]
