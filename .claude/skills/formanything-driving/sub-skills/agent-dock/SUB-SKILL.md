---
name: agent-dock
description: "FormAnything 0.15.0's agent dock and the programs it starts, Claude Code (claude), Codex (codex), OpenCode (opencode), Grok Build (grok), Cursor (cursor-agent), Antigravity (agy) and Ollama (ollama), its Assistant and Termux agents tabs, and its Install buttons: what each program gets in a dock tab (folder, the formanything_tab server, its own token, skills and instructions), how an agent inside a dock tab differs from one started outside, the Agent calls tab, the launcher's arms, and the one-window rule. Use when an agent finds itself in a dock tab, the person asks which program to use or why a program's button is missing, a tab's tools stopped answering, or an agent outside the window needs the same reach."
---

# agent-dock

## Purpose

Know where you are running and what that gives you, so every call reaches the right engine with the right credential and the person sees it. Hands back which program and server are in use, the working folder, and anything the person must do (install, sign in, open the window).

## Preconditions

None: load this first when the session started in a FormAnything dock tab, or when a program needs choosing. The tools themselves are `connect`'s.

## The dock

A panel at the bottom of the window or on the right (from 960 px of window width), opened from Agents in the status bar or with Ctrl+J (Cmd+J on a Mac); it remembers its side, size and last tab. It holds Chat (Claude Code answering in the panel), shell tabs, a head button for each installed program, a More agents menu with one row per program (installed, or not on this computer with its install line), and the read-only Agent calls tab, which appears at the first agent call and lists every agent's call to FormAnything, from a tab, from outside or from the command line, with how it ended.

A tab opened while a project is open starts in that project's folder; without one, in the home folder. A shell tab gets no token and no MCP address.

## The five programs in a dock tab

Every program tab gets the server `formanything_tab`: the launcher's `./formanything mcp` on stdio, which forwards each call to the engine's `/mcp` with the tab's own token. The token is made when the tab opens, works only at `/mcp`, is never on the program's command line, and is refused once the tab closes.

| | Claude Code | Codex | Cursor | Antigravity | Grok |
| --- | --- | --- | --- | --- | --- |
| Program | `claude` | `codex` | `cursor-agent` | `agy` | `grok` |
| Address and token | a 0600 file named by `--mcp-config`, deleted when the tab closes | its environment; the tab passes `-c` settings that name the variables, never their values | its environment; the entry is lent into the person's own `~/.cursor/mcp.json` with `${env:NAME}` references only and given back when the last Cursor tab closes | an entry with no token lent into the person's `~/.gemini/config/mcp_config.json` (the file the program reads before sign-in; the project's `.agents/mcp_config.json` is not read), restored on close | its environment; the entry is lent into the project's `.mcp.json` (the file Grok reads, in Claude Code's format) and given back byte for byte when the last Grok tab in that folder closes |
| Skills and instructions | `--plugin-dir` on a copy of `formanything-driving` and `form-app-author`, a tab note, and the read-only tools allowed without asking | the tab note as `developer_instructions`; the project's `AGENTS.md` and `.agents/skills` | the server's own instructions; the project's rules and `AGENTS.md` | the server's own instructions; the project's files | the server's own instructions; the project's `AGENTS.md` |
| Signed in, as the dock reports | yes or no | yes or no | not known | not known | not known |

Two more programs since 0.13.0. OpenCode (`opencode`) gets the same `formanything_tab` server from a private 0600 settings file in FormAnything's data folder, named by `OPENCODE_CONFIG` in its environment; the file holds no token (the server reads the tab's own variables) and goes when the tab closes. Its first message is typed once it is ready. Ollama (`ollama`) opens `ollama run` with the model chosen for Ollama in Preferences, Providers, or the first local model; it has no MCP server and calls no tool. Grok is labelled Grok Build everywhere.

The dock also has app tabs. Assistant is FormAnything's own small assistant: the person's chosen language model provider runs the window's own commands (the menus' commands) through tool calls; it is off until the person turns it on in Preferences, Providers, and it never calls MCP tools. On Android the dock has only Assistant and Termux agents: Claude Code, Codex, OpenCode and Grok Build run inside Termux when Termux reports them, started in a Termux session with no `formanything_tab` server.

