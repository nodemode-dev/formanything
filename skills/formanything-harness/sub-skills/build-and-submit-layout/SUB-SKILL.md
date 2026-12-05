---
name: build-and-submit-layout
description: "How FormAnything 0.10.0 lays out its Build and Submit features, file by file: the build steps read from a project's launcher (build_steps.py), the one-step-at-a-time runner with kept logs and Run (build.py), the build operations and their precheck, the Submit service split into state, sources, git, dependencies, rules, status, prepare, check and commands, the data folder files each keeps, and the panes that render them. Use before changing a build step, a refusal, how a log is kept, a submission item, what Prepare writes, how Check runs the registry's checker, or the commands Submit gives."
---

# build-and-submit-layout

## Purpose

Know where a Build or Submit change goes before making it, and which neighbours it must stay in step with. Hands back the files to change, the data folder files touched, and the operations whose answers change (so `agents sync` and the driving pack's `build-step` or `submit-step` follow).

## Preconditions

`laws-and-logs` is loaded and `backend/HASHOUT_LOG.md` read: its 0.4.0 entries on build and Submit are the reasons behind this layout. A change to an operation's declaration follows `add-an-operation`; a change to a pane follows `add-a-pane`.

## Build

| File | Holds |
| --- | --- |
| `backend/app/services/build_steps.py` | `STEPS`, the eight steps in formcompiler's order (doctor, install, install-desktop, build, freeze, cargo-check, desktop-build, run) with their launcher words and needs (node, python, rust, webview), `PIPELINE` (every step but Run, which serves), the Rust folder and jobs setting that reaches the app as its prefix and `_CARGO_TARGET_DIR`, the bundles the last desktop build made and `limits`, what this computer cannot make; `catalogue()` reads the project's launcher help with the kit's own parser and marks each step offered or not against the contract's command list; `probe()`, `machine()` and `remember()` read this computer (Node, Python, Rust, the platform's web view) and keep it; `blocked()` (the computer cannot) and `unready()` (the project is not ready: no venv, no `node_modules`, no PyInstaller, no icons); `ports()` from `frontend/vite.config.ts` and the launcher's library, and `clashes()` for Run |
| `backend/app/services/build.py` | the runner: one `Job` per project, one step at a time, a fixed argument list, no shell, FormAnything's own settings and secrets dropped from the child's environment (`child_env`); `_plan()` does every refusal (`not_offered`, `cannot_run_here`, `port_busy`, `build_busy`, `no_launcher`) and is also `ready()`, the precheck; each step's log written line by line to `builds/[id]/[step].log` and its last run to `builds/[id]/steps.json`; Doctor's own lines added after the launcher's; Run watched until its window answers, then serving until cancelled; `cancel()` stops the step's whole process group, ending it after five seconds; `stop_all()` at engine shutdown |
| `backend/app/features/build.py` | five operations: `build_steps` (read), `build_start` (approval, `precheck=ready`, `target=asked_for`, destructive), `build_options` (reads or sets the Rust folder and jobs, kept in the data folder; approval with `asks=options_change`, so only a change waits, and `target=options_asked`), `build_status` (read, `step`, `since`, `lines`), `build_cancel` (approval with `asks=cancel_asks`: waits only while a step runs, `target=cancel_asked`) |
| `backend/app/routers/build.py` | the two lines that make the routes |
| `frontend/src/panes/build/` | `index.ts` (the pane, order 50 in Steps), `steps.ts` (the rows, patched in place, arrow keys between them), `log.ts` (the streaming log of the chosen step, not read aloud line by line), `gate.ts` (the band that leads from the last check, shared with Project and Check), `desktop.ts` (the Bundles card, the Rust folder form and the card of limits) |

The engine emits `build.started`, `build.step`, `build.log`, `build.cancelling` and `build.ended` on the live channel; the pane listens and never keeps its own state. Data folder: `builds/[id]/` per project, and `builds/machine.json`, the last probe of this computer.

## Submit

| File | Holds |
| --- | --- |
| `backend/app/services/submit.py` | the per-project state in `submit/[id].json` (registry clone, credit, last prepare and check, the contract per commit); `choose()`; `registry_info()` (is this a clone of formanything-registry, and are formcompiler, formadaptor and formportal beside it); `contract_at()` (the kit's checker on the commit read out of git); `credit()`; `submission()` (the `submission.json` it would write, and the fields with no source); `gather()` and `target()`; `status()` |
| `backend/app/services/submit_sources.py` | only finds things in the project's files: the entry, `tauri.conf.json`, the products row, the instead-of line (`alt_of` first), the README's sections, the changelog section, `spec/PROVENANCE.md`, `NOTICE.md`'s third-party section, the screenshot, the licence |
| `backend/app/services/submit_git.py` | git with a fixed argument list, no hooks, no optional locks: the remote as a GitHub address, HEAD, a clean tree (ignoring `dist/submission/`), pushed as far as remote-tracking branches know, the tag, and the commit exported with `git archive` for the contract check |
| `backend/app/services/submit_deps.py` | every manifest's direct dependencies, build tools included, against `NOTICE.md`'s rows, as the registry's check 5 reads them |
| `backend/app/services/submit_rules.py` | the registry's own rules held in one place: image types by their first bytes and the 5 MiB limit (`SCREENSHOT_MAX`), the archive suffixes the registry refuses (`ARCHIVE_EXT`), licence identification, repository parsing (an address of `.` or `..` or ending in `.git` is refused), the fork name, version advice |
| `backend/app/services/submit_status.py` | the twenty items in their fixed order, each a function returning state, value, detail and fix (pane, file, line) |
| `backend/app/services/submit_prepare.py` | `prepare()`: the four files and the screenshot, each written through a temporary file and a rename, never through a link; it is refused as `invalid_folder` on `id` while a file it reads is changed in the app's folder and not committed, removes what the previous Prepare wrote and this one does not (`removed`), and reports `missing` and `extra`; `preview()` reads them back for `submit_files` |
| `backend/app/services/submit_check.py` | `run_registry()` (the clone's own `tools/check.py --json --source [project]`, isolated, with the Python that has `jsonschema`) and `run_own()` (Shape, Repository, the contract, the entry and Dependencies, the rest NOT RUN) |
| `backend/app/services/submit_commands.py` | the commands as text, in order, quoted, with `gh` forms (using `--body-file`) when `gh` is on the path; nothing is run |
| `backend/app/services/submit_body.py` | the registry's pull request template filled in from the prepared files and the last check, local paths taken out; written to `submit/[id].pull-request.md` in the data folder and carried by the compare address |
| `backend/app/services/submit_handoff.py` | runs the registry clone's `tools/handoff.py --preview` into a temporary folder after Check and keeps the three family files it would write; it computes nothing itself, and a clone without `--preview` shows nothing and says why |
| `backend/app/features/submit.py` | six operations: `submit_status`, `submit_commands`, `submit_files` (read), `submit_choose`, `submit_prepare`, `submit_check` (approval) |
| `frontend/src/panes/submit/` | `index.ts` (order 60 in Steps), `items.ts` (the twenty rows drawn before the answer and patched in place; a row opens its file and line in Project), `checks.ts` (the eight), `commands.ts` (Copy and Copy gh) |

## Rules this layout keeps

- Build runs the project's own launcher and nothing else; a new step is a row of `STEPS` matched to a command the contract lists, never a recipe of FormAnything's.
- Every refusal of a step is in `_plan()`, so the precheck and the start can never disagree, and the window never asks about a step that would be refused. A new code goes into `errors.STATUS` with its status.
- Submit only reads the project and git, and writes only `submit/[id].json` and the prepared folder. It never pushes, never signs, never runs `gh`, never opens a pull request; a change that would is refused at review.
- The credit is `submit.choose()` and `submit.credit()`: `author`, `contact`, `login`, `repository` and `origin` are kept in `submit/[id].json` only when the person or an agent gave them (a value read from the project's files is shown with its source and never written back as given), a refusal names its field (`bad_request`), `nodemode-dev` is refused as a login, and `rules.in_organisation` and `rules.fork_of` decide that an app already in nodemode-dev is its own fork. The window sends only the fields the person typed.
- Every word Prepare writes comes from `submit_sources`; a part with no source is reported missing with the file that would hold it.
- The status's twenty keys and their order are the window's rows; adding an item changes `submit_status.py`, the pane's `items.ts` and its strings together.

## Procedure

1. Find the row above for the change; read that file and its HASHOUT entry whole.
2. Change it with hand-made edits; keep the rules above.
3. Run the operation through the command line with `--local` on a scratch project, then through a running engine and the window (`verify`).
4. `./formanything agents sync` when an operation's declaration changed; update `build-step` or `submit-step` in the driving pack when what an agent sees changed.
5. Log the reason in `backend/HASHOUT_LOG.md` (and `frontend/HASHOUT_LOG.md` for the pane) in the same commit.

## Gate

The changed operation answers the same through its route, the command line and its tool; the pane shows it with no layout shift; `agents check` passes; the driving pack's page says what the tool now does.

## Hands back

The files changed, the data folder files affected, the operations whose answers changed, and what was run.
