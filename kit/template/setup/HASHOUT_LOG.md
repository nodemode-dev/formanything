# HASHOUT_LOG · scripts (setup/, the launchers and the check workflow)

Why the install, boot, build and check scripts are the way they are, newest first. Read before editing a script, and add an entry in the same commit as the change.

## Shared helpers and the ports · 0.1.0 (lib.sh)

Every script sources `lib.sh` and works from `FORMSTARTER_ROOT`, so it can be run from any folder. The helpers are FormCAD's (`setup/lib.sh` at 0.31.0) with the kernel, mesher and macOS framework helpers left out, because FormStarter has no worker programs. They are named `app_*` rather than after the app, so a new app made from the template by replacing `formstarter` keeps sensible names. The three ports live here and nowhere else in `setup/`: the window on 6280, its preview on 6281 and the engine on 8280, which `FORMSTARTER_PORT` may move. The engine always binds 127.0.0.1; there is no host variable, because an engine reachable from another computer is a vulnerability in every family app. Python 3.12 and Node 22.12 are the floors because the pinned FastAPI and Vite need them.
