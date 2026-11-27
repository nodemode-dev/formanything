---
name: licence-split
description: "The licence split inside FormAnything: GPL-3.0-only for the studio outside kit/, Apache-2.0 for kit/ and its template, which way code may flow between them and from the Form family's repositories, how a copy is credited, and the dependency licences allowed. Use before copying or adapting code from any Form app, form.ext or FormAnything's own folders, before adding a dependency, and whenever a change crosses the kit/ boundary."
---

# licence-split

## Purpose

Decide, before a line is copied, whether it may cross. Hands back a verdict for each piece of borrowed code (source, its licence, destination, allowed or not) and the credit it needs.

## Preconditions

None. Load it whenever code comes from anywhere but your own head.

## Two licences, one repository

| Part | Licence | Why |
| --- | --- | --- |
| everything outside `kit/`: `frontend/`, `backend/`, `src-tauri/`, `setup/`, the root scripts, `skills/` | GPL-3.0-only (`LICENSE`) | the studio, like form.ext, its closest relative |
| `kit/`: the contract, schemas, checker, hash tool and `kit/template/` | Apache-2.0 (`kit/LICENSE`) | an author copies the template and checker into their own app and must be free to license it as they choose; the registry vendors the kit unchanged |

## Which way code may flow

| From | Into FormAnything outside `kit/` (GPL) | Into `kit/` (Apache-2.0) |
| --- | --- | --- |
| FormAnything's own `kit/` | yes | yes |
| FormAnything outside `kit/` | yes | **never** |
| Apache-2.0 family repositories: `formCAD`, `formvis`, `formsculpt`, `formdeck`, `form.ext-registry`, and form.ext's `contract/`, `sdk/`, `templates/` | yes, adapted as new files with this app's names | yes, with credit |
| GPL family repositories: form.ext's other folders, `formcompiler`, `formportal`, `formadaptor`, `formMCP`, `formskills`, `formsubstrate`, `formslot` | yes, adapted as new files with this app's names | **never**; describe their data shapes in your own words instead |
| anything outside the family | never | never |

The arrow that matters: GPL code never moves into `kit/`, from this repository or any other. Moving a file from `backend/` into `kit/template/backend/` is exactly that move, even when you wrote the file yourself in this repository: write it anew in the kit from the Apache-2.0 sources, or from the behaviour described in your own words.

A data shape (a manifest's fields, a route's answer, a report's keys) is a fact about an interface. It may be described in the kit's own words and schemas whatever licence the code that produces it has.

## Crediting a copy

- Outside `kit/`: adapt as new files with FormAnything's names; nothing of the source repository is edited. Name the source in the HASHOUT entry of the commit that adapts it.
- Inside `kit/`: keep the source's copyright line where it had one, and name the source repository and file in `kit/HASHOUT_LOG.md`. A copy that lands in the template is credited in the template's `NOTICE.md`, because the template becomes another person's app and the credit must travel with it (contract clause 8.7).
- The dock module (`frontend/src/dock/`, and the template's) is copied unchanged and never edited; its `MANIFEST.json` lists the hash of every file. It is the family's own and may sit in the Apache-2.0 template with attribution, as the owner confirmed.

## Dependencies

- Permissive only: MIT, BSD, ISC, Apache-2.0, zlib; fonts under OFL-1.1. MPL unedited. GPL and AGPL never in a distributed build (PyInstaller, GPL-2.0 with its bootloader exception, is the family's freezing tool and is not distributed as a dependency of the app).
- Pinned to an exact version, preferably one a family app already uses.
- A row in `NOTICE.md` (and the template's `NOTICE.md` for a template dependency) in the same commit that adds it.
- Inside `kit/`, the checker and the hash tool stay on the Python standard library, so the registry and any author can run them with nothing installed.

## Never

- Never copy, open or quote anything from outside the family, nor a brick-building program's or CAD product's source, data or help text.
- Never relicense: a file keeps the licence of the folder it lives in.
- Never copy a family app's code into a person's project from FormAnything (that is the driving pack's rule, `read-the-family`).

## Gate

Every piece of borrowed code in the change has a verdict from the flow table, its credit is written where this page says, and every new dependency is permissive, pinned and in `NOTICE.md`.

## Hands back

The verdicts, the credits written, and the dependencies added with name, version and licence.
