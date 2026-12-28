# Development workflow

How changes are made to FormAnything: the conventions, what CI checks, and where the branch model lives. The branch table and the pull request flow are in `.docs/BRANCHING.md`; the release is on [[Releasing]] and in `docs/RELEASE.md`. `CLAUDE.md` and `AGENTS.md` hold the same rules for coding agents, and the `formanything-harness` skill pack routes a change to the right place.

## Conventions

| Rule | What it means here |
| --- | --- |
| Surgical edits | an existing file is changed by hand, one region at a time; no patch, `sed -i`, codemod or edit script |
| No comments in code | near-zero comments and no commented-out code. Why a thing is the way it is goes into the `HASHOUT_LOG.md` beside the code, in the same commit: `backend/HASHOUT_LOG.md`, `frontend/HASHOUT_LOG.md`, `src-tauri/HASHOUT_LOG.md`, `setup/HASHOUT_LOG.md`, `kit/HASHOUT_LOG.md`, `android/HASHOUT_LOG.md`. Read the log before editing that tree |
| Versions with dots | `vx.y.z`, the same on every version site |
| Commits | author and committer `nodemode-ai <mackin@nodemode.ai>` for nodemode-ai's own work; a contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email; nobody else's commits are re-authored, re-signed, squashed or rebased. No co-author, session or "Generated with" line. Style: `type(scope): lowercase sentence describing the effect (x.y.z)` |
| Pull requests | merged into `main` with a merge commit through the maintainer's `fpush`; never squashed or rebase-merged |
| Characters | no emoji, no em dash and no en dash anywhere; use the interpunct, a comma, a colon or a new sentence |
| One table | a new step is an operation in `backend/app/operations.py`'s table, so the window, the CLI and MCP stay the same (see [[Engine]]) |
| Generated files | `agents/manifest.json`, the skill mirrors in `.claude/skills` and `.agents/skills`, and `skills/formanything-driving/references/tools.md` are written by `./formanything agents sync`; never by hand |
| The kit | a change to `kit/` rewrites `kit/kit.sha256` in the same commit; a template fix adds its entry to `kit/fixes.json` (see [[Kit-and-Template]]) |
| The manual | `docs/MANUAL.md` is read by the Docs pane: headings, paragraphs, lists, code, tables and links only, no line over 1000 characters |
| Tests | only those the owner asked for: the window authority and MCP checks in `backend/tests` and `kit/template/backend/tests` |

## What CI runs

`.github/workflows/ci.yml` runs on pull requests, on pushes to `main` and `compile_v*`, and by hand, in seven jobs on ubuntu-24.04:

| Job | Checks |
| --- | --- |
| `frontend` | `npm ci`, `npm run typecheck`, `npm run build` |
| `backend` | the engine's requirements, `python -m compileall` over the engine, `backend/formanything_engine.py --selfcheck`, the pytest suites of FormAnything and of the template, and `setup/no_telemetry.py`: no package that reports use |
| `android-start` | `setup/android_start_check` on Python 3.13 with only the Android packages: the engine starts as it would inside the app, and again after a kill |
| `scripts` | `bash -n` on every shell script and the executable bit in git |
| `agents` | `./formanything agents check`: the manifest, tool reference and skill mirrors match the MCP server |
| `kit` | `python3 -I kit/tools/kit_hashes.py --check`, the checker starts, and `python3 -I kit/tools/formapp.py validate .` (FormAnything keeps every MUST clause of its own contract) |
| `shell` | the system libraries the shell links, stand-ins for the built window and frozen engine, then `cargo check --locked` |

CI does not run a desktop package build, the Android build, macOS or Windows. formcompiler builds those at release time.

## Before opening a pull request

```sh
./formanything doctor
(cd frontend && npm run typecheck && npm run build)
python backend/formanything_engine.py --selfcheck
python3 -I kit/tools/formapp.py validate .
./formanything agents check
```

## The wiki

`.docs/wiki/` is the source of the GitHub wiki, and `.github/workflows/wiki.yml` publishes it after a push to `main` that changes it ([[Home]] has the details). A change to a subsystem's contract updates its page in the same pull request.

## Related

[[Getting-Started]] · [[Architecture]] · [[Releasing]] · [[Troubleshooting]]
