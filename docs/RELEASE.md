# How a release of FormAnything is made

A release is a version that a maintainer chooses, and only a maintainer makes one. No push from a contributor starts a release, and nothing in FormAnything's engine, window or agents can start one. This page is the path every app in the Form family follows, written for FormAnything: the release commit, the pull request, the build, the draft, the publish and what comes after it.

## Contents

- [The path at a glance](#the-path-at-a-glance)
- [The release commit](#the-release-commit)
- [The pull request](#the-pull-request)
- [The build](#the-build)
- [The draft and the publish](#the-draft-and-the-publish)
- [After the publish](#after-the-publish)
- [The release notes](#the-release-notes)
- [Rules that never change](#rules-that-never-change)

## The path at a glance

| Step | Who | What happens |
| --- | --- | --- |
| 1 | the change's author | the work is committed on a working branch, one coherent change per commit, the release commit last |
| 2 | a maintainer | the branch is pushed with signed commits and a pull request opens into `main` |
| 3 | GitHub | the pull request's checks run (`ci.yml`) |
| 4 | a maintainer | the pull request is merged with a merge commit |
| 5 | a maintainer | `formai-build` offers the app and, after a typed confirmation, starts the build |
| 6 | formcompiler | the app is built for each platform its registry entry lists, and a draft release is made |
| 7 | a maintainer | the draft is read, then published on GitHub as the latest release |
| 8 | a maintainer | `fship` finishes what comes after the publish |

The pull request comes first and the build second: the build reads the version it finds on `main`, so a version that is not merged cannot be built.

## The release commit

The release commit is the last commit on the branch. Its subject is `chore(release): version x.y.z (x.y.z)`. It changes nothing but the version and the words about it, and it moves every version site in one commit, because the build reads one of them and the others must not disagree with it.

The version is written `x.y.z`: one digit, then 0 to 99, then one digit, with dots, never underscores or hyphens. A patch is for fixes, a minor for new features, a major for a milestone or a breaking change.

The version sites are:

| Site | What is there |
| --- | --- |
| `frontend/src/version.ts` | the version the window shows |
| `frontend/package.json` | the window package's version |
| `backend/app/__init__.py` | the version the engine reports |
| `src-tauri/tauri.conf.json` | the desktop app's version, and the one formcompiler reads |
| `src-tauri/Cargo.toml` | the desktop shell's crate version |

Two lock files repeat it and move with it: `frontend/package-lock.json` (its top `version` and the root package's) and `src-tauri/Cargo.lock` (the `formanything` package), since `cargo check --locked` refuses a lock that disagrees with `Cargo.toml`. So do the "Current build version" lines at the top of `backend/`, `frontend/`, `setup/` and `src-tauri/HASHOUT_LOG.md`.

Beside them the release commit writes the section of `CHANGELOG.md` for the version, and brings every document that names the current version up to it: the README's "What works in" heading and status note, the first paragraph of `docs/MANUAL.md`, `AGENTS.md`, `CLAUDE.md`, `SECURITY.md`, `CONTRIBUTING.md` and the `pack-version` of the skill packs and the descriptions that name the version. Where the packs or the tool list changed, `./formanything agents sync` is run and what it writes is committed before the release commit, as its own commit.

Before the release commit the whole tree is checked as `ci.yml` checks it, from a clean checkout:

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

CI also runs `bash -n` on every shell script and requires each to be executable in git.

`formapp.py validate .` must report no MUST clause failed, because FormAnything keeps its own contract. The working tree is clean.

## The pull request

- The branch is a working branch with any name except `main`, `compile_v*` and `gh-pages`. A release branch usually carries its version, for example `feat/close-0.5.0`.
- nodemode-ai's own work is committed as `nodemode-ai <mackin@nodemode.ai>`. A contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email, and those commits reach `main` as they were made. No commit carries an attribution line.
- The maintainer's own commits are signed when the branch is pushed. A contributor cannot sign for them, and an agent never signs or pushes.
- The pull request text is a file written from the real commits, with the title as its first line and these four headings.
- `main` accepts changes only through a pull request. It merges when the checks pass on an up to date branch and a maintainer has approved it after its last push.
- **A pull request is merged with a merge commit.** Never squash and never rebase-merge: a squash removes each commit and its signature from the history, and a rebase-merge drops the signatures. If `main` moved while the branch was waiting, `main` is merged into the branch and any conflict resolved before the push, not after.
- A change that needs no new version, such as a line of the README, is its own small pull request and needs no build.

The pull request text looks like this:

```markdown
# type(scope): what changed, in plain words (x.y.z)

## Summary
## Commits
## Version
## Checks
```

Summary is two to six bullets of what a person or a developer gets. Commits is one line per commit, oldest first and the release commit last, with no commit hashes, since signing at the push gives every commit a new one. The file is kept outside the repository and handed over beside the work: its first line is the title after `# `, as the maintainer's `fpush` reads it. Version names which sites were bumped. Checks says what was run and what it showed, then a line that begins "Not run:" with what was not. The text says only what the change is, not how to merge it or what comes next, and has no emoji and no long dash.

## The build

After the pull request has merged, the maintainer runs `formai-build` from any folder. It never runs on its own and nothing else starts a build.

1. It reads formcompiler's own gate fresh, so its choices match the gate: the version on `main`, whether it is already released, already drafted or already built, and whether the checks passed.
2. It lists the apps it can build now, each with the version on `main`, the branch `compile_vx.y.z` and what will happen to that branch, and a note where an earlier run of the same commit failed.
3. The maintainer picks the app by its number and confirms it, then types `BUILD`.
4. Only then does it create `compile_vx.y.z` at the latest `main` commit, or move it there by fast-forward, and start the release workflow.

A `compile_v*` branch is made only by this tool. Nobody creates, moves or pushes one by hand and nobody starts the release workflow by hand.

formcompiler builds FormAnything from its registry entry, `apps/formanything.json`, which this repository proposes and formcompiler holds. It reads the version from `src-tauri/tauri.conf.json`, requires the version to be above the highest already released, requires the check workflow `ci.yml` to have passed on the commit, runs the launcher's own steps (`./formanything install --lite`, `install-desktop` and `desktop build`) on each listed platform, and collects the installers, the checksums, a `form-app.json` card and a zip of the skill packs in `skills/`. FormAnything's entry leaves the release as a draft, so the build ends with a draft release for a maintainer to publish, and the approval is that publish.

Which platforms the build covers is the entry's list. The Linux build needs the WebKitGTK 4.1 development files, and every desktop build needs the app's icons in `src-tauri/icons/`; `./formanything doctor` says what is missing on a computer.

## The draft and the publish

The build leaves a draft release on the repository with the tag `vx.y.z` already at the built commit. The maintainer reads it before it goes out:

- the title and tag carry the version that was meant;
- every installer for each platform is there, with `SHA256SUMS.txt`;
- the text under "What's new" reads correctly (see below);
- the files have the sizes that make sense for an app of this kind.

Then the maintainer publishes the draft on GitHub and marks it the latest release. That click is the release; nothing publishes without it.

## After the publish

`fship` is the one command for everything after the publish. It can be run at any moment and as often as needed, because each time it works out from GitHub and the catalogue where things stand and does only what is still missing. It keeps no file of its own.

- It writes the release's text from the maintainer's release notes file, when the release has no text of its own.
- It waits for the catalogue's feed to include the new release, and starts a feed only when a release was published, or its text changed, after the last feed began.
- It merges the pull request that records the release in the catalogue, with a merge commit, when that pull request changes nothing else.
- It checks that the files are served from where the catalogue says, and does what is needed when they are not, asking the maintainer's own confirmation before it applies anything.
- It prints one table of every app and one sentence saying what, if anything, is left.

`fship --check` changes nothing and says where things stand. `fship` does not write the notes and does not publish the release.

## The release notes

A release's text is written by the rules of the family's release notes guide, from the changes since the last version a person could download, not only the last version number. If versions between the two were never published, the first sentence says that this release carries them.

- The text has no title line. It may begin with one sentence, then uses these headings in this order and leaves out an empty one: `### New`, `### Improved`, `### Changed`, `### Fixed`, `### Removed`, `### Known issues`, `### Under the hood`.
- One change per bullet, in the words of the person using the app, saying what happens now and, for a fix, what happened before. Three to twelve bullets is usual; a small release says so and stays small.
- Every claim is in the range of changes. Nothing is said to be tested or measured unless the repository says so for this version.
- Nothing from a private repository, and no internal names of machines, people, tokens, buckets or projects.
- Plain markdown: headings, bullets and backticks. No tables, pictures, HTML, emoji or long dashes. The table of files and the "needs" line are made by the maintainer's tool from the files that are really on the release, so the text never writes them.

The notes are one file per release, named with the repository's exact name, `formai_notes/formanything_v0.7.0.md` for example, and handed over in a zip named `formai_release_notes_v[NN].zip`; the maintainer's `fnotes` reads it, makes the tables of files from what is really on the release and refuses a file that breaks these rules. FormAnything has never been published, so the notes of its first release start by saying that they carry every version from 0.1.0 up to that one.

When a release has no section of its own in `CHANGELOG.md`, the draft's text is one line naming the commit. The changelog entry for a version is therefore written in the release commit, in the same plain words.

## Rules that never change

- One identity on every commit of nodemode-ai's own work, everyone else's own identity on theirs, and no `Co-Authored-By`, `Claude-Session` or "Generated with" line in a commit or a pull request.
- Another person's commits are never rewritten, re-authored, re-signed, rebased or squashed.
- Merge commits only. No squash, no rebase-merge, no force push.
- No agent and no contributor creates or pushes a `compile_v*` branch, publishes a release, or starts the release workflow.
- Every time written in a commit, a pull request or a note is US Eastern time, labelled EST or EDT, never UTC.
- Nothing is handed over with its checks unrun unless the pull request text says so in plain words under "Not run".
- A release's text never says that something was run, measured or checked unless that was done for that version.
