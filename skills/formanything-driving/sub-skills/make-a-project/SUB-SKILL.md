---
name: make-a-project
description: "Making, opening, listing and forgetting FormAnything projects: choosing the app's display name, id, identifier, kind, summary, ports and folder so the kit's template accepts them the first time, then reading what was made. Use when the person wants a new Form app started, an existing app folder added to FormAnything, the recent projects listed, or a project taken off the list."
---

# make-a-project

## Purpose

Turn the person's idea into a project FormAnything knows: a new app made from the kit's template, or an existing app folder opened. Hands back the project's row (`id`, `name`, `path`, `version`, `licence`, `kind`, `identifier`, `ports` with `window`, `preview` and `engine` as its files set them, `opened_at`, `exists`) and the folder on disk.

## Preconditions

`connect` is done: one call answered from the data folder you meant. Making an app and opening a folder not yet on the list wait for the person in the FormAnything window; forgetting a project and opening a listed one run at once. Agree the values with the person before the call either way.

## Choose the names before the first call

The engine passes the values to the kit's tool, and the kit's rules are stricter than the engine's. A value that breaks a rule comes back as `tool_failed` with the kit's own sentence. Agree the values with the person first, against this table:

| Value | Rule | Example |
| --- | --- | --- |
| name | One word of letters and digits, starting with a letter, 2 to 40 characters. No spaces. | `TideChart`, not `Tide Chart` |
| id | Lower-case letters and digits only, starting with a letter, 2 to 32 characters. No hyphen: the template writes the id inside Python, Rust and tool names. | `tidechart` |
| identifier | Reverse domain, lower case. Default `ai.nodemode.[id]`; an outside author uses their own domain. | `io.example.tidechart` |
| kind | The catalogue group, 2 to 24 lower-case letters and hyphens. | `charts` |
| summary | One plain line, at most 160 characters. Apostrophes, quotes, backslashes and other signs are fine; no long dashes and no pictographs. | `Draws tide tables as charts you can print.` |
| licence | Default `Apache-2.0`. One of the registry's eight (`Apache-2.0`, `MIT`, `BSD-2-Clause`, `BSD-3-Clause`, `ISC`, `MPL-2.0`, `GPL-3.0-only`, `GPL-3.0-or-later`; `formanything_projects_licences` lists them with the sentence on review and whether each is copyleft), or any other SPDX id, which is allowed and marked for the owners, never refused. Ask the person; do not choose for them. | `MIT` |
| hue | The app's accent and its colour in FormPortal, `#rrggbb`. Left out, one far from every family app's hue; one within 12 of a family app's is refused. | `#c5df90` |
| window port | 1024 to 65535; the preview takes the next port. | `6310` |
| engine port | 1024 to 65535, not the window's or the preview's. | `8310` |
| stack | The starter kit, what the engine is written in: `python` (the default), `go`, `rust` or `web`. | `go` |

Names that are refused whatever the spelling: the template's own id, name and identifier, and any id a family app already uses. Never put another vendor's product or company name in the name, id or summary; the registry refuses it (POLICY check 7).

### The starter kit

Every kit gives the same window, menus, settings, agent dock and desktop shell; only the engine differs, and it cannot be swapped later without writing it again. So settle it before the app is made. `formanything_stacks_suggest` (or `./formanything cli stacks suggest "what the app does"`) reads the person's own words and answers one kit and the reason; `formanything_stacks_list` says what each is good for and not for. Tell the person the suggestion, the reason and the next best kit, and take what they choose. The suggestion matches plain words, so when the idea clearly says something it missed (a library that exists only in Python, a file of many gigabytes), say so. Go and Rust apps need that toolchain on the computer that builds them; Build says when it is missing.

### Ports

Take the pair `formanything_projects_ports` proposes, or choose your own. Left out, the window and engine ports are that proposal: the first block from 6300 and 8300 that no family app, no other project and nothing running here uses (the template's own 6280 and 8280 are never the default). The family keeps its port blocks by tens, and every family app's ports are in the kit's `kit/family.json`; a port listed there is refused (8300, for one, is FormShot's engine). Prefer leaving the ports out. If you choose, pick a free ten, such as window 6310 with engine 8310, and check neither is listening before the person boots the app.

