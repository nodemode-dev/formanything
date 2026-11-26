# HASHOUT_LOG · engine (backend/)

Living record of decisions and removed context for the engine, newest first. Read before editing.

## The agent programs: status and launching · 0.2.0 (app/services/agent_programs.py)

FormCAD's service with the starter's names. `report()` answers dock clause 10 in one call for the four programs, `{installed, version, install, signedIn, title}` each and a `note` sentence for one that is missing or does not start, cached for a minute so opening the dock stays cheap. `signedIn` is read only for Claude Code (its `auth status`) and is null for the others, which have no such command. `open_terminal` (clause 11) gives each agent tab a fresh token scoped to `/mcp` and labelled with the program, passed in `FORMSTARTER_TAB_TOKEN` and never on the command line: Claude Code reads it through `${FORMSTARTER_TAB_TOKEN}` in its MCP configuration, Codex through `env_http_headers`, Cursor through a `.cursor/mcp.json` entry that names the two variables, and Antigravity, which reads only a file, through `.agents/mcp_config.json` in its own folder under the data folder, mode 0600, the entry removed when the tab closes. The token is revoked when the tab closes. A prompt for Claude Code is typed into a running Claude Code tab when there is one (clause 4); `resume` always makes a new tab. `CONTRACT` is the dock module version this engine meets, 2.2.1 (clause 16).

## The terminal service · 0.2.0 (app/services/terminal.py)

FormCAD's PTY sessions, renamed: ptyprocess on macOS and Linux, pywinpty (ConPTY) on Windows, at most 16 tabs, 256 KB of scrollback per tab, kept in memory for as long as the engine runs. Output is read in a thread per tab and handed to the event loop; a reader that falls 4000 messages behind loses output rather than holding the program back (dock clause 9). A restart keeps the tab's id, ends the program, clears the scrollback and sends a terminal reset so attached windows clear too (clause 5); closing twice is harmless (clause 6). The child's environment is the engine's minus its own secrets and minus every key from `backend/.env`. The one change from FormCAD is the working folder: FormCAD opens tabs in its Projects folder, which the starter does not have; a tab opens in `FORMSTARTER_TERMINAL_DIR` when set, else in the repository when the engine runs from source (where an agent working on the app's own code wants to be), else in the home folder for the desktop build.

## The family's agent program finder, unchanged · 0.2.0 (app/services/agent_lookup.py)

`agent_lookup.py` 1.0.1 is the family's one finder and starter for Claude Code, Codex, Cursor's agent and Antigravity, standard library only and shared byte for byte between engines (its SHA-256, `62667f9b...6c77d51`, is the same in FormCAD, FormVis and FormSculpt). It was copied as a file, not retyped, because its docstring says it is held to that hash and a retyped copy could differ by a byte; it is the one file in the engine with long docstrings, and they stay because they are part of the shared file. An app passes in what is its own (override variable names, its base environment, how long to wait) and never edits this file; a fix goes to the family's copy first.

Correction to the commit that added `main.py`: its message says the check ran with an in-process test client. It did not: Starlette's test client needs a package the starter does not pin. The same three checks were then run against the booted engine with curl on 127.0.0.1:8280 (health 200, a run without the key 401, with the key a note added and `GET /api/doc` showing it at revision 1).

## main.py: ROUTERS is the one place routers are mounted · 0.2.0 (app/main.py)

FormCAD's `main.py` shape. `ROUTERS` lists every router module with its prefix, and `register` mounts them in that order; a module named there that does not exist is skipped (only when the missing module is that one, so a broken import inside a router still fails loudly). A feature is a new router module plus one line in `ROUTERS`, which is how the contract's clause 4.12 reads for an app that mounts from a list. The lifespan writes the window key, starts the log and binds the live hub to the running loop. When `frontend/dist` (or `FORMSTARTER_DIST`) holds a built window, the engine serves it at `/` and puts the window key into `index.html` once; the API's own description pages stay off unless `FORMSTARTER_API_DOCS=1`. CORS lists the window's two development origins only; the guard's own origin check is the real gate.

## The live channel · 0.2.0 (app/routers/live.py)

FormCAD's events hub under the name the starter's window uses: a websocket at `/api/live`, the window key as `?token=`. On attach it sends the current `{"type": "doc", "revision": n}`, so a window that reconnects knows at once whether to read the document again, then every message the engine publishes: a `doc` event per change, and the outside-agent questions (`consent`, `consent_done`) described with the consent service. The engine never pushes the notes themselves; the window reads `GET /api/doc` when the revision moves, so a missed message cannot leave it showing stale notes. Publishing is thread-safe (commands run in worker threads) through the loop bound at start. At most 32 windows attach at once; the 33rd is closed with 4429.

## The document, undo and redo routes · 0.2.0 (app/routers/doc.py)

`GET /api/doc` is `{"notes": [...], "revision": n}`, read under the document's lock so the list and the number belong together. `POST /api/undo` and `POST /api/redo` take an optional `{"steps": n}` (1 to 200) and answer `{revision, labels, label}`: the titles of the commands taken back or put back, newest first, which is what an Edit menu or an agent shows. An undo with nothing to undo is not an error: it answers an empty `labels` and the unchanged revision. `GET /api/history` lists the titles waiting on each side, for a menu that greys out.

## The catalogue and run routes · 0.2.0 (app/routers/commands.py)

`GET /api/commands` gives the registry's catalogue, one `{name, title, summary, params, readOnly}` per command, which is what the window builds its palette and keys from. `POST /api/commands/run {name, params}` runs one through the runner in a worker thread (the document's lock may wait). An unknown name is 404 with the sentence, a refused parameter or a refusal from the command is 422 with its sentence, so the window can show the engine's own words.

