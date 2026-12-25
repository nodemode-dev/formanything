---
name: idea-step
description: "Working out a person's idea into a brief with FormAnything's idea tools: formanything_idea_start, idea_read, idea_write, idea_item, idea_prompt, idea_of_project and idea_list, and the CLI under ./formanything cli idea. Use when a person has only an idea for an app, a session was started from the Idea pane's Work it out with an agent, a project made before briefs has none, or a brief's name, kind, summary, who it is for, instead-of line, rules or ordered list of things a person must be able to do must be written or changed. Covers what to ask, one question at a time, what to write when, that only the person settles the brief, and the refusals. Not for the specification papers (use spec-step) and not for building the app (use stages)."
---

# idea-step

## Purpose

Settle the person's idea with them into a brief that FormAnything keeps and every later stage works from. The brief is JSON in the data folder's `ideas/` folder: never in an app, never in `kit/`. You write it only through the idea tools, which write only inside the data folder, so they never ask the person for approval. Hands back a brief the person has read and said is right, and a reminder that they settle it themselves.

## Preconditions

- Connected (`connect`). The person's window should be open so they see the brief fill in; the tools work without it.
- If the session was started from the Idea pane, the first message names the idea id. Use that id for every call. Otherwise call `formanything_idea_list` and ask which, or `formanything_idea_start` with `words`, the person's idea in their own words, to start one. `formanything_idea_start` with `project` starts the brief of an app made before briefs existed.

## Steps

1. `formanything_idea_read` with the idea id. Read it again before each change: the person may have typed in the pane, and a change of theirs wins.
2. Ask a few short questions, one at a time, waiting for each answer: who it is for; the three things a person must be able to do first, in the order that matters; what it stands in for, if anything; what it must never do. Skip what the brief already answers. The person may never have built software: plain words, short messages.
3. Propose a name by the family's rule (one word, Form and a noun, letters and digits only, such as FormDemo), a kind (a word or two, lower case, joined by a hyphen) and a one-line summary of at most 160 characters, with no long dash and no emoji. Let the person change them. The id is made from the name.
4. As each answer is agreed, write it at once. `formanything_idea_write` takes `name`, `kind`, `summary`, `instead_of`, `who_for`, `rules` and `words`; a field not given is left as it is and an empty text clears it. `formanything_idea_item` takes `action` `add`, `edit`, `move` or `remove`, with `title` and `detail` for an add, and `index` counting from 0 (`to` for a move). At most 40 items; each starts `todo`. Never write a field the person has not agreed to.
5. Keep the list to things a person can do and see, one per item, in the order they should be built, each with a short title and a detail of one or two sentences.
6. For an app made before briefs, read `README.md`, `spec/SPEC.md`, the app's files and its commands with `formanything_projects_tree` and `formanything_projects_file` first, fill in what they say, and ask only about the rest. Write each item you saw working with `formanything_idea_item` and `evidence`, one line saying where you saw it (the command, the menu, the key); add what is plainly missing with `state` `proposed`. Never mark an item done: the person ticks what you found, after reading it.
6a. When the brief says what the app stands in for, lay out from public descriptions only what a person does with that product, in groups, say for each group what the app lets a person do and does not yet, and ask which groups go in round 1 and which later. Give later items `round` 2 or more.
7. When the brief has a name, a kind, a summary, who it is for and its first items, read it back in a few lines and ask whether it is right. Stop when they say it is. Tell them to press **Settle the brief** in Idea.

8. Only if the person has settled it and then asks you to make the app: ask which folder it goes in (a full path) and which starter kit it is made from (`formanything_stacks_suggest` with the person's words gives one and the reason; pass their choice as `stack`), then call `formanything_projects_new` with `idea` (the idea id), that `folder` and the brief's `name`, `id`, `kind` and `summary` as they stand. It asks the person once, naming the app, whatever they allowed before: making a new app always asks. `projects_new` refuses with `bad_request` while the brief is not settled. The app carries the brief; the person's window says it was made by you and clears New.

## Rules

- **Only the person settles.** `formanything_idea_settle` and `formanything_idea_reopen` are declined for an agent with `declined` and a sentence saying so. Do not retry them and do not look for another way. A settled brief cannot be written to until the person reopens it, and a write to one says so.
- **Proposals are not decisions.** `formanything_idea_propose` adds items as `proposed` and a review's notes. The person accepts, drops, orders and starts rounds in the window; none has a tool.
- **Items are marked elsewhere.** An item's state is the stages' business: `formanything_stage_item` marks it `doing` or `stuck`, and only the person ticks it `done` (`stages`). The idea tools have no state action.
- **instead_of** is the one place another product's name may go. Leave it empty for an original app. Name no other product anywhere else, in the brief or the app.
- **Clean room.** Never open, run, download or read another product's program, files, help text or artwork; ask the person what they need instead.
- Write only through the idea tools: make no file, run no program and change nothing outside the brief.

## Refusals

| Code | Meaning | Next step |
| --- | --- | --- |
| `declined` | an agent tried to settle or reopen | read the brief back and ask the person to press Settle |
| `bad_request` | the brief is settled, an unknown field, a text too long, a state or index out of range, or the 40 item limit | read the message; it names the field |
| `invalid_name`, `invalid_id`, `invalid_kind` | the value breaks the family's rule | the message gives the rule and an example |
| `bad_request` on `projects_new` with `idea` | the brief is not settled yet | ask the person to press Settle the brief first |
| `not_found` | no idea or project has that id | `formanything_idea_list`, or start one |
| `id_taken` | the project already has a brief | `formanything_idea_of_project` returns it |

## Gate

Done when the person has said the brief is right and has been told to settle it, and `formanything_idea_read` shows `missing` empty. Do not say it is settled: only the window can.

## Hands back

The idea id, the brief's fields as written, what `missing` still lists if anything, and that the person's next step is **Settle the brief**, which takes them to New.
