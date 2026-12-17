# Architecture

FormAnything is an engine and a window. The engine (Python, FastAPI) owns all state and all work: projects, briefs, the spec, the contract check, builds, submissions, the agent dock's programs and the questions agents ask. The window (vanilla TypeScript, Vite) draws what the engine says and sends clicks back. The command line and the MCP server are made from the same table of operations as the window's panes, so the three always do the same thing. A Tauri 2 shell hosts both on the desktop; a Kotlin and Chaquopy shell hosts both on Android. The Form App Contract and the template live in `kit/`, which ships with the app and is vendored by formanything-registry.

## The parts

| Part | Where | Job |
| --- | --- | --- |
| Engine | `backend/` | the operations table, every feature, the MCP server, the CLI, consent, the dock's terminals and programs. See [[Engine]] |
| Window | `frontend/` | the shell (title bar, sidebar, menus, palette, status bar), the panes, the project workspace, the guide, Follow, the dock and the Assistant. See [[Window]] |
| Kit | `kit/` | the Form App Contract, `kit/tools/formapp.py` (the checker and maker), the template FormStarter, the licences, the fixes list. See [[Kit-and-Template]] |
| Desktop shell | `src-tauri/` | starts the frozen engine, shows the window, the macOS menu bar, the own title bar on Windows and Linux. See [[Desktop-Shell]] |
| Android shell | `android/` | Chaquopy runs the engine in the app, a WebView shows the window. See [[Android]] |
| Skill packs | `skills/` (mirrored to `.claude/skills`) | `formanything-driving`, `form-app-author`, `formanything-harness`. See [[Agents-and-MCP]] |
| Registry entry | `apps/formanything.json`, `apps/products-row.json` | FormAnything's own entry for formcompiler and its FormPortal row |
| Scripts | `setup/`, the root `formanything` launcher, `build_app` | install, boot, build, freeze, desktop, CLI, MCP, agents, doctor, the Android build |

## Top-level folders

| Folder | What lives there |
| --- | --- |
| `backend/` | `backend/app/` (the FastAPI package), `formanything_engine.py` (desktop entry: `--version`, `--selfcheck`, `cli`, `mcp`, `serve`), `formanything_android.py`, `backend/tests/`, the requirements files |
| `frontend/` | `frontend/src/` and the Vite config |
| `kit/` | the contract kit (Apache-2.0 inside a GPL-3.0-only repository) |
| `skills/` | the three skill packs |
| `agents/` | `manifest.json`, written by `./formanything agents sync` |
| `apps/` | FormAnything's registry files |
| `docs/` | `MANUAL.md` (shown in the window under Docs), `AGENT_DOCK.md`, `RELEASE.md`, `SUBMITTING.md`, `FIRST_SUBMISSION.md` |
| `src-tauri/`, `android/` | the desktop and Android shells |
| `setup/` | every script the launcher calls |
| `.github/workflows/` | `ci.yml` |

## How an action flows

Taking Run the Check as the example:

1. You press **Run the Check** (or an agent calls `formanything_check`, or you type `./formanything cli check <project>`).
2. All three reach the operation `check` in the table (`backend/app/operations.py`, declared in `backend/app/features/check.py`). The window goes through the route `backend/app/op_routes.py` made from the table, the agent through `/mcp` (`backend/app/mcp.py`), the CLI through a running engine's `/mcp` (`backend/app/cli.py`).
3. If the operation writes outside the data folder or runs a program and the caller is an agent, `backend/app/services/consent.py` holds it and the window shows the question. Reads and the window's own clicks never ask.
4. The service runs `kit/tools/formapp.py validate` on the app (`backend/app/services/kit_tool.py`; on Android inside the engine with `runpy`) and keeps the report in the data folder.
5. The engine publishes the change on its live channel (`backend/app/services/bus.py`, `backend/app/routers/live.py`); the Check pane, the Problems tab, the status bar and Follow update in place.

## Ports, data and one window

The window runs on http://localhost:6269 in development and the engine on 127.0.0.1:8269 (`FORMANYTHING_PORT`, `FORMANYTHING_WINDOW_PORT`, `FORMANYTHING_PREVIEW_PORT` in `setup/lib.sh`). `FORMANYTHING_HOME` sets the data folder. The engine keeps its port between starts, because the window's stored state is keyed by origin. It works with one window: the window claims a key once (`backend/app/services/window_key.py`), and a second window can only look. Apps you make get ports from 6300 and 8300 up, chosen so no family app, project or running program clashes.

## Related

[[Home]] · [[Getting-Started]] · [[Development-Workflow]]
