---
name: licences-and-notice
description: Applies the Form family's licence law to an app, which licences may be used and how, writes the NOTICE.md row every dependency, font, asset and data source needs before it lands, keeps the app's own licence named the same everywhere, and handles third-party marks. Use when adding a dependency, fetching data or a library at first run, adding fonts or art, choosing a licence other than Apache-2.0, or when clauses 8.x or registry check 5 fail.
---

# Licences and NOTICE.md

## Purpose

Make sure everything the app ships may be shipped, is credited where the family looks for credit, and that the app's own licence reads the same in every file. Hands back the `NOTICE.md` rows added, the licence checks passing, and any question the owners must decide named plainly.

## Preconditions

None: load this alone for a narrow question. Before adding a dependency, have its exact version and its licence as its own package metadata or licence file states it.

## The law

For everything a distributed build carries (contract section 8):

| Licence | Use |
| --- | --- |
| MIT, BSD, ISC, Apache-2.0, zlib and the like | Anywhere. |
| OFL-1.1 | Fonts. |
| MPL-2.0 | Files used unedited: no patch, no vendored edited copy. |
| LGPL | Only as a separate, replaceable library that is not patched. |
| GPL, AGPL | Never in a distributed build. A tool only run at build time, or a program the person installs themselves, is not distributed (PyInstaller, GPL with its bootloader exception, freezes the engine and is listed as a build tool). |

Where a capability exists only under a licence that is not allowed, it is written clean room from a functional spec (`sub-skills/clean-room-spec/SUB-SKILL.md`), never adapted.

An Apache-2.0 app copies code only from Apache-2.0 or more permissive sources and credits each (8.7). In the Form family that means FormCAD, FormVis, FormSculpt, FormDeck, form.ext-registry, and form.ext's `contract/`, `sdk/` and `templates/` folders; never form.ext's other folders, formsubstrate, formslot, formMCP, formskills, formportal, formcompiler or formadaptor, which are GPL-3.0-only, and never FormAnything outside its `kit/`.

## Adding a dependency

1. Read its licence from the package itself. Choose an exact version, preferably one a family app already pins.
2. Write its `NOTICE.md` row first, in the table for where it is used: the work and its version, its licence (with copyright where the licence asks for it), and where it is used. The template's `NOTICE.md` has a table for the window, one for the engine, one for the desktop shell, and one for what was adapted from the Form family.
3. Pin it: `frontend/package.json` with an exact version (no `^` or `~`) and the regenerated `package-lock.json` (4.10, 4.11); `backend/requirements.txt` with `==` (4.11); `src-tauri/Cargo.toml` with the version and `Cargo.lock` committed. A dependency whose name contains `icon` is refused in the window (4.10).
4. Run `formapp.py validate`: 8.3 wants a table with a licence column, 8.4 every direct dependency named, 8.5 no shipped npm package offered only under GPL or AGPL. The registry's check 5 repeats these and reports a shipped package under GPL, AGPL, LGPL or a similar licence to the owners.
5. Remove the row in the commit that removes the dependency.

## Data, assets and fonts

- **Fonts** ship under OFL-1.1, one row each. The template ships its interface and monospace fonts through their font packages, each with its row.
- **Icons and art** are the app's own: hand-written inline SVG in `frontend/src/ui/icons.ts`, and the app icon in `src-tauri/icons` from art the author owns. Never borrowed, never traced from another product.
- **Data the app fetches** (a parts library, a model, a dictionary) is fetched on first run only with the person's consent, from a public source whose licence allows it, and credited: title, source, licence (for example CC BY with its attribution) in `NOTICE.md`, and what is fetched, from where and when in the README's Network section and the submission's README. An app that needs a large public library asks first, fetches it on the person's say, and names the library's own site as the source. Nothing fetched is committed to the repository.
- **Data bundled** in the app is the author's own or under a licence above, with a row.

## The app's own licence

- `formapp.py new` writes Apache-2.0, the family's default, unless `--licence` names another SPDX id. It carries the full text of the eight on the registry's list (Apache-2.0, MIT, BSD-2-Clause, BSD-3-Clause, ISC, MPL-2.0, GPL-3.0-only, GPL-3.0-or-later) and writes the chosen licence into `LICENSE` and every place the app names it (the README's badge and Licensing section, `NOTICE.md`, `CONTRIBUTING.md`, `CLAUDE.md`, the packs, `frontend/package.json`, the crate, the entry and the products row). It also writes `LICENSES/Apache-2.0.txt`, because the dock module and every file taken from the template stay Apache-2.0 whatever the app's licence (8.9).
- A licence outside the eight is allowed and never refused: `new` writes `LICENSE` as a placeholder whose first line is `LICENSE PLACEHOLDER`, and clause 8.1 fails on it until the whole file is replaced with the licence's full text from its steward. An unlisted licence is marked for the owners' decision at review.
- `LICENSE` at the root is a licence text the checker recognises (8.1), and the licence is named the same in `frontend/package.json` (`license`), `src-tauri/tauri.conf.json` (`bundle.license`, when set), `apps/[id].json` (`catalog.licence`) and `apps/products-row.json` (`licence`) (8.2); `license` of `[package]` in `src-tauri/Cargo.toml` names the same, when set (8.8).
- Another open-source licence on the registry's `registry/licences.json` may be chosen; the owners weigh it at review. Change `LICENSE` and every site of 8.2 in one commit. A copyleft app cannot take code from the family's Apache-2.0 apps into itself nor give code to them, and the template's own code stays Apache-2.0 with its attribution to NodeAgentc, Inc. whatever the app declares (registry POLICY, Licences).
- `NOTICE.md`'s "Adapted from the Form family" table credits FormCAD, FormVis and the dock module. Keep it: it is the attribution the Apache licence requires.

## Third-party marks

Another product or company is named only where the law allows (contract 10.2): to name a file format or compatibility, in the README's one "instead of" line, in `spec/PROVENANCE.md`, in `apps/products-row.json`'s `alt_of`, and in a trademark notice, one sentence: "[Mark] is a trademark of [owner], which does not sponsor, authorise or endorse [Name]." Never in the app's names, code, identifiers, commands, MCP tools, skill packs or interface text.

## Gate

Done when every direct dependency and every font, asset and fetched data source has its `NOTICE.md` row, every pin is exact and every lock file committed, the licence is named the same at every 8.2 site, and `formapp.py validate` reports no 8.x line.

## Hands back

The rows added, the licences involved, the validate result, and any choice left for the owners (a non-default licence, a dependency the law limits).
