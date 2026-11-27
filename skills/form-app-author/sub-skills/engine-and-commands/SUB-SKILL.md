---
name: engine-and-commands
description: Builds a Form app's engine the family way, where the engine owns all state, through the document, the command registry, typed parameters, undo and redo, and the live channel. Use when adding a command step by step with the template's real files, choosing read-only or changing, refusing bad input, adding a route instead, or replacing the starter's list of notes with the app's own model.
---

# Engine and commands

## Purpose

Grow the app's engine one command at a time, so every action a person or an agent can take exists once and reaches the window, the command line, the MCP server and the skills together. Hands back new commands that appear in the catalogue, in `tools/list` and in the window's side panel, with the generated files written and the checks run.

## Preconditions

An app made from the template and installed (`sub-skills/start-an-app/SUB-SKILL.md`), and ideally the command tables of `spec/SPEC.md` (`sub-skills/clean-room-spec/SUB-SKILL.md`), which are the plan for the catalogue. Read `backend/HASHOUT_LOG.md` before the first edit.

## How the engine is put together

- **The engine owns all state.** Every document, process and setting lives in `backend/`; the window renders what the engine says and sends commands. A window or a script that keeps its own truth breaks `cli` and `mcp`, which must see what the window sees (contract 4.12).
- **The document**, `backend/app/doc/document.py`: one `Document` (the starter's is `self.notes`), a `revision` that rises on every change, an undo and a redo stack of `(label, before, after)` snapshots (200 steps), and `save()` that writes the document and its history atomically into the data folder. `document()` returns the one instance.
- **`change(label, work)`** is the only way state changes: under the document's lock it copies the state, runs `work`, and if the state differs pushes one undo step, empties redo, bumps the revision, saves and publishes. If `work` raises, the state is put back. So every command is exactly one undo step, however much it touches, and a refused command changes nothing.
- **The registry**, `backend/app/cmd/registry.py`: `@command(name, title, summary, params=(...), read_only=False)` records a `Command`; `Param(name, type, summary, required=True, max_length=0)` types each parameter as `string`, `integer`, `number` or `boolean`; `Command.clean()` refuses a missing, extra or mistyped parameter and a string over its maximum before the function runs. `load_modules()` imports every module in `backend/app/cmd/commands/`, so a new module is found without editing any list.
- **The runner**, `backend/app/cmd/runner.py`: `run(name, params)` resolves, cleans, and runs a changing command inside `doc.change(entry.title, ...)` or a read-only one under the lock; it returns `{ok, command, result, revision}`. `undo(steps)` and `redo(steps)` walk the stacks.
- **The live channel**, `backend/app/doc/events.py` and `backend/app/routers/live.py`: `publish({"type": "doc", "revision": n})` reaches every window over the WebSocket `/api/live`; the window's store reloads the document when the revision differs. Never push document content over the channel; push the revision and let the window read.
- **The surfaces**: `routers/commands.py` (`GET /api/commands`, `POST /api/commands/run`, behind the window key), `routers/doc.py` (`/api/doc`, `/api/history`, `/api/undo`, `/api/redo`), `automation/cli.py` (`./[id] cli`), `automation/mcp.py` and `automation/forms.py` (one `cmd_` tool per command, made from the catalogue). None of them is edited to add a command.

## Adding a command, step by step

The example adds `note.rename` to a new app `formdemo`. Replace the names with yours; the files are the same in every app made from the template.

1. **Name it.** An id `area.verb` (`note.rename`), a title in title case (`Rename Note`) and one sentence that says what it does. Decide whether it only reads. All three are required (contract 5.2). An id is permanent once released: agents and scripts call it.
2. **Write it**, in the area's module under `backend/app/cmd/commands/`, with one hand-made edit after reading the file (or a new module for a new area, written whole). For `note.rename`, after the last command of `backend/app/cmd/commands/notes.py`:

   ```python
   @command(
       "note.rename",
       "Rename Note",
       "Give the note with the given id new text.",
       params=(
           Param("id", "string", "The id of the note, as the document lists it.", True, 40),
           Param("text", "string", "The note's new text.", True, TEXT_MAX),
       ),
   )
   def rename(doc, id: str, text: str) -> dict:
       words = text.strip()
       if not words:
           raise CommandError("A note needs some text.")
       for note in doc.notes:
           if note["id"] == id:
               note["text"] = words
               return {"note": dict(note)}
       raise CommandError("There is no note %s." % id)
   ```

   The function takes the document and the parameters by name, changes only the document's state, and returns a small dict. It refuses with `CommandError("A plain sentence.")`, which every surface shows as written. It never writes files, starts processes or keeps state of its own. A command that only reads adds `read_only=True` to `@command(...)` and changes nothing.
3. **Sync**, from the app's root, in a shell that has the same `FORMDEMO_DATA_DIR` as the running engine (or with no engine running):

   ```sh
   export FORMDEMO_DATA_DIR=/tmp/formdemo-data
   ./formdemo agents sync
   ```

   It prints `[agents] wrote agents/manifest.json`, `[agents] wrote skills/formdemo-driving/references/command-catalogue.md` and the two mirrored copies of that reference. Those generated files go into the same commit as the command.
4. **See it everywhere.** In the same shell, on the throwaway data folder:

   ```sh
   backend/venv/bin/python backend/formdemo_engine.py --selfcheck      # "commands": 4, "tools": 10
   ./formdemo cli commands rename --compact                            # the catalogue entry
   ./formdemo cli run note.add text=hello --compact                    # {"ok":true,... "id":"n1" ...}
   ./formdemo cli run note.rename id=n1 text=goodbye --compact         # {"ok":true,...,"revision":2}
   ./formdemo cli run note.rename id=n9 text=x --compact               # {"ok":false,"error":"There is no note n9."}, exit 1
   ./formdemo cli undo --compact                                       # {"labels":["Rename Note"],...}
   python3 skills/formdemo-driving/scripts/list_tools.py --root .      # cmd_note_rename [destructive] required=id,text
   ./formdemo agents check                                             # [agents] clean: ...
   python3 skills/formdemo-harness/scripts/mcp_smoke.py --root .       # still passes
   ```

   `list_tools.py` starts `./formdemo mcp` and prints the live `tools/list`: the new tool is the id with `.` and `-` made `_`, prefixed `cmd_`. Boot the app and the side panel lists Rename Note; its parameters open in the parameter dialog, from the catalogue, with no window change.
5. **Log and commit.** One entry at the top of `backend/HASHOUT_LOG.md` (`## Title · version (files)` and a few sentences of why), then one commit with the command module, the log, `agents/manifest.json`, `skills/formdemo-driving/references/command-catalogue.md` and its mirrors under `.claude/skills` and `.agents/skills`, staged by path.

## Changing a command

Add a parameter as optional (`required=False`); never retype, rename or remove a released one. A replacement gets a new id, and the old one stays until the owner says otherwise. Run `agents sync` after any change to a title, a sentence or a parameter: `agents check` fails in CI otherwise (contract 5.4).

## A command or a route?

Anything that changes the document is a command: it reaches every surface and gets undo for free. A route is for what is not a command: health, capabilities, serving a file, a stream. Write `backend/app/routers/[name].py` with `router = APIRouter(...)`, add one line `("app.routers.[name]", "/api")` to `ROUTERS` in `backend/app/main.py`, run the selfcheck, and leave `backend/app/core/guard.py` alone: the route is behind the window key the moment it is mounted. Outside agents never call `/api`; give them a read-only command instead. The app's harness pack (`skills/[id]-harness/sub-skills/add-router/SUB-SKILL.md`) has the full steps.

## Replacing the starter document

When the app's own model replaces the list of notes, follow `references/replace-the-document.md`: it lists every file that carries the notes model in the engine, the window and the packs, and what to change in each while keeping undo, saving and the live channel intact.

## Common failures

| What you see | Why, and the fix |
| --- | --- |
| `agents sync` or `agents check`: `tools/list failed: ... HTTP 401: ... A valid X-[Name]-Token is required` | An engine of the app is running from another data folder, and the MCP server sync starts bridged to it with this shell's folder's window key. Export the running engine's `[ID]_DATA_DIR` in this shell, or stop the engine, and run it again. |
| `agents check`: `agents/manifest.json is not what the engine's catalogue says` | A command changed and `agents sync` was not run, or its output was not committed. |
| the selfcheck exits non-zero after adding a module | The module does not import: run `python -m compileall -q app` in `backend/` and read the error. |
| `cli run` answers `takes no parameter` or `needs` | The parameter names on the command line differ from the `Param` names; `cli commands [filter]` shows them. |
| the window does not list the new command | The engine was not restarted or reloaded; `./[id]` reloads the engine on change, `./[id] serve` does not. |

## Gate

Done when each new command appears in `./[id] cli commands`, in `list_tools.py`'s live list and in the window's side panel; the selfcheck's command count rose by one per command; `./[id] agents check` and `mcp_smoke.py` exit 0; a refused input returns `ok: false` with a sentence and leaves the revision unchanged; and the commit holds the generated files beside the code. Paste the output.

## Hands back

The command ids added, the commit, the selfcheck line, the `tools/list` lines of the new tools, and the `agents check` result.

## Owned resources

- `references/replace-the-document.md`: where the notes model lives, file by file, and how to swap it for the app's own. Open before changing `document.py`.
