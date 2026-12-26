# FormAnything, the repository map

Where each part lives and which sub-skill covers changing it. The tree wins over this page: when a path here is gone, list the folder and fix this page.

| Path | What it is | Licence | Sub-skill |
| --- | --- | --- | --- |
| `formanything`, `formanything.bat` | the launcher, a dispatcher over `setup/`; lists only commands that work | GPL | `install-and-boot` |
| `formanything_oc_install(.bat)`, `build_app(.bat)` | the install, and the whole desktop build for a person | GPL | `install-and-boot`, `freeze-and-ship` |
| `setup/` | one script per launcher command, each with its `.bat` twin (`serve` the built window from the engine, `mcp`, `agents`, `claude` for Claude Code connected to the tools); `lib.sh` holds the shared helpers and the ports; `agents.py` is the agent kit | GPL | `install-and-boot`, `verify` |
| `backend/app/operations.py`, `op_routes.py` | the operations table and the routes made from it | GPL | `add-an-operation` |
| `backend/app/features/` | one module per feature, each registering its operations | GPL | `add-an-operation` |
| `backend/app/services/` | the work: projects, check, contract, family, licences, sources, skills, spec, consent, the dock's terminals and agent programs, the window key, origin checks, paths | GPL | `add-an-operation` |
| `backend/app/services/build_steps.py`, `build.py`; `submit*.py` | the Build steps and their runner; the Submit service in nine files | GPL | `build-and-submit-layout` |
| `backend/app/routers/` | one router per feature, found by `main.py`; most are `router_for([feature])` | GPL | `add-an-operation` |
| `backend/app/cli.py` | the command line, made from the table | GPL | `add-an-operation` |
| `backend/app/mcp.py`, `backend/app/routers/mcp.py` | the stdio MCP server made from the table, and the engine's `/mcp` it forwards to with the agent token | GPL | `add-an-operation` |
| `backend/app/services/consent.py`, `backend/app/routers/consent.py` | the person's approval of gated tools in the window | GPL | `add-an-operation` |
| `backend/app/features/idea.py`, `stages.py`, `trust.py`; `services/brief.py`, `stages.py`, `trust.py`, `follow.py` | the brief, the path and the stage texts, trust for a dock tab, and the table that names the pane of an agent's call by operation prefix | GPL | `add-an-operation` |
| `backend/app/templates/stages/` | the eight stage texts and the shared blocks they are filled from, carried into the frozen engine as data | GPL | `add-an-operation` |
| `backend/app/templates/spec/` | the `SPEC.md` and `PROVENANCE.md` a project's spec starts from | GPL | `add-an-operation` |
| `backend/formanything_engine.py` | the entry the frozen sidecar and the launcher use: serve, `--selfcheck`, `--version`, `cli`, `mcp` | GPL | `verify`, `freeze-and-ship` |
| `frontend/src/shell/` | boot, pane discovery, the top bar, the sidebar with its Studio and Steps groups, status bar, theme, the window's hold on the key, DOM helpers, keyed lists | GPL | `add-a-pane` |
| `frontend/src/panes/[name]/` | one folder per pane: idea, home, new, project (Studio); family, spec, check, build, submit (Steps) | GPL | `add-a-pane` |
| `frontend/src/follow/`, `frontend/src/guide/`, `frontend/src/shell/approval.ts` | the window following an agent, the guide strip every step pane carries, and the one approval question with Always allow | GPL | `add-a-pane` |
| `frontend/src/dock-adapter.ts` | the dock's adapter: the five programs and their Install buttons, placement at the bottom or right, the Agent calls tab | GPL | `add-a-pane` |
| `frontend/public/` | the owner's icon files (`favicon.png`, `favicon.ico`, `apple-touch-icon.png`, `mark.png`) and the splash page; never redrawn | the owner's art | `freeze-and-ship` |
| `frontend/src/styles/tokens.css` | every colour, space, size and layer | GPL | `add-a-pane` |
| `frontend/src/strings.ts`, `icons.ts`, `engine.ts` | every sentence, every icon, the one engine client | GPL | `add-a-pane` |
| `frontend/src/dock/` | the family's dock module, copied unchanged; reached through the dock adapter | the family's own | never edited |
| `src-tauri/` | the Tauri 2 desktop shell; `src/titlebar.rs` decides FormAnything's own titlebar on Linux and Windows and keeps the Linux setting for the desktop's | GPL | `freeze-and-ship` |
| `frontend/src/shell/titlebar.ts`, `menus.ts`, `native-menu.ts`, `command-sets.ts` | the one command list feeding the in-window menus (Linux, Windows, Android with a keyboard), the macOS global menu bar, keys, the palette and the Assistant; the caption buttons and resize edges | GPL | `add-a-pane` |
| `backend/app/services/providers.py`, `backend/app/routers/providers.py`, `frontend/src/providers.ts`, `frontend/src/panes/prefs/providers.ts`, `frontend/src/assistant/` | the language model providers (keys in a 0600 file in the data folder) and the Assistant tab that runs the window's commands | GPL | `add-an-operation`, `add-a-pane` |
| `backend/app/services/formportal_paths.py` | FormPortal's data root, apps folder and install records, read as FormPortal reads them; finds formMCP | GPL | `add-an-operation` |
| `android/`, `setup/build_android`, `setup/android_wheels.py`, `setup/notices_android.py`, `setup/android_start_check`, `backend/formanything_android.py`, `backend/requirements_android.txt`, `backend/app/services/window_store.py`, `backend/app/services/outbox.py`, `frontend/src/shell/android.ts`, `save-copy.ts`, `typing.ts` | the Android app: Chaquopy runs the engine, a WebView shows the window; the start check starts the engine as Android does and runs before every APK and in CI; `Termux.kt` and `EngineProvider.kt` are the family's shared files, copied unchanged but for the package line; `paths.android()` guards what cannot run there | GPL | `freeze-and-ship` |
| `kit/CONTRACT.md`, `kit/schema/`, `kit/tools/` | the Form App Contract, its schemas, the checker and maker, the hash tool | Apache-2.0 | `change-the-kit` |
| `kit/template/` | the app every new project is made from | Apache-2.0 | `change-the-kit` |
| `kit/kit.sha256` | the hash of every kit file | Apache-2.0 | `change-the-kit` |
| `skills/` | the skill packs; mirrored into `.claude/skills` and `.agents/skills` by `agents sync` | GPL, except packs that carry their own licence file | `verify` |
| `agents/manifest.json`, `skills/formanything-driving/references/tools.md` | generated by `./formanything agents sync`; never edited by hand | GPL | `add-an-operation` |
| `.mcp.json`, `.codex/config.toml`, `.cursor/mcp.json`, `.cursor/rules/formanything.mdc` | the MCP wiring and the Cursor rule for agent programs in this checkout | GPL | `add-an-operation` |
| `docs/AGENT_DOCK.md`, `docs/MANUAL.md` | how the dock meets its contract per program; the manual for people, step by step | GPL | `laws-and-logs` |
| `apps/formanything.json`, `apps/products-row.json` | the proposed formcompiler entry and FormPortal row | GPL | `freeze-and-ship` |
| `.github/workflows/ci.yml` | type checks, builds, self-check, shell syntax, agents check, kit and contract checks | GPL | `verify` |
| `CLAUDE.md`, `AGENTS.md` | the laws and the agent rules | GPL | `laws-and-logs` |
| `*/HASHOUT_LOG.md` | the reasons, newest first, beside the code they explain | GPL | `laws-and-logs` |

