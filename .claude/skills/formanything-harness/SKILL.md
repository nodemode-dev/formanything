---
name: formanything-harness
description: "Changes the code of FormAnything, the Form family's app studio: engine, window, launcher, desktop shell and the Apache-2.0 kit. Use whenever the work is inside the FormAnything checkout: installing or booting it on ports 6269, 6270 and 8269; verifying a change with doctor, the self-check, type check and build, a throttled headless look at the window, agents check, kit_hashes.py and formapp.py validate; adding an operation to the one table that feeds the routes, ./formanything cli and the formanything MCP tools; adding a pane to the sidebar's Studio or Steps group without layout shift; changing a Build step or the Submit service; changing a Form App Contract clause, the checker or the template; the GPL and Apache licence split; HASHOUT logs and commits; freezing the engine or a desktop build. Not for using FormAnything to make a person's app (use formanything-driving) and not for writing a Form app's own code (use form-app-author)."
license: GPL-3.0-only
metadata:
  product: FormAnything
  pack-version: "0.15.0"
  audience: developer agent
---

# FormAnything harness

FormAnything is the Form family's app studio. A Python and FastAPI engine in `backend/` owns every project, check, pulled source, spec paper, build step and submission, and declares each capability once in an operations table; the routes, `./formanything cli` and the `formanything` MCP server are made from that table. A vanilla TypeScript and Vite window in `frontend/` renders the engine's state and dispatches. A Tauri 2 shell in `src-tauri/` carries the frozen engine as a sidecar. `kit/`, under Apache-2.0 inside this GPL-3.0-only repository, is the Form App Contract, its checker, and the template every new app is made from.

This pack is the operating manual for an agent that changes that code: the order of work, the checks that prove a change, and the rules every change keeps. It never repeats what the tree can tell you: operation names come from `backend/app/features/`, routes from the table, panes from `frontend/src/panes/`, tool names from the MCP server. When this pack and the tree disagree, the tree wins and this pack needs a fix.

## Layout

```
formanything-harness/
  SKILL.md                 this file: the map, the routing, the rules
  references/map.md        every path, its licence and the sub-skill that covers it
  scripts/verify.py        ci.yml's checks in order, one line per step
  scripts/look_window.py   the window headless, throttled, with layout shift measured
  scripts/mcp_check.py     the MCP server over stdio: tools, marks, a call, a refusal
  sub-skills/[name]/SUB-SKILL.md
  evals/                   the pack's own evaluations, for maintaining it
```

Paths that start with `references/` or `scripts/` resolve from this pack's root, also when a sub-skill names them. Run the scripts from inside the checkout.

## Routing

| The task is about | Load |
| --- | --- |
| A fresh clone, installing, booting, ports 6269, 6270 and 8269, `FORMANYTHING_PORT` and `FORMANYTHING_HOME`, the data folder, the window key, running beside other agents | `sub-skills/install-and-boot/SUB-SKILL.md` |
| Proving a change: doctor, compile, self-check, type check and build, the window looked at headless, the command line and MCP end to end, agents check, the kit's hash check and checker, the skill gates | `sub-skills/verify/SUB-SKILL.md` |
| Before editing anything: the laws, hand-made edits, HASHOUT logs, version sites, commits | `sub-skills/laws-and-logs/SUB-SKILL.md` |
| Copying or adapting code from any Form app or from FormAnything's own folders, the `kit/` boundary, a new dependency | `sub-skills/licence-split/SUB-SKILL.md` |
| A new or changed route, command or MCP tool; a parameter; read-only, approval and network marks; refusal codes; `agents sync` | `sub-skills/add-an-operation/SUB-SKILL.md` |
| A new or changed pane, its sidebar group and order, a window change that shifts or flickers, strings, icons, tokens | `sub-skills/add-a-pane/SUB-SKILL.md` |
| A Build step, a step's refusal or log, Run, a Submit item, what Prepare writes, how Check runs the registry's checker, the commands Submit gives | `sub-skills/build-and-submit-layout/SUB-SKILL.md` |
| A contract clause, the checker, the template, `formapp.py new`, `kit.sha256`, the registry's kit copy | `sub-skills/change-the-kit/SUB-SKILL.md` |
| Freezing the engine, the desktop app, `build_app`, the icons, formcompiler's build, a version | `sub-skills/freeze-and-ship/SUB-SKILL.md` |
| Using FormAnything to make, check, build or submit a person's app | the `formanything-driving` pack |
| How a Form app's own engine, window, commands, dock and packs are written | the `form-app-author` pack |

