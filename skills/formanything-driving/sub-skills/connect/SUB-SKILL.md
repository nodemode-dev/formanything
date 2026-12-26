---
name: connect
description: "Reaching FormAnything's engine as an outside agent: the formanything MCP server and its 42 tools, the ./formanything cli command line, the launcher's arms for the five programs, which engine a call lands on, the data folder, the twelve tools that wait for the person's approval in the window and what is refused when no window is open. Use when the formanything tools are missing, a call says the engine is not answering, a project seems to be missing, or a client (Claude Code, Codex, Cursor, Antigravity) needs setting up."
---

# connect

## Purpose

Get one working path to FormAnything's engine and know, before the first change, which calls will run, which will wait for the person, and which will be refused. Hands back the path in use (MCP or command line), the engine's mode and data folder, and the list of projects.

## Preconditions

A FormAnything checkout with its install done (`./formanything_oc_install`), or the desktop app. Nothing else: this sub-skill is the first one loaded in a session.

## The two paths, one engine

Both paths call the engine's own routes, so they do exactly what the window does and the person sees the result in the window.

| Path | How it starts | Best for |
| --- | --- | --- |
| MCP server `formanything` | `./formanything run mcp` on stdio (`./formanything mcp` is the same; `run mcp --check` says on one line whether it answers); a running engine also answers `POST /mcp` | an agent program with MCP: Claude Code, Codex, Cursor, the dock's tabs |
| Command line | `./formanything cli [command] ...`, JSON on standard output | a terminal, a script, or a client with no MCP |

The tools are named `formanything_[operation]`, one per operation of the engine's table, in groups:

| Group | Tools |
| --- | --- |
| projects | `formanything_projects_list`, `_new`, `_open`, `_show`, `_forget`, `_tree`, `_file` |
| check | `formanything_check`, `formanything_check_last`, `formanything_check_folder` |
| contract and family | `formanything_contract`, `formanything_family`, `formanything_family_app`, `formanything_family_rights` |
| source and skills | `formanything_source_get`, `_list`, `_files`, `_read`, `_search`, `_search_all`, `_remove`; `formanything_skills_list`, `_read` |
| spec | `formanything_spec_init`, `_read`, `_cite`, `_write`, `_undo`, `_borrow` |
| build | `formanything_build_steps`, `_start`, `_options`, `_status`, `_cancel` |
| submit | `formanything_submit_status`, `_choose`, `_prepare`, `_check`, `_commands`, `_files` |

FormAnything 0.15.0 answers 62 tools. The command line has the same operations as commands, the name split at its first underscore (`./formanything cli projects list`, `./formanything cli source get formcad`, `./formanything cli submit status tidechart`), with these exceptions: `check [id-or-folder]` covers `check` and `check_folder`, the last report is `last-check [id]`, `family-app`, `family-rights` and `kit-fixes` are one word each, and `source search-all` takes a hyphen. `./formanything cli --help` and `./formanything mcp --list-tools` print the live lists. Arguments and their names come from the live tool list or from `references/tools.md` in this pack, which `./formanything agents sync` writes from the same table. Never guess an argument name: a near miss fails at call time.

## Setting up a client

The repository carries the wiring; nothing needs writing by hand.

- Claude Code: `.mcp.json` at the repository root runs `./formanything mcp`. Open the session in the checkout.
- Codex: `.codex/config.toml`. Cursor: `.cursor/mcp.json` and the rule `.cursor/rules/formanything.mdc`. Each runs the same command.
- Any other client: the command is `[checkout]/formanything mcp`, stdio.
- The launcher's arms start a program already connected: `./formanything claude` in the checkout, and `./formanything claude|codex|cursor|antigravity|grok --in [folder or project id]` in an app's folder, with the `formanything` server registered for that run only. A first message for the program goes after `--` (`./formanything claude --in [id] -- "[text]"`), or in `FORMANYTHING_MESSAGE`, or in a file named by `FORMANYTHING_MESSAGE_FILE`; it arrives as one argument, with a leading dash and `&`, `%` or `$` intact. `./formanything agents status` says per program whether it is installed and signed in, where the server is registered and the line that starts it.
- For use outside the checkout, `./formanything agents install` registers the server with Claude Code, Codex, Cursor, Antigravity and Grok (`~/.grok/config.toml`) for the person's account (`--dry-run` shows what it would change first) and copies this pack and `form-app-author` to their skills folders; `./formanything agents status` says, program by program, whether it is installed and signed in, where the server is registered and which arm starts it. It changes the person's settings, so ask before running it.
- A tab of FormAnything's own agent dock is already connected, in the open project's folder, as the `formanything_tab` server with a token of its own (`agent-dock`).

The same files also wire `formmcp`, the family's general server. This pack covers only `formanything`.

## Which engine a call lands on

The server and the command line look for a running engine whose data folder is the same as theirs: first the port written in the data folder's `engine.port` (the desktop app's), then `FORMANYTHING_PORT` (default 8269). An engine that answers `/api/health` with another data folder is never used.

- The MCP server sends every tool call to that engine's `/mcp`, so the window sees it and can approve it. With no such engine, or with `./formanything mcp --local`, the tools run inside the server's own process against the same data folder.
- The command line sends reads to that engine over HTTP and runs everything else in its own process; the window still hears of a write, because the command line nudges the running engine after it.

| Variable | What it moves |
| --- | --- |
| `FORMANYTHING_HOME` | the data folder: the projects list, each project's last check, pulled sources |
| `FORMANYTHING_PORT` | the engine's port (default 8269) |
| `FORMANYTHING_CALLER_DIR` | the folder relative paths mean; the launcher sets it to the folder the command was typed in |

