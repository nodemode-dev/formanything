---
name: build-the-app
description: "Building a project with its own launcher through FormAnything's build operation: install, install-desktop and desktop build, run in the project's folder, with the log streamed back, and reading that log to the first real error. Use when the person wants their app installed, booted, built into a desktop app or an installer, asks why a build failed, or pastes a build log."
---

# build-the-app

## Purpose

Run the project's own launcher steps and turn the log into one plain answer: built, or stopped at this step for this reason with this fix. Hands back the step that ran, its exit, and the lines of the log that matter.

## Preconditions

A project with a clean check (`check-and-fix`): a build of an app that fails MUST clauses wastes the person's time. Starting a build waits for the person's approval in the FormAnything window, because it installs packages and toolchains on their computer; ask them to keep the window open (`connect`).

## The steps are the app's own

FormAnything never builds an app by its own recipe. It runs the commands the app's launcher already has, in the app's folder, the same three formcompiler runs when the family builds a release:

| Step | The command it runs | What it needs |
| --- | --- | --- |
| install | `./[id] install --lite` | Node 20.19, or 22.12 or newer; Python 3.12 or newer |
| install-desktop | `./[id] install-desktop` | PyInstaller (it installs it), Rust stable and the system libraries for the desktop shell |
| desktop build | `./[id] desktop build` | everything above, and the app's icons in `src-tauri/icons/` |

Run them in that order; each assumes the one before it. The person may also run them in a terminal in the app's folder; the result is the same.

Through FormAnything:

1. `formanything_build_start` with the project's `id`, and `steps` set to `all` (the default) or one of `install`, `install-desktop`, `desktop-build`. It answers at once; the job runs in the project's folder with a fixed command list and no shell. One job per project at a time: a second start is refused as `build_busy`.
2. `formanything_build_status` with `id` and `since` (start at 0, then the `next` it answers) gives the job's state, each step with its exit code, and the log lines from there. Poll it every few seconds until the state has ended; the whole log is also kept in the data folder's `builds/[id].log`.
3. `formanything_build_cancel` stops the running step and skips the rest.

The FormAnything build gives `desktop build` no `--config`; that is only for the family's release pipeline. A build started from the command line (`./formanything cli build start [id]`) is refused with `no_window`, since the command line has no window to ask; use the MCP server with the window open, let the person press Build in the window, or have them run the three commands in the app's folder or the dock's terminal tab.

To try the app without a desktop build, boot it from source: `./[id]` starts its engine and its window together, on the ports chosen when it was made. `./[id] doctor` checks its toolchain, installs and ports first.

## Reading the log

Read from the top down to the first line that says what failed, not the last line: the end of a log is usually the consequence. Then name the step, the line and the fix.

| What the log shows | Meaning | Fix |
| --- | --- | --- |
| `engine venv missing` or a missing Python package | install did not run, or ran with another Python | run install again; check `python3 --version` is 3.12 or newer |
| a Node version refusal | Node too old | Node 22.12 or newer |
| `cargo` or `rustc` not found | no Rust for the desktop shell | install Rust stable, then install-desktop again |
| `webkit2gtk` or a `pkg-config` failure (Linux) | the desktop shell's system libraries are missing | the distribution's WebKitGTK 4.1 development package |
| a missing file under `src-tauri/icons/` | the app has no icons yet | the person supplies one square 1024 px PNG with alpha and makes the icon set from it; never invent or borrow icon art |
| a port already in use | another app, or an old copy of this one, is on the port | stop that copy, or change the app's ports everywhere they are written |
| a type error in `frontend/` | the window's code does not type-check | fix the named file in the project, then build again |

The app's own `build_app` script, when the person runs it, keeps its whole log in `build_app.log` beside it; read that file rather than asking for a paste.

## Never

- Never edit FormAnything to make a project build.
- Never sign, notarise or publish anything. The family's release pipeline does that after approval; a local build is only for trying the app.
- Never install system packages without the person's agreement: name the package and let them run it.

## Gate

Done when the step's exit is 0, or when the first failing line is named with its fix and the person has the next command to run.

## Hands back

The step, its exit, the failing line or the built output's location, and the next command.
