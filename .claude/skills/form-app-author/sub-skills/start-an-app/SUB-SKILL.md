---
name: start-an-app
description: Takes an idea for a Form app to a booted, contract-clean new app folder made from the kit's template. Use when choosing the id, display name, identifier, kind, summary and ports, running formapp.py new (or FormAnything's New pane or ./formanything cli projects new), and for the first five minutes in the new folder.
---

# Start an app

## Purpose

Turn an idea into a folder that is already a whole Form app: it installs, boots, lists its MCP tools and passes the contract checker before a line of the app's own work is written. Hands back the new folder, its first commit, and the literal output of the checks below.

The template is a real app (FormStarter, a list of notes), not a set of fragments, so the honest first state of every new app is "it starts and its checks pass". Everything after this sub-skill changes a working app; nothing assembles one.

## Preconditions

- A FormAnything checkout, for the kit: `kit/tools/formapp.py` and `kit/template/`. Python 3.11 or newer runs the kit with the standard library only. The registry's `kit/` copy is the same files.
- For the new app: Node 22.12 or newer with npm, Python 3.12 or newer, and for desktop builds Rust and, on Linux, `libwebkit2gtk-4.1-dev`. The new app's `doctor` is the authority.
- An idea that is one kind of work (clause 1.3). If the idea is "like another product", load `sub-skills/clean-room-spec/SUB-SKILL.md` before writing any code, and keep that product's name out of every name chosen here.

## Procedure

### 1. Choose the names

Write all of them down before running anything; `new` writes each one into dozens of files.

| Name | Rule | Example |
| --- | --- | --- |
| id (`--id`) | `^[a-z][a-z0-9]{1,31}$`: lower-case letters and digits, no hyphen, because it is written inside Python and Rust names. It is the launcher, the registry name and the catalogue id, so it cannot be the name of a file or folder every app has at its root (`docs`, `agents`, `setup`, `skills`, `apps`) or of a Windows device (`con`, `nul`). | `formdemo` |
| display name (`--name`) | One word of letters and digits starting with a letter, 2 to 40 characters. `FormDemo`, never `Form Demo`. | `FormDemo` |
| identifier (`--identifier`) | `^[a-z0-9]+(\.[a-z0-9-]+)+$`. Default `ai.nodemode.[id]`, which is what the family's signing and FormPortal expect for a build in nodemode-dev (clause 4.6). | `ai.nodemode.formdemo` |
| kind (`--kind`) | `^[a-z][a-z-]{1,23}$`, the catalogue group. Default the id without `form` (formdemo is `demo`), never the template's `starter`. | `charts` |
| hue (`--hue`) | `#rrggbb`, the app's accent and its colour in FormPortal. Default one chosen from the id, at least 40 from every family app's hue in `kit/family.json`; a hue within 12 of a family app's is refused. | `#c5df90` |
| summary (`--summary`) | One printable line of at most 160 characters, without long dashes or pictographs. Apostrophes, quotes, backslashes and other signs are escaped for each file it is written into. | `Draws tide tables as charts you can print.` |
| licence (`--licence`, or `--license`) | An SPDX id. Default `Apache-2.0`. The kit carries the full text of the eight on the registry's list (Apache-2.0, MIT, BSD-2-Clause, BSD-3-Clause, ISC, MPL-2.0, GPL-3.0-only, GPL-3.0-or-later). Any other id is allowed and gets a placeholder `LICENSE` to replace, and the owners decide on it at review; the shape is a letter or digit, then 1 to 40 letters, digits, dots, plus signs and hyphens (`sub-skills/licences-and-notice/SUB-SKILL.md`). | `MIT` |
| ports (`--window-port`, `--engine-port`) | 1024 to 65535. The preview takes the window port plus one (clause 4.18); the engine port must differ from both. Left out, the first block from 6300 and 8300, in steps of ten, that no app in `kit/family.json` uses. | 6310, 8310 |
| starter kit (`--stack`) | `python` (the default), `go`, `rust` or `web`: what the engine is written in. The window, menus, settings, dock and desktop shell are the same in all four. `formapp.py stacks` lists what each is good for, and `stacks --for "what the app does"` suggests one with the reason. Choose before you make the app: another engine later means writing it again. | `go` |

Names must be the app's own (clause 10.3): not taken in formcompiler's registry or FormPortal's products, not close to another product's name, and holding no other vendor's product or company name (clause 10.2, registry check 7). When you have a list of the family's ids, pass it with `--family-ids FILE` and `new` refuses a taken id.

