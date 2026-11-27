<p align="center">
  <img src="assets/app-icon/formanything-256.png" width="128" height="128" alt="FormAnything icon: a ribbon-shaped letter A in pink, violet and blue">
</p>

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
  <a href="#what-it-is">What it is</a> · <a href="#what-works-in-030">What works</a> · <a href="#agents">Agents</a> · <a href="#what-is-not-there-yet">Not there yet</a> · <a href="#under-the-hood">Under the hood</a> · <a href="#run-it-from-source">Run from source</a>
</p>

<br>

## What it is

FormAnything is to whole apps what form.ext is to extensions. A person and their agent start a new Form app from a template that already boots and already keeps the family's laws, write a functional spec and its sources while they work, check the app against the Form App Contract clause by clause, build it with its own launcher, and open its submission to [formanything-registry](https://github.com/nodemode-dev/formanything-registry) as a pull request. FormAnything carries the knowledge of how a Form app is made in three forms that check each other: the contract says it, the checker checks it, the template does it.

It is not a code generator and not a code editor. It gives a working app shell and the knowledge to extend it; the person and their agent write the app.

## What works in 0.3.0

0.3.0 gives FormAnything to agents: its MCP server, three skill packs, the agent dock in the window, and the engine operations behind them (the contract as data, the family's public apps and their source and skills, the clean-room papers, and a build with the app's own launcher). FormAnything now keeps every MUST clause of its own contract. It is not released and has no installers.

