# Agents and MCP

An agent program reaches FormAnything three ways: the dock in the window, the MCP server, and the command line. All three use the engine the window uses, so what an agent does is in the window at once. The MCP server has 60 tools (35 only read, 18 wait for the person), listed in `agents/manifest.json`, over two transports: stdio (`./formanything mcp`) and HTTP on the engine's `/mcp`, which the dock's tabs use. The server is `backend/app/mcp.py`, the tools are made from the one table of operations in `backend/app/operations.py`, and the routes are in `backend/app/routers/mcp.py`. The user-facing page is [[Manual-Agent-Dock]].

## The programs

| Program | Command | Install line the dock's Install button runs when it is missing (macOS and Linux) |
| --- | --- | --- |
| Claude Code | `claude` | `curl -fsSL https://claude.ai/install.sh \| bash` |
| Codex | `codex` | `npm install -g @openai/codex` |
| Cursor | `cursor-agent` | `curl https://cursor.com/install -fsS \| bash` |
| Antigravity | `agy` | `curl -fsSL https://antigravity.google/cli/install.sh \| bash` |
| Grok Build | `grok` | `curl -fsSL https://x.ai/cli/install.sh \| bash` |
| OpenCode | `opencode` | `curl -fsSL https://opencode.ai/install \| bash` |
| Ollama | `ollama` | `curl -fsSL https://ollama.com/install.sh \| sh` |

On Windows each has its own line (PowerShell's `irm ... \| iex` for Claude Code, Cursor, Antigravity, Grok Build and Ollama, `npm install -g` for Codex and OpenCode), from `backend/app/services/agent_lookup.py` and `agent_programs.py`. Ollama is a model server, not an agent: its tab opens the model you chose, and the Assistant can use it as a provider.

FormAnything installs a program only when you press its Install button in the dock (or Install [program] in the palette): the maker's line above runs in a visible tab (PowerShell on Windows, your login shell elsewhere), and the program opens when it is done. It never signs one in and never sees a sign-in. Sign in once in a terminal as the program says.

`./formanything agents status` says, program by program, where it is found and its version, whether it is signed in, where FormAnything is registered with it and which line starts it. On the machine used for this page it found Claude Code 2.1.332, not signed in, and none of the other three.

## The dock

**Agents** in the status bar, or Ctrl+J, opens the dock at the bottom or the right of the window. It holds Chat, which talks to Claude Code in the panel, shell tabs, a tab for each program that is installed, the Assistant (FormAnything's own, with the language model set in Preferences, Providers; it runs the window's commands and is not an MCP client), and Agent calls, which lists every call an agent makes to FormAnything, from the dock, from outside or from the command line. A program's tab starts in the open project's folder, connected as the `formanything_tab` server with a token of its own that ends when the tab closes. The first time it opens, a guide of five steps shows what is where.

## Outside the window

- `./formanything run mcp` is the MCP server on stdio (`./formanything mcp` still works), and `./formanything run mcp --check` prints one line saying whether it answers and with how many tools. In a run on a scratch data folder it answered `initialize`, listed its tools (42 at the time of that run; `agents/manifest.json` now lists 62, 37 marked as only reading and 18 that wait for the person), answered `formanything_projects_list`, refused an unknown project with an error code and refused an unknown tool as a protocol error.
- `./formanything claude`, `codex`, `cursor`, `antigravity` and `grok` start a program with the server for that run only. `--in <folder or project id>` starts it in an app's folder, and a first message goes after `--`.
- `./formanything agents install --dry-run` says what registering with Claude Code, Codex, Cursor, Antigravity, Grok Build and OpenCode would change for your account, and `agents install` does it, backing up each file first. It writes Claude Code's user scope (through `claude mcp add --scope user` when the program is there), Codex's config.toml in the .codex folder of your home, Cursor's mcp.json in the .cursor folder, Antigravity's mcp_config.json in the .gemini config folder, Grok Build's `[mcp_servers.formanything]` in the config.toml of the .grok folder, and OpenCode's opencode.json in your config folder. One program's name after `install` limits it to that one. `./formanything agents status` reads it all back.
- `./formanything cli` is the command line, and it counts as an agent.

Antigravity 1.5.18 was seen reading only its user file, `~/.gemini/config/mcp_config.json`, before sign-in, never a project's `.agents/mcp_config.json`. So an Antigravity tab and `./formanything antigravity` lend FormAnything's entry, with no token, into that user file for the run and put your own file back when the program closes. What it reads after sign-in is not known. Grok Build reads a folder's `.mcp.json` in Claude Code's format, so a Grok Build tab lends its entry there and gives the file back when it closes; Grok Build takes no first message on its command line, so it is typed into the tab once it is ready. An OpenCode tab is connected to FormAnything's tools too, but `./formanything` has no `opencode` command of its own. Claude Code, Codex, Cursor and Antigravity were real in the checks and none was signed in; Grok Build was checked with a stand-in, and OpenCode and Ollama in the dock were not run here.

### Connecting by hand

Any MCP client that starts a program on stdio can run FormAnything's launcher with `mcp`: the command is the full path of `formanything` in your clone (or the installed app's own launcher) and the argument `mcp`. The project files `.mcp.json` (Claude Code and Grok Build), `.codex/config.toml` and `.cursor/mcp.json` in this repository already do this for an agent working in the repository.

