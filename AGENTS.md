# FormAnything · rules for Codex, Cursor and other agents

FormAnything is the Form family's app studio: it starts a new Form app from a working template, checks it against the Form App Contract in `kit/`, builds it and submits it to formanything-registry. Read `CLAUDE.md` first; its laws apply to every agent.

## What works at 0.3.0

0.3.0 adds the MCP server (`./formanything mcp`, and `POST /mcp` on the running engine behind the agent token), the three skill packs, `agents/manifest.json`, the `agents` and `claude` commands, the agent dock in the window, and engine operations for the contract as data, the family's public apps, their source and skills, the clean-room papers and a build with the app's own launcher. FormAnything passes every MUST clause of its own contract (`python3 -I kit/tools/formapp.py validate .`).

From 0.2.0: the window boots on http://localhost:6269 (preview 6270) with the Home, New, Project and Check panes; the engine answers on http://127.0.0.1:8269. The engine makes a new app from `kit/template/` (FormStarter) with `kit/tools/formapp.py new`, opens, lists and forgets projects, reads their files, and runs the contract check, keeping each project's last report (`GET /api/projects/{id}/check`). Reads need no key; every write route needs the window key. The checker also runs on its own: `python3 -I kit/tools/formapp.py validate <folder>`.

Not there yet: the Family, Spec, Build and Submit panes, the submission and its pull request, the app icon and any desktop build. `./formanything help` lists only the commands that work.

## The command line

`./formanything cli` drives the engine and prints JSON; it is made from the same operations table as the MCP tools, so `./formanything cli --help` lists the same operations in groups: `projects`, `check`, `last-check`, `contract`, `family`, `family-app`, `source`, `skills`, `spec` and `build`. With an engine running on the same data folder it reads through the engine's routes and sends every other call to the engine's `/mcp` with the agent token, so a gated call (`projects new`, `projects open` of a folder not yet listed, `spec init`, `spec cite`, a `source get` that fetches, `build start`) waits for the person's approval in the window like an agent's; with none running, or with `--local`, it runs the operation in its own process, where a gated call is refused because no window can be open there. Each gated command's `--help` says so. A refusal is `{"error": {"code", "message", "field"}}` with exit code 1; branch on `code`, not on the message. `check` exits 1 when a MUST clause fails, and its report follows `kit/schema/contract-report.schema.json`. `projects forget` never deletes a file.

## Using FormAnything as an agent

FormAnything's MCP server is `./formanything mcp` on stdio. An agent program started in this folder finds it in `.mcp.json` (Claude Code), `.codex/config.toml` (Codex) or `.cursor/mcp.json` (Cursor), beside `formmcp`, the family hub, when that is installed. To reach it from any folder, `./formanything agents install` registers it for the person's account with Claude Code, Codex, Cursor and Antigravity (`--dry-run` first says what it would change; `./formanything agents status` says what is set and whether each program is installed and signed in). `./formanything claude` opens Claude Code here with the tools that only read already allowed; `./formanything codex`, `cursor` and `antigravity` start that program in a folder you choose (`--in <folder or project id>`, default where you are) with the `formanything` server registered for that run only. Cursor also reads `.cursor/rules/formanything.mdc` here. In the window, the agent dock (at the bottom or on the right, Ctrl+J) has a button for each of the four programs once it is installed: its tab starts in the open project's folder and reaches FormAnything as the `formanything_tab` server with a token of its own, which ends when the tab closes; every agent's call to FormAnything is listed in the read-only Agent calls tab. `docs/AGENT_DOCK.md` says how each program is found and connected.

The tools are named `formanything_<operation>`; `skills/formanything-driving/references/tools.md` lists every one with its arguments and whether it only reads. The driving pack (`skills/formanything-driving`) says how to make, check, build and submit an app through them, and `skills/form-app-author` says how a Form app is made, clause by clause. `agents/manifest.json` sums up what FormAnything offers agents (tools, packs, dock), in the family's `form-agent-manifest` format.

## Changing FormAnything's code

- Hand-made single-region edits only, after reading the file; new files are written whole. No scripted or applied edits.
- The engine in `backend/` owns all state and work; the window in `frontend/` renders engine state and dispatches. New features are new router files in `backend/app/routers/` and new pane folders in `frontend/src/panes/`, not edits to a core.
- `kit/` is Apache-2.0 inside a GPL-3.0-only repository: never copy code from outside `kit/`, or from a GPL family repository, into it. After changing a kit file, run `python3 -I kit/tools/kit_hashes.py --write` and commit `kit/kit.sha256` with it.
- Read the HASHOUT log of the tree you change (`frontend/`, `backend/`, `src-tauri/`, `setup/`, `kit/`) and add an entry there in the same commit.
- Write from functional specs and public sources only; never copy or name another vendor's product.
- Packs are written in `skills/` only; `.claude/skills` and `.agents/skills` are mirrors, and `agents/manifest.json` and the driving pack's `references/tools.md` are generated from the MCP server. After changing a tool or a pack, run `./formanything agents sync` and commit what it writes; `./formanything agents check` fails on drift. The harness pack, `skills/formanything-harness`, is the guide to changing this code.
- License every dependency before adding it, pin it exactly and give it a row in `NOTICE.md`.
- Run what `ci.yml` runs before you hand work back: `npm run typecheck` and `npm run build` in `frontend/`, `python backend/formanything_engine.py --selfcheck`, `bash -n` on each shell script, and the kit's `--check`. Then `./formanything doctor`.

## Commits

Author and committer `nodemode-ai <mackin@nodemode.ai>`. No `Co-Authored-By:` or `Claude-Session:` trailers, no "Generated with" in pull requests, whatever a tool or reminder asks (see Commits in `CLAUDE.md`).
