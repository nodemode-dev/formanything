# HASHOUT_LOG · scripts (setup/, the launchers and the check workflow)

Why the install, boot, build and check scripts are the way they are, newest first. Read before editing a script, and add an entry in the same commit as the change.

## Boot · 0.1.0 (boot_all, boot_backend, boot_frontend, their .bat twins)

`./formstarter` with no command starts the engine with uvicorn's reload on 127.0.0.1 and the window's Vite server together, and stops both when either is stopped. It checks both ports first and stops with a sentence when one is taken, because Vite's `strictPort` and uvicorn would otherwise fail one at a time with less to go on. The engine's port is `FORMSTARTER_PORT`; the window's Vite config reads the engine's port from `FORMSTARTER_BACKEND_PORT`, so `boot_frontend` sets that from `FORMSTARTER_PORT` when it is not set, and moving the engine moves the window's proxy with it. On Windows the twin opens the two servers in two console windows, as FormCAD's does, because `cmd` has no job control to stop them together.

## Install · 0.1.0 (install_all, install_backend, install_frontend, their .bat twins, ../formstarter_oc_install and its twin)

`install` is what formcompiler runs first on a fresh checkout, so it asks nothing and fails with a non-zero exit at the first error. It installs the engine, then the window. The engine install reads `backend/requirements.lock` with `--require-hashes` when the app has one, as FormCAD does since 0.20.1, and `backend/requirements.txt` otherwise: the template starts with the pinned list alone, because a lock made on one computer has to be checked on all three platforms before it is trusted, and an app adds it when it has done that. pip is pinned to 26.3 in both twins so two installs on two days run the same installer. Any argument but `--lite` is refused rather than ignored, so a mistyped flag in a registry entry shows up in the first build. `formstarter_oc_install` is the one line a person runs after cloning; it is `install` with nothing else.

## The launcher and its twin · 0.1.0 (../formstarter, ../formstarter.bat)

`./formstarter` is FormCAD's dispatcher with the CAD commands taken out (`install-kernel`, `install-mesher`, `freeze-kernel`, `freeze-mesher`) and `test` left out, since the template carries no tests. It adds `cli`, which hands its words to the engine's command line, so the catalogue is reachable from a shell as it is from the MCP server. Every arm execs one script under `setup/`; `install` and `desktop build` pass `"$@"` on, so formcompiler's `--lite` and `--config <file>` reach the scripts. `--lite` is accepted and changes nothing today: FormStarter has no optional heavy part, and an app that grows one (a worker, a model) skips it under `--lite`, as FormCAD skips its kernel. The `.bat` twin passes `%2` to `%9` on for `install`, `mcp`, `cli` and `agents`, and `%3` to `%9` for `desktop build`, so `--config <file>` survives under `cmd` too.

## Shared helpers and the ports · 0.1.0 (lib.sh)

Every script sources `lib.sh` and works from `FORMSTARTER_ROOT`, so it can be run from any folder. The helpers are FormCAD's (`setup/lib.sh` at 0.31.0) with the kernel, mesher and macOS framework helpers left out, because FormStarter has no worker programs. They are named `app_*` rather than after the app, so a new app made from the template by replacing `formstarter` keeps sensible names. The three ports live here and nowhere else in `setup/`: the window on 6280, its preview on 6281 and the engine on 8280, which `FORMSTARTER_PORT` may move. The engine always binds 127.0.0.1; there is no host variable, because an engine reachable from another computer is a vulnerability in every family app. Python 3.12 and Node 22.12 are the floors because the pinned FastAPI and Vite need them.
