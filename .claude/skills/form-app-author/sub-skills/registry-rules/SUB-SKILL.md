---
name: registry-rules
description: "The six rules of formanything-registry the owners settled for apps: who may submit (any GitHub account, organisations included), every direct dependency with a NOTICE.md row (build tools included), symbolic links never followed and a link out of the app refusing the submission, nothing in submissions/[id]/ but four files and one screenshot, the eight accepted licences with any other marked for the owners, and the hand-off that runs before the merge with the approved row in the same pull request. Use when an author asks whether they may submit, why a check refused their folder or dependency list, which licence to choose, or what the owners do at approval."
---

# Registry rules

## Purpose

Answer the registry's settled questions the same way every time, with the reason, so an author fixes the right thing before the pull request. Hands back, for the question asked, the rule, why it holds, and what in the app or the folder must change.

## Preconditions

None: this sub-skill answers narrow questions directly. The checks and review as a whole are `sub-skills/registry-and-release/SUB-SKILL.md`; writing the folder is `sub-skills/submission-folder/SUB-SKILL.md`. The registry's own `POLICY.md` and `SUBMITTING.md` are the words of record; where they and this page differ, they win.

## The six rules

### 1. Any GitHub account may submit

A person's account or an organisation's. The account that opens the pull request, the owner of the app's repository and the login to be credited may all differ, for example a member submitting an organisation's app. The owners then confirm that whoever submits may speak for the repository's owner. `origin.login` in `submission.json` must name a person, because that person is made a maintainer of the fork and an organisation cannot be one.

### 2. Every direct dependency has a NOTICE.md row, build tools included

Check 5 reads every manifest and wants a row in the app's `NOTICE.md` for each direct dependency: a `package.json`'s `dependencies`, `devDependencies` and `optionalDependencies`; every requirement of every `requirements*.txt`; a `Cargo.toml`'s `dependencies`, `build-dependencies` and `dev-dependencies`, target tables included. A row is a table row whose first cell names the dependency, or a list item naming it. Why build tools too: what builds the app is part of what the family ships and signs, and its licence has to be seen. The manifests are read, never installed or run.

### 3. Links are never followed, and a link out of the app refuses it

Neither the checks nor the review follow a symbolic link in the app. A link whose target is outside the app (an absolute path, or one that climbs above the repository's root) refuses the submission; commit the file itself instead. Inside `submissions/[id]/` any link at all is refused. Why: a link could make the reviewed tree differ from what is built, or reach files on the reviewer's computer.

### 4. Four files and one screenshot, nothing else

`submissions/[id]/` holds `submission.json`, `README.md`, `PROVENANCE.md`, `CHANGELOG.md` and one screenshot. Any other file, any folder and any link is refused by name in check 1. The screenshot is a PNG, JPEG or WebP by its first bytes, named with that type's extension, at most 5 MiB, and it is the one image the README shows. Why: the folder points at the app; the app itself stays in its own repository at the named commit.

### 5. Eight accepted licences; any other is for the owners

Apache-2.0, MIT, BSD-2-Clause, BSD-3-Clause, ISC, MPL-2.0, GPL-3.0-only and GPL-3.0-or-later, the list in the registry's `registry/licences.json`, which only the owners change. Another licence is not refused by the checks: it is marked for the owners' decision, and it may decide whether the app is approved. Apache-2.0 is the default path: an app from FormAnything's template starts under it and can share code with most of the family both ways. A copyleft app can be approved, and then cannot share code with the Apache-2.0 apps. Code that came from the Form family's template keeps its Apache-2.0 licence and attribution whatever the app declares.

### 6. The hand-off runs before the merge, with the approved row in the same pull request

When an owner approves, they run the registry's `tools/handoff.py [id]` on the submission's pull request branch. It writes the files the family needs (the entry for formcompiler, the row for FormPortal, the row for formadaptor) and the app's approved row with its hand-off record; the owner adds that row to `registry/approved.json` in the same pull request and then merges. The registry's tools refuse an approved row without its record, a row whose commit or version is not the submission's, and a row added in a pull request that does not carry its submission. For the author this means: the commit and version in `submission.json` are what gets built; change them only by pushing a new commit and updating the folder on the same branch.

## Procedure

1. Name which rule the question is about.
2. Give the rule, its reason, and the file in the app or the folder that must change.
3. When the question is about a refusal, read the check's line (rule, file, line) and map it to the rule here before suggesting a fix.

## Gate

Done when the author has the rule, the reason, and the exact file to change, or knows the decision is the owners'.

## Hands back

The rule, its reason, and the change to make (or that the owners decide).
