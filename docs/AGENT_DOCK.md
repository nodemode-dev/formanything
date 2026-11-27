# The agent dock in FormAnything

FormAnything carries the Form family's dock module, version 2.2.1, in `frontend/src/dock/` (the same bytes as every family app, checked against its `MANIFEST.json` by `./formanything agents check`). The module never talks to the engine: `frontend/src/dock-adapter.ts` turns its calls into the engine's routes and sockets, and the engine in `backend/` delivers the sixteen clauses of `frontend/src/dock/CONTRACT.md` and its 2.1.0, 2.2.0 and 2.2.1 sections. This file says how each clause is met here, how each of the four agent programs is found, started and connected, and what was run on this machine to show it. Version 0.4.0.

The dock opens from the Agents item in the status bar or with Ctrl+J (Cmd+J on a Mac), at the bottom of the window or on the right (from 960 px of window width), and remembers its side, size, open state and last tab in `formanything.dock` in the window's storage; the page's first script reads the same entry, so the dock is in its place before the first paint.

## Clause by clause

| Clause | How FormAnything meets it |
| --- | --- |
| 1 The caller | Every dock route (`/api/terminal`, `/api/claude/tab`, `/api/agents/*`, `/api/chat/*`, `/api/consent/answer`) needs the window key; an agent's token is never accepted there (`routers/terminal.py` `window`, `services/window_key.py`). Tabs and Chat belong to the person; a list returns all of them, since one engine has one person. |
| 2 Streams | A terminal or Chat socket is admitted by its first message, `{"type": "window", "key": ...}`, within ten seconds; no ticket is needed. |
| 3 The record | `{ id, title, alive, kind, tip }` with `code` and `signal` once ended, which the adapter turns into the tab's `status` ("Ended with code 1"). `kind` is `shell`, `claude`, `codex`, `cursor`, `antigravity` or `agent`; `tip` is the working folder. |
| 4 Open | `POST /api/terminal` (shell), `/api/claude/tab` (with `prompt`, typed into a Claude Code tab already running in the same folder, or `resume`, always a new tab) and `/api/agents/tab` for the other three. Sizes are clamped to 10 to 500 columns and 4 to 200 rows. A tab opened while a project is open starts in that project's folder; without one, in the home folder. |
| 5 Restart | `POST /api/terminal/{id}/restart` keeps the id, clears the scrollback and sends a reset; refused with a sentence for the Agent calls tab, which runs no program. |
| 6 Close | `DELETE /api/terminal/{id}` stops the program, revokes the tab's token, gives back a lent MCP entry, and answers ok for an id already gone. |
| 7 Engine to window | Output as text frames, undecoded; on every attach the scrollback (up to 256 KiB, an empty string counts) and then, if the program has ended, the exit as a binary JSON frame. |
| 8 Window to engine | `{"type": "input"}` and `{"type": "resize"}` JSON frames; anything else is ignored. |
| 9 The rest | Several attachments per tab, each with the replay; a reader more than 4000 chunks behind loses output, the program is never blocked; no keep-alive. |
| 10 Status | `GET /api/agents/status` answers for the four programs in one request, cached for a minute and warmed when the dock lists its tabs; the adapter reads it as soon as the dock is open, so the buttons are there before the terminal emulator has loaded. |
| 11 Launching | The program learns the MCP address and its tab's token from its environment or a 0600 file, never its command line; a shell gets neither; the token ends with the tab; the engine sets the folder and drops its own secrets from the environment. Each program's way is in the next section. |
| 12 Chat | The module's own Chat pane over `claude -p` in stream JSON (`services/chat.py`): status, send, start with three modes, stop, permission answers, replay from the start, `state` with the session for "Continue in Claude Code". |
| 13 Refusals | Fixed codes (`window_key`, `not_installed`, `busy`, `no_pty`, `folder_missing`, `start_failed`, `bad_request`) mapped by the adapter to `refused`, `notInstalled`, `busy`, `unreachable` and `oldEngine`. A window that is not the one holding the key shows the top bar's sentence for a refusal, never "not reachable". |
| 14 Availability | `tabs()` offers Chat, the shell and the four programs, or Chat alone when the engine has no pseudo-terminal support. |
| 15 Consent | FormAnything asks in the window: each question is offered as Deny or Allow once, Escape denies, it expires after two minutes, and it is withdrawn when another window answered, the time ran out or no window was left. A call whose agent hangs up keeps waiting until one of those; that is a gap. After a reload the window reads the questions still waiting. Only the window key answers. No standing setting (`storedChoice`) is offered, so the module shows no Outside agents entry. |
| 16 Versions | `/api/terminal` and `/api/agents/status` report `contract: "2.2.1"`; the adapter treats any major other than 2 as an older engine. |
| 2.1.0 | Chat is the module's pane, not the app's, so the ask-line options for an own pane do not apply. |
| 2.2.0 | The adapter is `DockAdapter<'antigravity'>` and lists the four kinds; each gets a head button and a More agents row; part names (`launch.codex`, `menu.launch.cursor`, `tab.antigravity`) are what the checks here click; a tab's status line shows how its program ended. |
| 2.2.1 | The module's two guide sentences that name the other three programs are shown as the module writes them. |

## One window holds the key

The engine gives its window key to the first page that asks. While that page is present (one of its live streams is admitted, or it used the key in the last 15 seconds; the window beats every 4 seconds) every other page is told that FormAnything is already open in another window and can only read. When the page has gone (2.5 seconds after its last live stream closed, so a reload of the same tab, which keeps its key, never notices) the next page that asks gets a fresh key and works fully; a page that comes back with the old key is refused and shows the note.
