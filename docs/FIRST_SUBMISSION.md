# The first submission: FormBlocks on 8 December 2026

On 8 December 2026 FormBlocks is submitted to formanything-registry with FormAnything's Submit step. It is the first use of FormAnything and the first submission the registry receives. This page is the runbook for that day and the three days after it: what must be true first, every screen and command in order, what each of the two owners does, and what to do when a check fails.

FormAnything prepares and checks the submission and prints the commands. It never pushes, never signs, never runs `gh` and never opens a pull request: every push, commit signature and pull request on this page is made by an owner, by hand. Nobody creates a `compile_v*` branch, starts a release workflow, squashes or force pushes at any point; every pull request is merged with a merge commit.

## Contents

- [Who does what](#who-does-what)
- [What must be true first](#what-must-be-true-first)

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
