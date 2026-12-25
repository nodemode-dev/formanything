---
name: build-step
description: "The Build step of FormAnything 0.12.2, in the project workspace's Build step and through its tools: build_steps read first, Doctor run first, then one step at a time with build_start (doctor, install, install-desktop, build, freeze, cargo-check, desktop-build, run, or all), its log with build_status and step, build_cancel, build_options for the Rust build folder and jobs, and the refusals not_offered, cannot_run_here, port_busy and build_busy. Use when the person wants their app installed, built, frozen, bundled or run from FormAnything, asks why a step will not start, or wants the log of one step."
---

# build-step

## Purpose

Run the project's own launcher steps through FormAnything in the order that wastes nothing, and say for each step whether it passed, failed, or cannot run here and why. Hands back each step's state and exit code, the one line that matters from a failed log, and Run's address while the app serves.

## Preconditions

A project with a clean check (`check-and-fix`): the pane and `build_steps` say so first when the app has not been checked or fails a MUST clause. `build_start` waits for the person's approval in the window (`connect`); a refusal below comes before the question, so the person is never asked for a step that cannot start. Reading the steps and the logs never waits. How to read a failed log is `build-the-app`.

## The steps

Read from the app's own launcher against the contract's command list, in this order:

| `step` | Command | What it does | Needs |
| --- | --- | --- | --- |
| `doctor` | `./[id] doctor` | checks the toolchain, installs and ports; FormAnything adds what it read of this computer | nothing |
| `install` | `./[id] install --lite` | the engine's venv and the window's packages | Node, Python |
| `install-desktop` | `./[id] install-desktop` | PyInstaller, and checks Rust and the desktop toolchain | Python, Rust, the platform's web view |
| `build` | `./[id] build` | the window's production build into `frontend/dist` | Node |
| `freeze` | `./[id] freeze` | the engine frozen for the desktop bundle; a pass means the frozen engine answered its own `--selfcheck` | Python, Install done, PyInstaller |
| `cargo-check` | `cargo check --locked` in `src-tauri` | the desktop shell's Rust compiles against its lock file | Rust, the web view, and the app's own icons in `src-tauri/icons` |
| `desktop-build` | `./[id] desktop build` | the desktop bundle for this system, unsigned | Node, Python, Rust, the web view, and the app's own icons in `src-tauri/icons` |
| `run` | `./[id] boot` | the app's engine and window on the ports its files set; serves until cancelled | Node, Python, Install done, the ports free |

`all` runs every offered step up to the desktop build that this computer can run, in this order and including `cargo-check`, stopping at the first failure; it never includes `run`. These are the steps formcompiler runs for the app, so a pass here is the build that will be asked for later. Signing variables are taken out of every step's environment: nothing here signs.

Where Rust builds is a setting for every project, not for one: `formanything_build_options` reads it, and with `target_dir` (a full path, empty for each app's own `src-tauri/target`) or `jobs` (0 for cargo's own choice) it sets it, kept in the data folder. It reaches the app's scripts as `[APP]_CARGO_TARGET_DIR`, with [APP] the app's id in capitals. It runs nothing, but a change decides where later builds write, so an agent's change waits for the person in the window (Deny or Allow once); reading it does not. `formanything_build_cancel` waits for the person too while a step runs.

## Procedure

