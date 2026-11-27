---
name: registry-and-release
description: Takes a finished Form app through formanything-registry to a family release, covering the proposed apps/[id].json entry and products row, the submissions/[id] folder, the registry's eight checks, the owners' review and candidate build, the fork rule, and what formcompiler, FormPortal and formadaptor do after approval. Use when preparing a submission, when a registry check fails, when bumping a version for release, or when asking what happens to an app and its author once approved.
---

# Registry and release

## Purpose

Get an app from "it passes the checker" to "the family builds and lists it", with nothing left for the owners to fix. Hands back a submission folder whose eight checks pass, the pull request, and an author who knows what the fork means for later changes.

## Preconditions

- The app keeps the contract: `formapp.py validate` reports no MUST failed (`sub-skills/contract-and-laws/SUB-SKILL.md`), and every SHOULD not held has a reason ready.
- `spec/PROVENANCE.md` exists (`sub-skills/clean-room-spec/SUB-SKILL.md`) and `NOTICE.md` is complete (`sub-skills/licences-and-notice/SUB-SKILL.md`).
- The app's repository is public on the code host the registry reads, and the commit to submit is pushed there: the checks fetch it.

## The two proposed files in the app

`formapp.py new` writes both; the author finishes them.

- **`apps/[id].json`**, the entry formcompiler will hold (contract 11.1 to 11.6). The fields are fixed by the contract's table; a new app changes only `title`, `platforms`, `toolchain` where the app needs more, `build.install_args`, `build.windows_shell`, the `catalog` (`kind`, `summary`, `project_extensions`, `minimum_os`) and `notes_for_owner`. `repository` is `nodemode-dev/[repo]`, the fork the family will make; `release` stays `draft`; `catalog.state` stays `prelaunch` (11.9). Print it as the checker reads it with `python3 -I kit/tools/formapp.py entry [folder]`.
- **`apps/products-row.json`**, the row FormPortal will hold: `id`, `name`, `kind`, `summary`, `identifier`, `repository` (`https://github.com/nodemode-dev/[repo]`), `licence`, and `group`, `status` (`in-development` for a new app), `project_extensions`, `minimum_os`, and `alt_of` or `note` where they apply. Its `id`, `kind`, `identifier`, `licence` and `project_extensions` equal the entry's `catalog` (11.7).

## The version to submit

A release version, `x.yy.z` with no `-beta` or `-rc` suffix, the same at every site of contract section 7, bumped by hand in one commit, with a `## x.yy.z` section in `CHANGELOG.md` written plainly: what changed for the person, then for developers (12.3). That section becomes the release notes.

## The submission folder

A pull request to `nodemode-dev/formanything-registry` that adds exactly one folder:

```
submissions/[id]/
  submission.json    what the app is and where it lives
  README.md          what it does, one screenshot, Network, first run, the SHOULD clauses kept off
  PROVENANCE.md      the clean-room statement
  CHANGELOG.md       the entry for the submitted version
  screenshot.png     the screenshot the README shows
```

Nothing else: any other file, a folder or a link is refused by name, and the screenshot may have any name ending in the extension its bytes say. No app source, no build output, no binaries. Every field of `submission.json` is required and no other is allowed (`kit/schema/submission.schema.json`): `id`, `name`, `kind`, `summary`, `licence`, `identifier`, `platforms`, `project_extensions` and `version` agree with the app's own files at the commit; `commit` is the full 40-character hash; `origin` names the original repository, its author and login, and `fork` `nodemode-dev/[repo]`. `PROVENANCE.md` lists the public sources, the third-party code with licences, and the sentence "No other product's source code, binary, help text, artwork or data was opened, copied or used to make this app."

