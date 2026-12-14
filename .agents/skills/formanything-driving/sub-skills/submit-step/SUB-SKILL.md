---
name: submit-step
description: "The Submit step of FormAnything 0.11.0, in the project workspace's Submit step and through its tools: submit_status with its twenty items and what fixes each, submit_choose for the registry clone and the credit, submit_prepare writing the four files and the screenshot, submit_check running the registry's eight checks, submit_files, and submit_commands, the git and gh commands the person runs; FormAnything never pushes, never signs and never opens the pull request. Use when the person wants their app submitted to formanything-registry, asks what is still missing, wants the submission folder written or checked, or asks for the commands that open the pull request."
---

# submit-step

## Purpose

Take a project from "what is missing" to a prepared, checked submission folder and a list of commands the person runs themselves. Hands back the blocking items with their fixes, where the folder was written and what was left out, each of the eight checks with its status, and the commands in order.

## Preconditions

A project that passes its contract check (`check-and-fix`), with its papers current (`spec-step`) and its work committed and pushed to a public GitHub repository. What the registry asks for, and why, is `submit`. `submit_choose`, `submit_prepare` and `submit_check` wait for the person in the window every time, even if they answered Always allow in this project for you (`connect`); status, files and commands only read. When the guide handed you `papers` or `submit_blocked` (`stages`), fix only the items it lists as yours, in the app, and commit; the items it lists as the person's (the public repository, the push, their credit) are not yours to try, and you do not prepare the submission, push or open the pull request. Nothing in this step sends anything over the network.

## Procedure

1. `formanything_submit_status` with `id`. It answers `ready`, `blocking` (the keys still missing), `items`, `submission` (the `submission.json` it would write), `missing_fields` (fields it has no source for), `target` (where Prepare writes), `registry` (the chosen clone or null), `prepared` and `check` (the last of each), `stale` (`prepared` and `check` true when HEAD or the target folder moved since), and `credit`.
2. Read the twenty `items` in their fixed order: repository, commit, clean, pushed, tag, version, contract, entry, products_row, notice, instead_of, clean_room, provenance, licence, names, readme, screenshot, changelog, credit, registry. Each has a `state` (`ready`; `missing` blocks; `warn` is allowed but worth saying, such as no tag, no instead-of line, no registry clone; `unknown` cannot be told here), a `value`, a `detail` sentence and a `fix` (the `pane` to open, and the `file` and `line`). Fix every `missing` item in the project, commit, push, and read again. The contract item is checked on the commit read out of git, not on the working tree. Each missing item ends with what to change. Faults the first reading would miss:
   - the commit holds an archive file: `commit` is missing, naming it, since the registry's check 6 refuses it;
   - the screenshot is over 5 MiB or its bytes are not the type its name says: `screenshot` is missing with that reason;
   - a newer version heads the changelog than the one submitted: `changelog` warns;
   - an app already in nodemode-dev has a commit that is not on the remote's main, which is what is built: `pushed` warns;
   - the registry clone has local changes under `tools/`, `kit/`, `schema/` or `registry/`: `registry` is missing, naming the files; if it only differs from its main, a note gives the commands to start from main.
