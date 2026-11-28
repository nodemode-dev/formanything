# Agents

An agent program reaches FormAnything three ways: the dock in the window, the MCP server, and the command line. All three use the engine the window uses, so what an agent does is in the window at once.

## The four programs

| Program | Command | Install line the dock shows when it is missing |
| --- | --- | --- |
| Claude Code | `claude` | none was needed where this page was written: it was already installed |
| Codex | `codex` | `npm install -g @openai/codex` |
| Cursor | `cursor-agent` | `curl https://cursor.com/install -fsS \| bash` |
| Antigravity | `agy` | `curl -fsSL https://antigravity.google/cli/install.sh \| bash` |

FormAnything never installs a program, never signs one in and never sees a sign-in. Sign in once in a terminal as the program says.

`./formanything agents status` says, program by program, where it is found and its version, whether it is signed in, where FormAnything is registered with it and which line starts it. On the machine used for this page it found Claude Code 2.1.332, not signed in, and none of the other three.

## The dock

**Agents** in the status bar, or Ctrl+J, opens the dock at the bottom or the right of the window. It holds Chat, which talks to Claude Code in the panel, shell tabs, a tab for each program that is installed, and Agent calls, which lists every call an agent makes to FormAnything, from the dock, from outside or from the command line. A program's tab starts in the open project's folder, connected as the `formanything_tab` server with a token of its own that ends when the tab closes. The first time it opens, a guide of five steps shows what is where.

## Outside the window

- `./formanything mcp` is the MCP server on stdio. In a run on a scratch data folder it answered `initialize`, listed 42 tools (25 marked as only reading, and 14 that wait for the person, as `agents/manifest.json` lists them), answered `formanything_projects_list`, refused an unknown project with an error code and refused an unknown tool as a protocol error.
- `./formanything claude`, `codex`, `cursor` and `antigravity` start a program with the server for that run only. `--in <folder or project id>` starts it in an app's folder, and a first message goes after `--`.
- `./formanything agents install --dry-run` says what registering with all four would change for your account, and `agents install` does it, backing up each file first.
- `./formanything cli` is the command line, and it counts as an agent.

Antigravity 1.5.18 was seen reading only its user file, `~/.gemini/config/mcp_config.json`, before sign-in, never a project's `.agents/mcp_config.json`. So an Antigravity tab and `./formanything antigravity` lend FormAnything's entry, with no token, into that user file for the run and put your own file back when the program closes. What it reads after sign-in is not known. All four programs were real in the checks and none was signed in.

## What asks you first

An agent may read anything at once. A call that runs a program, brings code from the network or writes outside FormAnything's data folder waits for you: making an app, opening a folder not yet on the list, writing the spec, pulling a source, starting or stopping a build step, changing where Rust builds, choosing the registry folder, preparing or checking a submission. The window shows who asked and what for, with **Deny** and **Allow once**; Escape denies, an unanswered question is refused after two minutes, and with no window open the call is refused as `no_window`.

## The skill packs

`skills/` holds three packs: `formanything-driving` (using the tools step by step), `form-app-author` (how a Form app is made, clause by clause; Apache-2.0) and `formanything-harness` (changing FormAnything's own code). `.claude/skills`, `.agents/skills`, `agents/manifest.json` and the driving pack's tool reference are written by `./formanything agents sync`; never edit them by hand.
