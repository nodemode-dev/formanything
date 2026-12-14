---
name: dock-contract
description: "The agent dock's engine contract for an app's author, in plain words: the sixteen clauses of frontend/src/dock/CONTRACT.md (module 2.3.1) and its 2.1.0 to 2.3.1 sections, and what an app's adapter and engine must deliver for each of the five agent programs, Claude Code (claude), Codex (codex), Cursor (cursor-agent), Antigravity (agy) and Grok (grok), and the Install buttons. Use when writing or reviewing an app's dock-adapter.ts or its terminal, agent status, chat or consent routes, adding a program to the dock, or answering contract clauses 6.14 to 6.16 at review."
---

# Dock contract

## Purpose

Say what the dock needs from the app around it, clause by clause and program by program, so an author can tell whether their engine and adapter deliver it. Hands back, per clause, met, left out (with the port note that says so), or missing.

## Preconditions

An app made from the template, which already delivers every clause and all five programs; this sub-skill is for keeping that true while the app changes, and for reading a review question. Keeping the module's folder unedited and moving to a new module version are `sub-skills/dock-port/SUB-SKILL.md`. The contract's own words are in the app's `frontend/src/dock/CONTRACT.md`; where this page and that file differ, the file wins.

## The shape of it

The dock's code never calls the engine. It calls the adapter, a single object the app writes in `frontend/src/dock-adapter.ts`, and the adapter turns each call into the app's own routes and sockets. The contract says what an engine must make possible, without naming paths, headers or a language. An engine that cannot meet a clause says so in its port notes and the adapter leaves the matching member out; the dock then hides what depends on it.

## The sixteen clauses in plain words

**Who may call**

1. **The caller.** Every dock route and stream acts for the one caller the app recognises (its window key, or a session). Tabs and the Chat conversation are that caller's. An agent's credential is never accepted here: the dock belongs to the person.
2. **Streams.** A stream proves its caller the app's way: a short-lived single-use ticket, a first message carrying the key, or a cookie. The adapter hides the step.

**Terminals**

3. **The record.** A tab is `{ id, title, alive, kind }`, with `tip` (a tooltip, such as the working folder) when there is one. `kind` is `shell`, `claude`, `codex`, `cursor`, `antigravity` or `agent` (a read-only tab of agents' calls). The list comes back oldest first.
4. **Open.** Opening takes a kind, a size the engine clamps instead of failing, and for Claude Code an optional first prompt (which may be typed into a Claude Code tab already running, returning that tab) or a session to resume (always a new tab). A token is never a program argument.
5. **Restart.** Same id, the program started again, the screen cleared. Optional: without it, no restart button.
6. **Close.** Ends the program, and answers fine for a tab already gone.
7. **Engine to window.** The program's output, not decoded by the engine. Every attach replays the scrollback first and reports an ended program at once. Something is always sent on attach, even an empty replay, because a stream that closes before any data means "no engine".
8. **Window to engine.** Typed input and every resize; anything else is ignored.
9. **The rest.** Several attachments per tab, each with the replay. A reader that falls behind loses output or is closed; the program is never blocked. No keep-alive needed.

**Agent programs**

10. **Status.** One cheap call answers for every program the app offers: `installed`, `version` (or null), `install` (a command line to paste, never a sentence) and `signedIn` (true, false, or null when the engine cannot tell). A program left out is one the app does not offer. The answer is cached, since the dock asks whenever it opens.
11. **Launching.** The program learns the app's MCP address and a token made for that tab from its environment or from a file only the person's user can read (mode 0600), never from its command line. A plain shell tab gets no token. The token lives only while its tab is open. The engine sets the working folder and removes its own secrets from the child's environment.

**Chat**

12. **Chat.** Either the app gives its own Chat pane, or the adapter gives `status`, `send` and `subscribe` (and what it has of `start`, `stop`, `answer`, `modes`) and replays the conversation as the event list the contract names: state, user, blocks and their deltas, tools and their results, permissions when the engine asks, one result per turn, notices, reset and a usage meter.

**Refusals and availability**

13. **A refusal is not an outage.** The adapter tells the dock which it is: refused (shown as the engine said it), unreachable, not installed (the install line is shown), old engine, busy. Engines use fixed codes for these, not English the adapter must parse.
14. **Availability.** The app says cheaply which tabs this caller may use here, so a computer with no pseudo-terminal support offers Chat alone, or nothing.

**Outside agents**

15. **Consent.** Optional. An app that asks in the window gives each waiting call as a request with an id, the agent's name, what it asked, the answers the engine can honour (deny, once, always), what a standing yes would cover, when it expires and whether Escape denies. The engine can say a request is gone (caller hung up, time ran out, another window answered), and after a reload the waiting requests are shown again. Only the window answers. A standing choice (ask, allowed, blocked) is kept by the engine and sealed against edits made outside the app; an app that offers no standing choice shows no Outside agents entry.

**Versions**

16. **A number.** The engine reports the contract version it implements (2.3.1 now), so "too old" is decided by comparing numbers rather than by a missing route.

## The later sections in plain words

- **2.1.0** changes nothing an engine provides. An adapter may now say more: an own Chat pane is told when it is shown, hidden or closed; an optional ask line under every tab; the first-run guide counts its steps; the classes and tokens an app may rely on are listed in `DOCK_PUBLIC` and nowhere else; the folder must compile under the strict compiler options the section lists.
- **2.2.0** makes the agent kinds a list, with Antigravity the fourth. A kind is shown only when the adapter lists it in `tabs()` and the status reports it. An adapter that adds kinds is typed `DockAdapter<'antigravity'>`. A program's status may carry `note`, a whole sentence shown in its menu row. Every control has a part name (`launch.[kind]`, `menu.launch.[kind]`, `tab.[kind]`) for automation. A tab may carry a status line, such as how its program ended.
- **2.2.1** only rewords the guide's two sentences so they name the other three programs. Nothing for an adapter or engine to change.
- **2.3.0** adds Grok (`grok`) after Antigravity, offered like any further kind, and Install buttons: an adapter that gives `install(kind, { cols, rows })` has the engine run the maker's install line in a new visible tab (the template's `POST /api/agents/install`, refused with `no_install` for a kind with no line here), and the module opens the program when the tab ends. The dock now opens on Claude Code when it is installed.
- **2.3.1** draws the two Install buttons with the adapter's button class as well. Nothing for an engine to change.