3. Choose where Prepare writes and who is credited: `formanything_submit_choose` with `id` and any of `registry` (the absolute path of the person's local clone of formanything-registry; an empty string forgets it), `author`, `contact` (an email address or a URL), `login` (a person's GitHub login: `nodemode-dev` itself is refused), `repository` (the public repository the app is submitted from, `https://github.com/[owner]/[repo]`, only when it is not the app's git remote) and `origin` (the original repository to credit, only when the submitted one is a fork of someone else's work). The fork is always `nodemode-dev/[repo]` after the submitted repository, and for an app already in nodemode-dev it is that repository itself, so no fork is made. Left-out values stay; an empty value forgets what was given. Without a clone, Prepare writes into the project's own `dist/submission/[id]/` and Check runs only FormAnything's own checks.
4. `formanything_submit_prepare` with `id`. It writes `submission.json`, `README.md`, `PROVENANCE.md`, `CHANGELOG.md` and the screenshot into `submissions/[id]/` of the clone (or `dist/submission/[id]/`), every word taken from the project's own files. A part with no source is left out and listed in `missing` with the file that would hold it; it is never made up. Files already in the folder that Prepare did not write are listed in `extra`: the registry refuses them, so the person removes them. A file an earlier Prepare wrote and this one does not (a screenshot that changed its name) is removed and listed in `removed`. Prepare is refused as `invalid_folder` on `id` while a file it reads, the README for one, is changed in the app's folder and not committed, since the files would say what the commit does not: commit and push, or set the change aside, then Prepare again.
5. `formanything_submit_check` with `id`. With a clone chosen it runs that clone's own `tools/check.py` with `--source` pointing at the project, so the commit is read locally; checks 4 and 7 need formcompiler, formadaptor and formportal checked out beside the clone, and come back NOT RUN without them. Without a clone, FormAnything checks Shape, Repository, the contract at the commit, the entry and Dependencies, and marks Refusals, Names and the Block list NOT RUN. Either way, when Shape fails every later check is NOT RUN ("must pass Shape first"), so fix Shape first; a README that does not show the folder's screenshot fails Shape. Each check answers PASS, FAIL or NOT RUN with its errors (rule, file, line, message) and notes. Fix each FAIL in the project, commit, push, then Prepare and Check again.
   With a clone, Check then also runs the clone's own `tools/handoff.py --preview` into a temporary folder and keeps what the owners' hand-off would write for the three family repositories; a clone without `--preview` shows nothing and says why.
   An app in a private repository fails check 2 on the pull request (`repository.access`, checks 3 to 6 not run), because the registry's own token cannot read it, while this local check passes: say so to the person rather than calling the pull request green. Whether the owners then approve on the local report with the reviewer's own run beside it, or wait until the repository is public and run the registry's check again, is theirs to choose and is open; give both paths as the pane does and do not pick one. With a clone chosen and an open agent tab's temporary entry in a tracked file of the commit (`dock_entries` in the status), the clean item is missing and Check would fail until the tab is closed.
6. `formanything_submit_files` with `id` reads back what Prepare last wrote: the four file names as `files`, the filled-in pull request text as `body` and the file it was written to as `body_file` (in the data folder's `submit/`, with local paths taken out). The text is the registry's template with what the app does, repository and commit, network, licence and the eight checks written in; the boxes that only the person can tick are left for them, and the compare address and the `gh` form (`--body-file`) carry it.
7. `formanything_submit_commands` with `id`. Give the person the `commands` in order, each with its `note`, and the `gh` one-line form where `gh` is on the path: first, when the app's commit is not pushed yet, the app's own push (key `app`), then clone your fork (`fork`) and enter it (`enter`), copy the prepared folder in (`copy`), a branch `submit/[id]-[version]`, add and commit only `submissions/[id]`, push to the fork, and the compare address that opens the pull request. The person runs them.

## Refusals to expect

| Code and field | Meaning | Next |
| --- | --- | --- |
| `invalid_folder` on `registry` | the path is not absolute, not a folder, or not a clone of formanything-registry | give the clone's real folder, or an empty string to forget it |
| `invalid_folder` on `id` | Prepare: a file it reads is changed in the app's folder and not committed | commit and push the change, or set it aside, then Prepare |
| `symbolic_link` on `registry` | the path is a link | the folder it points to |
| `bad_request` on `author`, `contact` or `login` | too long, or not an email address or URL, or not a GitHub login | fix the value |
| `not_found` from `submit_check` | nothing prepared yet | `submit_prepare` first |
| `path_taken` on `registry` | a file or link sits where the folder or a file belongs | the person moves it |
| `python_missing` | no Python with `jsonschema` for the registry's checker | the person installs the clone's `tools/requirements.txt` |
| `git_missing`, `tool_failed`, `tool_timeout` | git is missing, or git or the checker failed | report the message |

## Never

- Never run the commands, push, sign, fork or open the pull request for the person. Give the commands; they run them.
- Never write a submission file by hand to fill a gap Prepare left: fix the project's own file Prepare reads, commit, and Prepare again.
- Never call a check green when `stale.check` is true; Check again on the new commit.

## In the window

The Submit pane opens with Read again, Prepare and Check, a sentence naming what is not ready, then What the submission needs (the twenty rows; picking one shows its fix and opens the named file and line in Project), Registry folder with the clone and the credit (Author, Contact, GitHub login, Save credit), Registry checks (the eight), Submission files in five tabs (the four files and Pull request text) moved with the arrow keys, and Pull request with each command and Copy, and Copy gh where `gh` was found.

## Gate

Done when `submit_status` has no `missing` item, the last check is on the current HEAD with no FAIL, and the person has the commands in order.

## Hands back

The blocking items with their fixes, the target folder with what was missing and extra, the eight checks' status, and the commands.
