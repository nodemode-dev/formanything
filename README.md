<h1 align="center">FormAnything</h1>

<p align="center">
  <b>The app studio of the Form family; make a whole Form app.</b><br>
  Start from a working template, write its spec clean room, check it against the Form App Contract,<br>
  build it and submit it to the registry. Free and open source.
</p>

<p align="center">
  <img alt="Python FastAPI engine" src="https://img.shields.io/badge/Python-FastAPI%20engine-3776ab?style=flat-square&logo=python&logoColor=white">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-window-3178c6?style=flat-square">
  <img alt="Tauri 2" src="https://img.shields.io/badge/Tauri-2-24C8DB?style=flat-square">
  <img alt="License: GPL-3.0" src="https://img.shields.io/badge/license-GPL--3.0-3a3a3a?style=flat-square">
  <img alt="Status: in development" src="https://img.shields.io/badge/status-in%20development-d69e2e?style=flat-square">
</p>

<p align="center">
  <a href="#what-it-is">What it is</a> · <a href="#what-works-in-010">What works</a> · <a href="#what-is-not-there-yet">Not there yet</a> · <a href="#under-the-hood">Under the hood</a> · <a href="#run-it-from-source">Run from source</a>
</p>

<br>

## What it is

FormAnything is to whole apps what form.ext is to extensions. A person and their agent start a new Form app from a template that already boots and already keeps the family's laws, write a functional spec and its sources while they work, check the app against the Form App Contract clause by clause, build it with its own launcher, and open its submission to [formanything-registry](https://github.com/nodemode-dev/formanything-registry) as a pull request. FormAnything carries the knowledge of how a Form app is made in three forms that check each other: the contract says it, the checker checks it, the template does it.

It is not a code generator and not a code editor. It gives a working app shell and the knowledge to extend it; the person and their agent write the app.

## What works in 0.1.0

0.1.0 is the scaffold. It is not released and has no installers.

- **The window** boots on http://localhost:6269: the shell with its top bar, sidebar, Home pane and status bar, dark by default with a light theme, laid out complete before the first paint.
- **The engine** runs on 127.0.0.1:8269 and answers `GET /api/health` with its version, data folder and the routers it mounted. The status bar shows the engine's state live.
- **The launcher** installs, boots, builds the window, freezes the engine and builds the desktop app (`./formanything help`). `./formanything doctor` checks the toolchain, the tree and the ports.
- **The Form App Contract kit** in `kit/` (Apache-2.0): the contract's schemas and `kit/tools/formapp.py`, which checks an app folder from the command line on its own.

### The engine's first operations (0.2.0, in development)

One engine answers the window and the command line alike. The projects list lives in the data folder and only remembers folders you chose; forgetting a project never deletes a file.

| Route | What it does |
|---|---|
| `GET /api/projects` | the projects, newest opened first, each with `id`, `name`, `path`, `version`, `licence`, `kind`, `opened_at`, `exists` |
| `POST /api/projects/new` | a new app from the kit's template: `{name, id, folder, identifier?, kind?, summary?, licence?, window_port?, engine_port?}` makes `<folder>/<id>` with `kit/tools/formapp.py new` |
| `POST /api/projects/open` | adds an existing app folder, `{path}`, reading its identity from `src-tauri/tauri.conf.json` |
| `DELETE /api/projects/{id}` | forgets a project; no file is touched |
| `GET /api/projects/{id}/tree` | the project's files, without `node_modules`, `venv`, `dist`, `target` and `.git` |
| `GET /api/projects/{id}/file?path=` | one UTF-8 text file inside the project, read only; links are not followed |
| `POST /api/projects/{id}/check` | the kit's contract report for the project, unchanged |

Writes need the window key. A refusal is `{"error": {"code", "message", "field"}}`. New apps are Apache-2.0 unless you choose another licence on the registry's list, which the owners weigh at review.

```sh
./formanything cli projects list
./formanything cli projects new FormDemo --id formdemo --folder ~/apps
./formanything cli projects open ../some-app
./formanything cli check formdemo        # or a folder: ./formanything cli check ../some-app
```

The command line prints JSON. It reads from a running engine that uses the same data folder, and otherwise runs the engine's own routes inside its own process.

## What is not there yet

These are planned and are being built now; none of them is in 0.1.0:

