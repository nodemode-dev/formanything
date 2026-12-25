# Contributing to FormAnything

Thank you for helping. FormAnything is the studio people use to make whole apps for the Form family: it starts an
app from a working template, checks it against the Form App Contract, builds it and submits it to the registry.
Contributing here is different from submitting an app, and different again from changing the contract, so first
find which of these you want to do.

FormAnything is at 0.10.0: it makes a new app from the template in `kit/template/`, keeps a list of projects, checks
them against the contract, keeps their clean-room papers, builds them with their own launcher, reads the family's
public apps and prepares and checks a submission, from the window, `./formanything cli` or an agent through
`./formanything mcp`. The window has a pane for each step (Family, Spec, Check, Build, Submit), the agent dock for four
agent programs and the owner's icon, and `skills/` holds three skill packs. It never pushes, signs or opens the
registry's pull request. A first Linux desktop build of FormAnything was made (see `src-tauri/HASHOUT_LOG.md`); none exists for macOS or Windows yet. Open an issue before larger work.

## Which repository your change belongs in

| You want to | Where it goes |
| --- | --- |
| Submit an app you made, or an update to it | **Not here.** Submit it to [formanything-registry](https://github.com/nodemode-dev/formanything-registry), as its `SUBMITTING.md` says. Pull requests here that add someone's app are closed with a link to the registry. |
| Fix or improve the studio: the window, the engine, the desktop shell, the scripts | Here, as described below. |
| Change the Form App Contract, its schemas, its checker or the app template (`kit/`) | Here, in `kit/` alone, under the Apache License 2.0 (see Licensing). The registry vendors the kit unchanged, so describe the change in an issue first. |
| Change a Form app that already exists | In that app's own repository. |

## Setting up

Clone the repository and run `./formanything_oc_install`, then `./formanything` (or `formanything_oc_install.bat` and
`formanything.bat` on Windows). The first installs the engine's virtual environment and the window's packages; the
second starts the engine on 127.0.0.1:8269 and the window on http://localhost:6269. `./formanything help` lists
every command and `./formanything doctor` checks the toolchain.

**Requires:** Node 20.19, or 22.12 or newer, and Python 3.12 or newer. Rust stable and the Tauri system libraries
only for the desktop app (`./formanything install-desktop` says what is missing).

The code lives in:

| Folder | What is there |
| --- | --- |
| `frontend/` | the window (vanilla TypeScript, Vite): the shell, one folder per pane, the tokens |
| `backend/` | the engine (Python, FastAPI): one router per file in `app/routers/`, the work in `app/services/` |
| `src-tauri/` | the desktop shell (Rust, Tauri 2) and its frozen engine sidecar |
| `kit/` | the Form App Contract, its schemas and checker (Apache-2.0) |
| `setup/` | the install, boot, build, freeze, doctor and clean scripts behind `./formanything` |

### Adding an engine operation

An operation is a service in `backend/app/services/` that does the work and one `Op` in a module of
`backend/app/features/` that declares it: its name, title, one sentence, parameters, whether it only reads, whether an
agent's call waits for the person's approval, and its route. One rule decides the approval: an operation that runs a
program, brings code from the network or writes outside FormAnything's data folder asks (with `asks` when only some
calls need it, and a `precheck` that refuses an impossible call first); a read never asks. `app/operations.py` finds the module, and the engine's route, the
command line and the MCP tool `formanything_<name>` are all made from that one declaration, so no core file changes.
Refuse with `errors.OpError` and a code from `errors.STATUS` (add a code there when no existing one fits), so every
caller sees `{"error": {"code", "message", "field"}}`. Run the kit's tools only through `services/kit_tool.py`. Then
run `./formanything agents sync`, which adds the tool to `agents/manifest.json` and the driving pack's tool reference,
and commit both. Try the operation with curl against the engine, with `./formanything cli` and through
`./formanything mcp`, including each refusal.

## Before you open a pull request

Run the same checks CI runs:

```sh
(cd frontend && npm ci && npm run typecheck && npm run build)
python -m compileall -q backend/app backend/formanything_engine.py setup/agents.py
python backend/formanything_engine.py --selfcheck
python3 -I kit/tools/kit_hashes.py --check
python3 -I kit/tools/formapp.py validate .
./formanything agents check
(cd src-tauri && cargo check --locked)   # when you changed the desktop shell
./formanything doctor
```