### The folder

The app is made at `[folder]/[id]`. The parent folder must exist; `[folder]/[id]` must not exist or must be empty. Use a folder the person chose, outside FormAnything's own checkout, so the app gets its own repository. With the command line, `--folder` defaults to the folder the command was typed in, which is rarely what the person meant: always pass it.

## Procedure

1. List first: `formanything_projects_list`, or `./formanything cli projects list` (`--limit N` for the recent ones). An id already on the list is refused as `id_taken`.
2. Make it, with every value from the table:

   ```bash
   ./formanything cli projects new TideChart --id tidechart --folder ~/apps \
     --kind charts --summary "Draws tide tables as charts you can print." \
     --window-port 6310 --engine-port 8310
   ```

   Through MCP the same values go to `formanything_projects_new` as `name`, `id`, `folder` (an absolute path), `kind`, `summary`, `licence`, `hue`, `stack`, `window_port` and `engine_port`; `references/tools.md` has every argument. Leave both ports out and the app gets the block `formanything_projects_ports` answers: the first from 6300 and 8300 that no family app, no other project and nothing running uses, so two made apps never clash.

   Making an app writes a new folder, so it waits for the person to allow it in the FormAnything window, from the MCP server and from the command line alike; with no window open it is refused as `no_window` (`connect`). Opening a folder that is not on the list yet waits the same way. The answer is `{project, stack, files, licence, copyleft, note, kit_notes}`: the row, every file written, the licence written, whether it is copyleft (such an app cannot share code with the family's Apache-2.0 apps), the sentence about review when the licence is not Apache-2.0, and the kit's own notes. With a licence outside the eight, `LICENSE` is a placeholder: tell the person to replace the whole file with the licence's full text, because clause 8.1 fails on it until they do.
3. Read back what was made: `projects show [id]`, `projects tree [id]`, `projects file [id] README.md`. The tree leaves out installs and build output. Reading a file outside the project, a symbolic link or a binary file is refused.
4. Check it at once (`check-and-fix`). A new app passes every MUST clause the tool checks; anything else means the values or the kit went wrong, and is worth reporting.
5. Tell the person the next steps are the Family step (what the app may take from the family, `family-step`), the Spec step (`spec-step`), then Check and Build, where Doctor, Install and Run boot the app on its own ports (`build-step`). The new app's folder has no git repository yet; the Submit step needs one, committed and pushed to a public GitHub repository.

### Opening an existing app

`projects open [path]` (or `formanything_projects_open` with an absolute `path`) adds a folder that already holds a Form app. The engine reads the identity from `src-tauri/tauri.conf.json` and `apps/`; a folder without a readable `src-tauri/tauri.conf.json` is `not_a_project`, and a folder given through a symbolic link is refused: open the folder it points to.

### Forgetting

`projects forget [id]` takes the project off the list and answers `files_deleted: 0`. While a build step or the running app of the project is still going it is refused as `build_busy`: stop it first. Nothing in FormAnything deletes a project's files. If the person wants the folder gone, they delete it themselves; say so plainly.

## Common issues

| Answer | Meaning | Next step |
| --- | --- | --- |
| `tool_failed` naming the name | the name has a space or a symbol | one word: `TideChart` |
| `tool_failed` naming a hyphen | the id holds a hyphen | `tidechart`, not `tide-chart` |
| `invalid_licence` on `licence` | not an SPDX id of the shape a submission takes: a letter or digit, then 1 to 40 letters, digits, dots, plus signs and hyphens | fix the value; any well-formed id is accepted |
| `folder_exists` | `[folder]/[id]` holds files | another folder or another id; never empty the folder for them |
| `invalid_folder` | the parent folder does not exist, or the path is relative over MCP | create it with the person's agreement, or pass an absolute path |
| `id_taken` | the id is on the list for another folder | another id, or forget the old row if the person agrees |
| `folder_missing` on a listed project | its folder was moved or deleted | open the new location; forget the stale row |

## Gate

The project is made when `projects show [id]` answers with `exists: true` and its first check reports `must_failed: 0`.

## Hands back

The project's row, its folder, the ports chosen, and the next command the person runs in the new app.
