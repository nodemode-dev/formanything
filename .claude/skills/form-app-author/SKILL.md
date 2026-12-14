---
name: form-app-author
description: "Turns an idea into a new Form family desktop app that keeps the Form App Contract and can be submitted to formanything-registry. Use whenever someone wants to make, start, scaffold or plan a new Form app, run formapp.py new, validate or entry, read a contract report or clause, write the clean-room spec/SPEC.md and PROVENANCE.md, add a command to an app's engine catalogue, add a pane with tokens and zero DOM flash, keep the shared agent dock and meet its sixteen-clause contract for Claude Code, Codex, Cursor and Antigravity, wire the MCP server, agents sync and agents/manifest.json, write an app's harness and driving skill packs, host form.ext extensions, fill NOTICE.md, or prepare apps/[id].json, the products row and a submissions folder under the registry's settled rules. Not for operating FormAnything's own window or changing FormAnything's source (formanything-driving, formanything-harness), and not for using a finished app through its tools (its own driving pack)."
license: Apache-2.0
metadata:
  product: FormAnything
  pack-version: "0.10.0"
  audience: app author and their agent
---

# Form app author

The knowledge of how a Form app is made, so a person and their agent can turn an idea into a new app of the Form family that keeps the Form App Contract and can be submitted to formanything-registry. A Form app is a desktop program for one kind of work: an engine that owns all state, a window that renders it, a launcher, one command catalogue that agents reach through an MCP server and skill packs, and the family's laws written where its agents read them.

The premise: never assemble an app. FormAnything's kit carries a template, FormStarter, that is already a whole app keeping every clause the checker reads; a new app is that template renamed by `formapp.py new`, and from then on every change is to a working app, checked after each step. The contract says what an app must be, the checker proves what it can, and this pack says how, with the template's real files.

This pack is licensed under the Apache License 2.0 (`LICENSE` in this folder), although FormAnything around it is GPL-3.0-only: what it teaches may go into an app under that app's own licence. It was written from FormAnything's Apache-2.0 kit and from the family's Apache-2.0 apps only. Use it from FormAnything (or installed for the agent program) rather than copying it into an app's `skills/`: an app's packs describe that app, and the checker's clause 1.5 reports every mention of FormStarter this pack makes.

## Layout

```
form-app-author/
  SKILL.md                         this file: premise, routing, gates, the bar
  LICENSE                          Apache-2.0
  references/                      pack-wide: the app's tree, the launcher's commands, the glossary
  scripts/                         make_and_check.py, clause.py
  sub-skills/
    start-an-app/                  idea to a booted, checked app
    contract-and-laws/             the contract in practice, the checker's report, the laws (references/clause-map.md)
    clean-room-spec/               spec/SPEC.md and spec/PROVENANCE.md first (assets/ templates)
    engine-and-commands/           the engine, adding a command, replacing the document (references/)
    window-and-tokens/             panes, tokens, icons, zero flash (references/throttle-check.md)
    dock-port/                     the shared dock unedited, the template's dock files, a new module version
    dock-contract/                 the sixteen clauses in plain words, and what each of the five programs needs
    mcp-and-manifest/              generated tools, approval, agents sync and check, the manifest
    skill-packs/                   the app's harness and driving packs (checklists/pack-gate.md)
    extension-host/                hosting form.ext extensions, and when not to yet
    licences-and-notice/           the licence law, NOTICE.md, data, assets, marks
    registry-and-release/          entry, products row, eight checks, review, the fork (assets/, checklists/submission-gate.md)
    registry-rules/                the six rules the registry's owners settled
    submission-folder/             submissions/[id]/ file by file, from the app's own files
  evals/                           the pack's evaluations and trigger phrases, for maintaining it
```

Paths inside a `SUB-SKILL.md` resolve against that sub-skill's own folder (`references/clause-map.md` is `sub-skills/contract-and-laws/references/clause-map.md`); a sibling is named as `sub-skills/[name]/SUB-SKILL.md`; `scripts/` and `references/` named in this file resolve from the pack root. Paths of an app (`backend/app/cmd/commands/`) are relative to the app's own root. `[id]` is the app's id (`formdemo`), `[Name]` its display name (`FormDemo`), `[ID]` the id in capitals, the environment prefix (`FORMDEMO_`).

## Route first, then load one sub-skill

