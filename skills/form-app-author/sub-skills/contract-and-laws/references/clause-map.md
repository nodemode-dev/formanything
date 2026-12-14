# The contract, clause by clause, in practice

Every clause of the Form App Contract, version 1 (`kit/CONTRACT.md`), with its level, who checks it, and what an author does to keep it in an app made from FormStarter. The contract's wording is the authority; this table is the working reading. `[id]` is the app's id. "tool" is `formapp.py validate`, "review" an owner.

## Contents

- 1 What a Form app is
- 2 Launcher and scripts
- 3 Layout
- 4 The engine and the window
- 5 The command catalogue
- 6 Agents
- 7 Versions
- 8 Licences and NOTICE.md
- 9 The laws in CLAUDE.md
- 10 Clean room and names
- 11 The registry entry and products row
- 12 Releases

## 1 What a Form app is

| Clause | Level | By | In practice |
| --- | --- | --- | --- |
| 1.1 | MUST | tool | One registry name: `./[id]` and `./[id]_oc_install` at the root, matching `^[A-Za-z][A-Za-z0-9.-]{1,40}$`. `new` names both. |
| 1.2 | SHOULD | tool | The registry name is lower case and is also the catalogue id. `new` only accepts such ids. |
| 1.3 | MUST | review | One kind of work; network use said plainly in the README; no tracking; looks like the family. |
| 1.4 | MUST | review | Built by formcompiler in `contract` mode on three systems from a public repository the family forks. |
| 1.5 | SHOULD | tool | No text file outside the dock still says `formstarter` or `FormStarter`. A hit is a file copied in by hand. |
| 1.6 | SHOULD | tool | The kind is the app's own word, never the template's `starter`; `new` takes the id without `form` when none is given. |
| 1.7 | SHOULD | tool | The hue and the ports are the app's own: none is another app's in the kit's `family.json`, no port is reserved there. `new` picks free ones when none are given. |

## 2 Launcher and scripts

| Clause | Level | By | In practice |
| --- | --- | --- | --- |
| 2.1 | MUST | tool | `./[id]` is executable and starts `#!/usr/bin/env bash`. Keep the bit: `git update-index --chmod=+x` if a tool drops it. |
| 2.2 | MUST | tool | The launcher handles boot, `install`, `install-desktop`, `desktop dev`, `desktop build`, `doctor`, `mcp`, `agents`, `help`. Never remove one. |
| 2.3 | SHOULD | tool | Also `backend`, `frontend`, `build`, `serve`, `freeze`, `clean`, `version`. |
| 2.4 | MUST | tool | `install` and `desktop build` pass `"$@"` on, so `--lite` and `--config FILE` reach the scripts and the bundler. |
| 2.5 | MUST | tool | Every `setup/` script the launcher names exists. Add the script before the launcher line. |
| 2.6 | MUST | tool | `[id].bat` exists and handles `install`, `install-desktop`, `desktop`. |
| 2.7 | SHOULD | tool | `[id].bat` handles every command of 2.2. |
| 2.8 | MUST | tool | `[id]_oc_install` and its `.bat` at the root. |
| 2.9 | SHOULD | tool | `build_app` and `build_app.bat` at the root. |
| 2.10 | SHOULD | tool | Every bash script in `setup/` has the shebang and a `.bat` twin, except `lib.sh` and one-platform scripts. |
| 2.11 | MUST | review | formcompiler's three calls run with nothing typed and exit non-zero on failure: `set -e`, no prompts, no window. |
| 2.12 | SHOULD | tool | The launcher handles `cli`. |

## 3 Layout

