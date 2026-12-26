# Engine

The engine is FormAnything's Python program: a FastAPI app on 127.0.0.1 that owns every piece of state and every piece of work. Its centre is one table of operations. Each feature declares its operations once, with their parameters, route and command-line name, and the window's routes, the command line and the MCP tools are all made from that table, so a step does the same thing whichever way it is asked.

## Layout

| Path | What lives there |
| --- | --- |
| `backend/formanything_engine.py` | the desktop entry: `--version`, `--selfcheck` (every router imports), `cli`, `mcp`, `serve` |
| `backend/formanything_android.py` | the Android entry: the data folder in the app's storage, the resources, the last start's port when it is free, uvicorn in a thread, and the script that puts the window's settings back |
| `backend/app/main.py` | the app, CORS, the two guards (origin and window key), every router, the built window |
| `backend/app/operations.py` | the operations table: `Op`, `Param`, register, load, arguments, call |
| `backend/app/op_routes.py` | each feature's HTTP routes, made from the table |
| `backend/app/cli.py` | the command line made from the table; writes go through a running engine's `/mcp` so the window can ask |
| `backend/app/mcp.py` | the MCP server made from the table, on stdio and on `/mcp` |
| `backend/app/features/` | one module per feature: `idea.py`, `projects.py`, `project_files.py`, `family.py`, `source.py`, `spec.py`, `check.py`, `contract.py`, `build.py`, `submit.py`, `stages.py`, `trust.py`, `missed.py`, `kit_fixes.py`, `app_icon.py`, `skills.py`, `catalogue.py` |
| `backend/app/routers/` | the routes that are not operations: health, window, settings, live, consent, mcp, manual, prefs, providers, terminal, claude, agents, chat, and one short router per feature |
| `backend/app/services/` | the work: `paths.py`, `settings.py`, `consent.py`, `trust.py`, `missed.py`, `follow.py`, `bus.py`, `window_key.py`, `kit_tool.py`, `projects.py`, `brief.py`, `spec.py`, `contract.py`, `family.py`, `sources.py`, `build.py`, `build_steps.py`, `tool_paths.py`, the `submit_*.py` family, `terminal.py`, `agent_lookup.py`, `agent_programs.py`, `claude_code.py`, `chat.py`, `providers.py`, `manual.py`, `formportal_paths.py` |
| `backend/app/templates/` | the spec templates that Start the spec fills (`backend/app/templates/spec/`) and the stage texts the guide hands to agents (`backend/app/templates/stages/`) |
| `backend/tests/` | the pytest suite for the window's authority and the MCP standard |

## How it works

An operation is a Python function with an `Op` entry: a name (`check`), a title, a description agents read, parameters, a route (`GET /api/projects/{id}/check`) and a CLI name. `backend/app/mcp.py` turns every entry into a tool named `formanything_<name>` with the description and the four annotation hints; `op_routes.py` mounts the routes; `cli.py` builds subcommands. `./formanything cli operations` prints the table.

Every call from an agent (a dock tab, an outside MCP client or the command line) passes `backend/app/services/consent.py`. A read runs at once. A call that runs a program, brings code from the network or writes outside the data folder waits up to 90 seconds for the person in the window, unless a trust from `backend/app/services/trust.py` covers it. With no window open it is refused as `no_window`; unanswered, it is kept by `backend/app/services/missed.py`. The window's own calls carry the window key and never ask.

Every change is published on the live channel (`backend/app/services/bus.py`, `backend/app/routers/live.py`) so the window, Follow (`backend/app/services/follow.py`) and Agent calls (`backend/app/services/agent_feed.py`) update without polling.

On Android, `kit_tool.py` runs the kit's checker inside the engine with `runpy` because there is no Python program to start; build steps, terminal tabs, source pulls and Submit's git steps answer `not_on_android`.

## The contract

1. A new step is an operation in the table, declared in its feature module, never a route or a tool written by hand. The window, the CLI and MCP must stay the same thing.
2. An operation that runs a program, reaches the network or writes outside the data folder is marked so in the table, and therefore asks. An operation that makes an app, any Submit step, and stopping a build the caller did not start are marked to ask every time.
3. An agent can propose but never decide: it cannot settle a brief, accept a proposal, tick an item done, set an icon or grant trust.
4. Tool names are never renamed after a release; `./formanything agents sync` rewrites `agents/manifest.json`, the skill mirrors and the tool reference, and CI's `./formanything agents check` fails when they drift.
5. Errors carry a code and one plain sentence; the window, the CLI and agents show the sentence as it is.
6. Source files carry no comments; the reasoning is in `backend/HASHOUT_LOG.md`.

## Gotchas

- The CLI counts as an agent. With no window open, a write from `./formanything cli` is refused as `no_window`; `--local` runs it in its own process, where no window can ever be open to ask.
- The engine keeps one window; a second one can only look.
- Missed questions and their allowances live in memory only; a restart forgets them.

## Related

[[Architecture]] · [[Window]] · [[Agents-and-MCP]] · [[Kit-and-Template]]
