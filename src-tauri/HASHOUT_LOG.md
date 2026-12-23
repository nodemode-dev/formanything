# HASHOUT_LOG · src-tauri · FormAnything

Living log for the desktop shell (Tauri 2). Source files stay comment-free; what they would have said lives here, newest entry first.

Current build version: v0.14.1

## Map

```
src-tauri/
├── Cargo.toml            the formanything crate, formanything_lib, Tauri 2 and its plugins
├── Cargo.lock            the resolved graph, as cargo wrote it
├── build.rs              the three app commands and their generated permissions
├── tauri.conf.json       name, version, identifier, the splash window, the sidecar, bundle
├── entitlements.plist    hardened runtime exceptions for the frozen engine
├── capabilities/         default.json: the engine's and the Vite window's origins
├── binaries/             the frozen engine sidecar is written here by the freeze step
└── src/
    ├── main.rs           calls formanything_lib::run()
    ├── lib.rs            engine start and stop, the main window, exit
    ├── engine_start.rs   waits, failures, the error dialog's text, the engine log's path
    ├── packaged.rs       where the engine is; `formanything cli` and `mcp`
    ├── reveal.rs         splash minimum, bar finish, fallback, rounded splash
    ├── traffic_lights.rs macOS lights in the 38 px row, set_window_title
    ├── window_store.rs   the copy of the page's local storage, put back on a new port
    └── win_job.rs        the Windows job object that ends the engine with the shell
```

Icons: the owner's, in `icons/` since 0.4.0. The first desktop build, its times and its bundles: `#first-build`.

---

## run mcp from the packaged app, the engine's folder on Windows, a copy of the window's memory · 0.14.0 (src/packaged.rs, src/window_store.rs, src/lib.rs, build.rs, capabilities/default.json, tauri.windows.conf.json)

`packaged.rs` hands `run mcp` and `--mcp` to the engine beside `mcp` and `cli`; `run` alone is not handed on, so a later word stays free.

`tauri.windows.conf.json` packs `binaries/formanything-engine-files` beside the engine's program: on Windows the engine is one folder, not one file that unpacks itself at each start.

`window_store.rs` copies the page's local storage to `window-store.json` in the config folder and puts it back before any script. Local storage belongs to one port; the engine's port can change when another program holds it, and the theme, panel sizes and the dock tour's flag were then lost. The window key is never in local storage.

---

## FormAnything's own titlebar on Linux and Windows, the desktop's as a Linux setting · 0.13.0 (src/titlebar.rs, src/lib.rs, build.rs, capabilities/default.json)

The family's menus and titlebar contract (C4, from discussion #43): on Linux and Windows the main window has no decorations and the window draws one row with the icon, the menus, the centred title and its own minimise, maximise or restore and close; macOS keeps its traffic lights and the global menu bar and never draws menus in the window. The decision is made before the window is built, because changing decorations after the first paint on some Linux compositors resizes the window under the person: `titlebar::decorated()` is true on macOS (the overlay style of 0.12.2 is unchanged) and on Linux when the person chose the desktop's titlebar, and false otherwise.