- the Check, Spec, Family, Build and Submit panes, and the registry pull request;
- the agent dock (terminal, Claude Code, chat), the MCP server, and the skill packs;
- the app template in `kit/template/`;
- release builds for macOS, Windows and Linux. The desktop shell is configured, but no desktop build has been made yet, and its icons are not in the tree, so every desktop build stops until they are (see [Desktop icons](#desktop-icons)).

## Under the hood

- **One engine:** a FastAPI engine owns all state and work; the window renders what the engine says and dispatches. Routers are found and mounted by `backend/app/main.py`; panes register themselves with the shell.
- **Local only:** the engine binds to 127.0.0.1 only. It refuses a request whose Host is not `localhost`, `127.0.0.1` or `::1`, and a request that sends an Origin other than the window's own (or the engine's own address). A request that sends no Origin, as the command line and curl send none, passes that check; every write, from anywhere, is still refused unless it carries the window key.
- **The kit:** `kit/` is the Form App Contract, version 1, its schemas and its checker, under the Apache License 2.0 so that what an author copies out is theirs to license. formanything-registry vendors the same kit and checks every submission with it.
- **The desktop app:** a Tauri 2 shell with the engine frozen into a sidecar by PyInstaller.

## Run it from source

**Requires:** Node 20.19, or 22.12 or newer, and Python 3.12 or newer. Rust stable and the Tauri system libraries only for the desktop app.

```sh
git clone git@github.com:nodemode-dev/formanything.git
cd formanything
./formanything_oc_install   # engine venv and window packages
./formanything              # window at http://localhost:6269, engine on 127.0.0.1:8269
```

On Windows use `formanything_oc_install.bat` and `formanything.bat`. `./formanything desktop dev` opens the desktop window over the source engine, and `./build_app` builds the desktop app start to finish, logging to `build_app.log`.

| Service | URL | Notes |
|---|---|---|
| Window | http://localhost:6269 | Vite dev server, localhost only, strict port |
| Preview | http://localhost:6270 | `vite preview` of the built window |
| Engine | http://127.0.0.1:8269 | FastAPI, loopback only; `FORMANYTHING_PORT` moves it |

`FORMANYTHING_HOME` moves the data folder. The contract checker needs only Python: `python3 -I kit/tools/formapp.py validate path/to/app`.

### Desktop icons

`src-tauri/tauri.conf.json` names five icon files that are not in the tree, so `./formanything desktop build` and `./build_app` stop at the bundle step until the owner supplies them. No art has been made for them and none was copied from another app. `./formanything doctor` prints a `warn` line naming each missing file. The files, in `src-tauri/icons/`:

| File | Size |
|---|---|
| `32x32.png` | 32 by 32 px, PNG with alpha |
| `128x128.png` | 128 by 128 px, PNG with alpha |
| `128x128@2x.png` | 256 by 256 px, PNG with alpha |
| `icon.icns` | macOS icon set, 16 to 1024 px |
| `icon.ico` | Windows icon, 16 to 256 px |

All five come from one square 1024 by 1024 px PNG with alpha: from the repository root, `frontend/node_modules/.bin/tauri icon path/to/app-icon-1024.png -o src-tauri/icons` writes them (and other sizes, which may stay out of the commit).

> [!IMPORTANT]
> **Status:** in development. FormAnything 0.1.0 boots from source and shows the engine's health; the studio's features arrive in the next versions. There is no release yet.

**Contributing:** changes to the studio and the kit come here as pull requests into `main`; apps you made go to [formanything-registry](https://github.com/nodemode-dev/formanything-registry). See [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) and [`AGENTS.md`](AGENTS.md). Report security issues privately as [`SECURITY.md`](SECURITY.md) describes.

## Repository

| Path | What it is |
|---|---|
| `frontend/` | the window (vanilla TypeScript and Vite): the shell and one folder per pane |
| `backend/` | the FastAPI engine |
| `src-tauri/` | the Tauri 2 desktop shell |
| `kit/` | the Form App Contract kit (Apache-2.0) |
| `setup/` | the install, boot, build, freeze, doctor and clean scripts behind `./formanything` |

Agents: [`CLAUDE.md`](CLAUDE.md), [`AGENTS.md`](AGENTS.md) · Changes: [`CHANGELOG.md`](CHANGELOG.md) · Notices: [`NOTICE.md`](NOTICE.md)

---

## Maintainers

| Maintainer | Role |
|---|---|
| [@nodemode-ai](https://github.com/nodemode-ai) | Owner |
| [@gbarnai](https://github.com/gbarnai) | Co-owner |

Code owners are set in [`.github/CODEOWNERS`](.github/CODEOWNERS).

## License

FormAnything is licensed under the GNU General Public License v3.0 ([`LICENSE`](LICENSE), SPDX `GPL-3.0-only`). Copyright 2026 NodeAgentc, Inc. The Form App Contract kit (`kit/`) stays under the Apache License 2.0 ([`kit/LICENSE`](kit/LICENSE)), so the apps you make with FormAnything are yours to license as you choose. Third-party notices: [`NOTICE.md`](NOTICE.md).
