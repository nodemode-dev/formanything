---
name: skill-packs
description: Writes a Form app's own skill packs, the harness pack an agent reads to change the app's code and the driving pack an agent reads to use the running app through MCP, in the routing SKILL.md and sub-skills layout the contract and the family's skill format gates require. Use when the app's document or commands change, when adding a sub-skill, reference or script to a pack, or when agents check reports a pack problem.
---

# Skill packs

## Purpose

Keep the app's packs a true manual for its agents: the harness pack for changing the code, the driving pack for using the running app. Hands back packs that pass the format gate, say only what the tree and the live server say, and are listed in the manifest and mirrored.

## Preconditions

An app made from the template, which starts with both packs: `skills/[id]-harness` (sub-skills `add-command`, `add-pane`, `add-router`, `install-and-boot`, `laws-and-logs`, `verify`; references `ports-and-env.md`; scripts `health_probe.py`, `mcp_smoke.py`) and `skills/[id]-driving` (sub-skills `agent-dock`, `connect-and-status`, `notes-and-commands`; the generated `references/command-catalogue.md`; script `list_tools.py`). Read both before changing either.

## What the contract and the family need

- The skills folder is `skills/`, and the registry entry's `agents.skills` names it (6.8). A pack is a folder in it with a `SKILL.md` (6.8, 6.9).
- `SKILL.md` front matter: `name` equal to the folder, at most 64 characters; `description` at most 1024; no tag in either (6.9). The template adds `license` and `metadata` (`product`, `pack-version`, `audience`); keep them.
- No archive, at most 200 files, under 30 MB per pack (6.10), because formcompiler zips every pack into the release's `[id]-skills-v[version].zip` and lists each pack's name, description and file count in `form-app.json` (section 12).
- One pack is `[id]-harness`, and there is at least one other (6.12). The manifest lists every pack and its sub-skills exactly (6.11), and every pack is mirrored unchanged into `.claude/skills` and `.agents/skills` (6.13): both are `agents sync`'s job.
- A pack carries the generated tool and command reference (5.3): the driving pack's `references/command-catalogue.md`.
- The checker reads every `SKILL.md` with `CLAUDE.md` for the laws (9.1 to 9.7), so the harness pack's hard-stops list may state them too.

## The layout of a pack

```
skills/[id]-[role]/
  SKILL.md                   what the pack is, a routing table, the core loop, hard stops, scripts and references
  sub-skills/[name]/SUB-SKILL.md   one job each, self-contained, with its own front matter
  references/                long material read on demand; a contents list from 100 lines
  scripts/                   standard library only; usage at the top; exit codes stated
```

`SKILL.md` routes; it does not explain everything. A sub-skill opened cold must make sense alone. Paths inside a `SUB-SKILL.md` are relative to the pack's root, as the template writes them (`sub-skills/laws-and-logs/SUB-SKILL.md`, `scripts/health_probe.py`). No `README.md` in a pack.

## Writing the description

The description is the only part always in front of an agent, and it decides whether the pack is opened. Lead with what the pack does, in the third person, then "Use when" with the requests people actually type (the app's name, its document, its commands, its launcher), then one sentence naming the sibling pack that takes the near misses. The template's two descriptions are the model: the harness pack says it is not for using the running app, and the driving pack says it is not for changing the source. Keep the trigger words inside the first 200 characters.

## The harness pack, as the app grows

- When a command, a route or a pane is added, the pack needs no change unless the way of adding one changed; the three add-sub-skills describe the method, not the list.
- When the document is replaced, update the examples that name the notes (`add-command`, `verify`) and `scripts/mcp_smoke.py`, which adds a note and undoes it (`sub-skills/engine-and-commands/references/replace-the-document.md`).
- When ports, environment variables or data files change, update `references/ports-and-env.md`.
- Add a sub-skill for any procedure the app's agents need that has its own steps and its own check (a file format, a library fetched with consent, a long-running job).

## The driving pack, as the app grows

- The core loop stays: status first, discover with `[id]_list_commands` or `list_tools.py`, read with `[id]_get_doc`, act with a `cmd_` tool or `[id]_execute`, read every result, verify by reading again, undo a mistake.
- Replace `notes-and-commands` with one sub-skill per area of the app's work, named for the area, each with the commands it uses and the traps (what a refusal means, what needs the window).
- Never copy the command list into a sub-skill by hand: point at `references/command-catalogue.md`, which `agents sync` rewrites, and at the live list.

## Steps for any pack change

1. Edit or add the files, by hand, one region per edit for existing files.
2. Run `checklists/pack-gate.md`.
3. `./[id] agents sync`, then `./[id] agents check`.
4. Commit the pack change with `agents/manifest.json` and the mirrors that sync wrote, staged by path.

If the family's skill-creator tooling is at hand, its validator is a stricter second opinion on the same gates (tag-shaped text anywhere in markdown, reference reachability); run it on the pack folder and fix what it fails.

## Gate

Done when `./[id] agents check` exits 0, the pack gate's lines all hold, the manifest lists the pack's sub-skills as they are on disk, and `formapp.py validate` reports no 5.3, 6.8 to 6.13 or 9.x line.

## Hands back

The packs changed, their file counts and description lengths, the `agents check` line, and the commit.

## Owned resources

- `checklists/pack-gate.md`: the format, shape, truth and after-the-change checks. Run before committing a pack change.
