# Pack gate

Run before committing a change to any pack in an app's `skills/`. Each line is checked by reading or by the command named; mark it or report it as a remaining problem.

## Format, checked by `./[id] agents check`

- [ ] The pack folder holds a `SKILL.md` whose front matter starts the file between two `---` lines
- [ ] `name` equals the folder name, at most 64 characters, lower-case letters, digits and hyphens, without the reserved words of the agent platforms
- [ ] `description` is present and at most 1024 characters
- [ ] No tag-shaped text (a word in angle brackets) in the front matter; placeholders use square brackets
- [ ] At most 200 files and under 30 MB in the pack; no archive file
- [ ] No U+2014, no U+2013 and no pictograph in any file of the pack
- [ ] `SKILL.md` is under 500 lines

## Shape

- [ ] `SKILL.md` routes with a table to `sub-skills/[name]/SUB-SKILL.md`; every sub-skill folder appears in a row
- [ ] Every `SUB-SKILL.md` has its own front matter with `name` (the folder) and `description`
- [ ] Long material sits in `references/`; any reference of 100 lines or more starts with a contents list
- [ ] Every file in the pack is named from some body, with what it holds and when to open it
- [ ] No `README.md` inside the pack
- [ ] Scripts use the standard library only, say their usage at the top, and exit 0, 1 or 2 as their usage says

## Truth

- [ ] Every command, path, port and tool name in the pack was read from the tree or the live server, not remembered
- [ ] The driving pack's generated reference (`references/command-catalogue.md`) was written by `agents sync`, not by hand
- [ ] The description says what the pack does, when to use it, and which sibling pack takes the near misses
- [ ] No other vendor's product or company name in the pack

## After the change

- [ ] `./[id] agents sync` run, and the manifest, the reference and both mirrors committed with the pack
- [ ] `./[id] agents check` exits 0
- [ ] `formapp.py validate` has no 6.8 to 6.13 line and no 9.x line
