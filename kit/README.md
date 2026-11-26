# The Form App Contract kit

This folder is the Form App Contract, version 1, and the tools that check it. It says what a whole app must have to join the Form family, in clauses a tool or an owner can check, and it carries the schemas of the files an app proposes to the registry.

The kit is licensed under the Apache License 2.0 (`LICENSE` in this folder), although the repository around it, FormAnything, is GPL-3.0-only. Anything here may be copied into an app under that app's own licence.

## What is here

| Path | What it is |
| --- | --- |
| `CONTRACT.md` | The contract: twelve sections of numbered clauses, each marked MUST or SHOULD and each saying how it is checked |
| `schema/submission.schema.json` | `submission.json` of a submission folder in formanything-registry (format `formanything-submission`, version 1) |
| `schema/products-row.schema.json` | `apps/products-row.json`, the app's proposed row in FormPortal's product list |
| `schema/contract-report.schema.json` | The JSON report `tools/formapp.py validate --json` prints |
| `tools/formapp.py` | The checker: `validate`, `entry`, `--version` |
| `tools/kit_hashes.py` | Writes and checks `kit.sha256` |
| `kit.sha256` | The SHA-256 of every other file in this folder |
| `HASHOUT_LOG.md` | Why the contract says what it says, newest first |

## Who uses it

- FormAnything runs the checker on the project that is open in it and shows the report clause by clause.
- formanything-registry vendors this folder unchanged, checks the copy against `kit.sha256`, and runs the checker on every submitted app at its pinned commit.
- An author runs the checker on their own app before they submit.

## Running the checker

Python 3.11 or newer and nothing else:

```
python3 -I kit/tools/formapp.py validate path/to/app
python3 -I kit/tools/formapp.py validate path/to/app --json
python3 -I kit/tools/formapp.py entry path/to/app
python3 -I kit/tools/formapp.py --version
```

`validate` prints one report: every MUST clause that failed, then every SHOULD clause that did not hold, each with its clause number, the rule, and the file and line where there is one, then the clauses an owner checks at review. It exits 0 when no MUST clause failed and 1 otherwise. `entry` prints the app's proposed registry entry, `apps/<app>.json`. The checker reads files only; it never runs, imports or builds anything from the folder it checks.

## Keeping the kit whole

```
python3 -I kit/tools/kit_hashes.py --write
python3 -I kit/tools/kit_hashes.py --check
```

Change a kit file, then write `kit.sha256` again in the same commit. A copy of the kit elsewhere is checked against the same list.
