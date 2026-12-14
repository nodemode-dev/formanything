---
name: family-step
description: "The Family step of FormAnything 0.12.0, in the window's Family pane or the project workspace's Family step and through its tools: the kept family list, family_rights and its take, read and review verdicts for one project (with folders that carry their own licence), pulling a family app's source at its released tag, searching every pulled source at once with source_search_all, and recording a part that was taken as a borrowed part. Use when the person asks what their app may take from the Form family, which apps it may copy from, wants one symbol found across the family, or has just taken code from a Form app."
---

# family-step

## Purpose

Answer, for one project, where code may come from, and carry anything taken into the project's papers. Hands back the verdict table for the project, the sources pulled with their tag and commit, the search hits read, and a `[Bn]` entry for each part taken.

## Preconditions

`connect` is done and a project exists (`make-a-project`). The family list has been read at least once on this computer, by `formanything_family` or by Fetch the list in the window; `family_rights` never reaches the network and answers from the kept copy. Recording a borrowed part writes into the project and waits for the person (`connect`).

## What the person sees

The Family pane, second in the sidebar's Steps group, has five cards: **The family list** (where it is read from, when it was fetched, how many public apps, how many sources are pulled, and the local clones folder when one is set), **Where code may come from** (three counts, take, read only and review, the project's licence and the rule in one sentence), **Apps** (a filter and one row per app with its kind, licence, the verdict for this project, what it offers as MCP, Skills, Dock and Ext marks, and whether its source is here), the chosen app's card (repository, licence, release, its own folder licences, and once pulled the tag and commit, where it came from, when, file count and size, with Pull and Remove), and **Search pulled source**. Fetch the list and Pull each ask in a small dialog in the window first, saying what will be read and from where.

## The rule the verdicts follow

One rule, answered by the engine, never by memory:

| The project's licence | Verdict for an Apache-2.0 family repository | Verdict for a GPL-3.0-only one | Anything else |
| --- | --- | --- | --- |
| Apache-2.0 (every app New makes) | take: copy and adapt, keeping attribution | read: read it and describe it in your own words; copy nothing | review |
| GPL-3.0-only | take | take | review |
| any other licence | review | review | review |

`review` means the registry's owners decide. A licence outside the registry's eight accepted ones comes back with `accepted: false` and a `note`; the pane shows that sentence. A pulled source's folder whose own `LICENSE`, `LICENCE` or `COPYING` names another licence gets its own row under `folders`, so form.ext's `sdk/` and `templates/` (Apache-2.0 inside a GPL-3.0-only repository) are take for an Apache-2.0 app while the rest of form.ext stays read.

## Procedure

1. `formanything_family` with `cached: true` reads the kept list without the network; without a kept list, ask the person before a plain `formanything_family` call reads the public file.
2. `formanything_family_rights` with the project's `id`. Read `licence`, `accepted`, `counts` and each app's `verdict` and `reason`. Report the counts and name every app with `read` or `review` before any code is discussed.
3. Pick the app that does the closest thing among those marked `take`, then `formanything_source_get` with its `app` (waits for the person when it fetches; nothing is fetched when that tag is here). With `FORMANYTHING_SOURCES_FROM` set, the copy comes from a local clone and the answer says so. Call `family_rights` again afterwards: folders with their own licence appear only once the source is here.
4. Find the thing across every pulled source with `formanything_source_search_all`: `query`, and optionally `apps` (a comma list), `glob`, `regex`, `case`, `limit`, `context`. Hits come grouped by app and file, each with its line, the lines around it, and the tag and commit read. It never reaches the network: only what `source_get` brought.
5. Read the files whole with `formanything_source_read` (`read-the-family` says how to read an app before reusing it).
6. When a part is taken into the project, record it at once: `formanything_spec_borrow` with `id`, `app`, `path` (inside the pulled source) and `used_for`. The engine writes the next `[Bn]` entry under Borrowed parts in `spec/PROVENANCE.md` with the repository, tag, commit and licence it knows from the pull, and answers the verdict. In the window, a search hit's Record as borrowed opens the Spec step's form already filled.
7. Give the part's repository a row in the project's `NOTICE.md`: Form code keeps its attribution.

## Refusals to expect

| Code | When | Next |
| --- | --- | --- |
| `family_unreachable` | no list could be read and none is kept | say so; the person fetches it later |
| `no_source` | search or borrow before the pull | `formanything_source_get` first |
| `no_spec` | borrow before the papers exist | `spec-step`, then `formanything_spec_init` |
| `not_found` on `path` | the path is not in the pulled source | list it with `formanything_source_files` |

## Never

- Never copy from an app whose verdict is `read`, even a few lines. Describe its behaviour and data shapes in your own words and write the code anew.
- Never record a part as borrowed to make a read-only copy look allowed: a `read` part is recorded as it happened, and the Spec checklist fails until the code is gone.
- Never fetch a family app's source by any other route than `source_get`.

## Gate

Done when the project's verdict counts are reported, every app touched has its verdict named, every part taken has a `[Bn]` entry whose verdict is `take` and a `NOTICE.md` row, and no `read` part is left in the project.

## Hands back

The verdict counts and the apps marked read or review, the sources pulled (app, tag, commit, from where), the files read, and the `[Bn]` entries written.