For experiments, point `FORMANYTHING_HOME` at a scratch folder so the person's real list is untouched.

## What waits for the person, and what is refused

Each tool carries its marks in the tool list: `readOnlyHint` true for a tool that changes nothing, and in `_meta`, `formanything/approval` true for a tool that waits for the person. Its description ends with "Needs the person's approval in the FormAnything window." when it does. The marks win over this page.

One rule decides: a tool that runs a program, brings code from the network or writes outside FormAnything's data folder waits for the person; a tool that only reads never does.

- **Reads never wait:** listing and showing projects, the tree and files, the contract, the family list (one public index file) and `family_rights`, the last check, listing, reading and searching pulled source and skills, reading the spec, the build steps and a step's log, the submission's status, its commands and its files.
- **Writes inside the data folder run at once, and the person sees them in the window:** forgetting a project, a check (FormAnything's own checker reads the project and keeps its report in the data folder), removing pulled source, cancelling a build step, opening again a folder already on the list, a `formanything_source_get` whose tag is already here. Say what you are about to change before you call them.
- **These wait for the person (eighteen tools; `formanything_projects_forget`, `formanything_source_remove`, `formanything_build_tools` and `formanything_check_folder` of a folder outside the listed projects also ask):** `formanything_projects_new` (writes a new folder), `formanything_projects_open` of a folder not on the list yet (its files become readable through the tools), `formanything_spec_init`, `_cite`, `_write`, `_undo` and `_borrow` (write into the project), `formanything_source_get` when it fetches (brings code from the network), `formanything_build_start` (runs the project's launcher), `formanything_build_options` when it changes the Rust folder or jobs (decides where later builds write), `formanything_build_cancel` while a step runs (stops the person's build), `formanything_submit_choose` (decides where Prepare writes), `formanything_submit_prepare` (writes the submission folder) and `formanything_submit_check` (runs the registry's checker). The window asks with Deny and Allow once, and, in a dock tab opened in one of the person's projects, Always allow in this project; nobody answering for 90 seconds counts as no.
- **With Always allow, in a dock tab, most of these run at once.** The person's answer is kept for that project's folder and your program: `spec_*`, `source_get`, `build_start` and `build_cancel` of your own build then run with no question and show in Agent calls as allowed by trust. It never covers `projects_new`, `submit_choose`, `submit_prepare`, `submit_check` or `build_cancel` of a build you did not start (they ask every time), `projects_open` of a new folder or `build_options` (about other projects), or any call from outside the dock, including the command line, which asks every time. You cannot give, widen or take back trust; `formanything_trust_list` only reads it.
- **Person-only, not even a question:** `formanything_idea_settle` and `formanything_idea_reopen` answer `declined`, and ticking an item done has no tool (`stages`, `idea-step`).

A gated tool is refused with one of three codes, each with a sentence to pass on:

| Code | Meaning | What to do |
| --- | --- | --- |
| `no_window` | no FormAnything window is open to ask | ask the person to open FormAnything, then call again |
| `declined` | the person chose deny | stop; do not call again unless they ask |
| `unanswered` | nobody answered within 90 seconds; the question is kept as a missed question and the message says the person did not answer and can see what you asked | ask the person to look at the window, then call again once with the same call; do not work around it. They may press Allow when it asks again, which lets that exact call run once within 30 minutes. `formanything_missed_list` shows what is kept |

The command line counts as an agent, since a command typed by an agent in a terminal cannot be told from one the person typed. With an engine running it sends a gated command to that engine, which asks in the window like any tool call; with no engine (or `--local`) it runs in its own process, where no window can be open, so a gated command such as `./formanything cli build start` or `cli projects new` is refused with `no_window`. Its help says so on each gated command. Run gated tools while the window is open, or let the person do them from the window, where nothing asks.

## Errors

Every refusal has one shape, from the MCP server and the command line alike:

```json
{"error": {"code": "not_found", "message": "no project has the id formdemo", "field": "id"}}
```

Branch on `code`, never on the message; `field` names the argument at fault. The command line exits 0 when done, 1 on a refusal or a check that fails, 2 on a usage error, 3 when the engine stopped answering. `references/errors.md` lists every code and the next step for each.

## When it fails

Work in this order. The first two are not problems this pack can fix.

1. No `formanything` tools at all: the client did not start the server. Check the client's MCP status; restart it in the checkout so it reads `.mcp.json`.
2. The server starts and every call fails with `python_missing` or a venv message: the install was not run. Ask the person to run `./formanything_oc_install`.
3. Isolate the server: run the same operation through `./formanything cli`. If that fails too, the engine is at fault, not the MCP wiring; report its error.
4. A tool name or argument that does not resolve: the client holds an old tool list. Restart the MCP server, then read `references/tools.md` again.
5. A project that was there is missing: another data folder is in use. `./formanything cli projects list` shows this data folder's list; compare `FORMANYTHING_HOME`.
6. `engine_gone` (exit 3): the engine stopped mid-call, often because the window closed. Call again once.
7. `engine_refused` with the message "Not Found" on a tool that exists: the running engine started before FormAnything was updated and lacks that operation's route (its health route's `routers` will not list the feature). Ask the person to restart FormAnything; `--local` runs the call in-process meanwhile.

## Gate

Connected means: one `formanything_projects_list` call (or `./formanything cli projects list`) answered with a list from the data folder you meant. Before the first gated tool, ask the person to keep the FormAnything window open.

## Hands back

The path in use, the data folder, and the project list.
