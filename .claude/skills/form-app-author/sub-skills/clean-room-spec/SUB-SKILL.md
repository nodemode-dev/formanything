---
name: clean-room-spec
description: Writes an app's clean-room papers, spec/SPEC.md and spec/PROVENANCE.md, from public sources only and before any code, so a Form app that does another product's kind of work is written from what the work is and never from how that product does it. Use when an app is "like" an existing product, when listing sources, when naming the app's own features, and when preparing the submission's PROVENANCE.md.
---

# Clean-room spec

## Purpose

Produce the specification an app is written from, and the record of where every behaviour came from, before the first line of the app's own code. Hands back `spec/` in the app (at least `README.md`, `NAMES.md`, `SPEC.md`, `PROVENANCE.md`) and the clean-room statement the submission carries.

The papers exist because the registry's review asks for a believable clean-room statement (contract 10.1, POLICY "standards the owners review"), and a statement written while the work is done is believable; one reconstructed at submission time is not.

## Preconditions

An app folder (`sub-skills/start-an-app/SUB-SKILL.md`) and an idea that is one kind of work. No code of the app's own yet; if code exists, write the papers now and bring the code in line with them.

## What may be opened, and what may not

| May be read, in a browser, and cited | Never opened, fetched, run, quoted or copied |
| --- | --- |
| Public manual and documentation pages on the web | The product's source code, open or closed |
| Published file format specifications and standards | Its binaries, installers or their unpacked contents |
| Public reviews, tutorials, videos and forum threads | Help text, manuals or tooltips that ship inside the product |
| Tables of contents of published books | Its artwork, icons, screenshots traced, presets, samples, templates |
| The author's own use of a product they own, as outcomes observed | Its data files, libraries or catalogues |
| | Decompiled or disassembled anything |

Read to learn what a person can do and what they see. Write it down in your own words, as an outcome. Never paste a sentence, a table, a list of names or a picture from a source; a fact (a file format's line types, a unit of length) is restated, not copied. When a source is unclear, say less rather than look closer at the product.

Code from elsewhere is a separate question, answered by the licence law (`sub-skills/licences-and-notice/SUB-SKILL.md`): an Apache-2.0 app takes code only from permissive sources, credited, and never from a product it is an alternative to.

## Naming

- The app's names (id, display name, identifier, project extensions) are its own and not close to another product's (contract 10.3).
- No other vendor's product or company name in code, identifiers, commands, MCP tools or interface text (10.2). Other products are named only in `spec/PROVENANCE.md`, to say where a page came from, in the README's "instead of" line, in a trademark notice, and in the products row's `alt_of`.
- Give every feature, tool and panel the app's own name in `spec/NAMES.md`, chosen as a plain generic word where one exists. Every other file, the code and the interface use those names and no others. A feature known by another product's coined name gets a plain description instead.

## Procedure

1. **Make the folder.** In the app: `spec/README.md` (what the folder is, the reading order, the rule below), `spec/NAMES.md`, `spec/SPEC.md`, `spec/PROVENANCE.md`. Start the last three from `assets/NAMES.template.md`, `assets/SPEC.template.md` and `assets/PROVENANCE.template.md`. Add a file per file format or model the app needs in depth, each in its own file beside `SPEC.md`.
2. **Read and record together.** Each time a public page teaches something, add it to `PROVENANCE.md` at once: id `[S1]`, title with revision or date, address, kind, the date read, and what it established. Never cite a source not in the list; never list one you did not read.
3. **Write the ground rules** (section 0 of `SPEC.md`): what a document is, units and conventions, the one command catalogue, what the person sees while the engine works. These decide the engine's document (`sub-skills/engine-and-commands/SUB-SKILL.md`).
4. **Write each feature area** in four parts: what the person sees, the rules, the edge cases, the commands. Every rule line ends with its source ids or `[our own design]`. Write outcomes a person can observe ("the part lands on the ground when nothing is near"), never mechanisms of another program.
5. **Plan the catalogue in the command tables.** Each row is an id `area.verb`, how the window reaches it, and whether it only reads. This table becomes the commands of the engine, one by one.
6. **Mark what is later.** A `Later` section lists what 0.x deliberately leaves out, so a reviewer sees it was chosen, not missed.
7. **Commit the papers before the code** that implements them, each file in its own commit. From then on, when the code and `spec/` differ, change one of them by hand in its own commit.

## Before building on the papers

- **Check the specification against itself.** Read it once only to find rules that contradict each other: the same key doing two jobs, two commands owning one outcome, a unit given two ways. Resolve each in the paper, by hand, before any code rests on it. Reason: a contradiction found after the build costs a rebuilt feature and a corrected paper; found before, it costs a sentence.
- **Mark a source you could not read whole.** A page too long to read through, or one that came back summarised, is recorded in `PROVENANCE.md` as partly read, with which sections were not seen. Every rule that rests on it carries `[provisional]` until a fuller reading settles it. Reason: a summary drops exactly the details a rule needs, and a later reader must be able to tell a settled rule from a guess.
- **Keep the papers true after the build.** When the built app differs from a table (a command that is undoable when the paper says it is not, a view that needs the window), change the paper in its own commit the same day. Reason: a reviewer reads the paper as what the app does, and a paper that is wrong in small ways is not believed in large ones.

## The submission's PROVENANCE.md

The registry's submission folder carries its own `PROVENANCE.md` (`sub-skills/registry-and-release/SUB-SKILL.md`): the public sources (from `spec/PROVENANCE.md`, or a pointer to it at the submitted commit), the third-party code as listed in `NOTICE.md` with licences, and the sentence "No other product's source code, binary, help text, artwork or data was opened, copied or used to make this app." If anything in the app came from a source that does not fit that sentence, say what and why rather than leave it out.

## Gate

Done when `spec/` exists in the app and is committed before the code it describes; every rule line in `SPEC.md` carries a source id that exists in `PROVENANCE.md` or `[our own design]`; every `PROVENANCE.md` entry has an address, a kind, a date read and what it established; `NAMES.md` covers every feature name used; and a search of the code, identifiers and interface strings finds no other vendor's product or company name.

## Hands back

The `spec/` files and their commits, the count of sources, and the draft of the submission's clean-room statement.

## Owned resources

- `assets/NAMES.template.md`: the names skeleton, copied to `spec/NAMES.md`.
- `assets/SPEC.template.md`: the specification skeleton, copied to `spec/SPEC.md`.
- `assets/PROVENANCE.template.md`: the provenance skeleton, copied to `spec/PROVENANCE.md`.
