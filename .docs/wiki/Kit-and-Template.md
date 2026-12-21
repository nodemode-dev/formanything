# Kit and template

`kit/` is the Form App Contract, version 1, with the tools that check it and the template every new app is copied from. FormAnything runs its checker on the open project, New copies its template, and formanything-registry vendors the whole folder unchanged and checks it against `kit/kit.sha256`. The kit is Apache-2.0 (its own `kit/LICENSE`) inside a repository that is GPL-3.0-only, so anything in it may be copied into an app under that app's own licence. `kit/README.md` is the kit's own full description.

## Layout

| Path | What lives there |
| --- | --- |
| `kit/CONTRACT.md` | the contract: twelve sections of numbered clauses, each MUST or SHOULD, each saying how it is checked |
| `kit/tools/formapp.py` | the checker and the maker: `validate` (with `--json` and `--explain <clause>`), `entry`, `stacks`, `new`, `--version`. Python standard library only; it reads files and never runs anything from the folder it checks |
| `kit/tools/kit_hashes.py` | writes and checks `kit/kit.sha256` |
| `kit/template/` | FormStarter, the smallest real Form app: a vanilla TypeScript and Vite window with the shell, palette and agent dock, a FastAPI engine with one document and an MCP server, a Tauri 2 shell, the launcher, skill packs and its registry entry |
| `kit/template/TEMPLATE.json` | the rename map: the tokens in the order they are replaced, what is copied byte for byte, what is never copied, and the licence block |
| `kit/stacks/` | the four starter kits: `python` (the template itself), `go`, `rust` and `web`. Each holds `STACK.json` and only the files that differ from the template; `kit/stacks/README.md` gives the rules |
| `kit/family.json` | the family's apps as the kit knows them: id, name, hue and default ports, so `new` refuses a taken id, hue or port |
| `kit/fixes.json` | the starter's faults fixed since apps were made from it, each with a probe that tells from an app's files that the fix is absent |
| `kit/licences/` | the standard texts `new` writes for a licence other than Apache-2.0, the placeholder for an unlisted one, and `LICENCES.json` with the registry's eight |
| `kit/schema/` | the JSON schemas of a submission's submission.json, the products row, the contract report, `TEMPLATE.json` and `STACK.json` |
| `backend/app/services/kit_tool.py` | how the engine runs the kit's tool: as a separate Python on a computer, inside the engine with `runpy` on Android |
| `backend/app/services/kit_fixes.py`, `backend/app/features/kit_fixes.py` | the fixes count the guide shows and the `formanything_kit_fixes` tool |

## How it works

New calls `formapp.py new <dest> --id ... --name ...` with the person's choices. It copies the template into an empty folder with the chosen starter kit's files laid over it (`--stack`, python by default), replaces every token of the rename map in text and in names, writes the chosen licence, and picks free ports from 6300 and 8300 when none are given. The summary is escaped for each file's own language, so an apostrophe or a quote in it is fine. `setup/stack.json` in the new app names its kit, and the checker reads the engine's clauses by it. It installs and builds nothing; the new app's next step is its own installer.

Check calls `formapp.py validate <app> --json` and keeps the report in the data folder. It exits 1 when a MUST clause fails. The report lists every MUST failure, every SHOULD that did not hold, what is left to the owners, and the licence it read. FormAnything keeps every MUST clause of its own contract, which CI checks with `python3 -I kit/tools/formapp.py validate .`.

## The contract

1. Every file in `kit/` is listed in `kit/kit.sha256`. A change to any of them rewrites it in the same commit with `python3 -I kit/tools/kit_hashes.py --write`; `--check`, which CI runs, fails on a mismatch. The registry checks its vendored copy against the same file.
2. The checker reads files only and uses the standard library only, so it runs the same inside the registry, in FormAnything's engine and on Android.
3. The clause text lives only in `kit/CONTRACT.md`; `--explain` reads it from there, never from a second copy.
4. A fix to the template that already-made apps lack gets an entry in `kit/fixes.json` with a probe, so the guide can offer it.
5. The template's files an app takes, above all the agent dock, stay Apache-2.0 whatever the app's own licence is.
6. The reasoning behind each clause is in `kit/HASHOUT_LOG.md`, newest first.

## Gotchas

- An unlisted licence is never refused by `new`: the app gets a placeholder `LICENSE` and clause 8.1 fails until the full text replaces it.
- `new` refuses the template's own id, name or identifier, and stops before writing anything if it meets a symbolic link.

## Related

[[Architecture]] · [[Engine]] · [[Manual-The-Steps]]
