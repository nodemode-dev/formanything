# HASHOUT_LOG · scripts (setup/, the launchers and the check workflow)

Why the install, boot, build and check scripts are the way they are, newest first. Read before editing a script, and add an entry in the same commit as the change.

## The launcher and its twin · 0.1.0 (../formstarter, ../formstarter.bat)

`./formstarter` is FormCAD's dispatcher with the CAD commands taken out (`install-kernel`, `install-mesher`, `freeze-kernel`, `freeze-mesher`) and `test` left out, since the template carries no tests. It adds `cli`, which hands its words to the engine's command line, so the catalogue is reachable from a shell as it is from the MCP server. Every arm execs one script under `setup/`; `install` and `desktop build` pass `"$@"` on, so formcompiler's `--lite` and `--config <file>` reach the scripts. `--lite` is accepted and changes nothing today: FormStarter has no optional heavy part, and an app that grows one (a worker, a model) skips it under `--lite`, as FormCAD skips its kernel. The `.bat` twin passes `%2` to `%9` on for `install`, `mcp`, `cli` and `agents`, and `%3` to `%9` for `desktop build`, so `--config <file>` survives under `cmd` too.

## Shared helpers and the ports · 0.1.0 (lib.sh)

Every script sources `lib.sh` and works from `FORMSTARTER_ROOT`, so it can be run from any folder. The helpers are FormCAD's (`setup/lib.sh` at 0.31.0) with the kernel, mesher and macOS framework helpers left out, because FormStarter has no worker programs. They are named `app_*` rather than after the app, so a new app made from the template by replacing `formstarter` keeps sensible names. The three ports live here and nowhere else in `setup/`: the window on 6280, its preview on 6281 and the engine on 8280, which `FORMSTARTER_PORT` may move. The engine always binds 127.0.0.1; there is no host variable, because an engine reachable from another computer is a vulnerability in every family app. Python 3.12 and Node 22.12 are the floors because the pinned FastAPI and Vite need them.
