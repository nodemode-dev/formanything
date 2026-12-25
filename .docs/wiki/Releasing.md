# Releasing

A release is a version a maintainer chooses; nothing in FormAnything's engine, window or agents can start one, and FormAnything builds nothing for release in its own repository. formcompiler (nodemode-dev/formcompiler) builds and signs it from its registry entry for FormAnything, and a private publishing pipeline puts the published files on the download store and in the catalogue that FormPortal and https://formai.tools/download/ read. `docs/RELEASE.md` is the full description; this page is the short form. The branch rules are in `.docs/BRANCHING.md`.

## The release flow

1. **The work.** Commits on a working branch (any name but `main`, `compile_v*` and `gh-pages`), one coherent change per commit, with no attribution line: nodemode-ai's own work as nodemode-ai; a contributor's, a chat's or agent's work for one included, under the contributor's own name and GitHub email, never re-authored, re-signed, squashed or rebased.
2. **The release commit.** Last on the branch: `chore(release): version x.y.z (x.y.z)`. It moves every version site at once (below) and writes the version's `CHANGELOG.md` section.
3. **The pull request.** The maintainer's `fpush` signs the maintainer's own commits, pushes and opens the pull request into `main` with the PR text (title, then Summary, Commits, Version, Checks). `ci.yml` runs.
4. **The merge.** With a merge commit, never squashed or rebase-merged, once the checks pass on an up to date branch and a maintainer approved it.
5. **The build.** The maintainer runs `formai-build`, picks FormAnything, confirms and types `BUILD`. Only then does it create `compile_vx.y.z` at main's head, or move it there, and start formcompiler's release workflow. Nobody creates or pushes a `compile_v*` branch by hand.
6. **The gate and the builds.** formcompiler reads the version from `src-tauri/tauri.conf.json`, requires it above the highest release and `ci.yml` green on the commit, then runs `./formanything install --lite`, `install-desktop` and `desktop build` on macOS (Apple silicon and Intel), Linux x64 and Windows x64, plus the experimental android extra, `setup/build_android "$FORMCOMPILER_VERSION"` (see [[Android]]). A failed experimental extra does not block the desktop release.
7. **The draft and the publish.** The build leaves a draft release `vx.y.z` on this repository, tagged at the built commit, with the installers, SHA256SUMS.txt, the form-app.json card and a zip of the skill packs. The maintainer reads it and publishes it as the latest release.
8. **After the publish.** `fship` writes the release text from the notes when it has none, waits for the catalogue's feed, merges the catalogue pull request, and checks that the files are served where the catalogue says. `fship --check` only reports.

formcompiler holds the Apple and Windows signing identities and the Android release key (`FORMAI_ANDROID_*`); none of them are in this repository.

## Version sites

The v0.13.0 release commit (`git show --stat 9d72993`) changed these, and every release changes the same set:

| File | What changes |
| --- | --- |
| `src-tauri/tauri.conf.json` | the desktop version, the one formcompiler and the Android build read |
| `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock` | the shell crate (CI's `cargo check --locked` refuses a lock that disagrees) |
| `frontend/package.json`, `frontend/package-lock.json` | the window package (two fields in the lock) |
| `frontend/src/version.ts` | the version the window shows |
| `backend/app/__init__.py` | the version the engine reports |
| `backend/HASHOUT_LOG.md`, `frontend/HASHOUT_LOG.md`, `setup/HASHOUT_LOG.md`, `src-tauri/HASHOUT_LOG.md` | the "Current build version" line |
| `README.md`, `AGENTS.md`, `CLAUDE.md`, `SECURITY.md` | the documents that name the current version |
| `skills/` and its mirrors `.claude/skills/` and `.agents/skills/` (the three packs' `SKILL.md` and the driving pack's connect sub-skill) | `pack-version` and the descriptions that name the version |
| `CHANGELOG.md` | the version's section, `## vx.y.z · date`, with New, Changed and Fixed written for the people who use the app |

## Checks before the release commit

From a clean checkout, as `ci.yml` checks:

```sh
(cd frontend && npm ci && npm run typecheck && npm run build)
python -m compileall -q backend/app backend/formanything_engine.py setup/agents.py
python backend/formanything_engine.py --selfcheck
python3 -I kit/tools/kit_hashes.py --check
python3 -I kit/tools/formapp.py validate .
./formanything agents check
(cd src-tauri && cargo check --locked)
./formanything doctor
```

## The release notes

One file per release, written by the family's release notes rules: no title line, the headings New, Improved, Changed, Fixed, Removed, Known issues and Under the hood in that order, one change per bullet in the user's words, no tables, emoji or long dashes. The maintainer's `fnotes` reads the file and refuses one that breaks the rules.

## Related

[[Development-Workflow]] · [[Desktop-Shell]] · [[Android]]
