---
name: connect
description: "Reaching FormAnything's engine as an outside agent: the formanything MCP server, the ./formanything cli command line, which engine a call lands on, the data folder, what waits for the person's approval in the window and what is refused when no window is open. Use when the formanything tools are missing, a call says the engine is not answering, a project seems to be missing, or a client (Claude Code, Codex, Cursor) needs setting up."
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
| MCP server `formanything` | `./formanything mcp` on stdio; a running engine also answers `POST /mcp` | an agent program with MCP: Claude Code, Codex, Cursor, the dock's tabs |
| Command line | `./formanything cli [command] ...`, JSON on standard output | a terminal, a script, or a client with no MCP |

The tools are named `formanything_[operation]`, one per operation of the engine's table: `formanything_projects`, `formanything_check`, `formanything_contract`, `formanything_family`, `formanything_source`, `formanything_skills`, `formanything_spec`, `formanything_build`. The command line has the same operations as commands (`./formanything cli projects list`, `./formanything cli check formdemo`). Arguments and their names come from the live tool list (`tools/list`) or from `references/tools.md` in this pack, which `./formanything agents sync` writes from the same table. Never guess an argument name: a near miss fails at call time.

Arriving in 0.3.0: the MCP server, `POST /mcp` and the operations beyond `projects` and `check` land in this version. Until `./formanything help` lists `mcp`, use the command line, which already has `projects` and `check`.

## Setting up a client

The repository carries the wiring; nothing needs writing by hand.

- Claude Code: `.mcp.json` at the repository root runs `./formanything mcp`. Open the session in the checkout.
- Codex: `.codex/config.toml`. Cursor: `.cursor/mcp.json`. Both run the same command.
- Any other client: the command is `[checkout]/formanything mcp`, stdio.
- A tab of FormAnything's own agent dock is already connected, in the open project's folder.

The same files also wire `formmcp`, the family's general server. This pack covers only `formanything`.

## Which engine a call lands on

On each call the server and the command line look for a running engine whose data folder is the same as theirs: first the port written in the data folder's `engine.port` (the desktop app's), then `FORMANYTHING_PORT` (default 8269). An engine that answers `/api/health` with another data folder is never used. When none matches, the call runs the engine's routes inside the calling process, against the same data folder.

Reads go to the running engine when there is one. Writes from the command line run in its own process today; the window still hears of them, because the command line nudges the running engine after each write.

| Variable | What it moves |
| --- | --- |
| `FORMANYTHING_HOME` | the data folder: the projects list, each project's last check, pulled sources |
| `FORMANYTHING_PORT` | the engine's port (default 8269) |
| `FORMANYTHING_CALLER_DIR` | the folder relative paths mean; the launcher sets it to the folder the command was typed in |

For experiments, point `FORMANYTHING_HOME` at a scratch folder so the person's real list is untouched.

## What waits for the person, and what is refused

Reading never waits: listing projects, reading a file, reading the contract, the family list, reading pulled source and skills, reading the spec, reading the last check.

Anything that writes waits for the person's approval in FormAnything's window: making a project, opening or forgetting one, running a check, pulling source, writing the spec papers, starting a build. The window asks; the person chooses. A change the person declines is not retried: say what was refused and ask what they want instead.

With no FormAnything window open, there is nobody to ask, so a gated tool is refused at once with a sentence that says so. That refusal is not an error to retry. Ask the person to open FormAnything, then call again.

Arriving in 0.3.0: the consent step in the window. Which operations are gated, and the exact refusal wording, are settled by the engine lane in this version; the live tool list marks each tool as read-only or not, and that mark wins over this page.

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

## Gate

Connected means: one `formanything_projects` call (or `./formanything cli projects list`) answered with a list, and you can say whether a FormAnything window is open to approve changes.

## Hands back

The path in use, the data folder, whether a window is open to approve, and the project list.
