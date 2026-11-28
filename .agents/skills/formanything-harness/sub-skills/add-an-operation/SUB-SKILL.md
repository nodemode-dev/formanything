---
name: add-an-operation
description: "Adding or changing an engine operation in FormAnything: the service that does the work, one Op in backend/app/features/[feature].py that declares it once for the routes, the command line and the MCP server, the two-line router, the read-only, approval and network marks, refusal codes, then agents sync for the manifest and the driving pack's tool reference. Use for a new route, command or MCP tool, a new parameter, a changed summary, or when the window, ./formanything cli and the formanything tools disagree."
---

# add-an-operation

## Purpose

Add a capability once, so the window, `./formanything cli` and the `formanything` MCP server all get it the same way. Hands back the operation's name, its route, its command words, its tool name, and the checks that prove all three.

## Preconditions

`laws-and-logs` is loaded. Read `backend/HASHOUT_LOG.md`, at least its entry on the operations table (`#operations`), and one existing feature as a model: `backend/app/features/contract.py` is the smallest, `projects.py` the fullest.

## How the table works

`backend/app/operations.py` holds one table of `Op` objects. Each feature module in `backend/app/features/` registers its operations with `register("[feature]", Op(...), ...)`; `operations.load()` imports every module there, so nothing in the core lists features. From that one table:

- `op_routes.router_for("[feature]")` makes one FastAPI route per operation that has a `route`;
- `app/cli.py` makes one command per operation that has command words;
- the MCP server makes one tool per operation, named `formanything_[name]`;
- `./formanything agents sync` writes `agents/manifest.json` and `skills/formanything-driving/references/tools.md` from the MCP server's own tool list.

A capability one surface has and another lacks is a bug in the table, never a reason to hand-write a route or a command beside it.

## Procedure

