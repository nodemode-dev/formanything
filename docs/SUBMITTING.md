# The first submission of an app

This page is the runbook for the first time an app is submitted to formanything-registry with FormAnything's Submit step: what must be true first, every screen and command in order, what each of the two owners does, and what to do when a check fails. The example app is FormDemo, in `nodemode-dev/formdemo`; replace its name, id and repository with your app's.

FormAnything prepares and checks the submission and prints the commands. It never pushes, never signs, never runs `gh` and never opens a pull request: every push, commit signature and pull request on this page is made by an owner, by hand. Nobody creates a `compile_v*` branch, starts a release workflow, squashes or force pushes at any point; every pull request is merged with a merge commit.

## Contents

- [Who does what](#who-does-what)
- [What must be true first](#what-must-be-true-first)
- [The submission](#the-submission)
- [The review and the hand-off](#the-review-and-the-hand-off)
- [The three family pull requests](#the-three-family-pull-requests)
- [The first builds](#the-first-builds)
- [When a check fails](#when-a-check-fails)

## Who does what

| When | Who | What |
| --- | --- | --- |
| before the day | both owners | settle what must be true first (below) |
| the day | the submitting owner | runs Submit in FormAnything on FormDemo, runs the printed commands, opens the submission's pull request in formanything-registry |
| the day | the reviewing owner | reviews it by the registry's `docs/REVIEWING.md`, runs the hand-off, adds the approved row to the same pull request, merges it with a merge commit |
| the day | both owners | the three family pull requests (formcompiler, FormPortal, formadaptor) made from the hand-off's files, each reviewed by the owner who did not push it and merged with a merge commit |
| after the merge | the maintainer | `formai-build` builds FormDemo from formcompiler's new entry, as drafts, on macOS, Windows and Linux; fixes go to `nodemode-dev/formdemo` by pull request |
| at release | the owner | the repositories go public and the drafts are published, as the release calendar says |

The submitting owner is credited as the app's maintainer in `origin.login`. If the app already lives in `nodemode-dev`, nothing is forked for it: the repository is its own origin and is what formcompiler builds.

## What must be true first

The first four are needed by Submit itself.

1. **The release commit is on `main`.** The release pull request of the version to submit is merged into `nodemode-dev/formdemo` with a merge commit, `ci.yml` passed on the merge commit, and the version's `CHANGELOG.md` section and `src-tauri/tauri.conf.json` agree. The submission names that commit and no other: anything merged later is not submitted. Until it is on `main`, Submit's **Commit pushed** is a note saying the commit is not on `origin/main`, and **Changelog entry** is a note if `CHANGELOG.md` already heads a newer version than `tauri.conf.json` says.
2. **One folder holds five clones, each up to date.** The registry's README gives this layout, and Submit finds the registry beside the app:

   ```sh
   cd <a folder of your own>
   git clone https://github.com/nodemode-dev/formdemo.git
   git clone https://github.com/nodemode-dev/formanything-registry.git
   for r in formcompiler formadaptor formportal; do git clone --depth 1 "https://github.com/nodemode-dev/$r.git"; done
   ```

   If they exist already, bring each to its `main`: `git -C <clone> switch main && git -C <clone> pull --ff-only`. The app's clone must be clean (`git status` prints nothing) and at the release's merge commit, because the registry's checker reads it with `--source` and refuses a checkout whose `HEAD` is not the submitted commit or whose files differ from it.
3. **The registry's checker can run.** It needs Python 3.12 or newer with `jsonschema`: `python3 -m pip install -r formanything-registry/tools/requirements.txt` for the Python on your path, or a `.venv` inside the registry clone, which Submit tries first. The clone is at its `main`: Submit shows what approval writes with the clone's hand-off `--preview`, and its own checklist reads the changelog heading, archives in the tree and the repository address the way that version's checker does. The clone has no local change under `tools/`, `kit/`, `schema/` or `registry/`: with one, **Registry clone** is Missing, since the report would not be the registry's judgement.
4. **FormAnything is started** with `./formanything` or as the desktop app. No other tab of the agent dock is open on FormDemo during the day: an Antigravity tab changes `.agents/mcp_config.json`, a file of the commit, and the registry's check then refuses the checkout.
5. **A private repository is settled.** While the app's repository is private, the registry's `verify` workflow cannot read it with the registry's own token, so on the pull request its check 2 fails ("could not be read") and checks 3 to 6 do not run. Nothing is added to the registry to let `verify` read a private repository: no secret, no wider token, no `pull_request_target` (the registry's `docs/REVIEWING.md`, "A private app"). How the pull request is checked meanwhile is the owners' choice, made before the day and said in the pull request. Both paths are built and neither is the default:
   - **Path A, approve on the local report.** Submit runs the registry's own checker with `--source` on a clean local checkout at the same commit, puts the eight results into the pull request's text and prints the command that posts the whole markdown report as a comment. The reviewing owner runs the same check from their own clones and posts their report beside it. The pull request is approved and merged on those two reports while `verify` shows check 2 failing.
   - **Path B, wait.** The pull request is opened and Submit's report is posted as the record of what was checked, but nobody approves it until the repository is public; then `verify` is run again, reads FormDemo with the registry's own token, and the review goes on from its result. The hand-off and the family pull requests wait with it.

   Either way, until the repository is public `verify` shows checks 1, 7 and 8 passing, check 2 failing with `repository.access`, and checks 3 to 6 not run.
6. **The `candidate` environment exists** in the registry's settings, with both owners as required reviewers, made before any run of `candidate`, since GitHub otherwise makes it on first use with no protection. It is not used for an app while the app is private.
7. **formcompiler's release credential reaches the app's repository,** and its read token reaches it while it is private, so `formai-build` can build it.

## The submission

The submitting owner does this, in FormAnything's window and then in a terminal. Where the page says `x.y.z`, Submit shows the real version from `src-tauri/tauri.conf.json`.

### 1. Open FormDemo

**Home**, **Open Folder**: type the full path of the FormDemo clone into **Folder path** and press **Open**. FormDemo appears under **Recent** and is the open project in every step.

### 2. The steps before Submit

They are read, not changed.

- **Family**: **Fetch the list** asks first, then reads the family's public list. **Rights** says what licence FormDemo has and which family repositories it may take code from, which is what its `NOTICE.md` records.
- **Spec**: the **Checklist** lists the registry's four points and the spec's own. Submit reads the provenance, the clean-room statement and the instead-of line from their own files and is what decides.
- **Check**: **Run the check**. It must say 0 MUST failed. Submit runs the same checker on the commit itself.
- **Build**: nothing to run. The build that counts is formcompiler's, after approval.

### 3. Submit

Press **Submit** on the toolbar. It reads FormDemo, its git and the contract at `HEAD`, which takes a few seconds.

- **The checklist** lists what the submission needs. On the release commit every item is **Ready** except notes: **Credit** (a login to confirm, below), **Registry clone** until one is chosen, and **Names**, which says whether the names are taken is not known until the clone with formcompiler beside it is chosen. **Version tag** is ready with "none needed": formcompiler makes the tag `vx.y.z` itself, so do not tag by hand. If anything else is **Missing**, choose the row: the sentence says what fixes it, and **Open** shows the file. The fix is made in the app's repository by pull request, then **Read again**.
- **Registry**: the **Registry clone** field already holds the clone found beside FormDemo. Press **Use**. The item then says the clone is up to date with `origin/main` as last fetched, and names formcompiler, formadaptor and formportal beside it. If it says the clone is behind, or that a checkout is missing, run the commands it gives and **Read again**.
- **The credit**: **Author** comes from `NOTICE.md`. **GitHub login of a person** is offered from the newest commit that is not a merge; press **Save credit** to confirm it, and its source line then says "Given here and saved". **Contact** follows the login's GitHub page. **Submitted repository** and **Original repository to credit** are `https://github.com/nodemode-dev/formdemo`, and **Fork in nodemode-dev** says no fork is made.
- **Prepare** writes `submissions/formdemo/` in the registry clone: `submission.json`, `README.md`, `PROVENANCE.md`, `CHANGELOG.md` and `screenshot.png`, the app's own `assets/screenshot.png`. **Left out** must say "Nothing: every part had a source". Prepare is refused while a file it reads (README.md, CHANGELOG.md, NOTICE.md, the spec papers, the entry, LICENSE, `tauri.conf.json`, the screenshot) is changed and not committed; a second Prepare replaces the first one's files.
- **Check** asks nothing more: it runs the registry's own `tools/check.py` from the clone with `--source` on FormDemo's folder and the three checkouts beside it. **Checks** must show all eight **Pass**. Its notes name the registry's commit, the kit copy and the three checkouts, and, while the app is private, say that `verify` cannot fetch it and that the owners choose between approving on this local report and waiting (path A or path B).
- **Files** shows the four files and a fifth, **Pull request text**: the registry's pull request template filled in from the prepared files and this check, with the eight results. Read all five as the reviewer will.
- **After** shows, read only, what the registry's hand-off will write when the submission is approved: formcompiler's `apps/formdemo.json` (with `repository` `nodemode-dev/formdemo` and `release` `draft`), FormPortal's row for `catalog/products.json` and formadaptor's row for `spec/ids.json`, made by the clone's own `tools/handoff.py --preview`, with formcompiler's registry check accepting the entry.

### 4. The commands

**Commands** lists the commands; each has **Copy**. For FormDemo they are, with the clone's real path:

```sh
cd <the registry clone>
git fetch origin main
git switch -c submit/formdemo-x.y.z --no-track origin/main
git add -- submissions/formdemo
git commit -m 'feat(submissions): propose formdemo x.y.z' -- submissions/formdemo
git push -u origin submit/formdemo-x.y.z
```

The branch is pushed to the registry itself, not to a fork, because the submitting owner is a member of nodemode-dev. Your own git signs the commit as it always does. The last row is the address that opens the pull request with its title, `Submit FormDemo x.y.z`, and the text already filled in; **Copy gh** gives the same as `gh pr create ... --body-file <file> --web` instead. On the page that opens, before **Create pull request**:

- add, after **Licence**, why the licence was chosen;
- tick the two boxes that are yours to tick: that `PROVENANCE.md` names the public sources and nothing of another product was used, and that you have read `POLICY.md`;
- leave the report section as it is.

Then the last row, **Copy** or **Copy gh**: the registry's whole report from Submit's check, with this computer's folders left out, posted as a comment on the pull request (`gh pr comment submit/formdemo-x.y.z --repo nodemode-dev/formanything-registry --body-file <file>`, or paste what `cat` prints). On path A this comment is what the owners approve on, beside the reviewer's own; on path B it is the record of what was checked, until `verify` can read the repository.

`verify` then runs on the pull request. While FormDemo is private it shows checks 1, 7 and 8 passing, check 2 failing with `repository.access` and checks 3 to 6 not run. That is expected and is said in the pull request's text, which names both paths; nothing in the submission is changed for it. On path B the pull request now waits.

## The review and the hand-off

The reviewing owner does this. GitHub does not let the author of a pull request approve it, so the owner who did not open it reviews and approves. The registry's `docs/REVIEWING.md` is the checklist.

### 1. Check it yourself

On path A this is the check the approval rests on; on path B it is optional at first, and once the repository is public `verify`'s own run takes its place. From your own clones, laid out as above, with the pull request's branch and a fresh clone of FormDemo at the submitted commit:

```sh
cd formanything-registry
gh pr checkout <number>
C=$(python3 -c "import json; print(json.load(open('submissions/formdemo/submission.json'))['commit'])")
git clone -q https://github.com/nodemode-dev/formdemo.git ../formdemo-check && git -C ../formdemo-check checkout -q "$C"
python3 tools/check.py submissions/formdemo --source ../formdemo-check \
  --formcompiler ../formcompiler --formadaptor ../formadaptor --formportal ../formportal --markdown ../formdemo-report.md
```

All eight must pass, and the report's first lines must say the registry's tools have no local change and that the checkout's `HEAD` is the commit in `submission.json`. Post it with `gh pr comment <number> --body-file ../formdemo-report.md` beside the submitter's.

### 2. Review

Work through `docs/REVIEWING.md`: the notes of check 3 and the points left to the owners' review, `PROVENANCE.md` and the history, the README and the app, the licence. `candidate` is not started while the app is private (it cannot check the app out). Ask for changes in the pull request; a change to FormDemo is a pull request to `nodemode-dev/formdemo`, after which the submitter runs Submit again on the new commit and pushes the new `submissions/formdemo/` to the same branch.

### 3. The hand-off, before merging

On path A this is done at once; on path B once `verify` has passed on the public repository, when `--source` may be left out. On the pull request's branch, in the same clone:

```sh
python3 tools/handoff.py formdemo --source ../formdemo-check --formcompiler ../formcompiler
```

It writes `dist/handoff/formdemo/`: formcompiler's `apps/formdemo.json`, FormPortal's row, formadaptor's row, `registry/approved-row.json` and a `PR_BODY_<repo>.md` for each family repository, and says formcompiler's registry check accepts the entry. The three family files are the ones Submit showed under **After**. Then:

1. Paste `dist/handoff/formdemo/registry/approved-row.json` into the `approved` list of `registry/approved.json`, with `approved_by` set to your own login. The row says `forked: false`.
2. Commit it on the branch and push: `git commit -m 'feat(registry): approve formdemo x.y.z' -- registry/approved.json` and `git push`.
3. Run the hand-off again: it says `registry/approved.json` already holds this hand-off's row.
4. `python3 tools/registry.py check` passes.

`dist/` is never committed.

### 4. Approve and merge

Approve, then merge with a merge commit. If the ruleset wants an approval after the last push, the owner who did not push the approved row's commit gives it. On path A, merged while the app is private, the registry's `self-check` on `main` then shows the app red at check 2 until the repository is public; that is expected, and it is run again then. On path B the merge comes after `verify` has passed on the public repository, so `self-check` has nothing to wait for.

If the app is already in `nodemode-dev`, nothing is forked: confirm its README and `NOTICE.md` name the author in `origin`, and that the submitting owner can maintain it.

## The three family pull requests

The hand-off's folder, `dist/handoff/formdemo/`, holds one change and one pull request text for each repository that lists an app. They are made the way every change to those public repositories is made: a working branch on a fresh clone of each repository's `main`, the file put in place by hand, the text from `PR_BODY_<repo>.md` (its first line is the title), pushed with `fpush` and opened with `formpr`. Each is reviewed by the owner who did not push it and merged with a merge commit; none is squashed and nothing is force pushed.

| Order | Repository | The change | Its check |
| --- | --- | --- | --- |
| 1 | formcompiler | `apps/formdemo.json`, the hand-off's file as it is: `repository` `nodemode-dev/formdemo`, `release` `draft` | `python3 scripts/registry.py check` passes with the file in place |
| 2 | formadaptor | the row `{"app": "formdemo", "repo": "formdemo", "catalog": "formdemo", "site": "formdemo"}` in `spec/ids.json`, in its place by app name | `python3 -I scripts/registry.py ids --compiler ../formcompiler --check` is in step only once formcompiler's entry is on its `main`; before that it says `formdemo: in spec/ids.json, not in the registry` |
| 3 | FormPortal | the row in `catalog/products.json`'s `products` list | `catalog/products.json` still validates against `catalog/schema/products.schema.json` |

formcompiler's goes first because formadaptor's check reads formcompiler's registry. FormPortal's row carries `alt_of`, the one field that names the product the app stands in for, and no forked build's `note`, since nothing is forked.

## The first builds

On path B this section waits too: formcompiler's entry is merged only after the approval, once the repository is public. When formcompiler's entry is merged and `ci.yml` is green on the app's `main`, the maintainer runs `formai-build` from any folder, picks the app by its number, confirms it and types `BUILD`. The tool creates `compile_vx.y.z` at `main` itself and starts the release; nobody creates that branch, moves it, pushes it or starts the release workflow by hand.

formcompiler builds the entry's four platforms and leaves a draft release on `nodemode-dev/formdemo` with its tag `vx.y.z` at the built commit. While the repository is private the draft stays a draft and the catalogue leaves it out. The owners install each installer on macOS, Windows and Linux and use the app: it starts, finds what it needs, saves and opens files, and closes with nothing left running.

A fault found here is fixed in FormDemo by a pull request to `nodemode-dev/formdemo`, merged with a merge commit, with a new version at every version site; then `formai-build` again. The submission is not changed for a build fix: the registry approved one commit, and later versions are pull requests to the repository, as the registry's `SUBMITTING.md` says under "Updating an app".

When the repositories go public, the owners publish the drafts, re-run `verify` on the submission's pull request and `self-check` on the registry's `main` so the registry's own run is on record, and run `fship`.

## When a check fails

The rule is the registry's: a check is never weakened to let an app in, and the submission's files are never edited by hand. A fault in FormDemo is fixed in FormDemo by a pull request to `nodemode-dev/formdemo`, merged with a merge commit; then pull the app's clone, **Read again**, **Prepare**, **Check**, and push the new `submissions/formdemo/` to the submission's branch with the same `git add`, `git commit` and `git push`. A check that did not run does not pass.

| What fails | What it means | What to do |
| --- | --- | --- |
| **Clean tree** missing | a file of the commit is changed in the folder, or an open dock tab has lent its entry into one | commit it through the app's pull request, or set it aside; close the dock tab |
| **Clean tree** note | files that are not in git | nothing, unless one belongs to the app: then commit it |
| **Commit pushed** missing | the commit is on no branch this computer knows of the remote | `git pull` in the app's clone after the release merge, or the push command the item gives; then **Read again** |
| **Registry clone** note | no clone chosen, the clone is behind `origin/main`, or a family checkout is missing beside it | run the commands the item gives, then **Read again** |
| **Credit** note | the login is offered, not confirmed | **Save credit** |
| **Credit** note naming NodeAgentc, Inc. | the author was read from the template's `NOTICE.md` and the repository is not in `nodemode-dev` | type the name to be credited under **Author**, then **Save credit** |
| **Commit to review** missing | the commit holds an archive file (`.zip`, `.tar.gz`, `.7z` and the like), which the registry's check 6 refuses | commit the files it holds instead, or remove it, in the app |
| **Commit pushed** note | the commit is on a branch of `origin` but not on `origin/main`, which is what formcompiler builds | merge the release into `main`, `git pull`, **Read again** |
| **Changelog entry** missing or note | no heading names the version as markdown reads headings (a `-rc` suffix or a heading in a code block does not count), or a newer version heads the file | write `## x.y.z` or `## vx.y.z` and its date above the entry; bump every version site if the newer one is the release |
| **Screenshot** missing with a file named | the screenshot is over 5 MiB, or its bytes are not the PNG, JPEG or WebP its name says | save it smaller or under the right name, commit it |
| **Registry clone** missing | the clone has local changes under `tools/`, `kit/`, `schema/` or `registry/`, so its report is not the registry's judgement | `git -C <clone> status`, set them aside, Prepare and Check again |
| Prepare refused | a file Prepare reads is changed and not committed | commit and push it through the app's pull request, or set it aside |
| Check stops: "the registry's checker needs Python 3.12 or newer with jsonschema" | no Python here has the checker's one requirement | `python3 -m pip install -r <clone>/tools/requirements.txt`, or point `FORMANYTHING_PYTHON` at a Python that has it |
| 1 Shape | the prepared folder does not follow the registry's rules | read the error's file and line: a missing source is named under **Left out**; a file in the folder that Prepare did not write must be removed from the clone's `submissions/formdemo/` |
| 2 Repository, in Submit | the checkout is not clean at the commit, or `LICENSE` does not read as the declared licence | the sentence names the files; make the clone clean at the release commit |
| 2 Repository, on the pull request only | `repository.access` while the app is private | expected until the repository is public; on path A the two posted local reports stand for it, on path B the pull request waits and `verify` is run again then |
| 3 The Form App Contract | a MUST clause is broken at the commit | the error names the clause, the file and the line; fix it in the app |
| 4 The proposed registry entry | `apps/formdemo.json` or `apps/products-row.json` disagrees with the submission, or formcompiler's own check refuses the entry | fix the entry in the app; "not run" means formcompiler's checkout is missing beside the clone |
| 5 Dependencies | a direct dependency has no `NOTICE.md` row, or a lock file is missing | add the row in the app |
| 6 Refusals | a secret, a prebuilt binary, an archive, a line over 1000 characters, an encoded blob or a link leaving the app | the error ends with what to do; do it in the app (a secret is revoked as well as removed) |
| 7 Names | the id, name or identifier is taken, or names another product | the names are settled; a failure here means a family list changed, and the owners decide |
| 8 Block list | the id or version is blocked | the owners decide |
| **After** "Not shown" | Shape failed, or the clone's hand-off has no `--preview` | fix Shape; bring the clone to the registry's `main` |

When `verify` fails at its first step, the kit copy's own check, that is the registry's to fix, not the submission's.

What was not run on a computer of this kind: any push, the pull request, `verify`, `self-check` and `candidate` on GitHub, `gh pr create` and `gh pr comment`, approving and merging, `fpush`, `formpr` and the family pull requests, `formai-build` and the drafts, FormAnything on macOS or Windows, and any `.bat`.
