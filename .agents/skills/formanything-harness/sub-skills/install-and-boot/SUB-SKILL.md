---
name: install-and-boot
description: "Installing and booting FormAnything from a checkout: ./formanything_oc_install, ./formanything to run the engine on 127.0.0.1:8269 and the window on localhost:6269 (preview 6270), the engine or window alone, FORMANYTHING_PORT, FORMANYTHING_HOME and FORMANYTHING_RELOAD, the data folder, the health route and the window key. Use on a fresh clone, when a port is busy, when the window shows no engine, or before any check of a change."
---

# install-and-boot

## Purpose

Get a checkout from clone to an engine and a window that answer, without disturbing anyone else's copy. Hands back the engine's address and data folder from its health route, and whether the window is up.

## Preconditions

Node 20.19, or 22.12 or newer; Python 3.12 or newer. Rust stable and the desktop shell's system libraries only for desktop builds (`freeze-and-ship`).

## Install

```bash
./formanything_oc_install        # same as ./formanything install: the engine venv, then the window packages
./formanything doctor            # toolchain, files, installs, kit tool, agent kit, icons, ports
```

The engine's venv is `backend/venv`, from `backend/requirements.txt` (exact pins); the window's packages are `frontend/node_modules`, from `frontend/package-lock.json`. Both are ignored by git and removed by `./formanything clean --all`. `./formanything install-desktop` adds PyInstaller and checks the Rust and Tauri toolchain; it is only for `freeze` and desktop builds.

`doctor` exits 1 only on a FAIL line. Its `warn` lines are expected on a machine without Rust, WebKitGTK, PyInstaller or the desktop icons, and when a port is already in use by a running FormAnything.

## Ports and variables

| Service | Address | Moved by |
| --- | --- | --- |
| window (Vite dev server) | http://localhost:6269 | fixed: `frontend/vite.config.ts` and `setup/lib.sh`, `strictPort`, `server.host` false |
| preview (`vite preview` of the built window) | http://localhost:6270 | fixed, the window port plus one |
| engine (FastAPI, loopback only) | http://127.0.0.1:8269 | `FORMANYTHING_PORT`; the window's `/api` proxy follows it |

| Variable | Effect |
| --- | --- |
| `FORMANYTHING_PORT` | the engine's port, for the engine, the window's proxy, the command line's probe and `doctor` |
| `FORMANYTHING_HOME` | the data folder; default `~/.local/share/ai.nodemode.formanything` on Linux, `~/Library/Application Support/ai.nodemode.formanything` on macOS, `%APPDATA%\ai.nodemode.formanything` on Windows |
| `FORMANYTHING_RELOAD` | `1` (default) reloads the engine on changes under `backend/app`; `0` runs it plainly |
| `FORMANYTHING_CALLER_DIR` | the folder relative command line paths mean; the launcher sets it |

The data folder holds `projects.json`, `checks/[id].json` (each project's last report), `engine.port` when the desktop app runs, and the pulled sources.

## Boot

```bash
./formanything                   # engine and window together; reuses either one already listening
./formanything backend           # the engine only, reloading
./formanything frontend          # the window only, on 6269
./formanything serve             # the engine alone serving the built window at its own address, no reload
```

Then confirm the engine:

```bash
curl -s http://127.0.0.1:8269/api/health
```

It answers `ok: true`, `app: "formanything"`, the version, `home` (the data folder in use), `kit`, `routers` and `router_errors`. A router that failed to import is named in `router_errors` and the rest still run: read that field after every change to the engine. Open http://localhost:6269 for the window; it shows the engine's state on Home.

## On a shared machine

Several agents may run FormAnything at once. Never use another agent's ports or data folder, and never stop a process you did not start.

```bash
export FORMANYTHING_PORT=8274 FORMANYTHING_HOME=/tmp/fa-data-mine
./formanything serve &           # your engine, serving the built window too (builds it when missing)
echo $!                          # keep this process id; stop only it, with kill [pid]
curl -s http://127.0.0.1:$FORMANYTHING_PORT/api/health
```

The Vite window's port cannot move, so only one development window runs per machine. `serve` sidesteps that: the window is at http://127.0.0.1:[your port]/, built, without reload. After changing the window, `./formanything build` and reload the page; after changing the engine, stop your engine by its id and serve again, since `serve` does not reload. `./formanything backend` is the engine alone, the same way, with `FORMANYTHING_RELOAD=0` when you want its process id to stay the engine's.

## The window key

Every write to the engine (anything but GET, HEAD and OPTIONS) needs the header `x-formanything-window-key`. The window claims the key once per engine start from `/api/window/key`, and only with the one-time code the launcher puts after `#claim=` in the address it prints (`FORMANYTHING_WINDOW_CLAIM`, held by the launcher and the engine only); a write without the key is refused with 403 and the code `window_key`. Do not try to read the key from outside: check writes through the command line, whose in-process calls carry their own access, or through the window itself. Requests from another origin or host name are refused with the code `origin`.

## Common issues

- **`engine venv missing`.** Run the install. `boot_all` runs it for you when either install is missing.
- **Port 6269 already in use.** Another window runs. `boot_all` reuses it; with `strictPort` a second Vite exits rather than moving.
- **Health answers with another `home`.** You reached someone else's engine: check `FORMANYTHING_PORT` and `FORMANYTHING_HOME`.
- **The window says the engine is away.** The engine is not on the port the window's proxy points to; both read `FORMANYTHING_PORT` at start, so restart the window after moving the engine.

## Gate

Booted means the health route answered with `app: "formanything"`, the `home` you meant and an empty `router_errors`, and, when the window was started, http://localhost:6269 answered.

## Hands back

The engine's address, its process id when you started it, its data folder, and whether the window is up.