## Health and capabilities · 0.2.0 (app/routers/system.py)

`GET /api/health` is the one route open without the window key: the launcher's doctor, the shell and the Vite proxy ask it before they hold a key. It answers `{"ok", "app", "version"}` and nothing about the computer. `GET /api/capabilities` (behind the key) says the version, the platform, the data folder and where that folder came from, and whether this is the desktop build, as FormCAD's does without the kernel.

## A command that fails leaves the notes as they were · 0.2.0 (app/doc/document.py)

`Document.change` puts the notes back from its snapshot when the command raises, so a command that refuses halfway through (an author's command that changes two things and fails on the second) leaves neither a half-made change nor an undo step behind.

## Three example commands and the runner · 0.2.0 (app/cmd/commands/notes.py, app/cmd/runner.py)

`note.add {text}`, `note.remove {id}` and `note.clear` are the examples an author reads before writing their own: each is a plain function of the document and its checked parameters, raises `CommandError` with a sentence when it cannot do what it was asked (empty text, an id that is not there), and returns a small result. None of them knows about undo: `runner.run` wraps every command that is not read-only in `Document.change`, which takes the snapshot and makes the undo step under the command's title, so every command an author adds is undoable without writing an inverse. A command that only reads runs under the document's lock and leaves no step. The runner is the one entry point for the window's route, the MCP tools and the command line, so they cannot disagree.

## The command registry · 0.2.0 (app/cmd/registry.py)

The one catalogue of section 5 of the contract. As in FormCAD, a command is a function under `app/cmd/commands/` with a `@command(...)` decorator, and the registry imports every module in that folder the first time anything asks, so adding a command is one new file or one new function and no edit to a core. FormCAD's entry carries aliases, groups and menus for its command line; the starter's carries what the contract asks of every command and nothing else: `name`, `title`, a one-sentence `summary`, typed `params` (each `name`, `type` of `string`, `integer`, `number` or `boolean`, `summary`, `required`, and `maxLength` for a string that has one) and `readOnly`. From that one entry come the catalogue route, the MCP tools' input schemas (`schema()`) and the command line's checks (`clean()`), which refuses unknown parameters, missing required ones and values of the wrong type with a sentence naming the parameter. A boolean is not accepted as a number.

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