For any task that edits files, load `laws-and-logs` as well as the specialist. For a change that spans several (a new feature with its operation, its pane and its driving sub-skill), load them in that order: operation, pane, then the driving pack's page for it.

## Start every job

1. Read `CLAUDE.md` and the `HASHOUT_LOG.md` of the tree you will change.
2. `git status --short` and `git log --oneline -15`: other agents may be working in other folders of the same checkout. Touch and stage only your paths.
3. Install and boot an engine of your own (`install-and-boot`); on a shared machine, your own `FORMANYTHING_PORT` and `FORMANYTHING_HOME`, and stop only the processes you started.
4. Make the change, then `verify`, then commit (`laws-and-logs`).

## Rules that hold everywhere

These are the working form of `CLAUDE.md`; it is the law of record.

- **Hand-made edits.** New files written whole; an existing file changed only by a hand-made single-region edit after reading it. No `sed -i`, `awk`, `perl -pi`, `patch`, `git apply` or codemod on tracked files.
- **The engine owns everything.** All state and work in the engine; the window renders and dispatches. A feature registers itself (an operation module, a pane folder); no core file lists features. Every write route needs the window key; the engine binds 127.0.0.1 only.
- **One table.** A capability is one operation in `backend/app/features/`; the routes, the command line and the MCP tools are made from it. Never hand-write one surface beside it.
- **Zero DOM flash.** Every container in its final layout before the first paint; nodes patched in place; checked under 4x CPU and network throttling.
- **Tokens only.** Colours, spacing, sizes and every `z-index` from `frontend/src/styles/tokens.css`; dark by default; inline `currentColor` SVG icons; no framework, no icon library.
- **Plain text.** No emoji or pictograph; no em dash and no en dash anywhere; near-zero comments, the reasons in the HASHOUT log beside the code, in the same commit.
- **Licences.** GPL-3.0-only outside `kit/`, Apache-2.0 inside; GPL code never moves into `kit/`. Dependencies permissive, pinned, and in `NOTICE.md`.
- **Clean room.** Functional specs and public sources only; no other vendor's product or company name in code, identifiers, commands or interface text.
- **Versions.** `x.yy.z`, written as the current version wherever a change introduces one; the five version sites and the changelog are the lead's, in the release commit.
- **No tests** until the owner asks in words.
- **Commits.** One real unit each, subject `type(scope): lowercase sentence (x.yy.z)`, no attribution trailers of any kind. nodemode-ai's own work is committed as `nodemode-ai` with `mackin@nodemode.ai`; working for a contributor, commit under the contributor's own name and GitHub email, and never re-author, re-sign, squash or rebase anyone else's commits.
- **Never claim unrun work.** Say what ran and what could not (no desktop build without Rust and the WebKitGTK development files, none ever made on macOS or Windows, no `.bat` without Windows).

## References and scripts

| File | What it holds | When to open it |
| --- | --- | --- |
| `references/map.md` | every path with its licence and sub-skill, the data folder, the operation groups | when you do not yet know where a change goes |
| `scripts/verify.py` | runs ci.yml's checks in order (`--only`, `--skip`, `--list`) | before every commit and before handing back |
| `scripts/look_window.py` | opens the window headless, throttled, measures layout shift on load and after clicks, writes a screenshot | after any window change |
| `scripts/mcp_check.py` | drives `./formanything mcp` over stdio: tool names and marks, a call, a refusal, an unknown tool, and any tool you add | after any change to the operations table or the MCP server |

## Maintaining this pack

`evals/evals.json` holds the pack's evaluations and `evals/triggers.txt` the phrases its description must match. After editing anything here, run the skill creator's validator on the pack, then `./formanything agents sync` so the mirrors in `.claude/skills` and `.agents/skills` follow, and `./formanything agents check`.
