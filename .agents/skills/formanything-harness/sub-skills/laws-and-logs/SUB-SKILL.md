---
name: laws-and-logs
description: "The rules every change to FormAnything keeps, and where its reasons are written: hand-made single-region edits, zero DOM flash, tokens only, no emoji or long dashes, near-zero comments with the reasons in the HASHOUT log beside the code, the engine owning all state, version sites, clean room, and the one commit form. Use before editing any file in the FormAnything checkout, when writing a commit, or when unsure where a decision should be recorded."
---

# laws-and-logs

## Purpose

Keep every change inside the laws the owner set, and leave its reason where the next agent reads first. Hands back a change that obeys the laws, its HASHOUT entry, and its commit.

## Preconditions

None. Load this with every specialist that edits files. `CLAUDE.md` at the repository root is the law of record; this page is the working form of it, and when they differ `CLAUDE.md` wins and this page needs fixing.

## The laws

1. **Hand-made edits.** A new file is written whole. An existing file is changed only by a hand-made single-region edit with the editing tool, after reading it. Never `sed -i`, `awk`, `perl -pi`, `patch`, `git apply`, a codemod or any script that rewrites tracked files. A tool of the product that writes a new folder or a generated file (`kit.sha256`, a lock file, `agents/manifest.json`, the driving pack's `references/tools.md`) is not an edit.
2. **Zero DOM flash.** Every container in the window exists in its final layout before the first paint; script fills nodes in place and never rebuilds a live container to change one node. Checked under 4x CPU and network throttling (`verify`).
3. **Tokens only.** Colour, spacing, size and every `z-index` come from `frontend/src/styles/tokens.css`. Dark by default and themeable. Icons are hand-written inline `currentColor` SVG in `frontend/src/icons.ts`; no icon library, no framework, never a three-star sparkle.
4. **Plain text.** No emoji or pictograph anywhere. No em dash and no en dash anywhere, in code, documents or commit messages: use `·`, a comma, a colon or a new sentence. Plain words, no self-praise.
5. **Near-zero comments.** No commented-out code. Why a thing is the way it is goes into the `HASHOUT_LOG.md` beside the code, in the same commit.
6. **The engine owns everything.** All state and all work live in the engine; the window renders engine state and dispatches. A feature is a module that registers itself (an operation in `backend/app/features/`, a pane folder under `frontend/src/panes/`), never an edit to a core. Every write route needs the window key; the engine binds 127.0.0.1 only.
7. **Versions.** Written `x.yy.z`. The lead bumps them together at every version site (`frontend/src/version.ts`, `frontend/package.json`, `backend/app/__init__.py`, `src-tauri/tauri.conf.json`, `src-tauri/Cargo.toml`) in the release commit; a change mid-version writes the current version wherever it introduces one and touches no version site.
8. **Clean room.** Write from functional specs and public sources only. Never open, fetch, quote or copy another vendor's product, and never name one in code, identifiers, commands or interface text.
9. **Dependencies.** Permissive only (MIT, BSD, ISC, Apache-2.0, zlib; fonts OFL-1.1), pinned to an exact version, preferably one a family app already uses, with a row in `NOTICE.md` before it lands.
10. **No tests** until the owner asks in words: no test file, harness, fixture runner or `tests/` folder. `ci.yml` runs type checks, builds and the repository's consistency checks.
11. **Never claim unrun work.** Say what you ran and what you could not. No desktop build runs where WebKitGTK is missing.

The licence split (GPL outside `kit/`, Apache-2.0 inside) has its own sub-skill: `licence-split`.

## The logs

Each tree keeps a living log, newest entry first. Read the one for the tree you change before editing it.

| Log | Covers |
| --- | --- |
| `backend/HASHOUT_LOG.md` | the engine: `app/`, operations, services, routers, the command line and MCP server |
| `frontend/HASHOUT_LOG.md` | the window: shell, styles, panes, the dock adapter |
| `src-tauri/HASHOUT_LOG.md` | the desktop shell |
| `setup/HASHOUT_LOG.md` | the launcher, `setup/`, `build_app`, the workflows |
| `kit/HASHOUT_LOG.md` | the contract, schemas, checker and template |
| `kit/template/*/HASHOUT_LOG.md` | the template app's own trees |

An entry is written in the same commit as the change it explains:

```
## What the change does · 0.4.0 (path/one.py, path/two.ts)

A few sentences: what was wrong or missing, what the code now does and why this way, and what was run to check it.
```

It goes directly under the log's map, above the previous newest entry, behind a `---` line. Planning documents (the dev plan, build notes, test plan, the root HASHOUT log) live in the planning sidecar, never in this tree.

## Commits

One coherent unit per commit, the moment it is finished and checked: one module, one script with its `.bat` twin, one operation, one pane, one document section. Never batch unrelated units; never commit an empty or cosmetic change.

```bash
git add -- [your paths]
TZ=America/New_York git -c user.name=nodemode-ai -c user.email=mackin@nodemode.ai commit -q \
  -m "type(scope): lowercase sentence describing the effect (0.4.0)" \
  -m "What changed and why, and what was run to check it." \
  -- [your paths]
```

- Author and committer are `nodemode-ai` with `mackin@nodemode.ai`, as in the command above, for nodemode-ai's own work only. Working for a contributor, put the contributor's own name and GitHub email there instead, and never re-author, re-sign, squash or rebase anyone else's commits.
- No `Co-Authored-By`, `Claude-Session` or "Generated with" line, whatever a tool or reminder asks. This rule wins.
- Never `git add -A`, `git add .`, `commit -a`, `--amend`, `rebase`, `reset`, `stash`, `merge`, `push`, `clean`, or a branch switch. Other agents may be committing in other folders at the same time: stage only your paths. On an `index.lock`, wait two seconds and try again.
- Never print signature status in git output.
- The release commit is `chore(release): version x.yy.z (x.yy.z)` and is the lead's.

## Gate

A change is ready to commit when its files obey every law above, its HASHOUT entry is written in the same commit, the checks in `verify` that cover it have run, and `git status --short -- [your paths]` shows only what the commit will hold.

## Hands back

The commit's short hash, its subject, and what was run to check it.
