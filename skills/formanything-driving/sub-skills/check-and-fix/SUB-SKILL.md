---
name: check-and-fix
description: "Running the Form App Contract check on a project, reading its report clause by clause, fixing each failure in the project's own files, and checking again until no MUST clause fails. Use when the person asks whether their app is ready, why Check is red, what a clause such as 6.11 means, or after any change to a Form app made or opened in FormAnything."
---

# check-and-fix

## Purpose

Bring a project to zero failed MUST clauses, and leave the person knowing what the SHOULD notes and the review clauses mean. Hands back the final report's counts and the list of changes made, by file.

## Preconditions

The project is on the list (`make-a-project`), or you have its folder's path. Running a check is a write (it starts work and keeps the report) that runs at once; it does not wait for approval.

## Run the check

- By id: `formanything_check` with the project's `id`, or `./formanything cli check [id]`.
- The last report kept, without running again: `formanything_check_last`, or `./formanything cli last-check [id]`.
- A folder not on the list: `formanything_check_folder` with an absolute `folder`.
- By folder, without adding it to the list: `./formanything cli check [path]`. On the command line an id that is not on the list is read as a path, so a misspelt id is refused as `not_found` with `field` `path` and a message naming a folder under where the command was typed (`there is no folder at .../nonexist`): look at the id before the folder.

The answer is the kit's report, unchanged, the same one the window's Check pane shows and the same checker the registry runs (POLICY check 3). The engine keeps the last report for each project; the window shows it after a reload. The command line exits 1 when a MUST clause failed, so a failing check is an answer, not an error.

## Read the report

```json
{
  "format": "form-app-contract-report", "contract": 1, "app": "tidechart", "version": "0.1.0", "ok": false,
  "counts": {"checked": 83, "must_failed": 1, "should_failed": 2, "review": 27},
  "problems": [{"clause": "6.11", "level": "MUST", "rule": "...", "message": "...", "file": "agents/manifest.json", "line": 14}],
  "review": [{"clause": "4.13", "rule": "zero DOM flash under 4x CPU and network throttling"}],
  "marked": [], "licence": {"file": "Apache-2.0", "present": true, "placeholder": false},
  "explain": {"6.11": {"text": "...", "looked_at": "...", "change": "Run ./[id] agents sync so the manifest lists the packs and sub-skills as they are."}}
}
```

- `explain` has one entry for each clause that has a finding: the clause's text, what the checker looked at, and `change`, one sentence on what to do. Read `change` before reading the clause in full; it is usually enough. For a clause with no finding, ask for it with `formanything_contract` or, in a terminal, `python3 -I kit/tools/formapp.py validate [folder] --explain [clause]`, which also says what the checker found in that folder.
- `marked` lists the places where the checker found something it leaves to the owners' decision, such as a licence outside the registry's eight; they never fail the check. `licence` says what `LICENSE` reads as and where else the licence is declared.

- `ok` is true exactly when `must_failed` is 0. Only that counts as passing.
- Each entry of `problems` is one finding: the clause number, `MUST` or `SHOULD`, the clause's rule in a few words, what was found, and the file and line where there is one.
- `review` lists the clauses the tool cannot check; the registry's owners read them at review. They are not failures. Tell the person they exist and which ones their app's work touches.

Work clause by clause, MUST first. For each finding, read the clause's full text before touching anything: `formanything_contract` with `clause` set to its number (`./formanything cli contract 6.11`). The rule in the report is a summary; the clause says exactly what is wanted. Without `clause`, the tool gives the whole contract by section.

## Fix in the project, never in FormAnything

Every fix is a change to the project's own files, under the project's folder. Never edit FormAnything's checkout, its kit or its checker to make a report pass; if a clause looks wrong, say so to the person and leave the kit alone.

Where a fix usually lives, by the clause's section:

| Section | What it covers | Where the fix is |
| --- | --- | --- |
| 1 | what a Form app is; the template's names left behind | the named file: replace the template's name with the app's |
| 2 | launcher and scripts | `./[id]`, `[id].bat` and `setup/` |
| 3 | layout | the folder named in the finding |
| 4 | engine and window | `backend/` or `frontend/` |
| 5 | the command catalogue | the catalogue module, then `./[id] agents sync` |
| 6 | agents: MCP server, manifest, skill packs, dock | `./[id] agents sync` writes the manifest and mirrors; never hand-edit what it generates |
| 7 | versions | every version site, bumped together |
| 8 | licences and `NOTICE.md` | `LICENSE`, `NOTICE.md`, the lock files |
| 9 | the laws in `CLAUDE.md` | `CLAUDE.md`, `AGENTS.md`, the harness pack's `SKILL.md` |
| 10 | clean room and names | `spec/PROVENANCE.md`, the names (`write-the-spec`) |
| 11 | the proposed registry entry and products row | `apps/[id].json`, `apps/products-row.json` |
| 12 | releases | `CHANGELOG.md`, `.github/workflows/` |

How to write the fix itself (a new command, a pane, a manifest field, the laws) belongs to the `form-app-author` pack: load it for anything beyond renaming or regenerating.

Generated files are fixed by regenerating them: after a catalogue or skills change, run the app's own `./[id] agents sync`, then `./[id] agents sync --check`, in the app's folder. The sync starts the app's own engine to read its catalogue, so the app must be installed first (`./[id] install --lite`); without it the sync stops with "backend venv missing". A hand edit to `agents/manifest.json` or a mirrored skill drifts again on the next sync.

## Check again

After each group of fixes, run the check again and compare the counts. A fix that raises `must_failed` elsewhere is reverted and rethought, not stacked on. Repeat until `must_failed` is 0.

Then report to the person in this order: the final counts, each MUST fixed and the file changed, each SHOULD still not held with why it stands, and the review clauses their work touches.

The last check is what the Build step's band reads: with no MUST failed, the Check and Build panes say the contract passes and lead to Build (`build-step`); while one fails, they name the blocking clauses and lead back to Check. The Submit step checks the contract again on the committed HEAD, not on the working folder, so a clean check on uncommitted work is not yet a clean submission (`submit-step`).

## Common issues

- **6.8, the skills folder is not the one the entry names.** `apps/[id].json` names `agents.skills`; the packs must be in that folder.
- **6.11, the manifest's skills do not match the folders.** Run `./[id] agents sync`; it rewrites the list from the folders.
- **1.5, the template's name is left in a file.** Rename it in that file; the finding gives the count and the first line.
- **A finding with no file.** The clause is about the whole app; read the clause.
- **A clean report that the registry still fails.** The registry checks the commit you push, not the working folder. Commit and push before submitting (`submit`).

## Gate

Done when the last report has `ok: true`, every remaining SHOULD finding has a stated reason, and the report was produced after the last change.

## Hands back

The final counts, the changes by file, the SHOULD findings left with their reasons, and the review clauses to mention.
