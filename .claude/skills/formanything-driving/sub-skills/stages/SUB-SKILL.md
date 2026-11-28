---
name: stages
description: "FormAnything's own stage texts and the path they follow: formanything_stage_list, stage_prompt and stage_item, and ./formanything cli stage. Use when a session was started by the guide's button with a text from FormAnything (the specification, the next item of the brief, continue, a fault told as what I did, what I saw and what I expected, a failed check, a failed build step, the papers, what Submit lacks), when you must know where a project is on the path from an idea to a submission, or when you build an item of the brief and must mark it doing or stuck. Covers what each text asks, the order of the path, that only the person ticks an item done, and what to do when a text and the project disagree. Not for writing the brief (use idea-step)."
---

# stages

## Purpose

FormAnything writes the text for each stage from the project's brief and files and hands it to an agent tab when the person presses the guide's button, so you are told one stage at a time and the person never copies a prompt. This sub-skill says what the texts are, what to do with each, and how to say where you are. Hands back the stage done, an item marked as you worked, and what you changed, so the person can try it.

## Preconditions

Connected (`connect`), working in the project's folder. If you were not handed a text, `formanything_stage_list` with the project id says where the project is, and `formanything_stage_prompt` with a `stage` gives the text the person would have handed you. Only reads.

## The path

`formanything_stage_list` returns `stages` in order, each with a state (done, todo, doing, failed, stuck, none or blocked) and a sentence, then `items` (numbered from 1) and `next`, the one next thing: its `stage`, the item and a sentence. The path is: idea, made, specification, each item of the brief in order, check, run, desktop app, papers, submit. It is worked out from the brief, the spec's checklist, the last check, the build records and Submit's items each time it is asked; nothing about it is kept. A project made before briefs has no items: its path keeps offering the next part and a brief.

## The eight texts

| Stage | It asks you to |
| --- | --- |
| `specification` | read public sources, write `spec/SPEC.md` and `spec/PROVENANCE.md` through `spec_init`, `spec_cite` and `spec_write`, with no code yet |
| `build_item` | build the next item not done, or the item named, and nothing after it; each must really work before the next |
| `continue` | carry on from where you stopped; it names what is done, being built and left |
| `fault` | find the cause of what the person did, saw and expected, fix it in the app, and say what was wrong and what you changed |
| `check_failed` | fix every MUST clause the last check failed and every SHOULD you can hold, and call `formanything_check` until 0 MUST failed |
| `build_step_failed` | read the step's log, find the cause, fix it in the app and tell the person; do not start the step, the person runs it again |
| `papers` | complete the clean-room papers Submit found missing |
| `submit_blocked` | fix the Submit items that are yours (a commit, a changelog entry) and leave the ones that are the person's |

Every text states the project's name and id, what the app is and who it is for, what it stands in for (the instead-of line goes only where the text says), the items in order, the person's rules (which bind you for the whole session, beside `CLAUDE.md`), how the work runs, and which tools to use. Read `CLAUDE.md` in the folder first, then the project's harness pack, and call `formanything_contract`, as the text says.

## Rules

- **One stage.** Do the stage you were handed and stop. Do not start the next stage, and do not build ahead of the item you were given.
- **Mark the item.** While you build an item call `formanything_stage_item` with `id`, `item` (the number from the list, from 1) and `state` `doing`, or `stuck` when you cannot go on. Only the person marks an item done, in the window, after trying it: `done` is refused with "state is one of doing, stuck", and there is no tool, command or route for it. Do not say an item is done; say what you changed and that it is ready to try.
- **The person tries it.** The person runs the app and ticks the item or says what went wrong. A `fault` text is their report: take it as written, do not argue with it, and find the cause.
- **No plan files.** Plans, questions and review notes are not part of the app and `CLAUDE.md` keeps planning documents out of the folder. Say the plan in your answer; if it must be a file, ask where it goes.
- **No tests.** Write no test, test file or test script unless the person asks. Checking by running the app is required.
- **Never push, sign or open a pull request,** and add no attribution line to a commit.
- **Asks wait.** A tool that changes files or runs a program may wait for the person in the window; wait for it. If the person trusted you in this project it may run at once, and it is still listed. Making a new app, every Submit step and stopping a build you did not start always ask (`connect`).

## When the text and the project disagree

The text is filled from the project's files at the moment it was made. If the files have changed, or a named file is not there, say so and ask the person; do not guess. A text names a project by id: if the folder you are in is another project, stop and say so.

## Gate

Done when the stage's own check holds: for the specification, `formanything_spec_read` shows the checklist complete and each section written; for an item, the app does the thing and you have said how to try it; for a check, `formanything_check` reports `ok: true` made after your last change; for a failed step, the cause is fixed and the person is told to run it again; for the papers or Submit, the items that were yours are no longer missing.

## Hands back

What you did for the stage, the item numbers you marked and how, what you changed and where, how the person can try it, and what is still left for them.
