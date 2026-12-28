---
name: spec-step
description: "The Spec step of FormAnything 0.12.2, in the project workspace's Spec step and through its tools: spec_read with its nine sections, each section's base and the registry's checklist; spec_write of one whole section against its base; spec_undo; spec_cite for a public source; spec_borrow for a part taken from family code; and the instead-of line, which is the registry entry's alt_of and never a line of SPEC.md. Use when the person wants a section of their spec written or changed, asks what the registry still needs from the spec, wants a change undone, or a write was refused because the section changed since it was read."
---

# spec-step

## Purpose

Change the project's clean-room papers one whole section at a time, without overwriting anyone's work, until the registry's part of the checklist is done. Hands back each section written with its new base, the sources and borrowed parts added, and the checklist as the engine last answered it.

## Preconditions

A project exists (`make-a-project`). The papers exist, or `formanything_spec_init` makes them (it waits for the person). What goes into the sections, and the clean-room rule, is `write-the-spec`; this sub-skill is how the step's tools carry it. Every write here waits for the person in the window (`connect`), unless they answered Always allow in this project for your program in a dock tab, when it runs at once and is still listed; either way say which section you are about to replace and show the new text first. When the guide handed you the `specification` text (`stages`), it already names the app, who it is for, the items and the person's rules: write the papers from those, cite only public sources, and write no code yet.

## The nine sections

| Section key | Where it lives | Holds |
| --- | --- | --- |
| `goal` | `spec/SPEC.md`, Goal | what the app lets a person do, two or three sentences |
| `non_goals` | `spec/SPEC.md`, Non-goals | what it will not do, one per line |
| `audience` | `spec/SPEC.md`, Who it is for | the people and what they already know |
| `features` | `spec/SPEC.md`, Features | outcomes a person can observe, one per line, each ending with `[Sn]` or `[our own design]`; `###` for parts |
| `open_questions` | `spec/SPEC.md`, Open questions | what the sources did not settle, and what would |
| `statement` | `spec/PROVENANCE.md`, Clean-room statement | how the app was specified and that nothing of another product was used |
| `sources` | `spec/PROVENANCE.md`, Sources | the `[Sn]` entries; add them with `spec_cite` rather than by hand |
| `borrowed` | `spec/PROVENANCE.md`, Borrowed parts | the `[Bn]` entries; add them with `spec_borrow` |
| `instead_of` | `apps/products-row.json`, the key `alt_of` | one line of at most 60 characters saying what the app stands in for; empty means nothing |

The instead-of line is never written into `SPEC.md`: `SPEC.md` names no other product, and the registry reads the line from the products row's `alt_of`. It is the one place in the project where another product may be named.

## Procedure

1. `formanything_spec_read` with `id`. It answers `sections` (each with `key`, `title`, `path`, `present`, `placeholder` while it still holds the template's bracketed hint, `text` and `base`), `checklist`, `sources`, `borrowed`, `checks` (sources cited but not listed, listed but never cited, feature lines with no tag), `others` (sections of a paper made by 0.3.0 that the step does not edit) and `undo`.
2. Work down the `checklist`. The first four items have `registry: true` and are what the registry asks: the instead-of line, the clean-room statement, every borrowed part with its provenance, every cited source listed. Then the goal, the non-goals, who it is for, the features. A `state` is `done`, `todo`, `warn` or `fail`; its `detail` is the sentence to pass on.
3. To change a section, write its whole new body: `formanything_spec_write` with `id`, `section`, `text` and `base` (the base `spec_read` gave). Always send `base`. The text is Markdown of at most 60000 characters with no level one or two heading (`###` for parts), no long dash and no emoji, and every code block closed; the person sees all of it in the question, however long. An empty text empties the section. A section missing from the file is added in its place.
4. For each public source, `formanything_spec_cite` with `id`, `address`, `kind`, `established`, and `title` and `read` (YYYY-MM-DD) when known. It lands as the next `[Sn]` at the end of Sources.
5. For each part taken from family code, `formanything_spec_borrow` (`family-step`).
6. Read again and repeat until the four registry items are `done`. Report the remaining `todo` and `warn` items in their own words.
7. A write that should not have happened: `formanything_spec_undo` with `id` puts back the last section written since the engine started, one step per call.

## Refusals to expect

| Code and field | Meaning | Next |
| --- | --- | --- |
| `bad_request` on `base` | the section changed since it was read (the person saved in the window, or another agent wrote) | read again, show the person the difference, write once more on the new base; never retry blind |
| `bad_request` on `text` | a long dash, an emoji, a level one or two heading, a code block that is not closed, or over the section's length | fix the text; the person was not asked |
| `bad_request` on `section` | not one of the nine keys | use a key from the table |
| `no_spec` | the papers do not exist | `formanything_spec_init` |
| `not_found` on `section` | `instead_of` with no `apps/products-row.json` in the project | the project is not from the template; fix the row first |
| `not_found` on `id` from `spec_undo` | nothing written since the engine started | nothing to undo |
| `bad_request` on `id` from `spec_undo` | the section was changed another way since that write | read again; undo by writing the old text |

## In the window

The Spec pane follows you while you write (the window goes to it on your `spec_*` calls and shows each section as you save it), and carries the guide strip at its top. It opens with Undo and Start the spec (quiet once the papers exist), then What the registry will ask for (the same checklist, "n of 8 done", each row with Open), then one card per section with its file, a state (Template hint, Saved, Not in the file), Revert and Save; Ctrl+S saves the section the cursor is in. The Instead of card counts to 60. Add a source and Add a borrowed part are forms under their sections; the borrowed form lists only pulled sources. The pane says how many sections are not saved and asks before the page closes with any.

## Gate

Done when `spec_read`'s four registry items are `done`, every write was made with the base just read, and the remaining items are reported to the person by name.

## Hands back

The sections written with their new base, the `[Sn]` and `[Bn]` entries added, and the checklist's state.
