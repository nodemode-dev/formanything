---
name: write-the-spec
description: "Writing a project's clean-room papers through FormAnything's spec operation: spec/SPEC.md, the app's behaviour as outcomes, and spec/PROVENANCE.md, every public source with when it was read and what it established. Use when the person describes what their app should do, wants an app that does the work another product does, asks what the registry means by a clean-room statement, or is about to submit."
---

# write-the-spec

## Purpose

Keep the record the registry's review asks for while the work is done, not reconstructed at the end. Hands back the two papers, current, with every behaviour traced to a public source or to the person's own words.

## Preconditions

A project exists (`make-a-project`). Writing the papers is a write and waits for the person's approval; reading them does not.

## The two papers

Both live in the project, under `spec/`, and travel with its repository.

**`spec/SPEC.md`: what the app does, as outcomes.** Each behaviour is written as what the person sees and gets: "Opening a tide table shows one chart per day, high and low water marked." Never how another product's screen looks, never its menu wording, never its internals. Group by the app's areas of work; give each behaviour a short heading the code and the changelog can refer to.

**`spec/PROVENANCE.md`: where each behaviour came from.** One row per public source:

| Source | Read on | What it established |
| --- | --- | --- |
| a published manual, file-format description, standard, review, video, or the person's own use of a product | the date | the behaviours or format facts it gave, by their heading in `SPEC.md` |

It ends with the third-party code the app uses (the rows of its `NOTICE.md`, with licences) and this sentence, or one that says the same: "No other product's source code, binary, help text, artwork or data was opened, copied or used to make this app." If something does not fit that sentence, the paper says what and why rather than leaving it out.

The submission's `PROVENANCE.md` is made from this paper (`submit`), and contract clause 10.1 is read against it at review.

## Procedure

1. Read what exists: the spec operation's read action for the project (or read `spec/SPEC.md` and `spec/PROVENANCE.md` as project files). Never overwrite the person's words without showing them the change.
2. Ask the person what the app is for and who uses it. Their own description is a source: record it as "the author's own use" or "the author's description, [date]".
3. For each public source the person names, read it with them, write the behaviours it gives into `SPEC.md` in your own words, and add its row to `PROVENANCE.md` in the same change.
4. Write both through the spec operation's write action, so the window's Spec pane shows the same papers. Argument names come from `references/tools.md`.
5. Whenever a new behaviour is added to the app later, add it to `SPEC.md` and its source to `PROVENANCE.md` in the same session.

Arriving in 0.3.0: `formanything_spec` and its read and write actions land in this version. Until then, write the two files directly in the project's folder with the same content; they are plain Markdown.

## What the spec step never does

FormAnything's spec step fetches nothing by itself, and neither does an agent following this pack:

- never open, fetch, quote, trace or copy another product's source, binary, help text, artwork, icon, preset, sample or data;
- never run, install or take apart another vendor's program to map it;
- never put another vendor's product or company name into the app's name, id, identifier, code, commands, tools or interface text. A name may appear only to name a file format or a compatibility, in the README's "instead of" line, in a trademark notice, and in the products row's `alt_of` (clause 10.2).

When the person asks for something on that list, say plainly that the family's clean-room rule forbids it, and offer the public route: the product's published documentation, a format standard, the person's own description of what they do with it.

## Gate

Done when every behaviour in `SPEC.md` has at least one row in `PROVENANCE.md`, every row names a public source a reviewer could find, the closing sentence is present, and no other vendor's name appears outside the places clause 10.2 allows.

## Hands back

The two papers, the list of sources added in this session, and any behaviour still without a source.
