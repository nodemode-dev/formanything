# HASHOUT_LOG · backend · FormAnything

Living log for the engine (Python, FastAPI). Source files stay comment-free; what they would have said lives here, newest entry first.

Current build version: v0.1.0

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
