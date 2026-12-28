---
name: contract-and-laws
description: Explains the Form App Contract clause by clause in practical terms, the difference between MUST and SHOULD and between tool and review clauses, how to run kit/tools/formapp.py validate and read its text or JSON report, and the laws every app's CLAUDE.md carries and why each exists. Use before changing an app, when a check fails, or when a reviewer cites a clause.
---

# Contract and laws

## Purpose

Make the contract usable while working: know which clauses can stop a submission, run the checker, turn each line of its report into a fix, and keep the laws an app's agents read first. Hands back a clean checker run (or the list of failures with their fixes) and, where asked, the reason behind a law.

## Preconditions

None; this sub-skill can be loaded on its own for a narrow question. To run the checker you need the kit (`kit/tools/formapp.py` in a FormAnything checkout or the registry's `kit/` copy) and Python 3.11 or newer.

## How to read a clause

- **MUST**: every app keeps it. One MUST that fails stops a submission at registry check 3.
- **SHOULD**: kept unless there is a reason, and the reason goes into the submission's `README.md`. The checker reports it; nothing stops.
- **tool**: `formapp.py validate` checks it and names the file and line. **review**: an owner checks it at review. Some clauses are both.
- A clause keeps its number for the life of a contract version. Version 1 can only gain SHOULD clauses; a new or stricter MUST is version 2, and `formapp.py --version` prints the version the checker judges by (`Form App Contract 1`).

`references/clause-map.md` holds all 110 clauses (80 MUST, 30 SHOULD), one row each, with what an author does to keep it. Open it when a report or a reviewer names a clause number, or before changing the part of the app a section covers.

## The sections, in one line each

1. What a Form app is: one registry name, one kind of work, built by formcompiler, answers only to its own names.
2. Launcher and scripts: `./[id]`, its `.bat` twin, the commands formcompiler calls and the ones every app has.
3. Layout: the root files, the folders, the HASHOUT logs, no planning documents, `ci.yml`.
4. Engine and window: 127.0.0.1, strict Vite ports, the identifier, tokens and layers, theme boot, pins, zero flash, the window key.
5. Catalogue: one list of commands feeds the palette, the MCP tools, the command line and the references.
6. Agents: `.mcp.json`, the manifest's exact shape, the skill packs and their mirrors, the dock module unedited.
7. Versions: `x.yy.z` at every site, by hand, in one commit.
8. Licences: the family's licence law, `NOTICE.md`, the licence named the same everywhere.
9. Laws: the seven laws stated in `CLAUDE.md`, no long dash in markdown, no emoji anywhere.
10. Clean room and names: public sources only, no other vendor's name, names not taken.
11. Registry entry and products row: `apps/[id].json` and `apps/products-row.json`.
12. Releases: the family releases, never the app; the changelog is the release notes.

## Running the checker

From a FormAnything checkout:

```sh
python3 -I kit/tools/formapp.py validate ~/src/formdemo
python3 -I kit/tools/formapp.py validate ~/src/formdemo --json
python3 -I kit/tools/formapp.py validate ~/src/formdemo --explain 7.2
python3 -I kit/tools/formapp.py validate --explain 8.1
```

`--explain CLAUSE` prints that clause's text as `CONTRACT.md` writes it, what the checker reads for it, what it found in the folder (or that the clause holds there) and one sentence on what to change; give it more than once for several clauses, and leave the folder out to read the clause alone.

or `./formanything cli check ~/src/formdemo` (also a listed project's id), which returns the same report as JSON. `-I` keeps the checker isolated from the folder you run it in. The checker reads files only: it never imports, runs or builds anything of the app, so it is safe on any folder. It skips `node_modules`, `venv`, `.venv`, `target`, `dist`, `build`, `.git` and `__pycache__`.

Exit 0 when no MUST failed, 1 otherwise. `scripts/make_and_check.py` at the pack root makes a fresh app in a temporary folder and prints this report, which is the baseline a changed app is compared with.

### Reading the text report

```
Form App Contract 1 · formdemo 0.1.10 · /home/me/src/formdemo

MUST failed
  2.6   [app].bat handles install, install-desktop and desktop: formdemo.bat is missing · formdemo.bat
  4.7   one tokens file with the --z-* scale and no numeric z-index elsewhere: a numeric z-index outside the tokens file · frontend/src/styles/extra.css:1
  7.1   the version keeps x.yy.z: 0.1.10 is not x.yy.z: ... · src-tauri/tauri.conf.json:4
  7.2   every version site holds the same version: 0.1.0 differs from 0.1.10 in tauri.conf.json · frontend/package.json:4
        to change: Write the version of tauri.conf.json at the site the finding names, by hand, in the same commit as the others.

SHOULD not held
  4.16  no raw colour literal in CSS outside a custom property and the dock module: ... · frontend/src/styles/extra.css:1
  7.3   CHANGELOG.md has a section for the current version: no ## 0.1.10 section · CHANGELOG.md

left to review by an owner
  1.3   one kind of work, network use said plainly, no tracking, looks like the family
  ...

fails: 4 MUST failed, 2 SHOULD not held, 78 clauses checked, 26 left to review
```

Each line is: the clause number, the clause's rule, a colon, what was found, and after `·` the file and line. The first line names the contract version, the app and its version as read from `tauri.conf.json`. Under each finding a line that begins `to change:` is one sentence on what to do. A clean app ends `passes every MUST clause the tool checks: 0 MUST failed, 0 SHOULD not held, 83 clauses checked, 27 left to review`. (The checker prints the template's own placeholder in the rule text where this page writes `[app]`.)

Work the report top down, and fix the cause, not the line: one wrong version in `tauri.conf.json` yields a 7.1 line and a 7.2 line for every other site. Re-run after each fix. The "left to review" list is not a failure; it is what the owners will read, and the review clauses in `references/clause-map.md` say what they look for.

### Reading the JSON report

`--json` prints one object of format `form-app-contract-report`, version 1 (schema `kit/schema/contract-report.schema.json`): `contract`, `folder`, `app`, `version`, `ok`, `counts` (`checked`, `must_failed`, `should_failed`, `review`), `problems` (each `{clause, level, rule, message, file, line}`, `line` null when the clause is about a file as a whole) and `review` (each `{clause, rule}`), and an `explain` object keyed by the clause number of each finding, each with `text`, `looked_at` and `change`, the same sentences `--explain` prints. Use it when a script or an agent acts on the report; `ok` is the single answer.

## The laws, and why each exists

The checker reads `CLAUDE.md`, `AGENTS.md` and every pack's `SKILL.md` together for clauses 9.1 to 9.7; the template's `CLAUDE.md` states all of them and more. When editing those files, keep the words the checker looks for (hand-made or single-region edits, DOM flash, tokens and `z-index`, emoji, em dash or U+2014, `HASHOUT_LOG`, a commit identity with `Co-Authored-By` forbidden).

1. **Hand-made edits (SEDO).** A file changes by a single-region edit made by hand with the editing tool, after reading it; new files are written whole. No patch, diff, `git apply`, `sed -i`, `awk`, `perl -pi`, codemod or edit script. Why: each change is one deliberate region a reviewer can read; a script can touch a second place unseen, and agents do most of the editing. A product tool that writes generated files (`agents sync`, a lock file) is not an edit.
2. **Zero DOM flash.** Every container exists in its final layout before the first paint; script fills it in place and never rebuilds a live container. Why: the family's apps feel solid because nothing jumps; a rebuilt container also loses focus, selection and scroll. Checked under 4x CPU and network throttling because a fast machine hides every flash.
3. **Tokens.** Colours, spacing, sizes and every `z-index` from `frontend/src/styles/tokens.css`; icons inline `currentColor` SVG from `frontend/src/ui/icons.ts`. Why: one file themes the app, light and dark stay in step, layers never fight, and icons follow the text colour with no library to licence.
4. **No emoji or pictograph anywhere.** Why: they render differently on each system, read as noise in a work tool, and break the family's plain voice.
5. **No em dash** (U+2014), and in the template no en dash either. Why: a house style that keeps sentences short; the interpunct `·`, a comma, a colon or a new sentence goes where a dash would. Checked in markdown by 9.8 and 9.10, and by the template's CI in every tracked markdown file.
6. **Logs.** Near-zero comments and no commented-out code; why a thing is the way it is goes into the `HASHOUT_LOG.md` beside the code (`frontend/`, `backend/`, `src-tauri/`, `setup/`), newest first, in the same commit. Why: comments rot beside code; a dated log entry records the decision once, next to where it applies.
7. **One commit identity.** Every commit carries the author and committer the app names and no `Co-Authored-By` or other attribution line, whatever a tool asks. `.claude/settings.json` keeps attribution off. Why: the history is the app's own and must read the same whichever tool typed it. The identity is the app's maker's for the maker's own work; someone else who contributes, and any chat or agent working for them, commits under their own name and GitHub email, and their commits are never re-authored, re-signed, squashed or rebased.

The template's `CLAUDE.md` adds laws the contract checks elsewhere: the engine owns all state and binds 127.0.0.1 (4.3, 4.12, 4.14), one catalogue (5.1), clean room (10.1, 10.2), licences (section 8), version sites (section 7), and planning documents outside the tree (3.6). Keep them; they are why the tool clauses hold after the first week.

## Gate

Done when `formapp.py validate` on the app exits 0 with its output pasted, every SHOULD that does not hold is either fixed or has its reason written for the submission's `README.md`, and the law files still state all seven laws (no 9.x line in the report).

## Hands back

The checker's literal output, the list of SHOULD clauses kept off with their reasons, and for each fix the clause it answered.

## Owned resources

- `references/clause-map.md`: every clause with its level, checker and practical meaning. Open when a clause number comes up.
