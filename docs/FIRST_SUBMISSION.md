# The first submission: FormBlocks on 8 December 2026

On 8 December 2026 FormBlocks is submitted to formanything-registry with FormAnything's Submit step. It is the first use of FormAnything and the first submission the registry receives. This page is the runbook for that day and the three days after it: what must be true first, every screen and command in order, what each of the two owners does, and what to do when a check fails.

FormAnything prepares and checks the submission and prints the commands. It never pushes, never signs, never runs `gh` and never opens a pull request: every push, commit signature and pull request on this page is made by an owner, by hand. Nobody creates a `compile_v*` branch, starts a release workflow, squashes or force pushes at any point; every pull request is merged with a merge commit.

## Contents

- [Who does what](#who-does-what)
- [What must be true first](#what-must-be-true-first)
- [On the day: the submission](#on-the-day-the-submission)
- [The review and the hand-off](#the-review-and-the-hand-off)
- [The three family pull requests](#the-three-family-pull-requests)
- [9 to 11 December: the first builds](#9-to-11-december-the-first-builds)
- [When a check fails](#when-a-check-fails)
- [The rehearsal of 27 November 2026](#the-rehearsal-of-27-november-2026)

## Who does what

| When | Who | What |
| --- | --- | --- |
| before 8 December | both owners | settle what must be true first (below) |
| 8 December | `nodemode-ai` | runs Submit in FormAnything on FormBlocks, runs the printed commands, opens the submission's pull request in formanything-registry |
| 8 December | `gbarnai` | reviews it by `docs/REVIEWING.md`, runs the hand-off, adds the approved row to the same pull request, merges it with a merge commit |
| 8 December | both owners | the three family pull requests (formcompiler, FormPortal, formadaptor) made from the hand-off's files, pushed with `fpush`, opened with `formpr`, each reviewed by the owner who did not push it and merged with a merge commit |
| 9 to 11 December | the maintainer | `formai-build` builds FormBlocks from formcompiler's new entry, as drafts, on macOS, Windows and Linux; fixes go to `nodemode-dev/formblocks` by pull request |
| 13 December | the owner | the repositories go public and the drafts are published, as the release calendar says |

`nodemode-ai` is credited as FormBlocks' maintainer in `origin.login`; the author is NodeAgentc, Inc. FormBlocks already lives at `nodemode-dev/formblocks`, so nothing is forked for it: the repository is its own origin and is what formcompiler builds.

## What must be true first

Each of these is checked before the day; the first four are needed by Submit itself.

1. **FormBlocks' release commit is on `main`.** The release pull request of the version to submit is merged into `nodemode-dev/formblocks` with a merge commit, `ci.yml` passed on the merge commit, and the version's `CHANGELOG.md` section and `src-tauri/tauri.conf.json` agree. The submission names that commit and no other: anything merged later is not submitted.
2. **One folder holds five clones, each up to date.** The registry's README gives this layout, and Submit finds the registry beside the app:

   ```sh
   cd <a folder of your own>
   git clone https://github.com/nodemode-dev/formblocks.git
   git clone https://github.com/nodemode-dev/formanything-registry.git
   for r in formcompiler formadaptor formportal; do git clone --depth 1 "https://github.com/nodemode-dev/$r.git"; done
   ```

   If they exist already, bring each to its `main`: `git -C <clone> switch main && git -C <clone> pull --ff-only`. FormBlocks' clone must be clean (`git status` prints nothing) and at the release's merge commit, because the registry's checker reads it with `--source` and refuses a checkout whose `HEAD` is not the submitted commit or whose files differ from it.
3. **The registry's checker can run.** It needs Python 3.12 or newer with `jsonschema` 4.26.0: `python3 -m pip install -r formanything-registry/tools/requirements.txt` for the Python on your path, or a `.venv` inside the registry clone, which Submit tries first. The registry's 0.6.0 pull request must be merged, because Submit shows what approval writes with its hand-off's `--preview`.
4. **FormAnything is the version that carries this page,** started with `./formanything` or as the desktop app. No other tab of the agent dock is open on FormBlocks during the day: an Antigravity tab changes `.agents/mcp_config.json`, a file of the commit, and the registry's check then refuses the checkout.
5. **The private repository is settled.** FormBlocks is private until 13 December. The registry's `verify` workflow fetches the submitted commit with the registry's own token, which cannot read another private repository, so on the pull request its check 2 fails ("could not be read") and checks 3 to 6 do not run. The `candidate` workflow checks the app out with the same kind of token, so it cannot build FormBlocks either while it is private. The owners decide before the day which of these holds, and say it in the pull request:
   - approve on the local report: Submit runs the registry's own checker on a clean local checkout at the same commit and puts its report into the pull request's text; the reviewing owner runs the same check from their own clones (see the review below); `verify`'s red check 2 is expected until 13 December; or
   - give `verify` a read-only token that reaches private nodemode-dev repositories (a change to the registry, made in its own pull request before the day); or
   - wait for 13 December.

   The first is what this page follows, because it keeps the calendar.
6. **The `candidate` environment exists** in the registry's settings, with both owners as required reviewers, made before any run of `candidate`, since GitHub otherwise makes it on first use with no protection. It is not used for FormBlocks while FormBlocks is private (point 5).
7. **formcompiler's release credential reaches `nodemode-dev/formblocks`,** and its read token reaches it while it is private, so `formai-build` can build it from 9 December.

## On the day: the submission

`nodemode-ai` does this, in FormAnything's window and then in a terminal. Where the page says `x.y.z`, Submit shows the real version from `src-tauri/tauri.conf.json`.

### 1. Open FormBlocks

**Home**, **Open folder**: type the full path of the FormBlocks clone into **Folder path** and press **Open**. FormBlocks appears under **Recent projects** and is the open project in every step.

### 2. The steps before Submit

They are read, not changed, today.

- **Family**: **Fetch the list** asks first, then reads the family's public list. **Where code may come from** says FormBlocks is Apache-2.0 and takes code only from Apache-2.0 family repositories, which is what its `NOTICE.md` records (FormCAD, FormVis and the dock module).
- **Spec**: **What the registry will ask for** lists the registry's four points and the spec's own. FormBlocks' `spec/SPEC.md` was written before the template's sections existed, so the goal, non-goals and who it is for show the template's hint there; Submit reads the provenance, the clean-room statement and the instead-of line from their own files and is what decides. Nothing in Spec needs saving today.
- **Check**: **Run the check**. It must say 0 MUST failed. Submit runs the same checker on the commit itself.
- **Build**: nothing to run. The build that counts is formcompiler's, from 9 December.

### 3. Submit

Open **Submit**. It reads FormBlocks, its git and the contract at `HEAD`, which takes a few seconds.

- **What the submission needs** lists twenty items. On the release commit all are **Ready** but two notes: **Credit** (a login to confirm, below) and **Registry clone** until one is chosen. **Version tag** is ready with "none needed": formcompiler makes the tag `vx.y.z` itself, so do not tag by hand. If anything else is **Missing**, choose the row: the sentence under the list says what fixes it, and **Open** shows the file. The fix is made in FormBlocks' repository by pull request, then **Read again**.
- **Registry folder**: the **Registry clone** field already holds the clone found beside FormBlocks. Press **Use**. The item then says the clone is up to date with `origin/main` as last fetched, and names formcompiler, formadaptor and formportal beside it. If it says the clone is behind, or that a checkout is missing, run the commands it gives and **Read again**.
- **The credit**: **Author** is NodeAgentc, Inc., from `NOTICE.md`. **GitHub login of a person** is offered as `nodemode-ai`, from the newest commit that is not a merge; press **Save credit** to confirm it, and its source line then says "Given here and saved". **Contact** follows the login's GitHub page. **Submitted repository** and **Original repository to credit** are `https://github.com/nodemode-dev/formblocks`, and **Fork in nodemode-dev** says no fork is made.
- **Prepare** writes `submissions/formblocks/` in the registry clone: `submission.json`, `README.md`, `PROVENANCE.md`, `CHANGELOG.md` and `screenshot.png`, the app's own `assets/screenshot.png`. **Left out** must say "Nothing: every part had a source".
- **Check** asks nothing more: it runs the registry's own `tools/check.py` from the clone with `--source` on FormBlocks' folder and the three checkouts beside it. **Registry checks** must show all eight **Pass**. Its notes name the registry's commit, the kit copy and the three checkouts, and say that `verify` cannot fetch FormBlocks while it is private, so this report is the one that counts.
- **Submission files** shows the four files and a fifth tab, **Pull request text**: the registry's pull request template filled in from the prepared files and this check, with the eight results. Read all five as the reviewer will.
- **What approval writes** shows, read only, what the registry's hand-off will write when the submission is approved: formcompiler's `apps/formblocks.json` (with `repository` `nodemode-dev/formblocks` and `release` `draft`), FormPortal's row for `catalog/products.json` and formadaptor's row for `spec/ids.json`, made by the clone's own `tools/handoff.py --preview`, with formcompiler's registry check accepting the entry.

### 4. The commands

**Pull request** lists the commands; each has **Copy**. For FormBlocks they are, with the clone's real path:

```sh
cd <the registry clone>
git fetch origin main
git switch -c submit/formblocks-x.y.z --no-track origin/main
git add -- submissions/formblocks
git commit -m 'feat(submissions): propose formblocks x.y.z' -- submissions/formblocks
git push -u origin submit/formblocks-x.y.z
```

The branch is pushed to the registry itself, not to a fork, because `nodemode-ai` is a member of nodemode-dev. Your own git signs the commit as it always does. The last row is the address that opens the pull request with its title, `Submit FormBlocks x.y.z`, and the text already filled in; **Copy gh** gives the same as `gh pr create ... --body-file <file> --web` instead. On the page that opens, before **Create pull request**:

- add, after **Licence**, why Apache-2.0 was chosen (it is the family's default and lets FormBlocks share code with the Apache-2.0 apps both ways);
- tick the two boxes that are yours to tick: that `PROVENANCE.md` names the public sources and nothing of another product was used, and that you have read `POLICY.md`;
- leave the report section as it is.

Then the last row, **Copy** or **Copy gh**: the registry's whole report from Submit's check, with this computer's folders left out, posted as a comment on the pull request (`gh pr comment submit/formblocks-x.y.z --repo nodemode-dev/formanything-registry --body-file <file>`, or paste what `cat` prints). While FormBlocks is private this comment is the record of the checks.

`verify` then runs on the pull request. While FormBlocks is private it shows check 1, 7 and 8 passing, check 2 failing with `repository.access` (the repository does not exist or is private to this run) and checks 3 to 6 not run. That is expected and is said in the pull request's text; nothing in the submission is changed for it.

## The review and the hand-off

`gbarnai` does this. GitHub does not let the author of a pull request approve it, so the owner who did not open it reviews and approves. The registry's `docs/REVIEWING.md` is the checklist; its sections "A private app" and "The first submission" give the registry's side of this day in the same order.

### 1. Check it yourself

From your own clones, laid out as above, with the pull request's branch and a fresh clone of FormBlocks at the submitted commit:

```sh
cd formanything-registry
gh pr checkout <number>
C=$(python3 -c "import json; print(json.load(open('submissions/formblocks/submission.json'))['commit'])")
git clone -q https://github.com/nodemode-dev/formblocks.git ../formblocks-check && git -C ../formblocks-check checkout -q "$C"
python3 tools/check.py submissions/formblocks --source ../formblocks-check \
  --formcompiler ../formcompiler --formadaptor ../formadaptor --formportal ../formportal --markdown ../formblocks-report.md
```

All eight must pass, and the report's first lines must say the registry's tools have no local change and that the checkout's `HEAD` is the commit in `submission.json`. Post it with `gh pr comment <number> --body-file ../formblocks-report.md` beside the submitter's.

### 2. Review

Work through `docs/REVIEWING.md`, sections 1 to 4: the notes of check 3 and the points left to the owners' review, `PROVENANCE.md` and the history, the README and the app, the licence. `candidate` is not started while FormBlocks is private (it cannot check the app out); the drafts of 9 to 11 December are where the app is tried on macOS, Windows and Linux. Ask for changes in the pull request; a change to FormBlocks is a pull request to `nodemode-dev/formblocks`, after which the submitter runs Submit again on the new commit and pushes the new `submissions/formblocks/` to the same branch.

### 3. The hand-off, before merging

On the pull request's branch, in the same clone:

```sh
python3 tools/handoff.py formblocks --source ../formblocks-check --formcompiler ../formcompiler
```

It writes `dist/handoff/formblocks/`: formcompiler's `apps/formblocks.json`, FormPortal's row, formadaptor's row, `registry/approved-row.json` and a `PR_BODY_<repo>.md` for each family repository, and says formcompiler's registry check accepts the entry. The three family files are the ones Submit showed under **What approval writes**. Then:

1. Paste `dist/handoff/formblocks/registry/approved-row.json` into the `approved` list of `registry/approved.json`, with `approved_by` set to `gbarnai`. The row says `forked: false`.
2. Commit it on the branch and push: `git commit -m 'feat(registry): approve formblocks x.y.z' -- registry/approved.json` and `git push`.
3. Run the hand-off again: it says `registry/approved.json` already holds this hand-off's row.
4. `python3 tools/registry.py check` passes.

`dist/` is never committed.

### 4. Approve and merge

Approve, then merge with a merge commit. If the ruleset wants an approval after the last push, the owner who did not push the approved row's commit gives it. While FormBlocks is private, the registry's `self-check` on `main` then shows FormBlocks red at check 2 until 13 December; that is expected, and it is run again once the repository is public.

Nothing is forked: FormBlocks is already `nodemode-dev/formblocks`. Confirm its README and `NOTICE.md` name NodeAgentc, Inc., the author in `origin`, and that `nodemode-ai` can maintain it.

## The three family pull requests

The hand-off's folder, `dist/handoff/formblocks/`, holds one change and one pull request text for each repository that lists an app. They are made the way every change to those public repositories is made: a working branch on a fresh clone of each repository's `main`, the file put in place by hand, the text from `PR_BODY_<repo>.md` (its first line is the title), handed back with the push card, pushed with `fpush` and opened with `formpr`. Each is reviewed by the owner who did not push it and merged with a merge commit; none is squashed and nothing is force pushed.

| Order | Repository | The change | Its check |
| --- | --- | --- | --- |
| 1 | formcompiler | `apps/formblocks.json`, the hand-off's file as it is: `repository` `nodemode-dev/formblocks`, `release` `draft` | `python3 scripts/registry.py check` passes with the file in place (here: "38 entries, 38 valid") |
| 2 | formadaptor | the row `{"app": "formblocks", "repo": "formblocks", "catalog": "formblocks", "site": "formblocks"}` in `spec/ids.json`, in its place by app name (after `formbench`) | `python3 -I scripts/registry.py ids --compiler ../formcompiler --check` is in step only once formcompiler's entry is on its `main`; before that it says `formblocks: in spec/ids.json, not in the registry` |
| 3 | FormPortal | the row in `catalog/products.json`'s `products` list | `catalog/products.json` still validates against `catalog/schema/products.schema.json` |

formcompiler's goes first because formadaptor's check reads formcompiler's registry. FormPortal's row carries `alt_of`, the one field that names the product FormBlocks stands in for, and no forked build's `note`, since nothing is forked.

FormAnything's own three entries (its `apps/formanything.json` and `apps/products-row.json`) go to the same repositories the same day in the same way; FormAnything is the programme's own app and is not submitted through the registry.

## 9 to 11 December: the first builds

When formcompiler's entry is merged and `ci.yml` is green on FormBlocks' `main`, the maintainer runs `formai-build` from any folder, picks FormBlocks by its number, confirms it and types `BUILD`. The tool creates `compile_vx.y.z` at `main` itself and starts the release; nobody creates that branch, moves it, pushes it or starts the release workflow by hand.

formcompiler builds the entry's four platforms and leaves a draft release on `nodemode-dev/formblocks` with its tag `vx.y.z` at the built commit. While the repository is private the draft stays a draft and the catalogue leaves it out. The owners install each installer on macOS, Windows and Linux and use the app: it starts, fetches or finds the parts library after consent, places and snaps parts, saves and opens files, and closes with nothing left running.

A fault found here is fixed in FormBlocks by a pull request to `nodemode-dev/formblocks`, merged with a merge commit, with a new version at every version site; then `formai-build` again. The submission is not changed for a build fix: the registry approved one commit, and later versions are pull requests to the repository, as `SUBMITTING.md` says under "Updating an app".

On 13 December the repositories go public, the owners publish the drafts, re-run `verify` on the submission's pull request and `self-check` on the registry's `main` so the registry's own run is on record, and run `fship`.

## When a check fails

The rule is the registry's: a check is never weakened to let an app in, and the submission's files are never edited by hand. A fault in FormBlocks is fixed in FormBlocks by a pull request to `nodemode-dev/formblocks`, merged with a merge commit; then pull FormBlocks' clone, **Read again**, **Prepare**, **Check**, and push the new `submissions/formblocks/` to the submission's branch with the same `git add`, `git commit` and `git push`. A check that did not run does not pass.

| What fails | What it means | What to do |
| --- | --- | --- |
| **Clean tree** missing | a file of the commit is changed in the folder, or an open dock tab has lent its entry into one | commit it through FormBlocks' pull request, or set it aside; close the dock tab |
| **Clean tree** note | files that are not in git | nothing, unless one belongs to the app: then commit it |
| **Commit pushed** missing | the commit is on no branch this computer knows of the remote | `git pull` in FormBlocks' clone after the release merge, or the push command the item gives; then **Read again** |
| **Registry clone** note | no clone chosen, the clone is behind `origin/main`, or a family checkout is missing beside it | run the commands the item gives, then **Read again** |
| **Credit** note | the login is offered, not confirmed | **Save credit** |
| Check stops: "the registry's checker needs Python 3.12 or newer with jsonschema" | no Python here has the checker's one requirement | `python3 -m pip install -r <clone>/tools/requirements.txt`, or point `FORMANYTHING_PYTHON` at a Python that has it |
| 1 Shape | the prepared folder does not follow the registry's rules | read the error's file and line: a missing source in FormBlocks is named under **Left out**; a file in the folder that Prepare did not write must be removed from the clone's `submissions/formblocks/` |
| 2 Repository, in Submit | the checkout is not clean at the commit, or `LICENSE` does not read as the declared licence | the sentence names the files; make the clone clean at the release commit |
| 2 Repository, on the pull request only | `repository.access` while FormBlocks is private | expected until 13 December; the posted local report stands for it |
| 3 The Form App Contract | a MUST clause is broken at the commit | the error names the clause, the file and the line; fix it in FormBlocks |
| 4 The proposed registry entry | `apps/formblocks.json` or `apps/products-row.json` disagrees with the submission, or formcompiler's own check refuses the entry | fix the entry in FormBlocks; "not run" means formcompiler's checkout is missing beside the clone |
| 5 Dependencies | a direct dependency has no `NOTICE.md` row, or a lock file is missing | add the row in FormBlocks |
| 6 Refusals | a secret, a prebuilt binary, a line over 1000 characters, an encoded blob or a link leaving the app | remove it from FormBlocks |
| 7 Names | the id, name or identifier is taken, or names another product | the names are settled; a failure here means a family list changed, and the owners decide |
| 8 Block list | the id or version is blocked | the owners decide |
| **What approval writes** "Not shown" | Shape failed, or the clone's hand-off has no `--preview` | fix Shape; bring the clone to the registry's `main` |

When `verify` fails at its first step, the kit copy's own check, that is the registry's to fix, not the submission's.

## The rehearsal of 27 November 2026

The whole day was rehearsed on 27 November 2026 on a Linux computer, with FormBlocks' `main` of that day (version 0.5.0) standing in for the release commit, and run again from a clean data folder after the fixes it led to. Everything ran on copies: a fresh clone of FormBlocks whose `origin` was set to `https://github.com/nodemode-dev/formblocks.git` (its remote branches as last fetched), a copy of the registry at the head of its 0.6.0 work, standing in for its `main`, and shallow clones of formcompiler, formadaptor and formportal beside it.

What ran, in the order of this page, on the second run:

1. FormAnything served by its engine with a new, empty data folder, driven in headless Chrome with real clicks, once at 1280 by 800 and once at 1000 by 700, each with the processor slowed four times and the network at 400 ms and 50 kB/s: Home, Open folder; Family, Fetch the list, which read the 32 public apps from the network and said "Fetched now"; Spec; Check, Run the check (83 clauses, 0 MUST failed); Build; Submit. Layout shift over the whole walk: 0, counted with and without recent input, at both sizes.
2. In Submit: before anything was chosen, every item was ready but two notes, Credit (`nodemode-ai` offered from the newest commit that is not a merge) and Registry clone (the clone beside FormBlocks already in the field). **Use** and **Save credit** made both ready. **Prepare** wrote five files with nothing left out. **Check** passed all eight checks with the registry's own checker, and the hand-off's preview showed the three family files, formcompiler's check accepting the entry. The pull request's text and the registry's report held no folder of this computer.
3. In a terminal, in the registry clone: the branch, `git add` and `git commit` as Submit printed them (the commit held the five files and nothing else). After the commit, Submit's commands left out the fetch and branch steps, since the clone was on that branch.
4. As the reviewing owner, in the same clone: `tools/check.py --source` on a fresh clone of FormBlocks at the commit, with the three family checkouts and `--markdown`, passed all eight; `tools/handoff.py --source --formcompiler` wrote the hand-off, formcompiler's check accepting `apps/formblocks.json`; the approved row was pasted with `approved_by` `gbarnai` and committed on the branch; the hand-off then said `registry/approved.json` already holds its row, and `tools/registry.py check` found 0 problems. The three family files the hand-off wrote were byte for byte the ones Submit had shown.
5. The three family changes on scratch clones: formcompiler's `scripts/registry.py check` with `apps/formblocks.json` in place (38 entries, 38 valid); formadaptor's row, whose `ids --check` said `formblocks: in spec/ids.json, not in the registry` against formcompiler's `main` without the entry and "in step" with it; FormPortal's row, with `catalog/products.json` valid against its schema and the row equal to the hand-off's; and formadaptor's `manifest.py check` on FormBlocks' `agents/manifest.json`.
6. `tools/check.py` without `--source`, as `verify` runs it: the fetch of the private FormBlocks failed, check 2 failed and checks 3 to 6 did not run, which is what the pull request will show until 13 December.

What could not be run here, because it happens on GitHub or on another computer:

- any push, the submission's pull request, `verify` and `self-check` on GitHub, the compare page filling in the title and text from its address, `gh pr create` and `gh pr comment`, approving and merging;
- `git fetch` of the registry, which is private;
- the `candidate` environment and workflow;
- `fpush`, `formpr` and the three family pull requests on GitHub;
- `formai-build`, the drafts and their installers on macOS, Windows and Linux;
- FormAnything on macOS or Windows, and any `.bat` script.

What the rehearsal changed in FormAnything is listed in the 0.6.0 changelog.