- **Agents:** `./formanything mcp`, the packs in `skills/`, `agents/manifest.json`, `./formanything agents sync|check|install|status` and `./formanything claude` (see [Agents](#agents)).
- **The agent dock:** the family's dock module 2.2.1 at the bottom of the window, with Chat and terminal tabs for a shell and the agent programs, run by the engine.
- **More of the command line:** `./formanything cli contract`, `family`, `family-app`, `source ...`, `skills ...`, `spec ...` and `build ...` beside `projects` and `check`; `./formanything cli --help` lists them.

What 0.2.0 brought is still there:

- **The template:** `kit/template/` is FormStarter, a small Form app under Apache-2.0 modelled on FormCAD (window, engine with three note commands and an MCP server made from its catalogue, Tauri 2 shell, launcher and `setup/` scripts, `agents sync` and `check`, two skill packs). `kit/tools/formapp.py new` copies it under a new app's names and ports. An app made this way was installed, booted and checked here: no MUST failure, its `agents check` clean and its MCP smoke script passing.
- **The window** boots on http://localhost:6269 with four panes: Home (recent projects, start a new app, open a folder), New (the form behind making an app), Project (the files as a tree, a read-only viewer, and the contract clause by clause with its state from the last check) and Check (the report; a finding opens its file at its line). Dark by default with a light theme. In 0.3.0 the panes, the dock and the approval question were looked at in a headless browser, with nothing shifting under a slowed processor and network.
- **The engine** runs on 127.0.0.1:8269: health, the projects list and the contract check, the same for the window and the command line.
- **The command line:** `./formanything cli projects list|new|open|forget` and `./formanything cli check`, printing JSON.
- **The launcher** installs, boots, builds the window and freezes the engine (`./formanything help`). `./formanything doctor` checks the toolchain, the tree and the ports.
- **The Form App Contract kit** in `kit/` (Apache-2.0): the contract, its schemas, the template, `kit/tools/formapp.py` (`validate`, `entry`, `new`) and `kit/kit.sha256`.

### The engine's operations

One engine answers the window and the command line alike. The projects list lives in the data folder and only remembers folders you chose; forgetting a project never deletes a file.

| Route | What it does |
|---|---|
| `GET /api/projects` | the projects, newest opened first, each with `id`, `name`, `path`, `version`, `licence`, `kind`, `opened_at`, `exists` |
| `POST /api/projects/new` | a new app from the kit's template: `{name, id, folder, identifier?, kind?, summary?, licence?, window_port?, engine_port?}` makes `<folder>/<id>` with `kit/tools/formapp.py new` |
| `POST /api/projects/open` | adds an existing app folder, `{path}`, reading its identity from `src-tauri/tauri.conf.json` |
| `DELETE /api/projects/{id}` | forgets a project; no file is touched |
| `GET /api/projects/{id}/tree` | the project's files, without `node_modules`, `venv`, `dist`, `target` and `.git` |
| `GET /api/projects/{id}/file?path=` | one UTF-8 text file inside the project, read only; links are not followed |
| `POST /api/projects/{id}/check` | the kit's contract report for the project, unchanged; the engine keeps it as the project's last report |
| `GET /api/projects/{id}/check` | the last report kept for the project, `{id, checked_at, report}`, with `report` null before the first check |

Reads need no key. Every write (`new`, `open`, `DELETE`, `check`, and the settings) is refused with 403 unless it carries the window key. A refusal is `{"error": {"code", "message", "field"}}`. New apps are Apache-2.0 unless you choose another licence on the registry's list, which the owners weigh at review.

```sh
./formanything cli projects list
./formanything cli projects new FormDemo --id formdemo --folder ~/apps
./formanything cli projects open ../some-app
./formanything cli check formdemo        # or a folder: ./formanything cli check ../some-app
```

The command line prints JSON. With an engine running on the same data folder it reads through the engine's routes and sends every other call to the engine's `/mcp`, as an agent would; with none, or with `--local`, it runs the operation in its own process. It counts as an agent, so `projects new`, `projects open` of a folder not yet listed, `spec init`, `spec cite`, a `source get` that fetches and `build start` wait for the person to allow them in the window, and are refused when no window is open (always so with no engine). Each of those commands says so in its `--help`.

## Agents

An agent reaches FormAnything three ways: its MCP server, its skill packs and the agent dock in its window. All three use the same engine as the window and the command line, so a project made by an agent is on the Home pane at once.

**What an agent can do.** `./formanything mcp` is the MCP server on stdio; the running engine also answers MCP at `POST /mcp`. Its tools, named `formanything_<operation>`, are made from the engine's one operations table: make or open an app and list, show or forget projects; read a project's tree and files; read the contract and check a project or a folder against it; write and read the clean-room papers and cite each public source; build an app with its own launcher and follow or stop the build; list the family's public apps, pull one's source at its released tag into the data folder and read and search it and its skills. Tools that only read say so (`readOnlyHint`) and run at once. A tool that runs a program, brings code from the network or writes outside FormAnything's data folder waits for the person to allow it in the window: making an app, opening a folder not yet listed, starting the spec and citing a source, a source pull that fetches, and starting a build. An agent in one of the dock's tabs reaches the tools with that tab's own token, which ends when the tab closes. [`skills/formanything-driving/references/tools.md`](skills/formanything-driving/references/tools.md) lists every tool with its arguments.

**How to connect one.**

| Where | How |
|---|---|
| In this folder | Claude Code, Codex and Cursor read `.mcp.json`, `.codex/config.toml` and `.cursor/mcp.json`, which start `./formanything mcp`, and `formmcp` beside it when formMCP is installed. `./formanything claude` opens Claude Code here with the read-only tools allowed. |
| From any folder | `./formanything agents install` registers the server for your account with Claude Code, Codex, Cursor and Antigravity, and formMCP's when it is found, and copies the packs an agent uses into their skills folders. `--dry-run` says what it would change; name one or more programs to set up only those. Files are backed up first, and a second run changes nothing. |
| Check | `./formanything agents status` says what each program has. |

**The packs.** Three skill packs in `skills/`, mirrored into `.claude/skills` and `.agents/skills`:

| Pack | For |
|---|---|
| `formanything-driving` | using FormAnything through its tools: make an app, check and fix it, write its spec, read the family, build it, ready it for the registry |
| `form-app-author` | how a Form app is made, clause by clause, for an author and their agent working in the app itself (Apache-2.0, like the kit) |
| `formanything-harness` | changing FormAnything's own code; it stays in this repository and is not installed for your account |

**The manifest.** `agents/manifest.json` says what FormAnything offers agents, in the family's `form-agent-manifest` format: the tools, which only read and which wait for approval, the transports, the packs and their sub-skills, and the dock's positions and tabs. `./formanything agents sync` writes it, the tool reference and the mirrors from the server's own answer; `./formanything agents check`, which `ci.yml` runs, fails when any of them has drifted.

## What is not there yet

These are planned; none of them is in 0.3.0:

- the Spec, Family, Build and Submit panes in the window (spec, family and build work through the tools and the command line), and the submission and its registry pull request;
- the app icon, which the owner is drawing;
- any desktop build, and release builds for macOS, Windows and Linux. The desktop shell is configured, but no desktop build has been made, and its icons are not in the tree, so every desktop build stops until they are (see [Desktop icons](#desktop-icons)).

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
> **Status:** in development. FormAnything 0.3.0 runs from source, makes a new app from the template, checks it and starts its own launcher's install and build steps, from the window, the command line or an agent; submitting arrives in a next version. There is no release yet.

**Contributing:** changes to the studio and the kit come here as pull requests into `main`; apps you made go to [formanything-registry](https://github.com/nodemode-dev/formanything-registry). See [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) and [`AGENTS.md`](AGENTS.md). Report security issues privately as [`SECURITY.md`](SECURITY.md) describes.

## Repository

| Path | What it is |
|---|---|
| `frontend/` | the window (vanilla TypeScript and Vite): the shell and one folder per pane |
| `backend/` | the FastAPI engine |
| `src-tauri/` | the Tauri 2 desktop shell |
| `kit/` | the Form App Contract kit (Apache-2.0) |
| `setup/` | the install, boot, build, serve, freeze, doctor, clean, `mcp`, `agents` and `claude` scripts behind `./formanything` |
| `skills/` | the three skill packs, mirrored into `.claude/skills` and `.agents/skills` |
| `agents/` | `manifest.json`, what FormAnything offers agents, written by `./formanything agents sync` |
| `apps/` | `formanything.json` and `products-row.json`, the proposed formcompiler entry and FormPortal row |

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