A lent entry is given back exactly when the last tab using that folder's file closes: the file is restored byte for byte, or removed when FormAnything made it, so the project's `git status` is clean afterwards.

## Inside a dock tab, or outside

| | Inside a dock tab | Outside the window |
| --- | --- | --- |
| Server name | `formanything_tab` (in Claude Code, tools appear as `mcp__formanything_tab__formanything_...`) | `formanything` |
| Started by | the person's head button or menu row in the dock | the agent program itself, `./formanything claude` in the checkout, an arm `./formanything claude\|codex\|cursor\|antigravity\|grok --in [folder or project id]`, or `agents install` for the person's account |
| Credential | the tab's own token, ended with the tab | the agent token the launcher's server reads from the data folder |
| Working folder | the open project's folder | wherever it was started (`--in` picks it) |
| Packs | handed to it (Claude Code) or in the project | `.claude/skills` or `.agents/skills` of the folder, or the person's account after `agents install` |
| Gated calls | wait for Deny, Allow once or Always allow in this project in the window | wait for Deny or Allow once; never trusted |
| Seen in Agent calls | yes | yes |

Neither may use the window's routes: the person's key is never given to an agent, and a tab's token is refused there. A gated call with no window open is refused `no_window` from both.

## Trust, the first message and being followed

- **Trust.** The person can answer a question with Always allow in this project. The engine keeps it for that project's folder and your program, so your later gated calls in that project, from a dock tab, run at once and are still in Agent calls ("done, allowed by trust"). `formanything_trust_list` shows what is trusted; you cannot grant, widen or take back trust, and no token can. It never applies outside the dock, to another project (`projects_open` of a new folder, `build_options`), or to making a new app, any Submit step (`submit_choose`, `submit_prepare`, `submit_check`) or stopping a build you did not start: those wait for the person every time. A moved or replaced folder voids it, and you are asked again. Do not treat trust as leave to decide for the person.
- **The first message.** A tab the guide or the Idea pane opens starts with FormAnything's text as its first message: after `--` for Codex, `agent -- [text]` for Cursor, `--prompt-interactive=[text]` for Antigravity and as the last argument for Claude Code, always as one argument; Grok takes none on its command line, so the text is typed into its tab once it is ready. On Windows a text the command interpreter would misread is typed into the tab the same way, and Claude Code's note goes in a private file. If you were started without it, ask the person to press the guide's button, or call `formanything_stage_prompt` or `formanything_idea_prompt` yourself (`stages`, `idea-step`). A tab for an idea starts in the idea's own folder under the data folder, not in an app.
- **Following.** While you call FormAnything's tools the person's window goes to the page the call concerns, chosen from the tool's name (`idea_*` Idea, `projects_*` Project or New, `family*` and `source_*` Family, `spec_*` Spec, `check*` and `contract` Check, `build_*` Build, `submit_*` Submit, `stage_*` nowhere), and the status bar says who is doing what. It holds still while the person types. Nothing is asked of you; call the tool for the work in hand, not for a page.

## When something is missing

- **A program's button is not there.** The program is not installed where the engine looks: the override variable `FORMANYTHING_[PROGRAM]_BIN` (`CLAUDE`, `CODEX`, `CURSOR`, `ANTIGRAVITY`, `GROK`), the engine's PATH, the usual install folders, then the login shell's PATH. Its menu row has an Install button (and the palette Install [program]): the person presses it, the maker's install line runs in a visible tab, and the program opens when the tab ends; then they sign in once. Never press it for them.
- **The tab's tools stopped answering.** The tab was closed and opened again (a new token), or the engine restarted: ask the person to open a new tab.
- **The window says it can only read.** FormAnything is open in another page; only one window holds the key at a time. The second takes over a few seconds after the first has gone.
- **No agent turn starts.** The program is not signed in; the person signs in once in a terminal. Never sign in for them.

## Gate

Done when the server name, the program, the folder and whether gated calls can be answered (a window open) are known and said to the person.

## Hands back

The program and server in use, the working folder, and what the person must do first, if anything.
