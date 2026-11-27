---
name: submission-folder
description: "How a Form app's submissions/[id]/ folder for formanything-registry is made: what each of submission.json, README.md, PROVENANCE.md, CHANGELOG.md and the one screenshot holds, which file of the app each is drawn from, how to shape those files so a generated folder comes out right, and the order from a pushed commit to an open pull request, by FormAnything's Submit step or by hand. Use when an author is about to submit, a prepared folder has gaps, the README or provenance in the folder is wrong, or the screenshot is refused."
---

# Submission folder

## Purpose

Make the folder the registry reads, with every word taken from the app's own files, so a gap is fixed once in the app rather than patched in the folder. Hands back the folder in a clone of the registry, the list of what had no source and was fixed, and the check report.

## Preconditions

- The app keeps the contract at the commit to submit (`sub-skills/contract-and-laws/SUB-SKILL.md`), and that commit is pushed to the app's public GitHub repository.
- `spec/PROVENANCE.md` is complete (`sub-skills/clean-room-spec/SUB-SKILL.md`), `NOTICE.md` has a row for every direct dependency (`sub-skills/licences-and-notice/SUB-SKILL.md`), and the proposed `apps/[id].json` and `apps/products-row.json` are finished (`sub-skills/registry-and-release/SUB-SKILL.md`).
- The author has forked formanything-registry and cloned the fork. The rules of the folder are `sub-skills/registry-rules/SUB-SKILL.md`.

## Each file, and where it comes from

| File in `submissions/[id]/` | Drawn from in the app | Shape the source so it comes out right |
| --- | --- | --- |
| `submission.json` | `apps/[id].json`, `apps/products-row.json`, `src-tauri/tauri.conf.json`, `LICENSE`, the git remote and commit | the entry's `catalog` holds the id, kind, summary, platforms, project extensions and minimum systems; the products row's `alt_of` holds the instead-of line (empty when none); `tauri.conf.json` holds the version and identifier; `LICENSE` reads as the declared licence |
| `README.md` | the app's `README.md` | its first `##` section says what the app does and for whom; a section whose heading names the network says everything sent or fetched, where and when, or that nothing is; a section for the first run or a download says what is fetched, from where and under which licence, and a `##` section whose heading names the licence (such as Licensing) is carried over too; no HTML and no picture fetched from elsewhere; relative links become links to the repository at the commit |
| `PROVENANCE.md` | `spec/PROVENANCE.md` and the third-party section of `NOTICE.md` | the clean-room statement in one sentence saying no other product's code, binary, help text, artwork or data was opened, copied or used; one `[Sn]` entry per public source; one `[Bn]` entry per borrowed Form part; a relative link in it, which is relative to `spec/`, becomes a link to the repository at the commit |
| `CHANGELOG.md` | the section of `CHANGELOG.md` headed with the submitted version | a `## x.yy.z` heading with no suffix, then what the app does at that version or what changed |
| one screenshot | a committed image named with "screenshot", in `docs/`, `assets/`, `spec/` or the root | the app as it is at the commit; PNG, JPEG or WebP, named with the extension its bytes say, at most 5 MiB |

`submission.json` also needs `author`, `contact` (an email address or a URL) and `origin` (the original repository, its author, the login of the person who will maintain the fork, and `fork` `nodemode-dev/[repo]`). They are not in the app's files; the author gives them.

## Making it with FormAnything

FormAnything's Submit step reads the app's files as the table says, writes the folder into a chosen clone of the registry (or into the app's own `dist/submission/[id]/` when none is chosen), leaves out any part with no source and lists it with the file that would hold it, runs the clone's own checker against the local commit, and shows the git commands that branch, commit, push and open the pull request. It never pushes or opens the pull request; the author runs the commands. When it lists a gap, fix the app's file, commit, push, and prepare again; do not type the missing part into the folder.

## Making it by hand

1. In the clone of the registry, make `submissions/[id]/`.
2. Fill `submission.json` from `sub-skills/registry-and-release/assets/submission.template.json`, taking every value from the files in the table; `commit` is the full 40-character hash of the pushed commit.
3. Write `README.md` from `sub-skills/registry-and-release/assets/SUBMISSION-README.template.md`, with the screenshot shown by a relative link.
4. Copy `spec/PROVENANCE.md` whole into `PROVENANCE.md` and add the third-party code from `NOTICE.md` with licences.
5. Copy the version's changelog section into `CHANGELOG.md`, and the screenshot beside it.
6. Run the registry's checks from the clone, with formcompiler, formadaptor and formportal cloned beside it (the registry's `SUBMITTING.md` gives the commands). All eight must pass and none may be NOT RUN.
7. Commit only `submissions/[id]` on a branch, push it to the fork, and open the pull request against `main` with its template filled.

## Gate

Done when the folder holds exactly the four files and one screenshot, every value in it can be traced to the app at the commit or to the author's own credit, the registry's checks pass with none NOT RUN, and `checklists/submission-gate.md` of `registry-and-release` is marked.

## Hands back

The folder's path, what had no source and the app file fixed for each, and the check report.
