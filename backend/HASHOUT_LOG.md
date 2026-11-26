# HASHOUT_LOG · backend · FormAnything

Living log for the engine (Python, FastAPI). Source files stay comment-free; what they would have said lives here, newest entry first.

Current build version: v0.1.0

---

## The window key · 0.1.0 (app/services/window_key.py)

Every write to the engine needs the window key, as in form.ext. The engine makes the key at start (`secrets.token_urlsafe(32)`, kept in memory only, compared with `hmac.compare_digest`). `WindowKeyGuard` is pure ASGI and is added once in `main.py`, so a router cannot forget it: any HTTP request whose method is not GET, HEAD or OPTIONS answers 403 `{"detail": "Only the FormAnything window can do this"}` unless it carries the header `X-FormAnything-Window-Key` with the key, its exact path is on `OPEN`, or it is an in-process call (`scope["formanything.inprocess"]`, which a network request cannot set; the Phase 3 command line will set it).

`OPEN` is explicit and short: only `/api/window/key` at 0.1.0. `/mcp` joins it in Phase 5 together with the router that serves it and that router's own Host, Origin and content-type checks; listing it before the route exists would open a path nobody guards. Copying a route into this engine never needs a guard of its own for writes; a websocket that takes input calls `admit(ws)`, which waits up to 10 s for a first message `{"type": "window", "key"}`.

How the window gets the key: with `FORMANYTHING_WINDOW_KEY_STDOUT=1` (set by the desktop shell) the engine prints `formanything-window-key: <key>` and later `formanything-engine: http://127.0.0.1:<port>` on standard output, the shell injects the key as `window.__FORMANYTHING_WINDOW_KEY` for the engine's own origin only, and `POST /api/window/key` answers 404. In a source run nothing is printed and `POST /api/window/key` hands the key to the first caller, then answers 409 and `GET /api/window` reports `secondClaim`. A source run is weaker by nature: the first page to ask gets the key; the Host check (`#origin`) keeps other sites' pages out of that race.

---

## The event bus · 0.1.0 (app/services/bus.py)

The engine owns state and the window renders it, so every change the window must see is an event on one bus: `bus.emit(name, data)` puts `{name, data, at}` on the queue of every live client. It is form.ext's bus unchanged in behaviour. `emit` is safe from any thread (it hops onto the server's loop with `call_soon_threadsafe`) and does nothing before the loop is attached, so services can emit during import or from a worker thread. Each client queue holds 1000 events and drops new ones when full, so one stalled window never holds the engine.

---

## The data folder and bundled folders · 0.1.0 (app/services/paths.py)

The data folder is resolved as form.ext resolves its own, named for this app: `FORMANYTHING_HOME` when set (a leading `~` expanded), otherwise `~/Library/Application Support/ai.nodemode.formanything` on macOS, `%APPDATA%\ai.nodemode.formanything` on Windows (then `%LOCALAPPDATA%`, then `~/AppData/Roaming`), and `$XDG_DATA_HOME/ai.nodemode.formanything` or `~/.local/share/ai.nodemode.formanything` on Linux. It is made on first use. `sub(name)` makes a named folder inside it, so later modules (`projects`, `sources`, `submissions`) ask for theirs without a new helper.

Bundled folders come from the frozen bundle (`sys._MEIPASS`) first and the repository second, so the same code serves a source run and the sidecar. `kit_dir()` is the kit the Phase 3 checker runs. `frontend_dist()` looks at `FORMANYTHING_DIST`, then the frozen `frontend_dist`, then `frontend/dist`, and returns a folder only when it holds `index.html`. The desktop shell's Rust side resolves the same data folder for its error message (src-tauri/src/engine_start.rs); the two must change together.

---

## The engine package · 0.1.0 (app/__init__.py, app/routers/__init__.py, app/services/__init__.py)

`app` is the engine package and `app.__version__` is its one version site, read by health, the live hello, `--version` and `--selfcheck`. `app.routers` holds one module per feature, each exposing `router`; `app.services` holds the state and work those routers call. Both package files are empty on purpose, so adding a feature never edits them.

---

## Pinned requirements · 0.1.0 (requirements.txt)

The engine imports only FastAPI and uvicorn at 0.1.0, so `requirements.txt` holds only those two, at the versions form.ext 0.11.0 and FormSubstrate 0.25.4 pin (`fastapi==0.141.1`, `uvicorn[standard]==0.53.0`), written FormCAD's way with the purpose and the licence after each pin. `uvicorn[standard]` brings the websocket support the live stream needs. `httpx`, `ptyprocess`, `pywinpty` and `keyring` come in with the Phase 3 and Phase 4 modules that import them, each with its row in `NOTICE.md` at that time.
