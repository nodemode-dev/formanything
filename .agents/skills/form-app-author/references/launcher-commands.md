# The launcher's commands

Every Form app is driven from its root by one launcher, `./[id]` (`[id].bat` on Windows), which changes to its own folder and hands each command to a script in `setup/`. This is the launcher of an app made from FormStarter; `./[id] help` prints the same list from the app itself, and when the two differ the app wins.

## Contents

- Install, boot and build
- Agents and the command line
- What formcompiler calls
- The kit and FormAnything

## Install, boot and build

| Command | Script | What it does |
| --- | --- | --- |
| `./[id]_oc_install` | `setup/install_all` | The one-step install after cloning: the engine venv in `backend/venv`, then `npm ci` in `frontend/`. |
| `./[id] install [--lite]` | `setup/install_all` | The same install. `--lite` is accepted for formcompiler and installs the same until the app has an optional heavy part. |
| `./[id] install-desktop` | `setup/install_desktop` | PyInstaller into the venv; checks Rust and the Tauri command line. |
| `./[id] doctor` | `setup/doctor` | ok, warn or FAIL for Node 22.12+, npm, Python 3.12+, the venv, `node_modules`, Rust, WebKitGTK on Linux, `src-tauri/icons`, and the three ports; FAIL when `[ID]_PORT` is not a port number or is the window's or the preview's. Exit 0 when no FAIL. |
| `./[id]` (also `boot`, `dev`) | `setup/boot_all` | The engine on 127.0.0.1 at the engine port (reloading only with `[ID]_RELOAD=1`), and the window's Vite server on localhost at the window port. Ctrl-C stops both. A taken port, or `[ID]_PORT` set to the window's or the preview's, stops it before anything starts, with one sentence naming the port and what to do, and exit 1. |
| `./[id] backend` | `setup/boot_backend` | The engine only; refuses a taken or clashing engine port the same way. |
| `./[id] frontend` | `setup/boot_frontend` | The window only; it proxies `/api` to `[ID]_PORT`, and its Vite config refuses an `[ID]_PORT` equal to the window's or the preview's port, which would proxy the window to itself. |
| `./[id] build` | `setup/build_frontend` | Type check and production build of the window into `frontend/dist`. |
| `./[id] serve` | `setup/serve` | The built window served by the engine on its own port. |
| `./[id] freeze` | `setup/freeze_backend` | The engine frozen with PyInstaller into `src-tauri/engine`. |
| `./[id] desktop dev` | `setup/desktop_dev` | The Tauri shell with the frozen engine beside it. |
| `./[id] desktop build [--config FILE]` | `setup/desktop_build` | Window build, freeze, then the desktop bundle; every argument goes on to the bundler. Needs `src-tauri/icons`. |
| `./build_app` | | The installable desktop app for a person, start to finish. |
| `./[id] clean [--all]` | `setup/clean` | Build output; `--all` also the venv and `node_modules`. |
| `./[id] version` | | The version from `frontend/src/version.ts` and the short commit. |

## Agents and the command line

| Command | What it does |
| --- | --- |
| `./[id] run mcp` (or `mcp`) | The MCP server on stdio; `run mcp --check` says on one line whether it answers and with how many tools. When an engine of this app is running it bridges to it, so the window shows every change; otherwise it runs headless on the same data folder. |
| `./[id] agents sync` | Writes `agents/manifest.json` and `skills/[id]-driving/references/command-catalogue.md` from the catalogue and the live tool list, and mirrors `skills/` into `.claude/skills` and `.agents/skills`. |
| `./[id] agents sync --check`, `./[id] agents check` | Changes nothing; exit 1 with one line per problem when the mirrors, the pack format, the MCP configs, the manifest, the command reference or the dock module's hashes have drifted. |
| `./[id] agents install [client ...] [--dry-run]` | Registers the app's MCP server and copies the packs for the agent programs of this user; `--dry-run` says what it would change. |
| `./[id] cli commands [FILTER]` | The catalogue as JSON. |
| `./[id] cli run NAME [PARAMS]` | Runs one command. PARAMS is a JSON object or `key=value` words: `./[id] cli run note.add text=hello`. |
| `./[id] cli doc` | The document and its revision. |
| `./[id] cli undo [N]`, `./[id] cli redo [N]` | Takes back or puts back N changes. |

Shared options of `cli`: `--settings-dir DIR` (an empty value means a throwaway folder: `--settings-dir ''`), `--compact`, `--version`. Every `cli` command prints one JSON object and exits 0, 1 when the command failed, 2 on a usage error. With an engine running the command goes through it; otherwise it runs in-process on the same data folder. The running engine is found from the data folder's `engine.port`, else the app's engine port, and its window key from the same folder: a shell whose `[ID]_DATA_DIR` differs from the running engine's is refused with "A valid X-[Name]-Token is required". `cli`, `mcp` and `agents sync` share this, so export the engine's `[ID]_DATA_DIR` in every shell that works on a running app.

## What formcompiler calls

From the root of a fresh checkout, on every platform, with nothing typed:

```
./[id] install --lite
./[id] install-desktop
./[id] desktop build --config FILE
```

or `call [id].bat` with the same words when the registry entry sets `build.windows_shell` to `cmd`. Contract clauses 2.4 and 2.11.

## The kit and FormAnything

Run from a FormAnything checkout (or from the registry's `kit/` copy, which is the same files):

| Command | What it does |
| --- | --- |
| `python3 -I kit/tools/formapp.py new DEST --id ID --name NAME [options]` | Makes a new app from a starter kit (`--stack python`, `go`, `rust` or `web`). DEST must not exist or must be empty, and its parent folder must exist. |
| `python3 -I kit/tools/formapp.py validate FOLDER [--json] [--explain CLAUSE]` | The contract report, with a "to change" sentence under each finding; exit 1 when a MUST clause failed. `--explain` prints a clause's text, what the checker reads, what it found and what to change. |
| `python3 -I kit/tools/formapp.py stacks [--for TEXT] [--kind KIND] [--json]` | The starter kits, what each is good for, and the one that suits TEXT with the reason. |
| `python3 -I kit/tools/formapp.py entry FOLDER` | Prints the proposed `apps/[id].json` as the checker reads it. |
| `python3 -I kit/tools/formapp.py --version` | The contract version the checker checks by (`Form App Contract 1`). |
| `./formanything cli projects new NAME --id ID [--folder DIR] [options]` | The same `new`, through FormAnything's engine; the app is made at `DIR/ID` and added to the projects list. |
| `./formanything cli check ID-OR-PATH` | The contract report of a listed project or a folder, as JSON. |
