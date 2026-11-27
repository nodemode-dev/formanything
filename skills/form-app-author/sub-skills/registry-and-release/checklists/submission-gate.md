# Submission gate

Run before opening the registry pull request. Each line names the command or file that proves it; a line that cannot be marked is fixed in the app first, or reported.

## The app at the commit

- [ ] The commit is pushed to the app's public repository, and `submission.json`'s `commit` is its full 40-character hash
- [ ] `python3 -I kit/tools/formapp.py validate [app]` exits 0; every SHOULD not held is in the submission README's Contract section with its reason
- [ ] `./[id] agents check`, the engine's `--selfcheck`, `npm run typecheck` and `npm run build` exit 0 at that commit
- [ ] The version is `x.yy.z` with no suffix, the same at every site of contract section 7, with a `## x.yy.z` section in `CHANGELOG.md`
- [ ] `src-tauri/icons` holds the app's own icons, from art the author owns
- [ ] `spec/` is committed, and `NOTICE.md` names every direct dependency, font, asset and fetched data source

## The proposed files

- [ ] `python3 -I kit/tools/formapp.py entry [app]` prints the entry with `repository` `nodemode-dev/[repo]`, `release` `draft`, `catalog.state` `prelaunch`
- [ ] `apps/products-row.json` has `status` `in-development`, and its `id`, `kind`, `identifier`, `licence` and `project_extensions` equal the entry's `catalog`
- [ ] `notes_for_owner` says what the owners must know before the first build

## The folder

- [ ] `submissions/[id]/` holds `submission.json`, `README.md`, `PROVENANCE.md`, `CHANGELOG.md` and the screenshot, and nothing else
- [ ] `submission.json` has every field of the schema and no other; its id, name, kind, summary, licence, identifier, platforms, project extensions and version agree with the app at the commit
- [ ] `origin` names the original repository, its author and login, and `fork` `nodemode-dev/[repo]`
- [ ] The README has what the app does, the screenshot, Network, First run, Contract and Licence sections
- [ ] `PROVENANCE.md` lists the public sources, the third-party code with licences, and the clean-room sentence
- [ ] No other vendor's product or company name anywhere but `alt_of`, the provenance sources and a trademark line

## The checks

- [ ] `python3 tools/check.py --formcompiler ../formcompiler --formadaptor ../formadaptor --formportal ../formportal submissions/[id]` exits 0 with all eight checks passed, none NOT RUN
- [ ] The report is pasted into the pull request description, with the pull request template filled in