Two ways to make and open it, each file traced to its source in the app: FormAnything's Submit step, which writes the folder, runs the registry's own checker on the local commit and gives the author the git commands to run, or by hand from `assets/`. `sub-skills/submission-folder/SUB-SKILL.md` walks both. Either way the author pushes and opens the pull request against `main` and fills in its template (what the app does, what it sends over the network, its licence). The rules the owners settled (who may submit, NOTICE rows, links, the folder's contents, licences, the hand-off) are `sub-skills/registry-rules/SUB-SKILL.md`.

## The eight checks

Run them as the `verify` workflow does, from a clone of the registry:

```sh
pip install -r tools/requirements.txt
for r in formcompiler formadaptor formportal; do git clone --depth 1 "https://github.com/nodemode-dev/$r.git" "../$r"; done
python3 tools/check.py --formcompiler ../formcompiler --formadaptor ../formadaptor --formportal ../formportal submissions/[id]
```

They read files only and never run anything of the app. Exit 0 only when all eight pass; without `--formcompiler`, checks 4 and 7 report NOT RUN, which fails.

| Check | Fails when | Fix in |
| --- | --- | --- |
| 1 Shape | `submission.json` breaks the schema, the version has a suffix, `origin.fork` is not `nodemode-dev/[repo]`, the folder name is not the id, a required file is missing | the submission |
| 2 Repository | not public, the commit is missing, `LICENSE` absent or not the declared licence, over 100000 files or 1 GiB; a licence not on `registry/licences.json` is marked for the owners, not failed | the app's repository |
| 3 Contract | the kit's checker finds a broken MUST clause at the commit, or the manifest fails formadaptor's schema; each line names clause, rule, file, line | the app, then a new commit in `submission.json` |
| 4 Entry | formcompiler's own `scripts/registry.py check` refuses `apps/[id].json`, or the entry, the row and `submission.json` disagree, or the row fails FormPortal's schema | `apps/` in the app |
| 5 Dependencies | a lock file is missing for a toolchain, or `NOTICE.md` lacks a direct dependency, build tools included; limited licences are noted for the owners | the app |
| 6 Refusals | a secret by pattern, a prebuilt executable or library, a source line over 1000 characters, a long encoded blob, or a symbolic link pointing outside the app | the app |
| 7 Names | the id, name or identifier is taken in formcompiler's registry or holds another vendor's name | the app's names (a new id means a new app folder) |
| 8 Block list | the id or version is on `registry/blocklist.json` | not resubmittable under another id |

A red check is fixed in the app's repository: push the fix, put the new commit (and version, if it changed) into `submission.json` on the same branch, and the checks run again.

## Review

An owner reads the submission, the repository at the pinned commit and the clean-room statement against the registry's `POLICY.md` standards (believable provenance, does what it says, respects the person, safe to leave installed, lawful, looks like the family, keeps the agent surface, a licence that fits), following the registry's `docs/REVIEWING.md`, and asks for changes in the pull request. When the app is worth trying on three systems an owner starts the `candidate` workflow: an unsigned build of the pinned commit with the app's own launcher on macOS, Windows and Linux, with no secrets, kept seven days. Then the owner approves: before merging, they run `tools/handoff.py [id]` on the pull request's branch, add the approved row it writes (with its hand-off record) to `registry/approved.json` in the same pull request, and merge. Or the owner declines and says which rule it does not meet.

## After approval: the fork rule

1. nodemode-dev forks the repository as `nodemode-dev/[repo]`. The fork is what formcompiler builds; the author's own repository is never changed by the family.
2. The original repository and author are credited by name in the fork's `README.md` and `NOTICE.md`, in `registry/approved.json` and in FormPortal's row; the fork is described as "the forked build included with the Form family" (contract 10.5).
3. The author becomes a maintainer of that one repository.
4. The hand-off that ran before the merge wrote the three files and pull request texts into the registry's `dist/handoff/[id]/`: the entry for formcompiler's `apps/[id].json` (with `repository` the fork), the row for FormPortal's `catalog/products.json`, the row for formadaptor's `spec/ids.json`. An owner opens the three pull requests.
5. formcompiler builds the fork when an owner pushes `compile_v[version]` on a commit of `main` whose version file names that version and whose `checks` passed. It signs the installers, drafts the release `v[version]` on the fork with the installers, `SHA256SUMS.txt`, `form-app.json` and `[id]-skills-v[version].zip`, and an owner publishes it. FormPortal offers the app from its next catalogue refresh; formadaptor describes it to agents.

Every later change is a pull request to the fork, reviewed there, version bumped at every site, with a `CHANGELOG.md` entry. Come back to the registry only when the name, kind, summary, identifier or licence changes. No workflow of the app ever signs, publishes or uploads, and no signing key or release token lives in its repository (12.1). Before approval, withdrawing is closing the pull request; after it, an issue in the registry.

## Gate

Done when `tools/check.py` on the submission exits 0 with all eight checks passed and its report pasted, the pull request is open with its template filled, and `formapp.py validate` at the submitted commit reports no MUST failed.

## Hands back

The pull request, the submitted commit and version, the check report, and the list of SHOULD clauses kept off with their reasons.

## Owned resources

- `checklists/submission-gate.md`: every line to hold before the pull request is opened. Run it last.
- `assets/submission.template.json`: every required field of `submission.json`, to fill.
- `assets/SUBMISSION-README.template.md`: the submission's `README.md` sections.