| Clause | Level | By | In practice |
| --- | --- | --- | --- |
| 3.1 | MUST | tool | `README.md`, `LICENSE`, `NOTICE.md`, `CLAUDE.md`, `AGENTS.md`, `.gitignore` at the root. |
| 3.2 | SHOULD | tool | `CHANGELOG.md`, `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `.editorconfig` at the root. |
| 3.3 | MUST | tool | `setup/`, `frontend/`, `backend/`, `src-tauri/`, `agents/`, `.github/workflows/` exist. |
| 3.4 | MUST | tool | `frontend/HASHOUT_LOG.md` and `backend/HASHOUT_LOG.md` exist; write in them with every decision. |
| 3.5 | SHOULD | tool | `src-tauri/` and `setup/` keep their own log. |
| 3.6 | MUST | tool | No `DEV_PLAN.md`, `BUILD_NOTES.md`, `TEST_PLAN.md` or `HASHOUT_LOG.md` at the root. |
| 3.7 | MUST | tool | `ci.yml` runs on pushes to `main` and `compile_v*` and on pull requests, with `permissions: contents: read`. |
| 3.8 | SHOULD | tool | Actions pinned to a 40-character commit with the version as a comment; no `${{ }}` inside a `run:` script. |
| 3.9 | MUST | review | `ci.yml` type-checks and builds the window, compiles and self-checks the engine, and runs `agents check`. |

## 4 The engine and the window

| Clause | Level | By | In practice |
| --- | --- | --- | --- |
| 4.1 | MUST | tool | `backend/app/main.py`, `frontend/index.html`, `frontend/src/main.ts` exist. |
| 4.2 | MUST | tool | `backend/[id]_engine.py` exists: the file the freeze turns into the desktop sidecar. |
| 4.3 | MUST | tool | The frozen entry names `127.0.0.1` and never `0.0.0.0`. |
| 4.4 | MUST | tool | `vite.config.ts` has `server` and `preview`, each with a numeric `port`, `host: false`, `strictPort: true`; no other `host`. |
| 4.5 | MUST | tool | `tauri.conf.json` has `productName`, a valid `identifier`, a `version`, and `build.frontendDist` `../frontend/dist`. |
| 4.6 | SHOULD | tool | The identifier is `ai.nodemode.[id]`. |
| 4.7 | MUST | tool | Layers only from `--z-*` in `frontend/src/styles/tokens.css`; no numeric `z-index` in another CSS file, no numeric `zIndex` in TypeScript. |
| 4.8 | MUST | tool | `index.html` has `data-theme` on `html` and an inline theme boot before the module script. |
| 4.9 | SHOULD | tool | The shell's first window is the hidden `splash.html`. |
| 4.10 | MUST | tool | Window dependencies pinned exactly; none has `icon` in its name. Icons live in `frontend/src/ui/icons.ts`. |
| 4.11 | MUST | tool | `requirements.txt` pins with `==`; `package-lock.json` and `Cargo.lock` are committed. |
| 4.12 | MUST | review | The engine owns state and work; features register themselves (a command module, a `ROUTERS` line, a part imported once). |
| 4.13 | MUST | review | Zero DOM flash, checked by a hard reload under 4x CPU and network throttling. |
| 4.14 | MUST | review | Every write route needs the window key; outside agents only through `/mcp`. Leave `core/guard.py` alone. |
| 4.15 | MUST | review | No interface framework. |
| 4.16 | SHOULD | tool | No raw colour in CSS outside custom property definitions and the dock. |
| 4.17 | SHOULD | tool | The frozen entry answers `--selfcheck`. |
| 4.18 | SHOULD | tool | Preview port is window port plus one. The engine port is a third port; the checker reads only the two. |
| 4.19 | SHOULD | tool | The family's 26 themes, FORM-DARK the default and true black, AMOLED Black, the accent the app's hue or the person's pick, text on it from `--accent-contrast`. Keep the template's `themes.css`, head script and `ui/themes.ts`. |
| 4.20 | SHOULD | tool | Interface size: `ui_scale.rs`, `ui-scale.ts`, Zoom In, Zoom Out and Actual Size on Ctrl or Cmd and `=`, `-`, `0`, and the size in Preferences. |
| 4.21 | SHOULD | tool | The AppImage uses the system's Wayland (`system_wayland.rs`) and adds itself to the applications menu (`desktop_entry.rs`, unchanged). |
| 4.22 | SHOULD | tool | `installerHooks` names a hooks file that ends the engine with `taskkill` before the Windows installer writes. |
| 4.23 | SHOULD | tool | The family's shell: mark and name, menu bar, page title and tool buttons on top; the sidebar with the brand (by nodemode.ai), pages, Create, Preferences and Help; Home in the family's layout. Add the app's work as pages (`addPage`). |

## 5 The command catalogue

| Clause | Level | By | In practice |
| --- | --- | --- | --- |
| 5.1 | MUST | review | One catalogue; palette, MCP tools, command line and references are made from it. A new command is one change plus `agents sync`. |
| 5.2 | MUST | review | Every command has a title, a sentence and says whether it only reads (`read_only=True`). |
| 5.3 | MUST | tool | The manifest lists at least one tool, and a pack carries a generated `references/` file named with `tool` or `command`: `skills/[id]-driving/references/command-catalogue.md`. |
| 5.4 | SHOULD | tool | `ci.yml` runs `./[id] agents check` or `sync --check`. |

## 6 Agents

| Clause | Level | By | In practice |
| --- | --- | --- | --- |
| 6.1 | MUST | tool | `.mcp.json` has `mcpServers.[id]` starting `./[id] mcp`. |
| 6.2 | SHOULD | tool | `.codex/config.toml` and `.cursor/mcp.json` name the same server; `.claude/settings.json` keeps attribution off. |
| 6.3 | MUST | tool | With the `http` transport listed, a `/mcp` route exists under `backend/app`. |
| 6.4 | MUST | review | Read-only tools change nothing; changing tools wait for the person's approval or are confined. |
| 6.5 | MUST | tool | `setup/` agents script handles `sync` and `--check`. |
| 6.6 | MUST | tool | `agents/manifest.json` has the exact shape; written only by `agents sync`. |
| 6.7 | MUST | tool | The manifest's `app` is the registry name. |
| 6.8 | MUST | tool | `skills/` exists, holds a pack, and is the folder `agents.skills` names in the entry. |
| 6.9 | MUST | tool | Each `SKILL.md` front matter: `name` equal to the folder, at most 64 characters; `description` at most 1024; no XML tag. |
| 6.10 | MUST | tool | A pack holds no archive, at most 200 files, under 30 MB. |
| 6.11 | MUST | tool | The manifest's `skills` matches the packs and their `sub-skills/` folders exactly. Run `agents sync` after adding a pack or sub-skill. |
| 6.12 | SHOULD | tool | One pack is `[id]-harness` and there is another. |
| 6.13 | SHOULD | tool | Every pack mirrored unchanged into `.claude/skills` and `.agents/skills`. |
| 6.14 | MUST | tool | With `dock.present`, every file of `frontend/src/dock/` matches `MANIFEST.json`: never edit the dock. |
| 6.15 | SHOULD | tool | Dock 2.2.1 or later, reached through `frontend/src/dock-adapter.ts`. |
| 6.16 | MUST | review | The engine meets the dock's sixteen engine clauses, or the port notes say which it leaves out. |
| 6.17 | SHOULD | tool | `.agents/mcp_config.json` names the server `[id]` for Antigravity; `AGENTS.md` names `CLAUDE.md` and `./[id] mcp`; `.cursor/rules/` holds an always-applied `.mdc` rule that sends Cursor to `AGENTS.md`. |
| 6.18 | SHOULD | tool | The launcher has the arms `claude`, `codex`, `cursor` and `antigravity` (the `.bat` twin dispatches them too), and the agents script has `status`. |
| 6.19 | SHOULD | tool | With `dock.present`, the manifest's `dock.tabs` names the four programs and `frontend/src/dock-adapter.ts` offers each of them. |
| 6.20 | SHOULD | review | A program tab gets the MCP address and its own token through its environment or a person-only file in a folder of its own under the data folder, never as an argument; a tab never rewrites the repository's agent files; the token reaches only the MCP address and is revoked at close; a waiting question is withdrawn when its caller hangs up. |
| 6.21 | SHOULD | tool | Dock 2.3.1 or later and the agent finder `agent_lookup.py` 1.2.0 or later. |
| 6.22 | SHOULD | tool | Grok is the fifth program: a `grok` arm in the launcher and its `.bat` twin, `agents install` writing `[mcp_servers.[id]]` to `~/.grok/config.toml`, and `grok` in the dock's tabs and the adapter. |

## 7 Versions

| Clause | Level | By | In practice |
| --- | --- | --- | --- |
| 7.1 | MUST | tool | `tauri.conf.json`'s version is `x.yy.z`: after 0.1.9 comes 0.2.0, never 0.1.10. |
| 7.2 | MUST | tool | Every version site holds the same version: `tauri.conf.json`, `Cargo.toml`, `Cargo.lock`, `package.json`, both fields of `package-lock.json`, `version.ts`, `backend/app/__init__.py`. |
| 7.3 | SHOULD | tool | `CHANGELOG.md` has `## x.yy.z` for the current version. |
| 7.4 | MUST | review | A release bumps every site by hand in one commit, strictly upward. |

