---
name: read-the-family
description: "Learning how a released Form app really does something before writing it: the family list, pulling an app's public source at its released tag into FormAnything's data folder, reading that app's skill packs, and reading an app's code well before reusing any of it (the verdicts themselves are family-step's). Use when the person asks how FormCAD or formvis does a pane, an MCP tool, a launcher step or an export, which Form apps exist, or whether code from another Form app may go into theirs."
---

# read-the-family

## Purpose

Ground the work in what a real Form app does, read live, instead of in memory. Hands back the files read (app, tag, path), what they showed, and the licence verdict for anything the person wants to reuse.

## Preconditions

`connect` is done. Only a source pull that fetches waits for the person's approval in the FormAnything window, because it brings an app's code from the network onto this computer; a pull of a tag already here, the family list (one public index file) and every read answer at once.

## The operations

| Tool | Command | What it does |
| --- | --- | --- |
| `formanything_family` | `family [--refresh] [--cached]` | Every public Form app as the family publishes it: id, name, repository, kind, launcher, licence, what it offers (MCP tools, skill packs, the agent dock, an extension host), newest release. Fetched at most every ten minutes and kept; `cached` never reaches the network; when the network fails it says so and gives the kept copy. |
| `formanything_family_app` | `family-app [app]` | One app from that list, by id, registry name, repository name or launcher. |
| `formanything_family_rights` | `family-rights [id]` | For one project, every app's verdict (take, read, review) and the folders with a licence of their own (`family-step`). |
| `formanything_source_get` | `source get [app]` | A shallow clone of the app's public repository at its newest released tag into the data folder's `sources/`, made read only, or a copy from a local clone when `FORMANYTHING_SOURCES_FROM` names one. Nothing is fetched when that tag is already here. Answers the folder, tag, commit, how and from where it was pulled, when, its file count and size, and the licence. |
| `formanything_source_list` | `source list` | The sources on this computer, with tag, commit, licence and folder. |
| `formanything_source_files` | `source files [app] [--under] [--glob]` | The files of a pulled source with sizes. |
| `formanything_source_search` | `source search [app] [query] [--glob] [--under] [--regex] [--context]` | Each match in one source with its file, line and text. |
| `formanything_source_search_all` | `source search-all [query] [--apps] [--glob] [--regex] [--context]` | The same across every pulled source at once, grouped by app and file, each hit with its tag and commit. |
| `formanything_source_read` | `source read [app] [path] [--start] [--lines]` | One text file by lines, 400 at a time by default. |
| `formanything_source_remove` | `source remove [app]` | Deletes that copy from the data folder's `sources/`, nothing else. |
| `formanything_skills_list` | `skills list [app]` | The pulled app's skill packs with descriptions and sub-skills. |
| `formanything_skills_read` | `skills read [app] [pack] [path]` | One file of a pack, its `SKILL.md` by default. |

`references/tools.md` has every argument.

## Procedure

1. Start from the list: `formanything_family`, then `formanything_family_rights` for the project. Pick the app that does the closest thing; the apps marked take are the ones whose code may go into this project.
2. Pull that app's source: `formanything_source_get` with its id. It is fetched at the app's newest released tag, not its working branch, so what you read is what ships. A second pull of the same tag fetches nothing. Note the licence it answers.
3. Read the app's own map first with `formanything_source_read`: its `CLAUDE.md`, `README.md` and the `HASHOUT_LOG.md` files beside the code you care about. They say why the code is shaped as it is.
4. Find the thing itself (a command id, a route, a pane folder) with `formanything_source_search`, or across every pulled app with `formanything_source_search_all`, then read the files whole, not just the matching line.
5. Read its skills: `formanything_skills_list` with the app's id, then `formanything_skills_read` for a pack or sub-skill. Its harness pack names its own conventions; its driving pack shows how its tools are meant to be used.
6. Write down for the person what you learnt: app, tag, file paths, and the behaviour in your own words.
7. Write the project's code anew from that understanding, in the project's own names. `form-app-author` says how the pieces of a Form app are built.

Specifics about each app are always read live, never recalled: the family changes every week, and a remembered detail is wrong within a month.

## Pulled source is read only

The copy in `sources/` belongs to FormAnything's data folder, not to any project. Never edit it, never move it into a project folder, and never point a project's build at it. Nothing pulled is kept in a project.

## Licences decide what may cross

A new app from the template is Apache-2.0 unless the person chose another licence when it was made (a copyleft licence means none of its code may be taken into the family's Apache-2.0 apps, and an Apache-2.0 app takes code only from Apache-2.0 sources). Code may move into it only from a source whose licence allows that, with credit. Since 0.4.0 the engine answers this for the project: `formanything_family_rights` gives every app a verdict, take, read or review, and gives a folder with a licence file of its own (form.ext's `sdk/` and `templates/`) a verdict of its own. Ask it rather than deciding from memory; `family-step` has the rule and what to do with each verdict. Anything outside the family is never copied, whatever the project's licence.

When a part is taken, record it with `formanything_spec_borrow` in the same session and give its repository a `NOTICE.md` row (contract clause 8.7). When a verdict is review, or a licence is unclear, do not copy: write anew and tell the person why.

Data shapes (a manifest's fields, a route's answer) are facts about an interface and may be described in your own words in any project.

## Common issues

- **The app is not on the family list.** It is private or not yet released. Do not fetch it some other way; say it is not public yet.
- **The pull is slow or refused.** It needs the network to reach the public repository host. Report the engine's sentence; do not retry in a loop.
- **The source and an app's docs disagree.** The source at the released tag wins. Tell the person about the difference.

## Gate

Done when every claim you make about another app names the app, the tag and the file it came from, and every piece of code headed for the project has its verdict from `formanything_family_rights` and, once taken, a `[Bn]` entry.

## Hands back

The app, tag and files read, the behaviour in your own words, and the licence verdict for anything the person wants to reuse.