## What asks you first

An agent may read anything at once. A call that runs a program, brings code from the network or writes outside FormAnything's data folder waits for you: making an app, opening a folder not yet on the list, writing the spec, pulling a source, starting or stopping a build step, changing where Rust builds, choosing the registry folder, preparing or checking a submission. The window shows who asked, in which project, what for and why, with **Deny**, **Allow once** and, for a dock tab in one of your projects, **Always allow in this project**; Escape denies, an unanswered question is refused after 90 seconds, and with no window open the call is refused as `no_window`. Writing a brief in Idea, reading the stage texts and every read never ask.

**Always allow in this project** is for one program in one project. Its later steps there run without a question and stay in Agent calls, marked "done, allowed by trust". The status bar names the trust, and Preferences lists it under Trusted agents with **Take back**, which works at the next call. Three kinds of step ask every time and show no Always button: making a new app, every Submit step, and stopping a build that tab did not start. An agent outside the dock, such as the command line or an outside MCP client, is never trusted. An agent cannot grant trust, and it never carries to another project, so adding a folder to your projects or changing where every app builds asks every time. Changing where Node and Python are (Preferences, Where tools are) asks too, since it decides which programs later builds run.

**A question nobody answered** is kept, not lost. The agent is told you did not answer and may ask once more; the status bar shows "1 missed question", and its card lists what was asked, the arguments and who asked. **Allow when it asks again** lets that same step, with the same arguments, from the same program in the same project, run once within 30 minutes; **Dismiss** forgets it. Only you can do either, and the list lives in the engine's memory only.

**An agent proposes, you decide.** After a review an agent proposes the next round's items with `idea_propose`. It cannot accept or drop them, order the brief, start a round or tick an item done, and it never sets an app's icon: it asks you for your own image.

## Follow

While an agent calls FormAnything's tools, the window goes to the page the call concerns, and the status bar says who is doing what. The page is chosen from the operation's name: `idea_*` Idea, `projects_*` Project or New, `family*` and `source_*` Family, `spec_*` Spec, `check*` and `contract` Check, `build_*` Build, `submit_*` Submit, `stage_*` nowhere. It holds still while you type, while the command palette is open and just after you chose a page. **Follow** in the status bar turns it off and on, and so does Alt+Shift+F.

## The skill packs

`skills/` holds three packs: `formanything-driving` (using the tools step by step), `form-app-author` (how a Form app is made, clause by clause; Apache-2.0) and `formanything-harness` (changing FormAnything's own code). `.claude/skills`, `.agents/skills`, `agents/manifest.json` and the driving pack's tool reference are written by `./formanything agents sync`; never edit them by hand. `./formanything agents check` (run in CI) fails when they no longer match the MCP server.

## On Android

The Android app has no stdio launcher, no shell tabs and no Chat. Its dock has the Assistant and the Termux agents tab, which starts Claude Code, Codex, OpenCode or Grok Build inside Termux (see [[Android]]). The engine publishes its address, its window key and `/mcp` to other Form apps signed with the same key through the shared engine provider; whether a Termux agent reaches FormAnything's tools from there has not been checked.

## Related

[[Architecture]] · [[Engine]] · [[Manual-Agent-Dock]] · [[Troubleshooting]]
