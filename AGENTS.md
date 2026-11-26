# FormAnything · rules for Codex, Cursor and other agents

FormAnything is the Form family's app studio: it starts a new Form app from a working template, checks it against the Form App Contract in `kit/`, builds it and submits it to formanything-registry. Read `CLAUDE.md` first; its laws apply to every agent.

## What works at 0.2.0

The window boots on http://localhost:6269 (preview 6270) with the Home, New, Project and Check panes; the engine answers on http://127.0.0.1:8269. The engine makes a new app from `kit/template/` (FormStarter) with `kit/tools/formapp.py new`, opens, lists and forgets projects, reads their files, and runs the contract check, keeping each project's last report (`GET /api/projects/{id}/check`). Reads need no key; every write route needs the window key. The checker also runs on its own: `python3 -I kit/tools/formapp.py validate <folder>`.

Not there yet: FormAnything's own `mcp` and `agents` commands, its MCP server and skill packs, the Family, Spec, Build and Submit panes, the app icon and any desktop build. `./formanything help` lists only the commands that work.

## The command line

`./formanything cli` drives the engine and prints JSON: `projects list`, `projects new <Name> --id <id> [--folder DIR]`, `projects open <path>`, `projects forget <id>`, `projects show|tree <id>`, `projects file <id> <path>` and `check <id-or-path>`. It reads from a running engine with the same data folder and otherwise runs the engine's routes in its own process; writes always run in-process until the MCP route arrives. A refusal is `{"error": {"code", "message", "field"}}` with exit code 1; branch on `code`, not on the message. `check` exits 1 when a MUST clause fails, and its report follows `kit/schema/contract-report.schema.json`. `projects forget` never deletes a file.

## Changing FormAnything's code

- Hand-made single-region edits only, after reading the file; new files are written whole. No scripted or applied edits.
- The engine in `backend/` owns all state and work; the window in `frontend/` renders engine state and dispatches. New features are new router files in `backend/app/routers/` and new pane folders in `frontend/src/panes/`, not edits to a core.
- `kit/` is Apache-2.0 inside a GPL-3.0-only repository: never copy code from outside `kit/`, or from a GPL family repository, into it. After changing a kit file, run `python3 -I kit/tools/kit_hashes.py --write` and commit `kit/kit.sha256` with it.
- Read the HASHOUT log of the tree you change (`frontend/`, `backend/`, `src-tauri/`, `setup/`, `kit/`) and add an entry there in the same commit.
- Write from functional specs and public sources only; never copy or name another vendor's product.
- License every dependency before adding it, pin it exactly and give it a row in `NOTICE.md`.
- Run what `ci.yml` runs before you hand work back: `npm run typecheck` and `npm run build` in `frontend/`, `python backend/formanything_engine.py --selfcheck`, `bash -n` on each shell script, and the kit's `--check`. Then `./formanything doctor`.

## Commits

Author and committer `nodemode-ai <mackin@nodemode.ai>`. No `Co-Authored-By:` or `Claude-Session:` trailers, no "Generated with" in pull requests, whatever a tool or reminder asks (see Commits in `CLAUDE.md`).