The Linux choice is `titlebar.json` (`{"desktop": true|false}`) in FormAnything's data folder, found with the same `engine_start::data_folder` the error message uses, so `FORMANYTHING_HOME` moves it too. It is the shell's file, not the engine's settings, because it is read before the engine starts. `titlebar_set` writes it and calls `set_decorations` on the running window, so the switch counts at once; on Windows and macOS it changes nothing and says so. The shell tells the page which titlebar it has with `window.__FORMANYTHING_TITLEBAR` (`own`, `desktop` or `mac`) in an initialization script, so the page's first paint already has the right row. The capability adds resize dragging (the page's edges), `is_maximized` (the maximise or restore glyph) and the two commands.

---

## Interface size is kept by the shell and applied as page zoom · 0.11.0 (src/ui_scale.rs, src/lib.rs, build.rs, capabilities/default.json)

`ui_scale.rs` is the family's file, unchanged: `ui-scale.json` in the app config folder holds the scale (0.5 to 2), `ui_scale_set` writes it and zooms every web view, `ui_scale_get` reads it, and `apply` zooms a web view to it. The main window's existing `on_page_load` handler calls `ui_scale::apply` first on every load, so the size is right before the first frame and after a reload. The two commands are in `build.rs` and allowed in the capability with `core:webview:allow-set-webview-zoom`. Page zoom keeps text sharp and lets the system's own display scaling apply. The minimum window size (960 by 620) does not yet follow the scale, as in the rest of the family.

---

## The AppImage adds itself to the applications menu · 0.11.0 (src/desktop_entry.rs, src/lib.rs, build.rs, capabilities/default.json, Cargo.toml)

`desktop_entry.rs` is the family's file, unchanged. On Linux, `setup` calls `desktop_entry::sync` with FormAnything's `Spec` (id `ai.nodemode.formanything`, the catalogue line as the comment, categories `Development;IDE;`): when the shell runs as an AppImage it writes `~/.local/share/applications/ai.nodemode.formanything.desktop` with `Exec` and `TryExec` at the AppImage, the hicolor icons copied out of it and `StartupWMClass`, rewrites the entry when the AppImage moves, and does nothing when the file `desktop-entry-off` is in the config folder. `desktop_entry_status` and `desktop_entry_set(on)` are commands, listed in `build.rs` and allowed in the capability; on macOS and Windows they are stand-ins that answer outcome `none`. The `DesktopEntry` state is managed only on Linux. `serde` with `derive` becomes a direct dependency for the file's `Serialize` types; the lock file gains only that line. deb and rpm get their entry from the package, as before.

---

## The AppImage starts with the system's Wayland libraries · 0.11.0 (src/system_wayland.rs, src/lib.rs)

On newer Mesa (Arch, CachyOS, Fedora) the AppImage stopped at start with "Could not create default EGL display: EGL_BAD_PARAMETER": the libwayland copies it carries do not match the system's EGL. `system_wayland.rs` is FormVis 2.10.1's file with the variable and the message prefix renamed: when `APPDIR` is set and the AppImage carries libwayland, the shell starts itself again once with the system's libwayland-client, -cursor, -egl and -server in `LD_PRELOAD`, and the engine sidecar inherits it. `FORMANYTHING_BUNDLED_WAYLAND=1` keeps the AppImage's own copies. It runs first in `run()` after `packaged::command_line()`, which answers a command-line call and exits before any window exists. deb, rpm and Flatpak are not affected. Checked with `cargo check` on Linux.

---

## The Windows installer stops a running engine first · 0.11.0 (windows/hooks.nsh, tauri.conf.json)

The engine is the sidecar `binaries/formanything-engine` (`bundle.externalBin`), so on Windows it is `formanything-engine.exe` beside the app. Installing over a running FormAnything, or uninstalling it, stopped at "Error opening file for writing" on that file. `windows/hooks.nsh` runs `taskkill /F /T /IM formanything-engine.exe` in `NSIS_HOOK_PREINSTALL` and `NSIS_HOOK_PREUNINSTALL`, pops its answer and waits 800 ms; `bundle.windows.nsis.installerHooks` names it. The engine's own lock already ends a leftover engine whose shell has gone (`backend/app/services/startup.py`: `WaitForSingleObject`, `born`, `shell` and `shellBorn`, `taskkill /T /F`, the Windows shell watch), so nothing changed there.

---

## formcompiler's Linux sequence on a cold Rust folder, for 0.7.0 · 0.7.0 (all of src-tauri)

Run on 27 November 2026 (US Eastern) on the same machine (2 processors shared with about fifteen other jobs, Rust 1.97.0, Node 22.23.5, Python 3.13.18), from a `git archive` of the branch's head into a scratch folder, by formcompiler's own `scripts/run_build.py --os linux --cli formanything --install-args=--lite` with this app's `tauri_config`, `FORMCOMPILER_UPDATER_TAURI=false` and `APPIMAGE_EXTRACT_AND_RUN=1`, unsigned, with `FORMANYTHING_CARGO_TARGET` on a Rust folder that had never been built in, under the machine's cargo lock. It passed in 2636 s for the three commands, of which the shell's release compile was 40 min 54 s from nothing. `Cargo.lock` came out byte for byte the same.

Measured: `FormAnything_0.6.0_amd64.deb` 32,164,662 bytes (39,532,317 unpacked), `FormAnything-0.6.0-1.x86_64.rpm` 39,540,793, `FormAnything_0.6.0_amd64.AppImage` 110,799,352, the shell 11,350,008, the frozen engine 28,081,976. The `.deb` depends on `libwebkit2gtk-4.1-0` and `libgtk-3-0`; the `.rpm` holds the licence in `/usr/share/licenses/form-anything/` and the notices in `/usr/share/doc/form-anything/`.

Seen in the `.deb` unpacked with `dpkg -x` and started under Xvfb (screenshots read): the splash with the owner's mark, then Home with the engine's address in the status bar; `GET /api/health` with `frozen: true`; Docs with the manual built into the engine; the dock with all four head buttons, a shell tab whose environment had no tab token, and Codex, Cursor and Antigravity tabs each starting the real program; closing the window (the window manager's close message) ended the engine and every tab's program, emptied `AgentTokens/` and gave back the lent entries. The AppImage reached Home and closed the same way. Each start that fails ended in a dialog with a sentence and exit code 1: no engine beside the shell, a data folder that cannot be made, and a data folder held by another engine. The engine started on its own, which opens the app beside it, gave an app that failed with code 255; fixed in `../backend/HASHOUT_LOG.md` and seen working with the engine frozen again.

---

## formcompiler's Linux sequence, run from a fresh clone for 0.6.0 · 0.6.0 (all of src-tauri)

Run on 27 November 2026 on Ubuntu 24.04 (2 processors shared with about a dozen other jobs, Rust 1.97.0, WebKitGTK 2.52.6, Node 22, Python 3.13.18 from the path), each time from a fresh `git clone` of the working branch into a scratch folder, by formcompiler's own `scripts/run_build.py --os=linux --cli=formanything --install-args=--lite --extra-config=<this app's tauri_config>` with `FORMCOMPILER_UPDATER_TAURI=false` and `APPIMAGE_EXTRACT_AND_RUN=1`, as `desktop-release.yml` calls it: it merged the config into `src-tauri/tauri.linux.conf.json` (and the kit template's, `../setup/HASHOUT_LOG.md`), then ran `./formanything install --lite`, `./formanything install-desktop` and `./formanything desktop build --config <file>`, unsigned, with the shared Rust folder (`FORMANYTHING_CARGO_TARGET`) under the machine's cargo lock. Nothing was installed on the system: the `.deb` was unpacked with `dpkg -x` and started under Xvfb.

The first run, on the branch as 0.5.0 left it with the Tauri pins of that release, passed: 572 s for the three commands (the shell's release compile 4 min 49 s), `FormAnything_0.5.0_amd64.deb` 31,879,376 bytes, `FormAnything-0.5.0-1.x86_64.rpm` 39,246,481, `FormAnything_0.5.0_amd64.AppImage` 110,488,056; linuxdeploy was fetched again into `~/.cache/tauri`. The window, the dock's shell tab, the Docs pane with the manual from the frozen engine, `GET /api/health` (`frozen: true`) and closing the window with no process left all worked; what the run and the reading around it found is fixed in this version's other entries here and in `../setup/HASHOUT_LOG.md` and `../backend/HASHOUT_LOG.md`. The last run, with those fixes and the engine's port memory (`../backend/HASHOUT_LOG.md`; its probe's one line for TIME_WAIT came after the run and was checked by freezing that engine into the unpacked package), passed in 247 s (the shell's compile 1 min 42 s): `.deb` 32,144,248 bytes, `.rpm` 39,521,585, AppImage 110,766,584, the shell binary 11.3 MB; the freeze's self-check reported the kit, the window, the manual, the terminal and the skill packs, and the frozen kit holds no `tauri.linux.conf.json`. Not done: a link clicked in the window, because no outward link is reachable in the window without a made app running from the Build pane; the shell's link handling is unchanged since the 0.5.0 check (`#links`), and the stand-in `xdg-open` recorded nothing.

---

## macOS and Windows, read against formcompiler and the family before the first formai-build · 0.6.0 (tauri.conf.json, capabilities/, entitlements.plist, icons/, ../apps/formanything.json, ../setup/) {#owner-runs}

Read only: nothing here was built or run on macOS or Windows. Compared with formcompiler's `release.yml`, `desktop-release.yml`, `run_build.py`, `tauri_config.py`, `plan.py`, `stage.py`, `windows_signing.py` and `windows_start_check.py`, and with form.ext, FormVis and FormCAD.

Same as the family, or different for a reason: the bundle identifier `ai.nodemode.formanything` is the catalogue's; the two hardened runtime exceptions in `entitlements.plist` are the family's pair and there are no `Info.plist` additions, as in all three; the five icon files are the family's set, `icon.icns` holds the same eight entries as FormVis's and FormCAD's and `icon.ico` seven sizes from 16 to 256 px; `minimumSystemVersion` is 14.0 (the owner's answer, FormVis and FormCAD; form.ext keeps 13.0) and Windows has none; there are no NSIS, WiX or DMG settings, as in FormCAD; `digestAlgorithm` and `timestampUrl` are form.ext's and FormVis's, and formcompiler adds the thumbprint or `signCommand` itself; there is no updater plugin and no public key, `createUpdaterArtifacts` is false and the registry's `updater.tauri` is false, so formcompiler adds no updater settings; the content security policy and the narrowed `shell` open scope are stricter than the family's by the 0.5.0 decision (`#links`). There is no `beforeBuildCommand` and no `resources`: in `contract` mode formcompiler runs `./formanything install --lite`, `install-desktop` and `desktop build --config <file>`, the launcher builds the window and freezes the engine, and the window, manual, kit and skill packs travel inside the one-file engine. The sidecar is `binaries/formanything-engine` and the freeze names it with `rustc`'s host triple; formcompiler builds each of the four platforms natively (`macos-latest`, `macos-15-intel`, `ubuntu-22.04`, `windows-latest`) with no `--target`, so the host triple is the target triple; only `macos-universal` and `windows-x86`, which this entry does not list, would need another name. On Windows the build runs in Git Bash (`windows_shell` bash, as FormCAD): `fa_python` finds setup-python's `python`, the freeze turns paths into Windows form with `cygpath -w` and uses `;` in `--add-data`, and the `.bat` twins are only for `windows_shell` cmd. `apps/formanything.json` passes formcompiler's own `registry.validate` with no problem and has FormCAD's shape. formcompiler's start check on Windows treats `formanything-engine.exe` as a helper by its `-engine` name; started alone it opens the app beside it, which the check counts as passing. Two faults this reading found are fixed in their own entries: the kit carried formcompiler's per-system Tauri file (`../setup/HASHOUT_LOG.md`), the engine lacked the skill packs, and the freeze did not name the terminal's module, which on Windows has binaries import analysis does not follow.

Cannot tell from here, the short list for the owner's first Mac and Windows runs, most likely first:

1. The shell's first compile on macOS and Windows. `traffic_lights.rs` (objc2 0.6, objc2-app-kit 0.3) and `win_job.rs` (windows-sys 0.61) have never been compiled; `ci.yml` checks the shell on Linux only.
2. macOS: the one-file engine inside the hardened, ad hoc signed app. `codesign -d --entitlements - FormAnything.app/Contents/MacOS/formanything-engine` should show the two exceptions, and the app should get past the splash; form.ext ships the same arrangement, FormVis signs each Mach-O of its engine itself.
3. macOS: which Python froze the engine. `fa_python` now takes setup-python's `pythonLocation` before any newer `python3.x` on the path (a Homebrew build for a newer macOS than 14 would otherwise be taken); the freeze's self-check line in the build log should say Python 3.12.
4. Windows: the windowed (`--noconsole`) engine's two lines reach the shell through its pipe; if not, the start ends in the 90 s wait dialog. The artifact `start-check-formanything-windows-x64` shows it.
5. Both: `formanything-engine` started on its own (formcompiler's Windows start check starts it so, and a person may double-click it) opens the app, and the app reaches Home rather than "its engine stopped with code 255". Before 0.7.0 the one-file bootloader's `_PYI_` variables went with it and the app's engine looked for Python in a removed folder; seen and fixed on Linux only.
6. Windows: a shell tab opens in the dock, which proves pywinpty and its ConPTY helpers were collected.
7. Windows: `formanything.exe cli --version` in a terminal prints its line; the shell is a Windows-subsystem program that hands the command to the engine.
8. Windows: the Git Bash steps (the venv's `activate`, npm's `tauri` shim); if `install` or `desktop build` fails there, `windows_shell` cmd runs `formanything.bat` instead (the entry's notes say so). `build_app.bat` runs with delayed expansion on, so a folder or `--config` path holding `!` loses that part; build from a path without one.
9. Both, from a dock tab once signed in: whether Antigravity reads the project's `.agents/mcp_config.json` (the dock's clause 11) or only `~/.gemini/config/mcp_config.json`, as agy 1.5.18 did before sign-in (`../docs/AGENT_DOCK.md`).

---

## A failed start says what to do · 0.6.0 (src/engine_start.rs)

Each way the engine can fail before the window opens was tried in the unpacked `.deb` under Xvfb on 27 November 2026. A missing engine and a second copy on a locked folder ended in a dialog and exit 1 already, but two sentences gave the person nothing to do: a data folder that cannot be written said "its engine stopped with code 5 before the window could open" and then named an engine log inside that same folder, which cannot exist; and the busy case said "another copy of its engine holds its data folder". The engine's own codes are now worded: 2, it is already running on its data folder, in another window or as an engine started from the command line, so switch to that window or quit it and open it again; 3 (the server never listened), a firewall or security program may be blocking local connections to 127.0.0.1; 5, it cannot write to its data folder, named in the engine's line below, so make it writable or set `FORMANYTHING_HOME`. The log's path is left out for 5 and for a missing engine, where no log was written. A port taken is not a failure of the desktop app: the shell asks the engine for any free port, and with `FORMANYTHING_PORT=9150` set and 9150 held by another process the app opened on another port. Checked in the rebuilt `.deb`: the dialogs for 2, 5 and a missing engine read as above, OK ended the app with exit 1, and nothing was left running; 3 was not brought about.

---

## One window per data folder on Linux, as FormCAD and FormVis have it · 0.6.0 (src/lib.rs)

The second copy of 0.5.0 was asked about: a second launch is handed to the running window by tauri-plugin-single-instance, and when it cannot be (no session bus, so no D-Bus on Linux) the second copy's engine finds the data folder locked, exits 2 and the shell shows the dialog and exits 1. That is the family's behaviour, and raising the first window is what the plugin already does whenever it can; the dialog is the fallback. One fault was found beside it. The plugin keys the hand-over on the bundle identifier, so on Linux a copy started on another data folder (`FORMANYTHING_HOME`) was handed to the running window and exited 0 without ever opening its own; run on 27 November 2026 with a shared bus, `FORMANYTHING_HOME=.../home2 formanything` left after 4.9 s and `home2` was never made. FormCAD and FormVis (1.92.8) key the D-Bus name on a hash of the data folder; FormAnything now does the same, with the folder resolved exactly as the engine resolves it (`engine_start::data_folder`) and made absolute. macOS and Windows keep the plugin's identifier key, as in the family. Checked in the rebuilt `.deb` under Xvfb with one session bus: a copy on `home2` opened its own window and engine beside the first; a copy on the same folder handed over and left in 0.97 s with exit 0 and no new process; a copy on the same folder without the bus showed the busy dialog and left with exit 1; closing each window left no process.

---

## The desktop build's command line is on the shell's minor line · 0.5.0 (../frontend/package.json, ../NOTICE.md)

The first builds ran `@tauri-apps/cli` 2.11.4 against the `tauri` 2.12.7 crate and printed `STATIC_VCRUNTIME is deprecated` from the shell's build script: the older command line sets that variable, which the 2.12 build crate no longer wants. The command line is now pinned exactly to 2.12.6, the newest 2.12 release on the npm registry (Apache-2.0 OR MIT), the lock rewritten by npm and the NOTICE row changed. Checked: `tauri --version` says 2.12.6, and `tauri build --no-bundle` on Linux finished in 1 min 20 s with no warning at all.

---

## The macOS bundle asks for macOS 14, as the catalogue says · 0.5.0 (tauri.conf.json)

The catalogue entry (`apps/formanything.json`) and the products row say the app needs macOS 14, and the kit's template declares 14.0, while `bundle.macOS.minimumSystemVersion` said 13.0. The owner's answer is macOS 14, so the bundle now declares 14.0; formcompiler sets the deployment target for the shell and the frozen engine from this field, so both are built for the macOS the catalogue names. Not built on macOS here.

---

## The first desktop build · 0.5.0 (all of src-tauri) {#first-build}

Run on 27 November 2026 on Ubuntu 24.04 (2 processors, Rust 1.97.0, WebKitGTK 2.52.6, Node 22, the engine's venv on Python 3.13), as formcompiler's `contract` mode runs it: `./formanything install --lite` (16 s), `./formanything install-desktop` (7 s), then `./formanything desktop build --config <file>` with the `--config` formcompiler writes for Linux when no signing or updater secret is set, which is only this app's `tauri_config` (`bundle.linux.rpm.compression` none) plus `createUpdaterArtifacts` false. Nothing was signed. `cargo check --locked` alone took 5 min 25 s from nothing; the first release compile of the 490 crates took 7 min 19 s; afterwards a whole `desktop build` (window, freeze, this crate with LTO, three bundles) took 2 min 25 s to 3 min 44 s. The freeze alone is about 30 s and the frozen engine 27.7 MB.

Bundles of the last build: `FormAnything_0.4.0_amd64.deb` 31.9 MB (package `form-anything`, depends on libwebkit2gtk-4.1-0 and libgtk-3-0), `FormAnything-0.4.0-1.x86_64.rpm` 39.2 MB, `FormAnything_0.4.0_amd64.AppImage` 107.5 MB (Tauri fetched linuxdeploy into `~/.cache/tauri` through the network on this machine's first AppImage build). The shell binary is 11.3 MB.

Run: the `.deb` unpacked with `dpkg -x` into a scratch folder (never installed) and the AppImage, each under Xvfb on display 94. The splash showed the mark, "Starting FormAnything" and the bar; the main window (1360 by 850 on a 1600 by 1000 screen) was mapped 1.4 s after launch on the engine's free port and the splash closed at 3.2 s, which is `app_ready` arriving (the fallback is 20 s); Home painted with the status bar's engine dot green; `GET /api/health` answered with `frozen: true`; the live socket was accepted; closing the window (`WM_DELETE_WINDOW`) stopped both engine processes, removed `engine.lock`, `engine.port` and the engine's unpacked folder, and left no process. `formanything cli` and `formanything mcp` from the unpacked package reached the frozen engine. The faults the run found are the other 0.5.0 entries of this log and those of `../setup/HASHOUT_LOG.md`. Not run: macOS and Windows, and the Build pane's link with a real click.

---

## A start that fails ends with exit code 1 · 0.5.0 (src/lib.rs, src/reveal.rs)

`engine_failed` closed the splash, ended the engine and then asked Tauri to exit with 1. On the built Linux app a second copy started without a session bus (so single instance could not hand over) showed the right dialog, "FormAnything could not start: another copy of its engine holds its data folder", and then left with exit code 0: closing the splash closed the last window, and Tauri exits with 0 when the last window is destroyed, before the request for 1 (behind the engine's stop of up to 1.5 s) is read. The splash is no longer closed by hand; `exit(1)` closes it with everything else, and `reveal::close_splash`, used nowhere else, is gone. Checked in the rebuilt `.deb` under Xvfb: the second copy's dialog, then OK, then exit code 1; the first copy kept running, and closing it left no process. Under `dbus-run-session` the second copy handed over to the first and left in about 0.3 s with no second engine.

---

## The Linux packages carry the licence and the notices · 0.5.0 (tauri.conf.json)

The first `.deb` (27 November 2026) held the two programs, the desktop entry and three icons, and no copy of the GPL: `bundle.licenseFile` reaches the Windows installer's licence page, not a Linux package, and GPL-3.0 section 4 asks that a copy of the licence go with every copy of the program. `bundle.linux` now puts `LICENSE` and `NOTICE.md` (the third-party rows) into each package: `/usr/share/doc/form-anything/` in the `.deb` and the AppImage, the licence under `/usr/share/licenses/form-anything/` in the `.rpm` as that format expects. `form-anything` is the package name Tauri makes from the product name. The `.deb` also gets the section `devel` (the app's category is DeveloperTool). formcompiler merges its own `rpm.compression` into the same `bundle.linux.rpm`, so its setting and these files sit side by side. Checked: rebuilt with formcompiler's settings; `dpkg -c` lists both files and `Section: devel`, the extracted AppImage holds both, and the `.rpm`'s file list names them.

---

## The two review items of 0.1.0 decided: a policy for both windows, and where links may go · 0.5.0 (tauri.conf.json, src/lib.rs, capabilities/default.json) {#links}

Decided against the first real build (Linux, WebKitGTK 2.52, 27 November 2026) and the family. form.ext, FormVis and FormCAD keep `"csp": null` and `shell:allow-open` with the plugin's default scope; FormSculpt, whose window Tauri serves, sets a policy in `tauri.conf.json`; FormCAD's shell refuses every navigation away from its engine's origin (`stays_home`). FormAnything takes the stricter of each.

Policy. The main window is the engine's page, so its policy is a header the engine sends (`backend/HASHOUT_LOG.md`, the entry on the content security policy). `app.security.csp` now covers what Tauri itself serves, the splash: scripts from the app only (Tauri adds the hash of the splash's inline script at compile time), inline styles, images from the app and `data:`, Tauri's `ipc:` channel, no plugins and no `<base>`. The shell's `eval` of `formanythingSplashDone` is not subject to it.

Links. The window (the frontend lane's `shell/outside.ts`, used by the Docs pane) opens http, https and mailto addresses through `plugin:shell|open`, so `shell:allow-open` stays and `plugins.shell.open` narrows the plugin's default by dropping `tel:`: `^((mailto:\w+)|(https?://\w+)).+`. The main window itself gets two guards: a navigation that leaves the page's own origin (the engine's, or the Vite window in a debug build) is refused, and a request for a new window (a `target="_blank"` link such as the Build pane's address, or `window.open`) never opens a web view; both hand an http, https or mailto address to the system's opener (`open_outside`, the plugin's Rust `open`, deprecated in favour of tauri-plugin-opener, which would be a new dependency) and drop anything else. `about:` stays allowed for the web view's own blank pages.

Checked in the built `.deb` under Xvfb with a stand-in `xdg-open` that records its arguments, from the web inspector's console: `plugin:shell|open` with `file:///etc/hostname` was refused with the scope's message and with an https address reached the opener; `window.open` of an https address (with a user gesture) reached the opener and made no window; `location.href` to an https address left the page where it was and reached the opener; the splash showed its mark, words and bar and closed at about 3 s. Not run: macOS and Windows.

---

## The window's Tauri package follows the shell's Tauri line · 0.5.0 (../frontend/package.json, ../frontend/package-lock.json, ../NOTICE.md)

The first desktop build ever run (27 November 2026, Linux, `./formanything desktop build --config <file>` as formcompiler runs it) froze the engine and then stopped in the Tauri command line before compiling anything: `Found version mismatched Tauri packages. Make sure the NPM package and Rust crate versions are on the same major/minor releases: tauri (v2.12.7) : @tauri-apps/api (v2.11.1)`, exit 1. `Cargo.lock` resolved Tauri 2.12 at 0.1.0 while the window pinned the 2.11 package. Going back to Tauri 2.11 is not possible without older plugins: tauri-plugin-dialog 2.8.4, tauri-plugin-shell 2.4.0 and newer and tauri-plugin-single-instance 2.5.0 and newer ask for tauri `^2.12`. So the window's `@tauri-apps/api` moves to 2.12.4, the version the kit template and FormBlocks pin beside the same 2.12 shell; the lock was written by `npm install`, and NOTICE's row follows. `npm run build` (type check and bundle) passed with it. The command line, `@tauri-apps/cli` 2.11.4, is not part of the check and stays.

---

## The development window moves to 6269 · 0.2.0 (src/lib.rs, tauri.conf.json, capabilities/default.json)

The owner chose new ports on 26 November 2026: window 6269, preview 6270, engine 8269. `DEV_URL`, `devUrl` and the capability's remote address are now `http://localhost:6269`, and a debug shell's window talks to the source engine on 8269. Release builds are unchanged: the engine still starts on a free port. The older entries below state the new numbers in place, except the entry on the move to 5660, which records what was decided then. Checked with `python3 -m json.tool` on both JSON files and `lib.rs` parsed with rustfmt; not compiled (no WebKitGTK here).

---

## Closed at 0.4.0, when the owner's icon landed: the icon files every desktop build needs · 0.1.0 (tauri.conf.json) {#icons}

Every Tauri build of FormAnything stops at the bundle step today, because `bundle.icon` in `tauri.conf.json` names five files that are not in the tree. No art was made and no other app's icon was copied (`#config`). The owner must add, in `src-tauri/icons/`: `32x32.png` (32 by 32 px), `128x128.png` (128 by 128 px), `128x128@2x.png` (256 by 256 px), each a PNG with alpha; `icon.icns` (macOS icon set, 16 to 1024 px); and `icon.ico` (Windows icon, 16 to 256 px). All five are written from one square 1024 by 1024 px PNG with alpha by `frontend/node_modules/.bin/tauri icon <file> -o src-tauri/icons` from the repository root. The README's Desktop icons section says the same, and `./formanything doctor` (and `doctor.bat`) prints a `warn` line naming each missing file, so the gap is seen before a build is started.

---

## Decided at 0.5.0 (`#links`): a content security policy and the shell's open scope · 0.1.0 (tauri.conf.json, capabilities/default.json) {#csp}

A review asked for a content security policy in place of `"csp": null` and a narrower `shell:allow-open`. Nothing was changed, because neither can be checked without a desktop build, which this sandbox cannot make (`#verify`). What was found:

- form.ext also sets `"csp": null`, and its `src-tauri/HASHOUT_LOG.md` gives no reason beyond the one copied into `#config` (the window's code is our own and talks only to its engine).
- Tauri's `app.security.csp` is applied to pages Tauri itself serves. Here that is only the splash (`splash.html` from `frontendDist`), which holds inline style and script that Tauri would have to hash. The main window is not served by Tauri: `open_main` in `src/lib.rs` loads `WebviewUrl::External` at the engine's own address (`http://127.0.0.1:<port>`, a free port chosen at each start), so a policy in `tauri.conf.json` would not reach it. A policy for the main window has to be a `Content-Security-Policy` header sent by the engine with the built window (`app/main.py`), and the window's script, the Tauri IPC calls (`invoke('app_ready')`, which in Tauri 2 go to `ipc:` and `http://ipc.localhost`), its websocket to `/api/live` and its fonts must all be allowed by it.
- `http://127.0.0.1:*` in `capabilities/default.json` is `remote.urls`, the origins allowed to call Tauri commands, not the scope of `shell:allow-open`. It cannot name one port: the release engine's port is chosen at start. `shell:allow-open` has no scope of its own here; tauri-plugin-shell 2 then checks every path against its default `^((mailto:\w+)|(tel:\w+)|(https?://\w+)).+`. The window does not call the shell's open at 0.1.0.

What must be tested on a real desktop build, on macOS, Windows and Linux, before either change lands: (1) with `"csp"` set to `default-src 'self'; connect-src 'self' ipc: http://ipc.localhost ws://127.0.0.1:* http://127.0.0.1:*; img-src 'self' data:; style-src 'self' 'unsafe-inline'; font-src 'self'`, the splash still shows, animates its bar and closes; (2) the engine sending the same policy with the built window, the main window paints, `app_ready` reaches the shell, the status bar goes up and a settings write succeeds with the injected key; (3) with `plugins.shell.open` set to `false` (or the permission removed) until a feature needs it, nothing at 0.1.0 breaks. Until then the review item stays open.

---

## The development window moves to 5660 · 0.1.0 (src/lib.rs, tauri.conf.json, capabilities/default.json)

The Vite window was first placed at the bottom of formsubstrate's block, which owns 5650 to 5659 (formslot's contract, section Ports, and formsubstrate's `vite.config.ts`), so the two apps could not run side by side. The family keeps its blocks by tens: 5620 formMCP, 5630 formskills, 5640 formslot and form.ext, 5650 formsubstrate, 5660 FormAnything. `DEV_URL`, `devUrl` and the capability's remote address are now `http://localhost:5660`; the source engine is on 8660. Release builds are unchanged: they still start the engine on a free port. The older entries below are corrected in place.

---

## The lock, and what was not built here · 0.1.0 (Cargo.lock) {#verify}

`Cargo.lock` was written by the first `cargo check` in the build sandbox, which resolved the crate graph (495 packages, Tauri 2.12.7) and is committed as generated so every machine builds the same versions. It was not copied from form.ext's lock, so its versions are the newest matching ones on 26 November 2026, not form.ext's.

The build sandbox has no WebKitGTK or GTK development files, so `cargo check` stops in the system crates before it reaches this crate: `error: failed to run custom build command for gdk-sys v0.18.2` (`gdk-3.0` not found by pkg-config). The shell's sources were parsed with rustfmt; they were not compiled, and the icons the bundle needs are missing (`#config`). The first compile check is the owner's first desktop build, as it was for form.ext.

---

## Starting and stopping the engine, and the main window · 0.1.0 (src/lib.rs, src/main.rs) {#engine}

`main.rs` only calls `formanything_lib::run()` and, in release builds, marks the program a Windows GUI program so no console opens. `lib.rs` is form.ext's `main.rs` with FormAnything's names.

Release builds start the frozen engine found by `packaged.rs` with `FORMANYTHING_PORT=0` (the system picks a free port, so a second Form app or an old engine on 8269 never blocks the start), `FORMANYTHING_WINDOW_KEY_STDOUT=1`, `FORMANYTHING_SHELL_PID` (this process, so the engine stops when the shell is gone and its lock knows its shell), `FORMANYTHING_LAUNCHER` and unbuffered output, with no console on Windows and inside the job object there. The shell reads the engine's standard output and error line by line and waits for two lines: `formanything-window-key: <key>` and `formanything-engine: http://127.0.0.1:<port>` (90 s for the address, then 10 s for the key; `engine_start.rs`). It then builds the main window on that address, so the page and its `/api` share one origin and no CORS is involved, and injects the key as `window.__FORMANYTHING_WINDOW_KEY` by an initialisation script that sets it only when the page's origin is the engine's. The engine's later output is drained and dropped. Any failure shows one error dialog with the reason, the engine's last lines and its log's path, then the shell closes the splash, ends the engine and exits 1.

The main window is 85% of the primary screen, at least 960 by 620, centred, on the page's ground colour, with Tauri's drop handler off (so the page receives dropped folders as ordinary drop events), and on macOS an overlay title bar with a hidden title (`traffic_lights.rs`). `engine_url` tells the page its engine's address. A second launch focuses the running window (single instance). On exit the shell sends SIGTERM and waits up to 1.5 s before killing the engine (on Windows it ends the job).

Debug builds (`./formanything desktop dev`) start no engine: they open `FORMANYTHING_DEV_URL` or `http://localhost:6269`, the Vite window that the launcher's boot serves with the source engine on 8269, and the window claims its key through `POST /api/window/key`. `FORMANYTHING_SIDECAR=1` makes a debug build use the sidecar instead.

---

## The window title and the macOS traffic lights · 0.1.0 (src/traffic_lights.rs)

On macOS the main window's title bar is an overlay with a hidden title, so the page's own top bar runs to the window's edge, and the three traffic lights are centred in the page's 38 px title row, 14 px from the left. Tao's own `traffic_light_position` is not used: it sizes the title bar container to the button height plus y and moves the buttons sideways only, and it reapplies that from its view's `drawRect`, so the buttons kept the system's height. Instead the container is made the whole row and every button's origin is set on both axes, each time AppKit lays the title bar out again (title, page load, resize, focus, theme, scale change, all wired in `lib.rs`) and once more 120 ms later, when AppKit has settled. This is form.ext's module with its comments moved here.

`set_window_title` is the page's way to name the window (the open project, for example): the title is set, then the lights are placed again, since a new title makes AppKit lay the bar out anew. On Windows and Linux `place` does nothing and the system title bar stays. The frontend lane's top bar reserves the 38 px row and the lights' width on macOS.

---

## Splash, then the main window with no blank frame · 0.1.0 (src/reveal.rs) {#splash}

The family's splash, as form.ext and formvis have it. `mark_launch` (the first line of `run`) starts the clock. `round_splash` makes the macOS splash non-opaque with a clear background and masks its content layer to 16 px corners, then shows it (elsewhere it is simply shown). The main window is built behind it: on macOS hidden and then put on screen at alpha 0 with clicks passing through, because a hidden web view stops its animation frames and the page could never report its first paint; elsewhere built visible behind the splash. Both carry the page's ground (`BACKGROUND`, `#0a0a0a`), so no white frame shows.

The window calls the `app_ready` command once its first pane has painted (the frontend lane's shell). The shell then waits out `SPLASH_MIN` (2.6 s from launch, the length of the splash bar's ease), runs `window.formanythingSplashDone()` in the splash so its bar completes, waits `BAR_FINISH` (220 ms), shows and focuses the main window and closes the splash. `REVEALED` makes this happen once. If the page never reports, `FALLBACK` shows the main window after 20 s anyway. `close_splash` is for the failure path.

What the frontend lane supplies: `frontend/public/splash.html`, a 360 by 200 page on `#0a0a0a` with a 16 px radius, the app's mark, the words "Starting FormAnything" and the family gradient bar easing to 92% over 2.6 s, that defines `window.formanythingSplashDone` to finish the bar; and a call to `invoke("app_ready")` after the first frame. form.ext's `frontend/public/splash.html` is the model.

---

## The engine ends with the shell on Windows · 0.1.0 (src/win_job.rs)

Windows has no parent-death signal and `TerminateProcess` on the engine leaves the frozen engine's own child behind. The shell therefore puts the engine in a job object made with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` (`hold`, right after spawning): when the shell exits by any route, a crash included, the system closes the job and ends every process in it. `end` terminates the job at once on a normal exit. A job that cannot be made leaves `hold` returning false and the engine still ends through its own shell watch (`startup.watch`, the engine log's `#startup`). form.ext's module, unchanged but for the crate; compiled on Windows only.

---

## Where the packaged engine is, and `formanything cli` and `mcp` · 0.1.0 (src/packaged.rs)

form.ext's `packaged.rs`, renamed. The engine program is `formanything-engine` (`.exe` on Windows): first in a one-folder `engine/` (macOS `Contents/Resources/engine`, elsewhere `engine/` beside the binary), which is how the freeze step ships a fast-starting engine, then the one-file sidecar Tauri puts beside the binary. `launcher()` is the path a person runs, the AppImage itself on Linux when there is one, passed to the engine as `FORMANYTHING_LAUNCHER` so it can write agent configuration that names the installed app.

When the app's own binary is run as `formanything cli ...` or `formanything mcp ...` no window is built: the arguments go to the engine binary (`exec` on macOS and Linux, so the agent's stdio is the engine's; a child and its exit code on Windows). The engine hands them to `app.cli` and `app.mcp`. `app.cli` exists from 0.2.0 (`backend/HASHOUT_LOG.md`, `#cli`); `app.mcp` comes with Phase 5, and until then the engine says it is not part of this build. The working folder is kept across the hand-over, so a relative path typed after `formanything cli` means the folder the person was in, and the packaged engine's `engine.port` in the data folder is how the command line finds a running app. Not run here: no packaged build exists in this sandbox.

---

## A start that fails says why · 0.1.0 (src/engine_start.rs)

form.ext's `engine_start.rs`, named for FormAnything and without its test module (the owner's no-tests answer). It names the waits and the ways a start can fail, and writes the one dialog the person sees. Waits: 90 s for the engine's address line (a cold frozen engine on a slow disk can take most of a minute to unpack), then 10 s more for the window key line. Failures: the engine program missing from the install, the program not starting (the system's reason), the engine stopping before the window opened (with its exit code; code 2 is the engine's own "another copy holds the data folder"), a wait running out, and the window failing to open.

`Tail` keeps the engine's last 12 lines, each cut to 300 characters with control characters removed, and never a line holding `window-key`, so the key cannot reach a dialog or a screenshot. `message` puts the sentence, those lines and the engine log's path together. `data_folder` and `log_path` resolve the same folder as the engine's `paths.home()` (`FORMANYTHING_HOME` with `~` expanded, then the per-system folder named `ai.nodemode.formanything`) and the log as `Logs/formanything-engine.log` inside it; these two and the engine's `paths.py` and `runtime.py` change together.

---

## Hardened runtime exceptions · 0.1.0 (entitlements.plist)

The macOS build is signed with the hardened runtime, and the frozen Python engine inside it loads its own extension libraries, which are not signed by Apple's team identifier, and maps executable memory for them. Two exceptions allow that and nothing else: `com.apple.security.cs.disable-library-validation` and `com.apple.security.cs.allow-unsigned-executable-memory`. These are form.ext's two, and every frozen family engine needs the same pair. No network, camera, file or JIT entitlement is asked for.

---

## What the page may ask of the shell · 0.1.0 (capabilities/default.json)

One capability for the splash and main windows, form.ext's with FormAnything's address. The main window's page is loaded from the engine at `http://127.0.0.1:<port>` (a port chosen at start) or, in development, from `http://localhost:6269`; both are remote origins to Tauri, so `remote.urls` lists them, and no other origin gets any Tauri access. Granted: Tauri's core defaults; setting the title, closing, minimising and toggling maximise of its own window; `shell:allow-open` for links and folders handed to the system; the system's open, save, message and ask dialogs; and the three app commands from `build.rs` (`app_ready`, `engine_url`, `set_window_title`). Nothing grants file system access or process spawning to the page: the engine owns both.

---

## The app's configuration and splash window · 0.1.0 (tauri.conf.json, binaries/.gitkeep) {#config}

`tauri.conf.json` is the version site formcompiler reads: productName `FormAnything`, mainBinaryName `formanything`, version `0.1.0`, identifier `ai.nodemode.formanything`. Development loads `http://localhost:6269` (the Vite window); a build bundles `../frontend/dist`, though the release shell loads the window from the engine's own address instead (see `#engine`).

The one window declared here is the splash, exactly as form.ext and formvis have it: label `splash`, 360 by 200, not resizable, undecorated, centred, transparent, shadowless and built hidden; the shell rounds and shows it (`src/reveal.rs`). Its page is `splash.html` from the window's `public/` folder, which the frontend lane supplies. The main window is not declared; the shell builds it in code once it knows the engine's address. `macOSPrivateApi` is on for the transparent splash. `csp` is null as in the family, since the window's code is our own and talks only to its engine.

The bundle carries the frozen engine as the sidecar `binaries/formanything-engine` (Tauri appends the target triple; the setup folder's freeze script writes it there, and `.gitignore` keeps everything in `binaries/` but `.gitkeep` out of git). Category DeveloperTool, publisher NodeAgentc, Inc., the root `LICENSE` as the licence file, macOS 13 or newer with the hardened runtime and `entitlements.plist`, Windows digests SHA-256 with DigiCert's timestamp server, no updater artifacts, as form.ext.

Icons: the list names the family's five files (`icons/32x32.png`, `128x128.png`, `128x128@2x.png`, `icon.icns`, `icon.ico`), but none is in the tree. The Form family's generic icon folder (`formcompiler/assets/app-icon/`) holds only `formcompiler-256.png`, which is formcompiler's own mark at one size, so it was not copied and no art was made. The owner supplies a 1024 px source and `tauri icon` writes the five files; until then any Tauri build stops at the missing icon.

---

## The crate and its build step · 0.1.0 (Cargo.toml, build.rs)

The crate is `formanything` 0.1.0, GPL-3.0-only, with the same dependencies as form.ext 0.11.0's shell: Tauri 2 with `devtools` and `macos-private-api` (the transparent splash needs it; it matters only for the Mac App Store), the shell, dialog and single-instance plugins, `regex` (reading the engine's two start-up lines), `serde_json`, `windows-sys` on Windows (the job object that ends the engine with the shell) and `objc2` with `objc2-app-kit` on macOS (splash corners, the hidden first frame, the traffic lights). The release profile is form.ext's: one codegen unit, LTO, size-optimised, abort on panic, symbols kept for crash reports.

The code lives in a library target, `formanything_lib`, and `main.rs` only calls its `run()`, as Tauri 2's own layout does; the library is `rlib` only, since there is no mobile build. `build.rs` declares the three app commands (`app_ready`, `engine_url`, `set_window_title`) so Tauri generates their `allow-*` permissions, which `capabilities/default.json` grants.

No `Cargo.lock` is written by hand; the first `cargo` run that resolves the graph makes it, and it is committed then. No `rust-toolchain.toml`, since form.ext has none; stable Rust at or above `rust-version` builds it.

## v0.12.2 · On macOS the window can be dragged, and Tauri places the window buttons (capabilities/default.json, traffic_lights.rs, lib.rs)

Two faults the owner met in FormLingo were here too.

- **The window could not be moved.** The top bar carries Tauri's `data-tauri-drag-region` marks (`frontend/index.html`: `.fa-top`, `.fa-top-l`, `.fa-top-mid`, `.fa-top-project`), and Tauri's drag script answers a press on them by invoking `plugin:window|start_dragging`. The capability did not allow that command, so on macOS, where the title bar is an overlay and the page covers it, the shell refused every drag. `core:window:allow-start-dragging` is now in the list, after `core:window:allow-toggle-maximize`. The double-click zoom uses `internal_toggle_maximize`, which `core:default` already allows. Measured before the change, in the built window presented as a macOS window with Tauri 2.12.5's own drag script: 75 of 100 points along a 1200 wide bar ask for a drag, unbroken from the name to the tools, so the marks were right and only the permission was missing.
- **The red, yellow and green buttons jumped.** `traffic_lights::place` moved them by hand from two threads (the second after `SETTLE`, 120 ms) after the window was built, after each page load, after every title change and on every `Resized`, `Focused`, `ThemeChanged` and `ScaleFactorChanged` event, while AppKit laid them out again by itself. The window builder now gives the place to Tauri: `traffic_light_position(LogicalPosition::new(LEFT, DROP))` = `(14, 22)`, which tao applies inside the window's own `drawRect:`. tao makes the buttons' container a button's height plus `DROP`, which is the 38 pixel top bar, and AppKit centres the buttons in it.

Removed from `traffic_lights.rs`: `const ROW: f64 = 38.0;`, `const SETTLE`, both forms of `pub fn place` and `unsafe fn inset`; `set_window_title` stays without its `place(&window);`. Removed from `lib.rs`: the `PageLoadEvent::Finished` branch of `on_page_load`, `traffic_lights::place(&window.as_ref().window());` after the build, the whole `.on_window_event(...)` that only called `place`, and the `WindowEvent` import.

Run: `cargo check --locked` for Linux and for `aarch64-apple-darwin` (a type check with a stand-in C compiler; it does not link or run). Not run on a Mac.