| The request is about | Load |
| --- | --- |
| An idea for a new app, naming it, choosing ports, `formapp.py new`, FormAnything's New pane or `cli projects new`, the first five minutes | `sub-skills/start-an-app/SUB-SKILL.md` |
| What a clause means, MUST against SHOULD, running the checker, a red report, the laws in `CLAUDE.md` and why | `sub-skills/contract-and-laws/SUB-SKILL.md` |
| An app "like" another product, sources, naming features, `spec/`, the clean-room statement | `sub-skills/clean-room-spec/SUB-SKILL.md` |
| A new command, the document, undo, typed parameters, the live channel, a route, replacing the notes | `sub-skills/engine-and-commands/SUB-SKILL.md` |
| A pane, a panel, a key, a token, an icon, a flash or a layout shift | `sub-skills/window-and-tokens/SUB-SKILL.md` |
| The agent dock folder, the dock check failing, where the template serves the dock, a new dock version | `sub-skills/dock-port/SUB-SKILL.md` |
| What a dock clause asks, the adapter's members, what Claude Code, Codex, Cursor, Antigravity or Grok needs from the engine, the Install buttons, clause 6.16 at review | `sub-skills/dock-contract/SUB-SKILL.md` |
| MCP tools, `tools/list`, approval of outside agents, `agents sync` or `agents check`, `agents/manifest.json` | `sub-skills/mcp-and-manifest/SUB-SKILL.md` |
| The app's own harness or driving pack, a sub-skill, a pack problem | `sub-skills/skill-packs/SUB-SKILL.md` |
| Plugins or extensions in the app | `sub-skills/extension-host/SUB-SKILL.md` |
| A dependency, a font, fetched data, a licence choice, `NOTICE.md`, another product's name | `sub-skills/licences-and-notice/SUB-SKILL.md` |
| `apps/[id].json`, the products row, a registry check, review, release, the fork | `sub-skills/registry-and-release/SUB-SKILL.md` |
| Who may submit, NOTICE rows for build tools, links in the app, what the folder may hold, which licences are accepted, what the owners do at approval | `sub-skills/registry-rules/SUB-SKILL.md` |
| Making `submissions/[id]/`: each file and where it comes from, a gap Prepare left, a refused screenshot | `sub-skills/submission-folder/SUB-SKILL.md` |

For a whole new app, go in this order, each sub-skill's gate passed before the next: start-an-app, clean-room-spec, engine-and-commands, window-and-tokens, mcp-and-manifest, skill-packs, licences-and-notice, contract-and-laws (a clean report), registry-and-release, submission-folder. Load dock-port, dock-contract, extension-host and registry-rules only when their subject comes up. For any task that edits an app, keep the laws below in view.

## Rules that hold in every sub-skill

These come from the contract and from the laws every app's `CLAUDE.md` carries; `sub-skills/contract-and-laws/SUB-SKILL.md` gives the reasons.

- Hand-made single-region edits after reading the file; new files written whole. No patch, `git apply`, stream editor, codemod or edit script on tracked files. Generated files (`agents sync`, lock files) are written by their tools, never by hand.
- The engine owns all state and work and binds 127.0.0.1; the window renders and dispatches. Every engine write needs the window key; outside agents come in only through MCP. A feature is a module that registers itself.
- One command catalogue. Add a command once, then `./[id] agents sync`, and commit what it wrote with it.
- Zero DOM flash, checked under 4x CPU and network throttling. Colours, spacing and every `z-index` from the tokens file; icons inline `currentColor` SVG of the app's own.
- No emoji or pictograph anywhere; no em dash and no en dash; near-zero comments, reasons in the `HASHOUT_LOG.md` beside the code in the same commit; one commit identity with no attribution lines.
- Clean room: functional specs from public sources only; no other vendor's product or company name in the app's names, code, commands, tools or interface.
- Licences: permissive dependencies pinned exactly, each with a `NOTICE.md` row before it lands; GPL and AGPL never in a distributed build; an Apache-2.0 app copies only from permissive sources.
- `frontend/src/dock/` is never edited.
- Versions are `x.yy.z`, bumped by hand at every site in one commit.
- Never claim a step works unless it was run; say what ran, what it printed, and what could not run.

## Shared scripts

Run them; do not read them into context. Standard library only; both find the kit from `--kit`, the `FORM_APP_KIT` environment variable, or a `kit/` folder beside or above the script or the current folder.

| Script | What it does |
| --- | --- |
| `scripts/make_and_check.py [--kit DIR] [--id ID] [--name NAME] [--keep] [--json]` | Makes an app with `formapp.py new` in a temporary folder, runs `formapp.py validate` on it and prints the report: the baseline a changed app is compared with. Exit 0 clean, 1 a MUST failed, 2 no kit or `new` refused. |
| `scripts/clause.py NUMBER ...` or `--section N` | Prints contract clauses in the contract's own words. Exit 0 found, 1 not found, 2 no kit. |

## Pack-wide references

| File | Open when |
| --- | --- |
| `references/app-tree.md` | You need to know where something lives in an app, what is generated, and which clause each part keeps. |
| `references/launcher-commands.md` | You need the exact launcher, `cli`, `agents`, kit or FormAnything command and what it prints. |
| `references/glossary.md` | A word is ambiguous; every sub-skill uses the meanings there. |
| `references/lessons-from-a-first-build.md` | Before the engine, the command line and the window are built, and before measuring: rules with their reasons from a first real build. |

## The bar before calling an app ready

- `python3 -I kit/tools/formapp.py validate [app]` exits 0 with no MUST failed; every SHOULD not held has a written reason. Paste the report.
- In the app: `./[id] doctor`, `./[id] agents check`, the engine's `--selfcheck`, `npm run typecheck` and `npm run build` in `frontend/`, `skills/[id]-harness/scripts/mcp_smoke.py` all exit 0.
- `skills/[id]-driving/scripts/list_tools.py --root .` lists one `cmd_` tool per command.
- A throttled hard reload of the window shows a layout shift score of 0, and its screenshot was looked at.
- `spec/` and `NOTICE.md` are complete, and the registry's `tools/check.py` passes all eight checks on the submission.
- Anything not run (a desktop build without its toolchain, a system not at hand) is reported as not run.

## Maintaining this pack

`evals/evals.json` holds the pack's evaluations, each with the behaviour a run must show, and `evals/triggers.txt` the phrases its description must match. Both are for whoever changes the pack, not for an author making an app. The pack is Apache-2.0: take text only from the kit, the registry, the family's Apache-2.0 apps and your own words.