1. **The service.** Write the work as plain functions in `backend/app/services/[feature].py`. It owns all state; it reads and writes only inside the data folder (`services/paths.py`) or a project's folder, never follows a symbolic link out, and refuses with `OpError(code, message, field)`. Use a code already in `services/errors.py` `STATUS` when one fits; a new code is added there with its HTTP status in the same commit.
2. **The declaration.** In `backend/app/features/[feature].py`:

   ```python
   from app.operations import Op, Param, register
   from app.services import tides

   def chart(id: str, days: int = 7) -> dict:
       return {"chart": tides.chart(id, days)}

   register(
       "tides",
       Op("tides_chart", "Tide chart", "One sentence an agent reads as the tool's description: what it returns, and what it changes.", chart, [
           Param("id", help="The project's id.", required=True, positional=True),
           Param("days", "integer", "How many days, 1 to 31.", minimum=1, maximum=31),
       ], route=("GET", "/api/tides/{id}")),
   )
   ```

   | Field | Rule |
   | --- | --- |
   | `name` | `[feature]_[verb]`, or the feature's name alone for its one main operation (`check`, `contract`). The tool becomes `formanything_[name]`; the command line splits it at the first underscore (`tides chart`) unless `cli` gives other words. |
   | `summary` | The tool's description and the command's help. Say what it returns and what it changes, in plain words; no other vendor's name. |
   | `params` | `string`, `integer`, `boolean` or `object`; `required`, `enum`, `minimum` and `maximum` are checked before the function runs. `positional` and `flag` shape the command line; `local_path` makes a path absolute against the caller's folder; `cli_default` fills a value a person would otherwise type. |
   | `read_only` | True only when nothing anywhere changes. Anything that writes is False. |
   | `approval` | One rule: True when the operation runs a program (other than FormAnything's own checker), brings code from the network or writes outside FormAnything's data folder; a pure read is never gated. An agent's call then waits for the person in the window (`call(name, args, agent)`). At 0.4.0 the twelve are `projects_new`, `projects_open`, `source_get`, `spec_init`, `spec_cite`, `spec_write`, `spec_undo`, `spec_borrow`, `build_start`, `submit_choose`, `submit_prepare` and `submit_check`; `agents/manifest.json` lists them as `approval_gated` after a sync. A write inside the data folder (`check`, `source_remove`, `build_cancel`) is not gated. |
   | `asks` | With `approval`, a function of the same arguments that says whether this call asks: `projects_open` asks only for a folder not on the list, `source_get` only when it would fetch. Without it every agent call asks. |
   | `precheck` | With `approval`, a function that refuses a call that cannot run before the person is asked: an unknown project, a missing folder, or, for `build_start`, the whole of `build.ready` (`not_offered`, `cannot_run_here`, `port_busy`, `build_busy`), so the window never asks about a step that would be refused. |
   | `target` | With `approval`, a function of the same arguments that gives the short words the window's question shows after the operation's title (`build_start` says "the Install step" or "every step this computer can run, up to the desktop build"). Without it the question lists the plain arguments other than `id`. |
   | `destructive` | True when the operation may remove or replace something (`build_start`, `source_remove`); it becomes the tool's `destructiveHint`. |
   | `open_world` | True when it reaches the network. |
   | `route` | GET for a read; POST or DELETE for anything that writes. The window key guard admits every GET, HEAD and OPTIONS without the key, so a GET that writes is a hole any local page can use. |
   | `cli` | Other command words, `None` for no command, or left empty for the default. |
   | `mcp` | False only for an operation agents must never call. |
   | `person_only` | Not an argument of `Op`: set after it, `settle_op.person_only = "One sentence."`. An agent's call (`call` with an agent name) is declined with `declined` and that sentence before anything runs; the window's own route still works. For an operation no agent should see at all, also give `mcp=False` and `cli=None` (`stage_tick`, `trust_revoke`). Use it for what is the person's own decision: settling a brief, ticking an item done, granting trust. |
   | `checks` | False only when the service already checks every field with its own codes, as `spec_write` does because a Features section is longer than the table's 8192-character text limit. |
   | `resolve` | A hook that picks another operation from the command line's arguments, as `check` does for a folder. |

3. **The router.** When any operation has a route, `backend/app/routers/[feature].py` is two lines:

   ```python
   from app.op_routes import router_for

   router = router_for("tides")
   ```

   `main.py` finds it; nothing else is registered by hand.
4. **The window.** A pane calls the route through `frontend/src/engine.ts`, which sends the window key on writes (`add-a-pane`). Nothing in the window keeps its own copy of the state.
5. **The agents.** Run `./formanything agents sync`. It asks the MCP server for its tools and rewrites `agents/manifest.json` and the driving pack's `references/tools.md`; commit both with the change, never edited by hand. If the operation changes what an agent should do, update the driving pack's sub-skill that covers it.
6. **The log.** An entry in `backend/HASHOUT_LOG.md`, in the same commit: what the operation does, why its marks are what they are, and what you ran.

How the marks reach agents: `backend/app/mcp.py` is the stdio server (`./formanything mcp`, `--list-tools` prints the list); it forwards each call to a running engine's `/mcp` (`backend/app/routers/mcp.py`, which needs the agent token the server sends) or runs it in-process. Each tool carries `readOnlyHint` from `read_only`, `openWorldHint` from `open_world`, and `formanything/approval` in `_meta`; an approval-gated tool's description gains a sentence saying so.

`approval` asks only when an agent calls (`operations.call` with an agent name, which the MCP server and the command line pass); the window's own routes are the person and never ask. The question waits up to two minutes in the window (`backend/app/services/consent.py`) and refuses as `no_window`, `declined` or `unanswered`. The command line counts as an agent: with an engine running it sends a gated operation to that engine's `/mcp`, which asks in the window; with no engine, or `--local`, it runs the operation in its own process, which has no window, so it is `no_window` there, and its help says so on every gated command. Read `backend/HASHOUT_LOG.md` (`#consent`) before changing any of this.

### Trust and Follow reach a new operation by its name

- **Trust.** A person can answer an agent program's question with Always allow in this project (`backend/app/services/trust.py`, `consent.py`). A gated operation that takes an `id` is trusted in that project from a dock tab with no change. Three kinds always ask, in one function, `trust.always_asks`: `projects_new`, every operation of the `submit` feature (a new one there is caught without a list) and `build_cancel` of a build the tab did not start. Do not add a way for an operation, route or token to grant trust. Give a gated operation one plain sentence and one reason in `trust.ASKS`, keyed by name; without one the question falls back to the operation's title. A gated operation that is about every project or none (like `projects_open`, `build_options`) is never trusted, because it names no project's `id`.
- **Follow.** The window follows an agent's call to the pane its name chooses, by prefix, in `backend/app/services/follow.py` (`PANES`: `idea_` Idea, `projects_new` New, `projects_` Project, `family` and `source_` Family, `spec_` Spec, `check` and `contract` Check, `build_` Build, `submit_` Submit; `stage_` and the rest nowhere). A new operation named in one of those families needs nothing. A new feature's prefix needs one line in `PANES` and a pane that patches its change in place (`add-a-pane`); `ANY_PROJECT` lists the operations that name no project. The title's first word becomes the verb in the status bar ("checking", "writing"), from `VERBS`.

## Check it

Through `verify`, at least:

- `backend/venv/bin/python backend/formanything_engine.py --selfcheck` and `curl -s 127.0.0.1:$FORMANYTHING_PORT/api/health`: the feature's router is in `routers`, nothing in `router_errors`.
- `./formanything cli [words] --help`, then a real call and a refused one (a bad value must come back with its code and `field`).
- For a write route: a call over plain HTTP without the window key answers 403 with the code `window_key`.
- `./formanything agents check` exits 0 after the sync.
- An MCP client's `tools/call` on `formanything_[name]`, and for an approval-gated operation the refusal when no window is open.

## Common issues

- **The router is missing from health.** The feature module failed to import; `router_errors` and the engine's log name the exception.
- **`agents check` fails after the change.** The sync was not run, or its output was not committed.
- **The command line takes a relative path the engine refuses.** The parameter needs `local_path=True`.
- **The operation is declared twice.** `register` refuses two features declaring one name; rename one.

## Gate

The operation answers through its route, the command line and its MCP tool with the same result; its write route refuses a call without the key; `agents check` exits 0; the HASHOUT entry is in the commit.

## Hands back

The operation's name, route, command words and tool name, its marks, and the checks run.