Ports: the family takes blocks of ten so each app's ports read as one pair. Every family app's ports, and the reserved ones (the template's 6280, 6281 and 8280, and the usual local model servers), are in `kit/family.json`, and `new` refuses one of them: 8300, for one, is FormShot's engine. Leave the ports out and `new` takes a free block, or pick a free block and confirm nothing listens there (`ss -ltn` or `netstat -ltn` on Linux where installed, `lsof -iTCP -sTCP:LISTEN` on macOS); the new app's `doctor` checks its three ports again in step 4.

### 2. Make the folder

Three ways, one result. Default: the kit's own command, because it needs nothing running.

```sh
mkdir -p ~/src
python3 -I kit/tools/formapp.py new ~/src/formdemo --id formdemo --name FormDemo \
  --kind charts --summary "Draws tide tables as charts you can print." \
  --window-port 6310 --engine-port 8310
```

Run it from the FormAnything checkout. The destination must not exist or must be empty, and its parent folder must already exist: `new` refuses `the folder ~/src does not exist` otherwise, which is why `mkdir -p` comes first. Add `--json` for `{"path", "id", "name", "files"}` on success or `{"error"}` on refusal.

- In FormAnything's window: the New pane asks for the same fields (name, id, folder, identifier, kind, summary, licence, ports; the licence is a menu of the eight with a box for another id, and a sentence under it says what the choice means) and the Create button makes `[folder]/[id]` and opens it as a project.
- From FormAnything's command line: `./formanything cli projects new FormDemo --id formdemo --folder ~/src` (free ports, a hue and a kind are chosen when left out). It makes `~/src/formdemo` and adds it to FormAnything's projects list. The name is one word here too: `"Demo App"` is refused.

`new` prints what it made and the next step, for example:

```
made /home/me/src/formdemo: FormDemo (formdemo) from the FormStarter template, Python engine
  identifier ai.nodemode.formdemo · window 6310 · preview 6311 · engine 8310 · kind charts · hue #b0d879 · licence Apache-2.0
  270 files; nothing was installed, built or regenerated
next: cd /home/me/src/formdemo && ./formdemo_oc_install, then ./formdemo doctor
```

It replaced every spelling of the template's names, ports, kind, summary and licence in text and in file names, copied the dock module, `LICENSE`, fonts and binary files byte for byte, and installed nothing.

### 3. Commit the template's output unchanged

```sh
cd ~/src/formdemo
git init -b main
git add -A
git commit -m "chore(scaffold): start formdemo from the FormStarter template (0.1.0)"
```

This is the one commit that stages the whole tree at once; every later commit stages its own paths. Use the commit identity the app's `CLAUDE.md` names: the person making the app, as git is already set up on their computer, never `nodemode-ai` unless that is who is making it. The first commit being the template's output, untouched, lets a reviewer read every later change as the app's own work.

### 4. The first five minutes

From the new folder, in this order; stop at the first failure.

```sh
./formdemo_oc_install                      # engine venv in backend/venv, then npm ci in frontend/
./formdemo agents sync                     # writes nothing new: the template's generated files are already right
./formdemo doctor                          # exit 0; warns about icons and, on Linux, WebKitGTK until desktop builds
./formdemo agents check                    # exit 0, "[agents] clean: ..."
backend/venv/bin/python backend/formdemo_engine.py --selfcheck   # one JSON line: routers 8, commands 3, tools 9
python3 -I /path/to/formanything/kit/tools/formapp.py validate .  # ends "passes every MUST clause the tool checks: 0 MUST failed, 0 SHOULD not held", exit 0
```

Then boot it on a throwaway data folder, so a trial never touches real data. Export the folder in every shell that works on the running app: `./formdemo cli`, `./formdemo mcp` and `./formdemo agents sync` find the running engine through it, and from a shell without it they read another folder's window key and are refused with HTTP 401.

```sh
export FORMDEMO_DATA_DIR=/tmp/formdemo-data
./formdemo                                                           # first shell: engine and window
python3 skills/formdemo-harness/scripts/health_probe.py --wait 30   # second shell, same export: PASS engine, PASS window
python3 skills/formdemo-harness/scripts/mcp_smoke.py --root .      # its own throwaway folder: adds a note, undoes it
```

Open http://localhost:6300: the top bar says FormDemo, the side panel lists Add Note, Clear Notes and Remove Note, the main area is the empty notes list. `scripts/make_and_check.py` at the pack root runs the make and the checker part of this in a temporary folder when you only want to see the report.

### 5. Make it yours, in this order

1. The clean-room papers, before any code: `sub-skills/clean-room-spec/SUB-SKILL.md`.
2. The document and the first commands: `sub-skills/engine-and-commands/SUB-SKILL.md`.
3. The window: `sub-skills/window-and-tokens/SUB-SKILL.md`.
4. `README.md` (what the app does, what it sends over the network), `CHANGELOG.md`, `NOTICE.md` rows for anything added, `notes_for_owner` in `apps/[id].json`, and the app's icons in `src-tauri/icons` from art you own.

## Gate

This sub-skill is done when, in the new folder: the first commit holds the template's output unchanged; `doctor`, `agents check` and the selfcheck exit 0; `formapp.py validate` reports no MUST failure and no SHOULD that does not hold; `health_probe.py` and `mcp_smoke.py` exit 0. Paste their output; a step not run is reported as not run.

## Hands back

The app's folder path, its id, name, identifier, kind and ports, the first commit's hash, and the literal check output.

## Common failures

| What you see | Why, and the fix |
| --- | --- |
| `formapp new: the folder ... does not exist` | The destination's parent is missing. `mkdir -p` it and run again. |
| `the name 'Demo App' is not one word of letters and digits` | Display names are one word. Use `DemoApp` or `FormDemo`. |
| the id is refused | A hyphen, a capital, a leading digit, or the template's own id `formstarter`. |
| `engine venv missing, run ./[id] install` | The install did not run or failed; read its output and run `./[id]_oc_install` again. |
| a port warning from `doctor` | Something listens on that port. Choose another block, or move only the engine with `[ID]_PORT` for a session. |
| clause 1.5 reports a file that still says `formstarter` | A file copied in by hand from the template. Rename the leftover by hand. |
