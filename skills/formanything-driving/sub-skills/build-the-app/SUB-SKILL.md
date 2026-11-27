---
name: build-the-app
description: "Reading a Form app's build log to the first real error and naming the fix: a missing venv or package, an old Node, no Rust, no WebKitGTK, no icons, a busy port, a type error. The steps themselves run through build-step. Use when the person asks why a build or a step failed, pastes a build log, or a step's summary needs explaining."
---

# build-the-app

## Purpose

Turn a step's log into one plain answer: built, or stopped at this step for this reason with this fix. Hands back the step, its exit, and the lines of the log that matter.

## Preconditions

A step has run (`build-step`), or the person pastes a log or points at `build_app.log`. Reading a log never waits for the person.

## The steps are the app's own

FormAnything never builds an app by its own recipe. It runs the commands the app's launcher already has, in the app's folder: Doctor, Install (`--lite`), the window build, the desktop toolchain, the engine freeze, the desktop build and Run, one at a time. Running them, the order, and every refusal before a step starts are `build-step`; read `formanything_build_steps` before anything else. The person may also run the same commands in a terminal in the app's folder, or in a shell tab of the dock; the result is the same.

The FormAnything build gives `desktop build` no `--config`; that is only for the family's release pipeline. From the command line with no engine running, or with `--local`, `./formanything cli build start [id]` is refused with `no_window`, since no window can be open to ask; with the window open it waits for the person like any agent's call.

Each step keeps its last log in the data folder's `builds/[id]/[step].log` (`log_file` in `formanything_build_status`), so read a failure from there, not from memory.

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