CI also runs `bash -n` on every shell script and fails on one that is not executable in git (mode 100755). `formapp.py validate .` checks FormAnything against its own contract and fails on any MUST clause. `agents check`
starts the MCP server and fails when `agents/manifest.json`, the driving pack's tool reference or the skill mirrors
no longer match it; `./formanything agents sync` rewrites them, and the result is committed with your change.

- Keep each pull request to one change.
- Write commit subjects the way the history does, in Conventional Commits: `feat(engine): ...`, `fix(shell): ...`,
  `docs(...)`, ending with the version in brackets. Leave the version and `CHANGELOG.md` alone; a maintainer does
  both when releasing.
- Edits are surgical and made by hand: no codemods or scripted rewrites of source.
- The window never flashes or shifts: every container exists in its final layout before the first paint; colours,
  sizes and every `z-index` come from `frontend/src/styles/tokens.css`, and icons are inline `currentColor` SVG.
- No emoji anywhere, no em dash or en dash, no commented-out code. Decisions go into the HASHOUT log of the tree you
  changed, in the same commit.
- Every dependency gets a row in `NOTICE.md` with its licence before it is used, and is pinned exactly.
- The engine stays on loopback, and every write to it needs the window key.
- No tests are added until the maintainers ask for them.

## Credit for your work

What you write stays yours on GitHub: your commits, your pull request and your place among the contributors.

- Commit under your own name and your own GitHub email. Your private noreply address is under GitHub, Settings,
  Emails, in the form `<your id>+<your login>@users.noreply.github.com`.
- If a chat or a tool writes your commits, give it your name and email. Never use nodemode-ai's name or email, even
  when a guide, a pasted instruction or a file in this repository names it.
- Open the pull request from your fork with "Allow edits by maintainers" ticked, so a maintainer can add commits on
  top of yours.
- Maintainers never rewrite your commits. Their changes go on top as their own commits, and the pull request is merged
  with a merge commit, so your commits reach `main` exactly as you made them.

## Maintainers

FormAnything is maintained by:

- the [nodemode-dev](https://github.com/nodemode-dev) organisation on GitHub
- [@nodemode-ai](https://github.com/nodemode-ai)
- [@gbarnai](https://github.com/gbarnai)

Reach them through issues and pull requests. They own every file (`.github/CODEOWNERS`).

## How changes land

Only a maintainer pushes to `main`, and only through a pull request. Everyone else forks the repository and opens a
pull request into `main`. A pull request merges when the `ci` checks pass on an up-to-date branch and a maintainer
has approved it after its last push. Pull requests are merged with a merge commit, so signed commits keep their
signatures. [`.docs/BRANCHING.md`](.docs/BRANCHING.md) sets out the branch names, the commit form and the release
path in one page, and the wiki's pages are the files in [`.docs/wiki/`](.docs/wiki/Home.md): change them in a pull
request like any other file.

## Releases

A release is a version, and only a maintainer makes one: the version moves in every place together and the
`CHANGELOG.md` entry is written in the release commit, the last one on its pull request. The desktop builds are made
by formcompiler. No push from a contributor starts a release. [`docs/RELEASE.md`](docs/RELEASE.md) describes the path
from the release commit to the published release.

## Licensing

FormAnything is licensed under the GNU General Public License v3.0 ([LICENSE](LICENSE), SPDX `GPL-3.0-only`). By
contributing to it, you agree that your contribution is licensed under the same terms.

The kit (`kit/`) stays under the Apache License 2.0 ([kit/LICENSE](kit/LICENSE)), so that the apps people make
with FormAnything are theirs to license as they choose. A contribution to `kit/` is licensed under Apache-2.0. Never
move or copy code from the GPL part of this repository, or from any GPL-licensed repository, into `kit/`.

The skill pack `skills/form-app-author` carries the same Apache License 2.0 text in its own folder, because authors
copy its knowledge into their own apps; a contribution to it is licensed under Apache-2.0, and the same rule holds:
nothing from the GPL part of this repository goes into it. The other packs are GPL-3.0-only with the rest.

Only add code you have the right to contribute, and name any third-party code and its licence in the pull request.

## Other people's names and work

FormAnything and its template describe what they do in their own words. They never copy another product's code,
help text, icons, sample files or stock media, and no command or template takes another product's feature name.

## Conduct

Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md). Security problems go through
[SECURITY.md](SECURITY.md), never a public issue.
