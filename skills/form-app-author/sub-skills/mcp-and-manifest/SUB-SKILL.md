---
name: mcp-and-manifest
description: Explains and keeps a Form app's agent surface, the MCP server whose tools are generated from the command catalogue, read-only and approval-gated tools, the agent program configs, ./[id] agents sync and agents check, and agents/manifest.json in its exact shape. Use when a tool is missing or wrong in tools/list, when agents check or a manifest clause fails, when changing the fixed tools' wording, or when registering the server with agent programs.
---

# MCP and manifest

## Purpose

Keep what agents see true to what the app does: every command a tool, every tool marked as reading or changing, the person asked before an outside agent changes anything, and the manifest the family reads generated from the live server. Hands back a server whose `tools/list` matches the catalogue, a clean `agents check`, and a manifest that keeps clauses 5.3 and 6.1 to 6.13.

## Preconditions

An installed app. Commands are added in `sub-skills/engine-and-commands/SUB-SKILL.md`; this sub-skill covers what is generated from them and the server around them.

## The server

- **Two transports, one server.** `./[id] mcp` speaks MCP on stdio (`setup/mcp` runs `backend/[id]_engine.py mcp`). When an engine of this app is running it bridges each call to it, so the window shows the change and the person can answer; otherwise it runs headless on the same data folder. The running engine also serves `POST /mcp` (`backend/app/routers/mcp.py`), which the dock's agent tabs use with a per-tab token; like every engine route it is behind the window key (contract 4.14).
- **The tools** (`backend/app/automation/mcp.py`): six fixed tools named `[id]_status`, `[id]_list_commands`, `[id]_get_doc`, `[id]_execute`, `[id]_undo`, `[id]_redo`, and one tool per command made by `automation/forms.py`: `cmd_` plus the command id with `.` and `-` made `_` (`note.rename` is `cmd_note_rename`). Its input schema comes from the command's `Param`s, its title and description from the catalogue. So a command added to the catalogue is a tool with no edit here (contract 5.1).
- **Read-only and approval-gated.** A command's `read_only` becomes the tool's `readOnlyHint`. A read-only tool runs at once and changes nothing. Every other tool is approval-gated: for an outside agent the call waits (up to 90 seconds) for the person's answer in the window's dock, or follows the person's standing choice (`ask`, `allowed`, `blocked`, kept by `services/consent.py` and sealed against hand edits); headless with no window, a change is refused unless the person chose `allowed` (contract 6.4). No agent is trusted by the name it gives itself. Hints come from `forms.hints`, which needs a title and all four hints as booleans; undo is not destructive. Outside agents reach `/mcp` with the key in `agent.token`, which no `/api` route accepts; the window key never touches the disk. A refusal comes back as a tool error with one sentence, never as a crash.
- **The first thing an agent reads** is `INSTRUCTIONS` and the fixed tools' descriptions in `automation/mcp.py`. Rewrite them in the app's words when the document stops being notes (`sub-skills/engine-and-commands/references/replace-the-document.md`).

## Registering the server

The app's root already names the server for the agent programs, each with the server named `[id]` running the launcher with `mcp`: `.mcp.json` (clause 6.1, a MUST), `.cursor/mcp.json` and `.codex/config.toml` (6.2). `.claude/settings.json` keeps commit and pull request attribution off (6.2). `./[id] agents install [client ...] [--dry-run]` registers the server for this user's agent programs outside the repository; `--dry-run` prints what it would change. `agents check` verifies the three files still name the launcher and `mcp`.

## agents sync and agents check

`./[id] agents sync` (`setup/agents.py`):

1. starts the MCP server headless and reads its live `tools/list`, and imports the catalogue;
2. writes `agents/manifest.json` and `skills/[id]-driving/references/command-catalogue.md` when they differ;
3. mirrors `skills/` into `.claude/skills` and `.agents/skills`, removing what `skills/` no longer has;
4. checks the dock module's hashes.

`./[id] agents check` (also `agents sync --check`) changes nothing and exits 1 with one `[agents]` line per problem: a mirror missing, stale or different; a pack failing the format gate (front matter, name equal to folder, 64 and 1024 characters, no tag, at most 200 files, under 30 MB, no archive, no long dash or pictograph); an MCP config that does not name the launcher; attribution on; the manifest or the command reference not what the catalogue says; the dock not matching its hashes. CI runs it (5.4).

Step 1 starts `./[id] mcp`, which bridges to a running engine of the app when one answers on its port. So run `sync` and `check` either with no engine running or in a shell whose `[ID]_DATA_DIR` is the running engine's; otherwise the bridge carries another folder's window key and both fail with `tools/list failed: ... HTTP 401`.

Run `sync` after adding or changing a command, a fixed tool, a pack or a sub-skill, and commit what it wrote in the same commit. Never edit the manifest, the command reference or a mirror by hand: the next `check` fails, and the hand edit is lost at the next `sync`.

## The manifest

`agents/manifest.json`, format `form-agent-manifest`, version 1. Every key below, and no other except `dispatch` (clause 6.6):

| Key | In an app made from the template |
| --- | --- |
| `format`, `version` | `"form-agent-manifest"`, `1` |
| `app` | the registry name, `[id]` (6.7) |
| `mcp.tools` | every tool name of the live server, fixed tools first |
| `mcp.read_only` | the tools whose `readOnlyHint` is true |
| `mcp.approval_gated` | every other tool |
| `mcp.transports` | `stdio` when `setup/mcp` exists, `http` when a `/mcp` route exists under `backend/app` (6.3) |
| `mcp.dispatch` | only when a tool runs commands by name that have no tool of their own: `{"tool", "reaches"}` |
| `skills` | one `{name, sub_skills}` per pack in `skills/`, sorted, each with the folders under its `sub-skills/` that hold a `SUB-SKILL.md` (6.11) |
| `dock` | `present` (the dock's `MANIFEST.json` exists), `positions`, `tabs` |
| `extensions` | `null`, or `{"host_api": "1"}` for an app that hosts form.ext extensions (`sub-skills/extension-host/SUB-SKILL.md`) |

Names in the lists match `^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$` and never repeat. `mcp` is `null` only for an app with no server, and then `agents.mcp` in `apps/[id].json` is false (11.5). The registry also validates the manifest against formadaptor's agent manifest schema (registry check 3), and the family's spec reads it at every released tag.

## Checking it by hand

```sh
python3 skills/[id]-driving/scripts/list_tools.py --root .       # the live tools/list, one line each
python3 skills/[id]-harness/scripts/mcp_smoke.py --root .        # status, a change, an undo, through stdio
./[id] agents check
```

`list_tools.py` tags each tool `[read]`, `[write]` or `[destructive]` from its annotations and lists its required and known arguments.

## Gate

Done when `list_tools.py` lists one `cmd_` tool per catalogue command and the six fixed tools, `mcp_smoke.py` and `./[id] agents check` exit 0, and `formapp.py validate` has no 5.3, 6.1 to 6.13 or 11.5 line. Paste the output.

## Hands back

The tool count and names, the `agents check` line, and the manifest's `mcp` and `skills` as written.