## 8 Licences and NOTICE.md

| Clause | Level | By | In practice |
| --- | --- | --- | --- |
| 8.1 | MUST | tool | `LICENSE` holds the app's licence. An empty file fails, and so does the placeholder `new` writes for an unlisted licence (first line `LICENSE PLACEHOLDER`) until it is replaced with the licence's full text; a text the checker does not recognise, or a named licence off the registry's eight, is listed under `marked` for the owners' decision. |
| 8.2 | MUST | tool | The licence is named the same in `package.json`, `tauri.conf.json` (when set), `apps/[id].json` and `apps/products-row.json`. |
| 8.3 | MUST | tool | `NOTICE.md` has a table with a licence column. |
| 8.4 | SHOULD | tool | Every direct dependency of `package.json` and `requirements.txt` is named in `NOTICE.md`. |
| 8.5 | MUST | tool | No shipped npm package is GPL or AGPL only. |
| 8.6 | MUST | review | The licence law holds for the engine's frozen packages and the shell's crates. |
| 8.7 | MUST | review | An Apache-2.0 app copies only from permissive sources, credited, never from a GPL-3.0-only family repository. |
| 8.8 | SHOULD | tool | `license` of `[package]` in `src-tauri/Cargo.toml`, when set, names the same licence as the sites of 8.2. |
| 8.9 | SHOULD | tool | An app whose `LICENSE` is not Apache-2.0 and that carries the dock module also carries the Apache-2.0 text in `LICENSES/Apache-2.0.txt` (which `new` writes), because the dock and every file taken from the template stay Apache-2.0. |

