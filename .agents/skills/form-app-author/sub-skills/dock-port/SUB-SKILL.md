---
name: dock-port
description: Keeps the family's shared agent dock module working in a Form app, copied unchanged into frontend/src/dock and checked against its MANIFEST.json, reached only through the app's own dock-adapter.ts, where the template keeps each of the module's sixteen engine clauses, and moving to a new module version; the clauses themselves are dock-contract's. Use when the dock check fails, when moving to a new dock version, when changing what the dock offers, or when the engine's terminal, agent program, chat or consent routes change.
---

# Dock port

## Purpose

Keep the agent dock (terminal tabs, the agent program tabs, Chat, the outside-agent questions) present and unedited, and the engine and adapter that serve it correct. Hands back a dock that passes the hash check, an adapter that names only what the engine provides, and port notes that say which engine clauses are left out, if any.

## Preconditions

An app made from the template: it already carries module 2.3.1, its adapter and the engine services for it, and `agents check` passes. Read `frontend/HASHOUT_LOG.md`, whose dock entries are the port notes.

## The one rule

`frontend/src/dock/` is the family's shared module, the same in every app. It is never edited, not one byte, not to fix a typo (contract 6.14, a MUST). `MANIFEST.json` names the module (`dock`), its version and the SHA-256 of every other file in the folder; `./[id] agents check` and `formapp.py validate` both hash the folder and fail on any file that differs, is missing or is extra. Why: one module in many apps stays one module only if no app forks it; a fix goes to the source app, which cuts a new version every app copies whole.

Everything app-specific lives outside the folder:

| File | What it is |
| --- | --- |
| `frontend/src/dock-adapter.ts` | The adapter: one object of type `DockAdapter` from `dock/adapter.ts`, plus mounting the dock in the shell and registering its window commands (`dock.toggle`, `dock.terminal`); the module itself answers the `Mod+J` chord. |
| `frontend/src/styles/dock-tokens.css` | Sets every `--dock-*` property the module reads from the app's tokens. The module's own `dock.css` is linked unchanged. |
| `frontend/src/io/terminal-api.ts`, `io/chat-api.ts`, `io/outside-agents.ts` | The clients the adapter calls, with the window key. |
| `backend/app/routers/terminal.py`, `routers/agents.py`, `routers/chat.py` | The engine's routes for terminals, agent program status, outside-agent consent and Chat. |
| `backend/app/services/terminal.py`, `agent_programs.py`, `agent_lookup.py`, `chat.py`, `consent.py` | The engine's work behind those routes. |

## The adapter

The adapter tells the module who the app is and how to reach the engine. In the template it gives: `words` (the app's name, what the person's work is called, a lead sentence and an example request, the start command); `placement` (where the dock sits and its sizes, stored under `[id].agentDock`); `chordLabel`; `tabs()` (the built-in tabs it offers: chat, shell and the agent program kinds); `classes` (the app's control classes, so the dock looks native); `t` (sentence substitution); `onTheme`; `keyHeaders`; `errors` (`message` and `kind`, mapping engine answers to `refused`, `unreachable`, `notInstalled`, `oldEngine`, `busy`); `terminal` (`list`, `open`, `restart`, `close`, `channel`); `agentStatus`; `chat` (`status`, `start`, `send`, `stop`, `answer`, `modes`, `subscribe`); `consent` and `storedChoice`.

A member the engine cannot serve is left out of the adapter, and the module hides what depends on it. Change words and placement freely: update `WORDS`, `LEAD` and the `example` when the app's document stops being notes.

## Where the template meets the sixteen clauses

`frontend/src/dock/CONTRACT.md` states them; `sub-skills/dock-contract/SUB-SKILL.md` says each in plain words, with what every one of the five programs (Claude Code, Codex, Cursor, Antigravity, Grok) needs from the adapter and the engine. This table is only where the template keeps each clause, for finding the file to change.

| Clause | Asks | In the template |
| --- | --- | --- |
| 1 The caller | Every route acts for the window's caller; an agent's credential is never accepted for dock routes. | the window key in `core/guard.py` |
| 2 Stream authentication | Streams authenticate the app's way; a ticket is single use and short-lived. | the key on the WebSocket query |
| 3 The record | Terminals are `{id, title, alive, kind}` (and `tip`); `list()` oldest first. | `GET /api/terminal` |
| 4 Open | `open(kind, {cols, rows, prompt, resume})`; a token is never a program argument. | `POST /api/terminal`, `POST /api/terminal/agent` |
| 5 Restart | Keeps the id, restarts the program; may be left out. | `POST /api/terminal/{id}/restart` |
| 6 Close | Kills the program; safe to repeat. | `DELETE /api/terminal/{id}` |
| 7 to 9 The channel | Replay scrollback on every attach, report exit, accept input and resize, never block the program. | `/api/terminal/{id}/stream` |
| 10 Status | One cheap call for every agent program offered: installed, version, install line, signed in. | `GET /api/agents/status` |
| 11 Launching an agent program | The MCP address and a per-tab token reach the program through its environment or a 0600 file, never its command line; the engine strips its own secrets. | `services/terminal.py`, `agent_programs.py` |
| 12 Chat events | Either an own pane, or `status`, `send`, `subscribe` with the event set the clause lists. | `/api/agent/claude/...` routes in `routers/chat.py` |
| 13 Refusals | Fixed codes distinguish refused, unreachable, not installed, old engine, busy. | `errors.kind` in the adapter |
| 14 Availability | Which tabs this caller may use, read cheaply. | `tabs()` and `available` from `/api/terminal` |
| 15 Consent | Outside agents' changes wait for an answer in the window; a standing choice `ask`, `allowed` or `blocked`, sealed against edits. | `routers/agents.py`, `services/consent.py`, `io/outside-agents.ts` |
| 16 Versions | The engine reports the contract version it implements. | `contract` in `/api/terminal` and `/api/agents/status` |

An engine that leaves a clause out says so in its port notes (an entry in `frontend/HASHOUT_LOG.md` or `backend/HASHOUT_LOG.md`), and the adapter leaves the matching member out (contract 6.16, a review MUST).

## Moving to a new dock version

1. Take the new version's whole folder from the source app named in its `CONTRACT.md` (FormVis writes `MANIFEST.json`), at a released tag.
2. Replace every file of `frontend/src/dock/` with it, byte for byte, `MANIFEST.json` included; remove files the new manifest no longer lists. Do not open any file to change it.
3. Read the new `CONTRACT.md` section for that version. Change the adapter, the dock tokens and the engine only where it says something new is asked or offered.
4. `./[id] agents check` (the hashes), `npm run typecheck` and `npm run build` in `frontend/`, boot, open the dock, and run the throttled check of `sub-skills/window-and-tokens/SUB-SKILL.md` with the dock open.
5. One commit for the folder, one for the adapter and engine changes, each with its HASHOUT entry; `NOTICE.md` names the module and its version.

## Gate

Done when `./[id] agents check` reports the dock module matches its hashes, `formapp.py validate` has no 6.14 or 6.15 line, the dock opens and a terminal tab starts in the running app, and any engine clause left out is named in the port notes with the matching adapter member removed.

## Hands back

The dock version, the `agents check` line, what was opened and seen in the running dock, and the port notes changed.