## The data folder

`FORMANYTHING_HOME`, or the system's app data folder under `ai.nodemode.formanything`:

| Path | What the engine keeps there |
| --- | --- |
| `projects.json`, `projects.lock` | the projects list and its lock; the list only remembers folders |
| `checks/[id].json` | each project's last check report |
| `sources/[app]/` | family apps' source pulled at their released tag, read only |
| `engine.port` | the desktop app's engine address, for the command line and MCP server to find |
| `family/family.json` | the kept family list, with when and from where it was fetched |
| `builds/[id]/[step].log`, `builds/[id]/steps.json`, `builds/machine.json` | each step's last log and last run, and the last probe of this computer |
| `submit/[id].json` | the Submit step's per-project state: registry clone, credit, last prepare and check, the contract per commit |
| `agent-skills/` | the copy of the driving and author packs, with a plugin file, that Claude Code tabs and Chat load |
| `AgentTokens/` | the 0600 MCP config files of open Claude Code tabs, deleted when each tab closes |
| `ideas/[idea]/` | each brief as JSON, and the folder an Idea tab's agent starts in; never in an app or in `kit/` |
| `trust.json` | the trust a person gave a dock program in one project (0600), with the folder's real path, device and inode |
| `agent.token` | the token `./formanything mcp` sends to the engine's `/mcp`; never printed or copied |

## The operations

Each operation is a tool named `formanything_[name]` and, unless it says otherwise, a command made by splitting the name at its first underscore. The groups at 0.10.0, 72 operations and 60 tools, the same as at 0.9.0 (`operations`, the table itself, and the eleven that only the person runs have no tool: `stage_tick`, `trust_revoke`, `idea_accept`, `idea_drop`, `idea_order`, `idea_round_start`, `idea_tick_found`, `missed_allow`, `missed_dismiss`, `icon_choose`, `icon_plain`).

The groups: `idea_*` (start, read, write, item, propose, list, settle, reopen, prompt, of_project, and the person's accept, drop, order, round_start, tick_found), `stage_*` (list, prompt, item, tick), `trust_*` (list, revoke), `missed_*` (list, allow, dismiss), `icon_*` (state, choose, plain), `kit_fixes` (command `kit-fixes`), `projects_*` (list, new, ports, licences, open, show, forget, tree, file), `check`, `check_last`, `check_folder`, `contract`, `family`, `family_app`, `family_rights`, `source_*` (get, list, remove, files, read, search, search_all), `skills_*` (list, read), `spec_*` (init, read, cite, write, undo, borrow), `build_*` (steps, start, options, tools, status, cancel), `submit_*` (status, choose, prepare, check, commands, files).

Since then: `idea_*` (start, list, read, write, item, settle, reopen, prompt, of_project), `stage_*` (list, prompt, item, and `stage_tick`, which has no tool or command) and `trust_*` (list, and `trust_revoke`, which has none); at 0.9.0 `idea_propose` and the person's five round operations, `missed_*`, `icon_*`, `kit_fixes` and `build_tools`, 72 operations and 60 tools in all on the built engine; at 0.14.0 `stacks_*` (list, suggest), the starter kits, 74 operations and 62 tools. The live list is `./formanything cli --help` and the driving pack's generated `references/tools.md`.
