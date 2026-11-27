# Replacing the starter document with your own model

FormStarter's document is a list of notes. A real app keeps its own model: a drawing, a deck, a model of parts. This page says, file by file, where the notes model lives in an app made from the template and how to swap it for yours without losing undo, the live channel or the agent surface. `[id]` is the app's id; every path is from the app's root.

## Contents

- Before you start
- The engine: document, commands, MCP text
- The window: types, store, view, words
- The packs and the smoke script
- Large models
- Checks

## Before you start

- Write `spec/SPEC.md` section 0.1 first (`sub-skills/clean-room-spec/SUB-SKILL.md`): what a document is made of, in the app's own words. The model below is that paragraph as data.
- Decide the document's JSON shape: one object, plain values, ids as strings. It is what `[id]_get_doc` returns to agents and what the window renders, so it is a public shape from the first release.
- Work in small commits: the engine first (the window may show nothing useful for a commit or two), then the window, then the packs. Run `./[id] agents sync` after every commit that touches a command.

## The engine: document, commands, MCP text

| File | What carries the notes today | What to do |
| --- | --- | --- |
| `backend/app/doc/document.py` | `FILE_NAME = "notes.json"`, `FORMAT = "[id]-notes"`; `self.notes` and `self.next_id`; `load()`, `save()`, `snapshot()`; `change()` deep-copies `self.notes` before and after; `_step()` restores `step[index]` into `self.notes`. | Replace `self.notes` with your state (for example `self.model: dict`). Change the same six places to read, write, copy, compare and restore your state instead. Give the file and the format your own names (`model.json`, `[id]-model`) so an old notes file is ignored, not misread. Keep `revision`, the history file, `_changed()` and the lock exactly as they are: they give undo, redo, saving and the live channel to every command for free. |
| `backend/app/cmd/commands/notes.py` | `note.add`, `note.remove`, `note.clear`. | Add your area modules beside it (`commands/[area].py`), one command at a time (the add-a-command steps in `SUB-SKILL.md`). Delete `notes.py` in the commit that removes the last use of the notes state. |
| `backend/app/automation/mcp.py` | `INSTRUCTIONS` (describes the list of notes), `t_status` (`"notes": len(doc.notes)`), the descriptions of `[id]_status`, `[id]_get_doc` and `[id]_execute`. | Rewrite each in the app's words: what the document holds, the first call, an example command. `t_status` reports a count that means something in your model. These strings are what an agent reads first. |
| `backend/app/automation/forms.py` | The suffix added to each changing tool's description: "Changes the notes; one undo step...". | Say what a change touches in your model. |
| `backend/app/automation/cli.py` | `HELP`: `doc  print the notes and the revision`. | Say what `doc` prints. |
| `backend/app/automation/stdio.py` | A lost-reply message that says "Read the notes before sending it again". | Name your document. |

## The window: types, store, view, words

| File | What carries the notes today | What to do |
| --- | --- | --- |
| `frontend/src/io/api.ts` | `Note`, `NotesDoc` and `api.doc()`. | Types for your document's shape. |
| `frontend/src/ui/doc-store.ts` | `DocStore.apply()` diffs notes by id into `changed` and `removed` sets. | Diff your model the same way: by stable ids, so a view patches only the nodes that changed. Keep `load()`, the live subscription and the revision check. |
| `frontend/src/ui/notes-view.ts`, `frontend/src/styles/notes.css` | The main area: the list, its empty line, the add box. | Write your view as a new part (`sub-skills/window-and-tokens/SUB-SKILL.md`), import it in `main.ts` and link its sheet in `index.html`; then remove the notes view, its import and its sheet in one commit. |
| `frontend/src/app.ts` | `aria-label="Notes"` on `.ui-main`. | Your area's label. |
| `frontend/src/ui/topbar.ts`, `frontend/src/ui/status.ts` | "Undo the last change to the notes.", "The notes could not be read from the engine." | Your words. |
| `frontend/src/dock-adapter.ts` | `WORDS.noun`, `LEAD` and the dock's `example` prompt. | What the person's work is called and a real first request in your app. |

The side panel, the command palette and the parameter dialog read the catalogue, so your commands appear there without a change.

## The packs and the smoke script

| File | What to do |
| --- | --- |
| `skills/[id]-driving/SKILL.md` and its `notes-and-commands` sub-skill | Rewrite for your document and commands: the core loop, the first reads, the refusals. Rename the sub-skill folder to your area and run `agents sync` (the manifest lists sub-skills, clause 6.11). |
| `skills/[id]-harness/scripts/mcp_smoke.py` | It adds a note through `cmd_note_add` and undoes it. Point it at one of your changing commands and a count your `get_doc` returns, so the smoke still proves a change and an undo. |
| `skills/[id]-harness/sub-skills/add-command/SUB-SKILL.md` | Its example names `notes.py`; name your area module. |
| `skills/[id]-driving/references/command-catalogue.md` | Generated. `agents sync` rewrites it. |

## Large models

The template's undo keeps a deep copy of the whole state before and after each change, up to 200 steps, and saves the history beside the document. That is right for a list of notes and wrong for a model of thousands of parts. When a snapshot grows past what a change should cost, keep the same `change()` contract (one label, one step, revision, save, publish) and store a smaller step: the inverse of what the command did, or only the parts it touched. Write the decision and its numbers into `backend/HASHOUT_LOG.md`. Commands and every surface above stay unchanged.

## Checks

After the swap, in this order: `python -m compileall -q app [id]_engine.py` in `backend/`; the selfcheck (`commands` is your count); `./[id] cli doc` shows your empty document; `./[id] cli run [area].[verb] ...` changes it and `./[id] cli undo` takes it back; `./[id] agents sync` then `./[id] agents check`; `mcp_smoke.py --root .`; `npm run typecheck` and `npm run build` in `frontend/`; a hard reload under throttling with nothing shifting; `formapp.py validate .` with no MUST failed.
