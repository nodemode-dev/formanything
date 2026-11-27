---
name: change-the-kit
description: "Changing FormAnything's kit/, the Apache-2.0 Form App Contract kit, in the order that keeps it whole: the contract text, then the checker's clause table and check, then the template that does it, then kit.sha256, then the registry's vendored copy. Use when a clause is added, reworded or found wrong, the checker misreads an app, the template or formapp.py new needs a fix, kit_hashes.py --check fails, or the registry must take a new kit."
---

# change-the-kit

## Purpose

Keep the contract, the checker and the template saying the same thing, and every copy of the kit provably the one FormAnything committed. Hands back the kit commit, its hash check, the checker's result on this checkout and on a new app, and the note the registry needs to copy it.

## Preconditions

`laws-and-logs` and `licence-split` are loaded: `kit/` is Apache-2.0, takes code only from the Apache-2.0 family sources, and never from FormAnything's GPL folders. Read `kit/HASHOUT_LOG.md` and the clause you are changing in `kit/CONTRACT.md`.

## Three forms that check each other

The knowledge of what a Form app is lives three times: `kit/CONTRACT.md` says it, `kit/tools/formapp.py` checks it, `kit/template/` does it. A clause without a check (or a review mark) and without an example in the template is not in the contract yet. A change to one form is a change to all three, in this order.

## Procedure

1. **The contract.** Edit the clause in `kit/CONTRACT.md` in its exact form, one line per clause: `- **[section].[n]** MUST, tool. [text]` (or `SHOULD`, and `tool` or `review`). The engine's contract operation parses this form to serve the clauses as data, and the window shows them; a line in another shape disappears from both. A new clause takes the next free number in its section; numbers are never reused. A change of meaning that would fail apps which passed before is a new contract version, recorded under "Versions of this contract", and needs the owner's word.
2. **The checker.** In `kit/tools/formapp.py`, the `CLAUSES` table holds each clause's number, level, how it is checked and its rule in a few words; that rule is what every report prints. Change the row, then the check that reads it. The checker reads files only: it never runs, imports or builds anything from the folder it checks, and it stays on the Python standard library.
3. **The template.** Make `kit/template/` keep the clause, and run `python3 -I kit/tools/formapp.py new` into a scratch folder: the new app must still report `must_failed: 0`. If the template's names, ports or copy rules change, update `kit/template/TEMPLATE.json` and its schema `kit/schema/template.schema.json` together. A template file is Apache-2.0 and is credited in the template's `NOTICE.md` when adapted from a family source. Every place the template names its licence is listed in `TEMPLATE.json`, and `new --licence` rewrites each of them; a new place that names the licence is added to that list in the same commit, and `new` is run once with `MIT` and once with an unlisted id (`EUPL-1.2`) to see it follow. The licence texts live in `kit/licences/` (one file per listed licence, `LICENCES.json` as the index, `UNLISTED.txt` as the placeholder): a text is copied from its steward, never retyped, and its source and hash go into `kit/HASHOUT_LOG.md`.
4. **The log.** An entry in `kit/HASHOUT_LOG.md`: what changed, why, and what was run.
5. **The hash list.** `kit/kit.sha256` lists every kit file. Inside this checkout `kit_hashes.py` hashes the files git tracks under `kit/`, so stage a new kit file before writing the list:

   ```bash
   git add -- kit/[new file]
   python3 -I kit/tools/kit_hashes.py --write
   python3 -I kit/tools/kit_hashes.py --check
   ```

   Commit `kit/kit.sha256` in the same commit as the kit files it describes. A kit commit without its hash list fails `ci.yml` and the registry's own check.
6. **Check it.** `python3 -I kit/tools/formapp.py validate .` on FormAnything, `validate` on the new app from step 3, and `validate` on one released family app pulled with the source operation when the clause is about something they all have: a clause that fails every released app is more likely wrong than they are. Report the counts before and after.
7. **The packs that read the contract.** The `form-app-author` pack explains the clauses in practical terms and the driving pack's `check-and-fix` maps sections to fixes; a changed clause may need either one changed, by whoever owns it.

## The registry's copy

formanything-registry vendors the kit unchanged and checks it against `kit.sha256` before every run. It is never edited there. After the kit commit lands in FormAnything:

1. In the registry checkout, copy every file FormAnything's git lists under `kit/` at that commit, `kit.sha256` with them, over its `kit/`.
2. Copy `kit/schema/submission.schema.json` to the registry's `schema/submission.schema.json` byte for byte.
3. Run `python3 -I tools/check_kit.py` there, then its checks.
4. Commit naming the FormAnything commit the copy came from. That is the registry lane's commit, not this repository's.

## Common issues

- **`kit_hashes.py --check` fails on a fresh clone.** A kit file changed without `--write`, or the list was written before a new file was staged.
- **The window's Contract or Project pane lost a clause.** The clause line in `CONTRACT.md` broke the one-line form.
- **A new app fails a clause the template should keep.** The template was not updated, or `TEMPLATE.json`'s rename map misses a new name.
- **The registry's check fails after a copy.** A file was edited in the registry's copy, or the schema copy differs; copy again whole.

## Gate

The three forms agree; `kit_hashes.py --check` exits 0 with the list in the same commit; `validate` reports the expected counts on FormAnything and `must_failed: 0` on a new app; the HASHOUT entry is in the commit; the registry lane has the commit to copy.

## Hands back

The kit commit, the before and after counts, the new app's report, and the commit the registry copies from.
