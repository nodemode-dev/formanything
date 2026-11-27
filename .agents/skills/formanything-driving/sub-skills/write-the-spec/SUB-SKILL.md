---
name: write-the-spec
description: "What goes into a project's clean-room papers and why: spec/SPEC.md, the app's behaviour as outcomes each traced to a source, and spec/PROVENANCE.md, the clean-room statement, every public source with when it was read and what it established, and every borrowed part; the tools that write them are spec-step's. Use when the person describes what their app should do, wants an app that does the work another product does, asks what the registry means by a clean-room statement, or is about to submit."
---

# write-the-spec

## Purpose

Keep the record the registry's review asks for while the work is done, not reconstructed at the end. Hands back the two papers, current, with every behaviour traced to a public source or to the person's own words.

## Preconditions

A project exists (`make-a-project`). The spec tools (`formanything_spec_init`, `_cite`, `_write`, `_undo`, `_borrow`) write into the project's folder, so each waits for the person to allow it in the FormAnything window and is refused with no window open (`connect`); say what you are adding before you call them, so the question in the window is no surprise. Reading the papers never waits.

## The two papers

Both live in the project, under `spec/`, and travel with its repository. `formanything_spec_init` makes them from FormAnything's templates; a file already there is kept as it is.

**`spec/SPEC.md`: what the app does, as outcomes.** Each rule is one line saying what the person does and sees: "Opening a tide table shows one chart per day, high and low water marked." It ends with the id of the public source it came from, such as `[S1]`, or with `[our own design]`. Never how another product's screen looks, never its menu wording, never its internals, and no other product is named in this file. Since 0.4.0 the template has one `## ` heading per section: Goal, Non-goals, Who it is for, Features (ground rules, first use and the first area of work as `###` parts) and Open questions. Only Features holds rules that need a source tag; the other sections are prose.

**`spec/PROVENANCE.md`: where each rule came from.** Its Clean-room statement section says: "No other product's source code, binary, help text, artwork or data was opened, copied or used to make this app." Under Sources, one `[Sn]` entry per public source: the title, the address, the kind of source, the date it was read, and what it established. Under Borrowed parts, one `[Bn]` entry per piece of Form family code taken into the app, with its repository, tag, commit and licence. It is the one paper where another product or company may be named, and only to say where a public page came from. If something in the app does not fit the clean-room sentence, the paper says what and why rather than leaving it out.

**The instead-of line is not in either paper.** What the app stands in for is the registry's `alt_of`, kept in `apps/products-row.json` and written with `spec_write` on the section `instead_of` (`spec-step`), at most 60 characters, empty when it stands in for nothing.

The submission's `PROVENANCE.md` is made from this paper (`submit`), and contract clause 10.1 is read against it at review.

## Procedure

1. Read what exists: `formanything_spec_read` with the project's `id` (`./formanything cli spec read [id]`) gives both papers and the provenance entries as data. If there are none, `formanything_spec_init` (`spec init [id]`) makes them.
2. Ask the person what the app is for and who uses it. Their own description is a source: cite it with `kind` "the author's own use" and their words as `address`.
3. For each public source the person names, read it with them, then cite it with `formanything_spec_cite`: `id`, `address`, `kind` (such as "file format standard"), `established` (what it gave, in your own words), and `title` and `read` (YYYY-MM-DD, default today). It is appended as the next `[Sn]`; the answer gives that id.
4. Write the rules it gave into the Features section, each ending with its `[Sn]`: read the section, add your lines to its text, show the whole new text, and write it with `formanything_spec_write` on `features` with the `base` you read, so a line the person saved in the meantime is never lost (`spec-step`). Write the goal, non-goals and who it is for the same way, in the person's own words.
5. Whenever a behaviour is added to the app later, cite its source and add its rule in the same session.
6. Finish with `spec_read`'s `checklist` and `checks`: no source cited but not listed, no feature line without a tag, and the four registry items done.

## What the spec step never does

FormAnything's spec step fetches nothing by itself, and neither does an agent following this pack:

- never open, fetch, quote, trace or copy another product's source, binary, help text, artwork, icon, preset, sample or data;
- never run, install or take apart another vendor's program to map it;
- never put another vendor's product or company name into the app's name, id, identifier, code, commands, tools or interface text. A name may appear only to name a file format or a compatibility, in the README's "instead of" line, in a trademark notice, and in the products row's `alt_of` (clause 10.2).

When the person asks for something on that list, say plainly that the family's clean-room rule forbids it, and offer the public route: the product's published documentation, a format standard, the person's own description of what they do with it.

## Gate

Done when every rule in the Features section of `SPEC.md` ends with an `[Sn]` that `PROVENANCE.md` lists or with `[our own design]`, every entry names a public source a reviewer could find, the clean-room sentence is present, and no other vendor's name appears outside `PROVENANCE.md` and the places clause 10.2 allows.

## Hands back

The two papers, the list of sources added in this session, and any behaviour still without a source.
