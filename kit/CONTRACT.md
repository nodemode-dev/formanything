# Form App Contract, version 1

One contract for every whole app that joins the Form family. An author makes the app to it, FormAnything checks a project by it, formanything-registry checks a submission by it, and the owners review what no tool can judge. It describes what the family's released apps (FormCAD 0.31.0, FormVis 2.8.1, FormSculpt 1.27.0, FormDeck 0.46.3) already do; where they differ, it says which form it chose, and `HASHOUT_LOG.md` says why.

How to read a clause:

- **MUST** clauses are kept by every app. One MUST that fails stops a submission.
- **SHOULD** clauses are kept unless there is a reason, which the author gives in the submission's `README.md`. A SHOULD that does not hold is reported and does not stop anything.
- **tool** means `tools/formapp.py validate` checks the clause and names the file and line. **review** means an owner checks it when the submission is reviewed. Some clauses are both: the tool checks what it can read, the owner the rest.
- `<app>` is the app's registry name: the file name of its launcher, of its registry entry and of its releases. `<id>` is `<app>` in lower case.

The checker reads files only. It never runs, imports or builds anything of the app it checks.

## 1. What a Form app is

A Form app is a desktop program for one kind of work, built and released by the family's own pipeline. It has one engine that owns all state and work, one window that shows the engine's state and sends it commands, a launcher that installs, boots and builds it the same way on macOS, Linux and Windows, a command catalogue that agents reach through an MCP server and skill packs, and the family's laws written where its agents read them.

- **1.1** MUST, tool. The app has one registry name, `<app>`: the file name of its launcher at the root and of `<app>_oc_install`. It matches `^[A-Za-z][A-Za-z0-9.-]{1,40}$`.
- **1.2** SHOULD, tool. A new app's registry name is lower case, matches `^[a-z][a-z0-9-]{1,31}$`, and is also its catalogue id, so one word names the app everywhere. Older apps that differ keep their names.
- **1.3** MUST, review. The app does one kind of work well, says plainly what it sends over the network if it sends anything, keeps no tracking, and looks and behaves like a member of the family.
- **1.4** MUST, review. The app is built from its own source by formcompiler with the `contract` build mode (clause 2.4), on macOS, Linux and Windows, from a public repository that the family forks into `nodemode-dev` on approval (section 11).

## 2. Launcher and scripts

The launcher is a short bash dispatcher at the root, `./<app>`, that changes to its own folder and hands each command to a script in `setup/`. Its `.bat` twin does the same under Windows' `cmd`. formcompiler's `contract` build mode calls exactly three things, on every platform, from the root of a fresh checkout:

```
./<app> install <install_args>        (install_args is usually --lite, or empty)
./<app> install-desktop
./<app> desktop build --config <file>
```

or `call <app>.bat ...` with the same words when the registry entry sets `windows_shell` to `cmd`.

- **2.1** MUST, tool. `<app>` is at the root, is executable, and starts with `#!/usr/bin/env bash`.
- **2.2** MUST, tool. The launcher handles these commands: no command (boot the engine and the window together), `install`, `install-desktop`, `desktop dev`, `desktop build`, `doctor` (check the toolchain, installs and ports), `mcp` (the MCP server on stdio), `agents` (with `sync`, `sync --check` and `install`, clause 6.5) and `help`.
- **2.3** SHOULD, tool. It also handles `backend`, `frontend`, `build` (the window's production build), `serve`, `freeze` (the engine frozen for the desktop bundle), `clean` and `version`, the commands every released app but one or two has.
- **2.4** MUST, tool. `install` and `desktop build` pass every further argument on (`"$@"`), so `--lite` and `--config <file>` reach the scripts; the script behind `desktop build` passes them on to the desktop build.
- **2.5** MUST, tool. Every script the launcher hands a command to under `setup/` exists.
- **2.6** MUST, tool. `<app>.bat` is at the root and handles `install`, `install-desktop` and `desktop`.
- **2.7** SHOULD, tool. `<app>.bat` handles every command of clause 2.2.
- **2.8** MUST, tool. `<app>_oc_install` and `<app>_oc_install.bat` are at the root: the one-step install a person runs after cloning.
- **2.9** SHOULD, tool. `build_app` and `build_app.bat` are at the root and build the installable desktop app start to finish.
- **2.10** SHOULD, tool. Every bash script in `setup/` starts with `#!/usr/bin/env bash` and has a `.bat` twin, except `lib.sh` and scripts that exist for one platform only.
- **2.11** MUST, review. The three commands formcompiler calls run with no question asked, no window opened and nothing typed, and they fail with a non-zero exit when they fail.
