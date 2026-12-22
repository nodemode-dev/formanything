---
name: freeze-and-ship
description: "Taking FormAnything from source to a desktop app and a release: ./formanything install-desktop, freeze (the engine into src-tauri/binaries as a PyInstaller sidecar with its self-check), desktop dev and desktop build --config, ./build_app and its log, the owner's five icons, the first Linux build, the three calls formcompiler makes in contract mode, apps/formanything.json and the products row, version sites and the release commit. Use when freezing the engine, building or debugging the desktop app, preparing a version, or when formcompiler's build of FormAnything fails."
---

# freeze-and-ship

## Purpose

Produce a frozen engine and a desktop build that start, and leave a version ready for the family's release pipeline. Hands back what was built where, the frozen engine's self-check, and what could not be built on this machine.

## Preconditions

The checkout passes `verify`. For desktop work: Rust stable, the Tauri system libraries (WebKitGTK 4.1 on Linux), and the app's icons. `./formanything doctor` names each missing piece in a `warn` line.

## Freezing the engine

```bash
./formanything install-desktop   # PyInstaller at the pinned version; checks Rust and Tauri
./formanything freeze
```

`setup/freeze_backend` builds the window if `frontend/dist` is missing, copies `kit/` without installs or build output into `backend/build/kit`, and freezes `backend/formanything_engine.py` with PyInstaller (one file; on Windows one program and its folder, `formanything-engine-files`, because a one-file engine unpacks itself at every start and an antivirus can hold it there) carrying the built window as `frontend_dist` and the kit as `kit`. It writes `src-tauri/binaries/formanything-engine-[target triple]` and runs that file's `--selfcheck` with a scratch data folder; the freeze fails if the self-check does. `FORMANYTHING_TARGET` sets the triple when `rustc` is absent.

The frozen engine answers the same entry points as the source one: `--selfcheck`, `--version`, `cli ...`, `run mcp` (with `--check`; `mcp` stays), and serving. It carries no Python of its own for the kit's tool, so `--selfcheck` reports `kit_python`: the interpreter `projects new` and `check` would start, or that none was found.

## The desktop app

```bash
./formanything desktop dev                     # the desktop window over the source engine
./formanything desktop build --config [file]   # bundle; --config passes a Tauri config to merge
./build_app                                    # the whole chain for a person, logged to build_app.log
```

The shell in `src-tauri/` starts the frozen sidecar, shows a splash, and reveals the window after its first paint; its log is `src-tauri/HASHOUT_LOG.md`. The engine started on its own opens an app whose engine can start: the one-file bootloader's `_PYI_` variables are left out of the environment it passes on, because the app's sidecar is the same file and, given them, took itself for a child and ended with code 255 (seen in the unpacked `.deb` under a virtual display; not run on macOS or Windows). Read `build_app.log` from the top to the first failing line.

### The icons

`src-tauri/tauri.conf.json` names five files, `icons/32x32.png`, `icons/128x128.png`, `icons/128x128@2x.png`, `icons/icon.icns` and `icons/icon.ico`. They are the owner's art and have been in the tree since 0.4.0 (the originals are in `assets/app-icon/`); `./formanything doctor` says `ok` for them. Never draw, generate or borrow icon art, and never replace these files: only the owner supplies art. An app made from the template starts with none, and its desktop build stops at the icon step until its author's own art is in its `src-tauri/icons/`.

### The first Linux build and what it taught

A first desktop build was made on Linux on 27 November 2026, as formcompiler runs it (`install --lite`, `install-desktop`, `desktop build --config [file]` with only this app's `tauri_config` and the updater off, nothing signed): a `.deb`, an `.rpm` and an AppImage, started once each under a virtual display. `src-tauri/HASHOUT_LOG.md` (`#first-build`) has the times and the faults it found. What to keep from it:

- The window's `@tauri-apps/api` must stay on the same minor line as the shell's `tauri` crate, or the build stops at once.
- `FORMANYTHING_CARGO_TARGET` names the Rust build folder for `desktop build` and `build_app`, so a shared machine can keep it outside the checkout.
- The freeze packs `docs/MANUAL.md` into the engine, and the frozen engine's `--selfcheck` fails without it; a frozen engine that cannot show the Docs pane's manual is a failed freeze.
- The engine sends a `Content-Security-Policy` header with every built page (`backend/app/services/origin.py`); a new inline script in the built page needs its hash in the policy, which the engine reads from the files on disk. The desktop window stays on the engine's address and hands `http`, `https` and `mailto` addresses to the system.
- A start that fails ends the shell with exit code 1, and the deb, rpm and AppImage carry the licence and the notices.
- `./formanything doctor` checks Rust, a C compiler, `webkit2gtk-4.1`, `javascriptcoregtk-4.1`, `libsoup-3.0`, `gtk+-3.0` and `dbus-1` on Linux and names only what is missing.

## How the family builds it

formcompiler builds every Form app the same way, in contract mode, from `apps/formanything.json` (`build.mode: "contract"`, `build.cli: "formanything"`). It makes three unattended calls, each of which must fail with a non-zero exit:

1. `./formanything install --lite`
2. `./formanything install-desktop`
3. `./formanything desktop build --config [file]`

It reads the version from `src-tauri/tauri.conf.json` and runs `ci.yml` first. `apps/products-row.json` is FormAnything's proposed row in FormPortal's catalogue. Both files are checked by contract section 11; change them only with the lead, since formcompiler and FormPortal read them.

No workflow in this repository signs, notarises or publishes anything, and none holds a release secret (clause 12.1). Signing happens in formcompiler's one place.

## A version

- Every version is `x.yy.z`. The five version sites move together, by hand, in one commit: `frontend/src/version.ts`, `frontend/package.json`, `backend/app/__init__.py`, `src-tauri/tauri.conf.json`, `src-tauri/Cargo.toml`.
- That commit is the lead's release commit, `chore(release): version x.yy.z (x.yy.z)`, and comes last; so is the `CHANGELOG.md` section, written plainly because the release notes are that section (clause 12.3). An agent working inside a version touches neither.
- Before the release commit: `verify` in full, `./formanything agents check`, `kit_hashes.py --check`, and `formapp.py validate .` with no failed MUST clause.

## What cannot run here

On a machine without WebKitGTK no Tauri build runs; a freeze needs Rust's target triple or `FORMANYTHING_TARGET`. Report each of these as not run, with its reason. No macOS or Windows desktop build has ever been made, and no `.bat` script has been run. Never describe a desktop build as working unless one finished and started on this machine.

## Gate

The freeze ends with `sidecar ready` and its self-check passed; a desktop build, when the machine allows one, finished and started; otherwise the blocker is named. Version sites and the changelog are untouched unless you are the lead.

## Hands back

The sidecar's path and self-check, the bundle's path or the named blocker, and the version state.