## What each program needs from the app

The template does all of this; the table is what to keep when changing it. `[APP]` is the app's environment prefix and `[app]_tab` the server name a tab's program sees.

| | Claude Code | Codex | Cursor | Antigravity | Grok |
| --- | --- | --- | --- | --- | --- |
| Program the engine looks for | `claude` | `codex` | `cursor-agent` (or `agent` when its real path says cursor) | `agy` | `grok` |
| Where it looks | the override `[APP]_CLAUDE_BIN`, the engine's PATH, the usual install folders, then the person's login shell PATH | the same with `[APP]_CODEX_BIN` | the same with `[APP]_CURSOR_BIN` | the same with `[APP]_ANTIGRAVITY_BIN` | the same with `[APP]_GROK_BIN` |
| Clause 10: `signedIn` | read from its own status command | read from its own login status command | null unless the app has verified a status command | always null: it has no status command | always null |
| Clause 10: `install` | its published install line for the system | its package manager line | its published install line | its published install line | its published install line (finder 1.2.0 runs each in a visible tab for the dock's Install button) |
| Clause 11: how the address and token arrive | both in the environment; an MCP config passed to the program names the token only as a variable reference | both in the environment; configuration overrides on its command line name the variable, never its value | both in the environment; the tab starts in a folder of its own under the data folder, whose `.cursor/mcp.json` (0600) holds the entry with references to the variables, no secret | the tab starts in a folder of its own under the data folder, whose `.agents/mcp_config.json` (0600) holds the `[app]_tab` entry with the token itself, every other entry kept, and the entry is taken out when the tab closes | the tab starts in a folder of its own under the data folder, whose `.mcp.json` (0600, Claude Code's format, which Grok reads) holds the `[app]_tab` entry as `{type: http, url, headers}` with the token, taken out when the tab closes |
| Instructions and skills in a tab | a system note appended to its prompt; the read-only tools allowed | the note as its developer instructions | an always-applied rule and `AGENTS.md` in its folder | `AGENTS.md` and the driving pack in its folder | `AGENTS.md` in its folder; a first message is typed into the tab once Grok is ready, as it takes none on its command line |
| Adapter | its own head button and the ask line | listed in `tabs()` | listed in `tabs()` | listed in `tabs()`, adapter typed `DockAdapter<'antigravity' \| 'grok'>` | listed in `tabs()` when the engine's contract is 2.3 or later |

A tab never rewrites the repository's own agent files, which is why the template's Cursor and Antigravity tabs start in folders of their own (contract clause 6.20, a review SHOULD). An app that starts them in another folder instead must leave the person's files as it found them when the last tab using a lent file closes. Either way the token is revoked the moment its tab closes, and a question waiting for the person is withdrawn when its caller hangs up. Clauses 6.17 to 6.19 are what the checker reads of the same work: the repository's files per program, the four launcher arms and `agents status`, and the dock's four tabs in the manifest and the adapter.

## Procedure

1. Read `frontend/src/dock/CONTRACT.md` in the app; note the module version in `MANIFEST.json`.
2. For each clause, find the route or service that meets it (the template's are in `backend/app/routers/terminal.py`, `agents.py`, `chat.py` and `backend/app/services/terminal.py`, `agent_programs.py`, `agent_lookup.py`, `chat.py`, `consent.py`) and the adapter member that calls it.
3. For each program, open a tab with a stand-in program put on the path through the override variable: a small script that records its arguments, folder and environment names and calls the MCP address with the token. The token must be in the environment or a 0600 file, never in the arguments; a call with it must work while the tab is open and be refused after.
4. Write any clause left out in the port notes (`frontend/HASHOUT_LOG.md`) and remove its adapter member.

## Gate

Done when every clause has a route or a port note, each of the five programs was opened with a stand-in or the real program and the token checks of step 3 held, and the dock check (`./[id] agents check`) passes.

## Hands back

Per clause: met (where), or left out (the port note). Per program: real or stand-in, and what the token checks showed.
