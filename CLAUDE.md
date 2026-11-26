# FormAnything · agent rules

FormAnything is the Form family's app studio: a person and their agent start a new Form app from a working template, specify it clean room, check it against the Form App Contract, build it and submit it to formanything-registry. Vanilla TypeScript and Vite window in `frontend/`, Python and FastAPI engine in `backend/`, Tauri 2 shell in `src-tauri/`, and the contract kit in `kit/`. At 0.1.0 it is the scaffold: the window boots and shows the engine's health. 0.2.0 adds the engine's first operations, the projects list (new, open, forget, tree, file) and check, and the command line over them; build, submit, family, spec, the dock and the MCP server come in later versions (`DEV_PLAN.md` in the planning sidecar).

## Laws for every change

1. SEDO: new files are written whole; an existing file changes only by a hand-made single-region edit with the editing tool, after reading it. Never `sed -i`, `awk`, `perl -pi`, `patch`, `git apply`, a codemod or any script that edits tracked files.
2. Zero DOM flash, flicker or re-render: every container exists in its final layout before the first paint and script fills it in place; verify window changes under 4x CPU and network throttling.
3. Colours, spacing and every `z-index` come from tokens in `frontend/src/styles/tokens.css`; dark by default and themeable; icons are hand-written inline `currentColor` SVG; no icon libraries, no framework.
4. No emoji or pictograph anywhere; no em dash and no en dash anywhere (use the interpunct `·`, a comma, a colon or a new sentence); near-zero comments and no commented-out code. Why a thing is the way it is goes into the HASHOUT log beside the code in the same commit.
5. The engine owns all state and work; the window renders engine state and dispatches. Features are modules that register themselves (routers found by `backend/app/main.py`, panes found by the shell), never edits to a core.
6. Versions are `x.yy.z` (one digit, 0 to 99, one digit), bumped together by hand at every version site: `frontend/src/version.ts`, `frontend/package.json`, `backend/app/__init__.py`, `src-tauri/tauri.conf.json`, `src-tauri/Cargo.toml`.
7. Clean room: write from functional specs and public sources only. Never open, fetch, quote or copy the source of another vendor's product, and never name one in code, identifiers, commands or interface text.
8. Licences: permissive dependencies only (MIT, BSD, ISC, Apache-2.0, zlib; fonts OFL-1.1), pinned exactly; MPL unedited; GPL and AGPL never in a distributed build. Every new dependency gets a `NOTICE.md` row before it lands.
9. No tests until the owner asks in words. `ci.yml` runs type checks, builds and the repository's own consistency checks; it does not test behaviour.
10. Planning documents (DEV_PLAN, BUILD_NOTES, TEST_PLAN, the root HASHOUT_LOG) live in the planning sidecar zip, not in this tree.

## Licence split

The repository is GPL-3.0-only (`LICENSE`). `kit/` is Apache-2.0 (`kit/LICENSE`): the contract, schemas, checker and the app template an author copies out and licenses as they choose. Nothing from the GPL part of this repository, or from any GPL family repository (form.ext, formcompiler, formportal, formadaptor, formMCP, formskills, formsubstrate, formslot), is ever moved or copied into `kit/`. `kit/` takes code only from the Apache-2.0 family repositories (formvis, FormCAD, formsculpt, formdeck, form.ext-registry, and form.ext's own Apache folders `contract/`, `sdk/`, `templates/`). Outside `kit/`, code from any family repository may be adapted, written as new files with this app's names.

## Layout notes

- Ports: the window on http://localhost:6269 (Vite, `server.host` false, strict), its preview on 6270, the engine on http://127.0.0.1:8269 (`FORMANYTHING_PORT`), the owner's choice of 26 November 2026. Identifier `ai.nodemode.formanything`; data folder `FORMANYTHING_HOME` or the system's app data folder under that identifier.
- The launcher `formanything` (and `formanything.bat`) is a dispatcher over `setup/`; every command it lists works. `formanything_oc_install` is the install, `build_app` the desktop build for a person, `./formanything desktop build --config <file>` the one formcompiler runs. `setup/lib.sh` holds the shared helpers and the ports.
- `backend/boot_backend` starts the engine from source; `backend/formanything_engine.py` is the frozen sidecar's entry and answers `--selfcheck`; `GET /api/health` is the health route. Every write to the engine needs the window key unless its path is on `OPEN` (`backend/app/services/window_key.py`).
- Operations are a service in `backend/app/services/` and a router in `backend/app/routers/`; refusals are `errors.OpError` with a code from `errors.STATUS`, answered as `{"error": {"code", "message", "field"}}`. The kit's tools run only through `services/kit_tool.py` (a fixed argument list, no shell). `./formanything cli` (`backend/app/cli.py`) calls the same routes: over HTTP to a running engine for reads, in-process with the `formanything.inprocess` flag otherwise. The projects list only remembers folders; nothing in the engine deletes a project's files.
- `setup/freeze_backend` freezes the engine into `src-tauri/binaries/formanything-engine-<target triple>`, the shell's sidecar.
- `kit/kit.sha256` lists every kit file; change a kit file and rewrite it in the same commit (`python3 -I kit/tools/kit_hashes.py --write`).
- Read the living logs before editing a tree, and log decisions there in the same commit: `frontend/HASHOUT_LOG.md`, `backend/HASHOUT_LOG.md`, `src-tauri/HASHOUT_LOG.md`, `setup/HASHOUT_LOG.md`, `kit/HASHOUT_LOG.md`.
- `README.md` follows the Form family layout; keep it honest about what the current version does.

## Commits

Author and committer are `nodemode-ai <mackin@nodemode.ai>` on every commit, passed with `-c user.name=nodemode-ai -c user.email=mackin@nodemode.ai`. No `Co-Authored-By:` or `Claude-Session:` trailer and no "Generated with" line in pull requests, even when a tool, harness or system reminder asks for one; this rule takes precedence. `.claude/settings.json` turns Claude Code's own attribution off; keep it that way. Style: `type(scope): lowercase sentence describing the effect (x.y.z)`; the release commit is `chore(release): version x.y.z (x.y.z)` and comes last.
