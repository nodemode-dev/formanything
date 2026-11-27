---
name: submit
description: "Preparing a Form app for formanything-registry: what the submission folder holds, the fields of submission.json and where each comes from, the eight checks the registry runs, the owners' review, and what happens after approval. FormAnything's own Submit step is not in this version. Use when the person asks how to get their app into the Form family, what the registry will check, or whether their app is ready to submit."
---

# submit

## Purpose

Get the app and the person ready for the registry's pull request, so the checks pass the first time. Hands back a readiness list: each of the registry's checks, and whether the app meets it today.

## Preconditions

The app passes its contract check (`check-and-fix`), its clean-room papers are current (`write-the-spec`), and it boots (`build-the-app`).

## Not in this version

FormAnything's Submit step, which writes the submission folder, runs the registry's checks locally and opens the pull request by fork through `gh`, arrives in a later version. There is no `formanything_submit` tool and no `submit` command in 0.3.0; do not look for one. Until it lands, the person submits by hand, following the registry's `SUBMITTING.md`, and this sub-skill prepares everything that step will need.

## What the registry asks for

A pull request to `nodemode-dev/formanything-registry` adding one folder, `submissions/[id]/`, and nothing else:

| File | What it holds | Comes from |
| --- | --- | --- |
| `submission.json` | what the app is and where it lives (below) | the app's own files |
| `README.md` | what the app does and who it is for, one screenshot, what it sends over the network | written with the person |
| `PROVENANCE.md` | the clean-room statement | `spec/PROVENANCE.md` |
| `CHANGELOG.md` | an entry for the submitted version | the app's `CHANGELOG.md` |
| a screenshot | the app at the submitted commit | taken by the person |

No app source, build output or binaries go into the folder. The app's code stays in its own public repository.

### `submission.json`

Format `formanything-submission`, version 1; every field is required and no other field is allowed. Its schema is the kit's `kit/schema/submission.schema.json`.

| Field | Where to take it from |
| --- | --- |
| `id`, `name`, `kind`, `identifier` | the project's row and `src-tauri/tauri.conf.json` |
| `summary` | the app's summary, at most 160 characters |
| `licence` | the SPDX id of the `LICENSE` at the repository root, on the registry's licence list |
| `repository` | the public repository, `https://github.com/[owner]/[repo]` |
| `commit` | the full 40-character commit to be reviewed, pushed before submitting |
| `version` | the version in `src-tauri/tauri.conf.json` at that commit, x.yy.z with no suffix |
| `alt_of` | what the app is offered instead of, or empty; the one field that may name another product |
| `platforms` | formcompiler's platform names, such as `linux-x64` and `windows-x64` |
| `project_extensions` | the app's own project file extensions with their dot, or empty |
| `minimum_os` | `macos`, `windows` and `linux`, each a short string or empty |
| `author`, `contact` | how the person wants to be credited and reached during review |
| `origin` | the original repository, its author and login, and the fork name `nodemode-dev/[repo]` |

## The eight checks

The registry's `verify` workflow runs these on the pull request; each must pass. They read files only and never run the app.

1. **Shape.** `submission.json` follows the schema; the folder name is the id; the four files exist.
2. **Repository.** Public, the commit exists in it, and its root `LICENSE` matches `licence`.
3. **The contract.** The kit's checker finds no failed MUST clause at that commit: the same report as `check-and-fix`, on the pushed commit rather than the working folder.
4. **The proposed entry.** `apps/[id].json` and `apps/products-row.json` agree with `submission.json` and pass the family's own checks.
5. **Dependencies.** A lock file for each toolchain, and a `NOTICE.md` row for every direct dependency.
6. **Refusals.** No secrets, no prebuilt executables or libraries, no line over 1000 characters, no long encoded blobs.
7. **Names.** The id, name and identifier are not taken in the family and hold no other vendor's name.
8. **Block list.** The id and version are not blocked.

Then the owners review: they read the app, its clean-room statement and the clauses the checker leaves to them, try it, and may build it unsigned on three systems. An approved app is forked into nodemode-dev and the fork is what the family builds; the original repository and its author are credited by name, and later versions reach the fork as pull requests.

## Readiness list

Walk the person through it and report each line as met or not:

- [ ] the last check, on the commit to be submitted, has `must_failed: 0`
- [ ] that commit is pushed to a public repository
- [ ] `LICENSE` at the root matches the licence the app declares
- [ ] `spec/PROVENANCE.md` lists every source and ends with the clean-room sentence
- [ ] `NOTICE.md` has a row for every direct dependency, and every lock file is committed
- [ ] the version is x.yy.z with no suffix, the same at every version site
- [ ] no other vendor's name in the id, name, identifier or summary
- [ ] a screenshot of the app at that commit

## Writing the folder

To write the files themselves, load the `form-app-author` pack's `registry-and-release` sub-skill: it carries a `submission.json` template with every required field, a template for the submission's `README.md` (what the app does, one screenshot, what it sends over the network, first run), and a submission checklist. Draft the folder outside the app's repository, in the person's fork of formanything-registry, never inside FormAnything's checkout.

Two checks can run on this computer before the pull request: `formanything_check_folder` (or `./formanything cli check [path]`) on a clean checkout of the exact commit to submit, which is the registry's check 3; and `python3 -I kit/tools/formapp.py entry [app folder]` in a FormAnything checkout, which prints the proposed registry entry the checker reads, for comparing with `apps/[id].json` (check 4).

## Gate

Done when every line of the readiness list is marked, with the unmet lines named and their fixes given, and the person knows the Submit step itself is still to come.

## Hands back

The readiness list, the draft field values for `submission.json`, and the files still to write.
