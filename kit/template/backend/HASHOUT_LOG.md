# HASHOUT_LOG · engine (backend/)

Living record of decisions and removed context for the engine, newest first. Read before editing.

## The document: notes, a revision and the history · 0.2.0 (app/doc/document.py, app/doc/events.py)

The starter's document is a list of notes, each `{"id", "text"}`, with a revision number that rises by one on every change, undo and redo included, so the window can tell whether what it shows is current. It is saved after each change to `notes.json` in the data folder, written to a part file and moved into place, so a crash never leaves half a file. Ids are `n1`, `n2` and so on from a counter that is saved with the notes and never goes back, so an undo that brings a note back cannot give its id to another. Undo and redo keep the notes before and after each command (at most 200 steps, in memory only: a restart starts a fresh history, as in FormCAD's documents). A command that changes nothing leaves no step and no new revision. `events.py` is FormCAD's: subscribers in the engine, then the live channel's hub; each change publishes `{"type": "doc", "revision": n}`.

## Runtime: switches, the log file and the one-engine lock · 0.2.0 (app/core/runtime.py)

FormCAD's `runtime.py` without the control port. The frozen engine takes `--user-data-dir`, `--port`, `--log-level` and `--portable` and turns them into environment variables before anything reads them. The log rotates at 1 MB, three files kept, under `Logs/` in the data folder. `engine.lock` holds the running engine's process id, so a second engine on the same data folder refuses to start (exit 2) instead of writing the same document beside the first; a lock left by a dead process is taken over.

## The guard: loopback only, the window key, agent-tab tokens · 0.2.0 (app/core/guard.py)

FormCAD's `Guard` middleware, kept whole in its checks and cut down in what it carries. Every request must name a loopback Host; an `Origin`, when sent, must be one of the allowed origins or the engine's own; a request with no `Origin` passes unless the browser marks it cross-site. Every path under `/api` and `/mcp` then needs the window key in `X-FormStarter-Token` (a websocket gives it as `?token=`), except `/api/health`. So every write needs the key, and reads do too, as in FormCAD. The key is new at each start, written to `session.token` in the data folder with mode 0600 (the development window's Vite server and the stdio bridge read it there), injected once into `index.html` as `<meta name="formstarter-token">` when the engine serves the built window, or printed as `formstarter-window-key: ...` when the shell asks with `FORMSTARTER_WINDOW_KEY_STDOUT=1`. FormCAD's macro run tokens and their route lists are gone with the macros; what is left is the agent tab's token: scoped to `/mcp`, refused with 403 anywhere else, and labelled with the tab's program so the outside-agent question can name it. The caller is kept in a context variable for the request (`tab:<program>` or empty for the window).

## Configuration: the names, the ports and the data folder · 0.2.0 (app/core/config.py)

FormCAD's `config.py` with its names replaced and its project, output and autosave folders dropped. Every spelling the rename tool substitutes appears here in its plain form: `formstarter`, `FormStarter`, `FORMSTARTER_`, 6280 for the window and 8280 for the engine, so a new app gets its own names by text substitution alone. The preview port is written `FRONTEND_PORT + 1` as FormCAD writes it. The data folder is `FORMSTARTER_DATA_DIR`, else `FormStarterData` beside a portable build, else the system's application data folder named after the app. The allowed origins are the window and preview on both loopback names, the engine itself and the two Tauri origins.

## The engine package and its pins · 0.2.0 (app/__init__.py, requirements.txt)

The engine is FormCAD's skeleton with everything about drawings taken out. `app/__init__.py` holds the one Python version site, `0.1.0`, the template's own version; an app made from the template starts there. `requirements.txt` keeps FormCAD's four lines that a starter needs, with FormCAD's exact versions and its licence notes: FastAPI and uvicorn for the engine, ptyprocess and pywinpty for the dock's terminals. Everything else FormCAD pins (geometry, keyring, httpx) serves drawings or downloads and is left out; an author adds a line, with its licence note, when a feature needs it.
