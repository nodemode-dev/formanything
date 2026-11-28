---
name: submit
description: "Preparing a Form app for formanything-registry: what the submission folder holds, the fields of submission.json and where each comes from, the eight checks the registry runs, the owners' review, and what happens after approval; the tools that write and check the folder are submit-step's. Use when the person asks how to get their app into the Form family, what the registry will check, or whether their app is ready to submit."
---

# submit

## Purpose

Get the app and the person ready for the registry's pull request, so the checks pass the first time. Hands back a readiness list: each of the registry's checks, and whether the app meets it today.

## Preconditions

The app passes its contract check (`check-and-fix`), its clean-room papers are current (`write-the-spec`), and it boots (`build-the-app`).

## The Submit step does the writing

Since 0.4.0 FormAnything's Submit step writes the submission folder from the project's own files, runs the registry's checks on this computer and gives the person the commands that open the pull request; it never pushes, signs or opens the pull request itself. Its tools are `submit-step`'s. This sub-skill says what the registry asks for, so the person can fix the project before Prepare, and what happens after the pull request. Submitting by hand, following the registry's `SUBMITTING.md`, stays possible.

## What the registry asks for

A pull request to `nodemode-dev/formanything-registry` adding one folder, `submissions/[id]/`, and nothing else:

| File | What it holds | Comes from |
| --- | --- | --- |
| `submission.json` | what the app is and where it lives (below) | the app's own files |
| `README.md` | what the app does and who it is for, one screenshot, what it sends over the network | the app's `README.md`: its first section and the sections on the network, the first run or a download |
| `PROVENANCE.md` | the clean-room statement, the sources and the third-party code | `spec/PROVENANCE.md`, with the third-party section of `NOTICE.md` |
| `CHANGELOG.md` | an entry for the submitted version | the section of the app's `CHANGELOG.md` headed with that version |
| one screenshot | the app at the submitted commit: PNG, JPEG or WebP, named with the extension its first bytes say, at most 5 MiB | a file named with "screenshot" in `docs/`, `assets/`, `spec/` or the root, committed |

Nothing else: any other file, a folder or a link in `submissions/[id]/` is refused by name. No app source, build output or binaries go into the folder. The app's code stays in its own public repository.

### `submission.json`

Format `formanything-submission`, version 1; every field is required and no other field is allowed. Its schema is the kit's `kit/schema/submission.schema.json`.

| Field | Where to take it from |
| --- | --- |
| `id`, `name`, `kind`, `identifier` | the project's row and `src-tauri/tauri.conf.json` |
| `summary` | the app's summary, at most 160 characters |
| `licence` | the SPDX id of the `LICENSE` at the repository root; the accepted eight are Apache-2.0, MIT, BSD-2-Clause, BSD-3-Clause, ISC, MPL-2.0, GPL-3.0-only and GPL-3.0-or-later, and another is marked for the owners rather than refused |
| `repository` | the public repository, `https://github.com/[owner]/[repo]` |
| `commit` | the full 40-character commit to be reviewed, pushed before submitting |
| `version` | the version in `src-tauri/tauri.conf.json` at that commit, x.yy.z with no suffix |
| `alt_of` | what the app is offered instead of, or empty; the one field that may name another product; Prepare takes it from `alt_of` in `apps/products-row.json`, which the Spec step writes |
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
5. **Dependencies.** A lock file for each toolchain, and a `NOTICE.md` row for every direct dependency, build tools included (`devDependencies`, `build-dependencies` and `dev-dependencies` too).
6. **Refusals.** No secrets, no prebuilt executables or libraries, no archives (a file named as a zip, tar, gzip or 7z archive, or a package such as a wheel: commit what it holds instead), no line over 1000 characters, no long encoded blobs. Links in the app are never followed, and a link that points outside the app refuses the submission.
7. **Names.** The id, name and identifier are not taken in the family and hold no other vendor's name.
8. **Block list.** The id and version are not blocked.

Then the owners review: they read the app, its clean-room statement and the clauses the checker leaves to them, try it, and may build it unsigned on three systems. Any GitHub account may submit, an organisation's included; `origin.login` names the person who will maintain the fork. Before merging, the approving owner runs the registry's hand-off on the pull request's branch and adds the approved row to `registry/approved.json` in the same pull request. An approved app is forked into nodemode-dev and the fork is what the family builds; the original repository and its author are credited by name, and later versions reach the fork as pull requests.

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

`formanything_submit_status` answers most of these lines as items with their fix; use it to mark the list rather than reading the files one by one.

## Writing the folder

Prepare writes it (`submit-step`). What makes each file come out right lives in the app's own files: the README's sections, `spec/PROVENANCE.md`, `NOTICE.md`, the changelog entry, the committed screenshot. When a person writes the folder by hand instead, the `form-app-author` pack's `submission-folder` sub-skill says how, file by file. Either way the folder lives in the person's clone of formanything-registry, never inside FormAnything's checkout.

## Gate

Done when every line of the readiness list is marked, with the unmet lines named and their fixes given, and the person knows the next step is Prepare and Check in `submit-step`.

## Hands back

The readiness list, the draft field values for `submission.json`, and the files still to write.