1. `formanything_build_steps` with `id`. Each step answers `command`, `described` (the launcher's own words), `offered` and `reason`, `blocked` (this computer cannot run it, as the last Doctor found), `unready` (something in the project comes first, such as Install), `needs`, and its last run: `state` (none, waiting, running, passed, failed, cancelled), `started_at`, `duration_ms`, `exit_code`, and for a failure a `summary` sentence from the end of its log. `machine` is what the last Doctor read (Node, Python, Rust, the web view); `ports` are the app's window, preview and engine ports; `running` is the step running now.
   `rust` says where Rust builds for this project (`target_dir`, where that came from, `jobs`, the `bundles_in` folder, the app's `prefix`), `limits` says in plain sentences what this computer cannot make (macOS and Windows bundles on Linux, signing, a release), and the `desktop-build` step carries `bundles`, the files and folders of the last desktop build with their kind and size and whether each is still there. Relay `limits` rather than promising a bundle for another system.
2. Doctor first: `formanything_build_start` with `id` and `steps: "doctor"`. Until Doctor has run, `machine` is empty and FormAnything cannot say what this computer lacks.
3. Start the next step that is offered and neither blocked nor unready, one at a time: `formanything_build_start` with `steps` set to that step. It answers at once. One step runs at a time for a project.
4. Follow it: `formanything_build_status` with `id` (and `step` to read a step that is not the running one), `since` (0, then the `next` it answered) and `lines` (at most 5000). It answers `record` (state, exit code, duration, summary), `lines`, `next`, `total` and `log_file`. Poll every few seconds until the state has ended. The engine keeps each step's last log, so a step that ended before an engine restart is still readable.
5. On `failed`, read the log (`build-the-app`) and fix the project, then start the same step again. On `passed`, go to the next.
6. To try the app, `steps: "run"`. `build_steps` then gives Run's address while it serves. An address that ends in `#claim=` and a code gives the app's key to the first window that opens it, once for each run: leave it for the person unless they ask you to open the app. `formanything_build_cancel` with `id` stops it, or stops any running step (its whole process group, ended after five seconds).

## Refusals

| Code | Meaning | Next |
| --- | --- | --- |
| `not_offered` (422) | the app's launcher has no such command, or `all` found nothing this computer can run, or Run cannot read the window port from `frontend/vite.config.ts` | read the `reason`; fix the launcher in the project (`check-and-fix`, section 2) |
| `cannot_run_here` (422) | this computer lacks what the step needs (Rust, the web view), or a step before it has not run, or the app has no icons for a desktop build | the message names the missing tool (Rust, Node, the web view) and where to get it: pass that on to the person, and run Doctor again once it is there; an agent's request for such a step is refused before the person is asked anything |
| `port_busy` (409) | something already listens on the app's window or engine port | stop what holds it (an old copy of the app), or change the app's ports everywhere they are written |
| `build_busy` (409) | a step of this project is already running | follow it with `build_status`, or `build_cancel` |
| `no_launcher` (422) | no runnable launcher at the project's root | fix the launcher (contract clauses 1.1 and 2.1) |
| `bad_request` on `steps` or `step` | not one of the names above | use a name from the table |

## In the window

The Build pane opens with the launcher's name, a band that leads from the last check (the contract passes: build it; or which MUST clauses block, with Open Check), then Steps with Build all, one row per step (its command, its state, Start), a line saying what Doctor last read, and the Log card for the chosen step with its line count, Copy log and the download of the whole log. The arrow keys move between steps, each showing its log. A step that is running when the window is reloaded or opened again is shown still running, with its log so far and its Cancel. Beside the log are the Bundles card, the Rust build folder with its jobs and the card of what this computer cannot do. Run has its own card with the address, the ports, the identifier and the version.

## Never

- Never start a step the steps list marks blocked or unready to see what happens; the refusal says it already.
- Never give the desktop build icons that are not the person's own art. `formanything_icon_state` says whether the icon is set or the plain stand-in; when it is not set, ask the person for a PNG of their own (square, at least 1024 pixels) to set in Project, in the Icon card, and never draw, generate, download or take art. Setting it is the person's own, with no tool.
- Where Node and Python are is found by one search (FormAnything's own path, the shell's and the usual install folders). When a step says a tool was not found, the message lists where it looked; `formanything_build_tools` reads it; a value is the person's own choice in Preferences, and your call with one is refused, so tell them which folder you think is right. A step found done on the disk (`evidence.found` in `formanything_build_steps`) was made outside FormAnything: it has no log, and you need not run it again.
- Never run the launcher's commands yourself in a shell beside a running step of the same project.

## Gate

Done when Doctor has run, each step the person asked for is `passed`, or the first failing step is named with its `summary`, the line of the log that matters and the next command.

## Hands back

The state and exit code of each step that ran, the failing line and fix where one failed, and Run's address while it serves.