## 9 The laws in CLAUDE.md

| Clause | Level | By | In practice |
| --- | --- | --- | --- |
| 9.1 to 9.7 | MUST | tool | The law files (`CLAUDE.md`, `AGENTS.md`, every `SKILL.md`) state the seven laws in words the checker finds: hand-made or single-region edits; DOM flash or flicker; tokens and `z-index`; emoji; em dash or U+2014; `HASHOUT_LOG`; a `name [address]` commit identity and `Co-Authored-By` forbidden. Keep the template's wording when you edit. |
| 9.8 | MUST | tool | No markdown file holds U+2014. |
| 9.9 | MUST | tool | No text file holds an emoji or pictograph. |
| 9.10 | SHOULD | tool | No markdown file holds U+2013. |
| 9.11 | MUST | review | The laws are kept in the history and the code. |

## 10 Clean room and names

| Clause | Level | By | In practice |
| --- | --- | --- | --- |
| 10.1 | MUST | review | Written from functional specs made from public sources; the submission's `PROVENANCE.md` lists them. |
| 10.2 | MUST | review | No other vendor's product or company name in names, code, identifiers, commands, MCP tools or interface text; only for file formats, the README's "instead of" line, a trademark notice, `alt_of`. |
| 10.3 | MUST | review | Names not taken in formcompiler's registry or FormPortal, not confusable. |
| 10.4 | MUST | review | No feature the owners declined, under another name. |
| 10.5 | MUST | review | On approval the family forks and credits the original repository and author. |

## 11 The registry entry and products row

| Clause | Level | By | In practice |
| --- | --- | --- | --- |
| 11.1 | MUST | tool | `apps/[id].json` exists and is one object. |
| 11.2 | MUST | tool | It has every field of the contract's table and no other. `formapp.py entry` prints it as read. |
| 11.3 | MUST | tool | `app`, `repository` `nodemode-dev/[repo]`, `release` `draft`, `version.file`, `checks` workflows exist, platforms on the list. |
| 11.4 | MUST | tool | `build.mode` `contract`, `build.cli` `[id]`, both installs true, `windows_shell` `bash` or `cmd`. |
| 11.5 | MUST | tool | `agents.skills` is `skills`; `agents.mcp` true exactly when the manifest's `mcp` is not null. |
| 11.6 | MUST | tool | `catalog.identifier` equals `tauri.conf.json`'s; id, kind, state and extensions match their patterns. |
| 11.7 | MUST | tool | `apps/products-row.json` follows the schema and agrees with `catalog`. |
| 11.8 | MUST | review | formcompiler's `scripts/registry.py check` accepts the entry (registry check 4 runs it). |
| 11.9 | MUST | review | A new app proposes `prelaunch` and `in-development`. |

## 12 Releases

| Clause | Level | By | In practice |
| --- | --- | --- | --- |
| 12.1 | MUST | review | No workflow signs, notarises, publishes or uploads; no signing key or release token in the repository. |
| 12.2 | SHOULD | tool | A kept copy of `form-app.json` under `apps/` carries the app's version. |
| 12.3 | MUST | review | Release notes are the `CHANGELOG.md` section, plainly written: the person first, then developers. |
| 12.4 | MUST | review | Before the first release the candidate build installs and starts on macOS, Windows and Linux. |
