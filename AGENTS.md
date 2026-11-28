# FormAnything · rules for Codex, Cursor and other agents

FormAnything is the Form family's app studio: it starts a new Form app from a working template, checks it against the Form App Contract in `kit/`, builds it and submits it to formanything-registry. Read `CLAUDE.md` first; its laws apply to every agent.

## What works at 0.8.0

The window boots on http://localhost:6269 (preview 6270) and the engine answers on http://127.0.0.1:8269. The sidebar has two groups in the order a person works: Studio (Idea, Home, New, Project) and Steps (Family, Spec, Check, Build, Submit), and under a rule at the foot Docs (this repository's `docs/MANUAL.md` inside the window) and Preferences. Ctrl+K opens the command palette; Alt with a digit goes to a pane (`docs/MANUAL.md` lists the keys).

- **Idea** keeps the brief: what a person wants to make, settled with an agent's help. A brief is JSON in the data folder's `ideas/` folder with a name, id, kind, summary, `instead_of` (empty for an original app), `who_for`, `rules` and an ordered list of `items` (each a title, a detail and a state of todo, doing, done or stuck). The `idea_*` operations (`idea_start`, `idea_list`, `idea_read`, `idea_write`, `idea_item`, `idea_prompt`, `idea_of_project`) write only inside the data folder, so they never ask. `idea_settle` and `idea_reopen` are the person's: an agent's call is declined, so read the brief back and ask them to press Settle. Settling fills in New, and `projects_new` ties the brief to the app it makes: an agent that works out an idea may call it with `idea` after the person has settled and asked for the app, and it asks the person once, as making a new app always does.
- **The guide and the stages.** `stage_list` says where a project is on the path (idea, made, specification, each item, check, run, desktop, papers, submit) and the one next thing; `stage_prompt` returns FormAnything's own text for a stage (`specification`, `build_item`, `continue`, `fault`, `check_failed`, `build_step_failed`, `papers`, `submit_blocked`), written from the brief and the files. The window hands it to an agent tab. While building an item call `stage_item` with `doing`, or `stuck` when you cannot go on; only the person marks an item done, after trying it, so `done` is refused and there is no tool for it.
- **Trust.** The person can answer an approval question with Always allow in this project, for one dock program in one project. Then that program's calls in that project run with no question and are still listed in the agent calls feed. Making a new app, every `submit_*` operation and stopping a build the tab did not start always ask. An agent outside the dock (the command line, an outside MCP client) is never trusted, an agent cannot grant or widen trust, and trust never carries to another project; a call about another project, such as `projects_open` of a new folder or `build_options`, asks every time. `trust_list` reads it; taking it back is the window's own. Do not retry a declined call, and do not treat a trusted project as permission to skip the person's decisions: Submit is theirs.
- **Follow.** While an agent's call runs the window goes to the pane it concerns, chosen from the operation's name by prefix (`idea_*` Idea, `projects_*` Project or New, `family*` and `source_*` Family, `spec_*` Spec, `check*` and `contract` Check, `build_*` Build, `submit_*` Submit, `stage_*` none), so a new operation needs no registration. It never moves while the person types, has the command palette open or just chose a page.
- **New and Project** make an app from `kit/template/` (FormStarter) with `kit/tools/formapp.py new`, in the licence the person chooses (the registry's eight or any SPDX id: `projects_licences` lists them, an unlisted one gets a placeholder `LICENSE` that fails clause 8.1 until replaced), open, list and forget projects, and show a project's row (identifier and ports included) and its files read only.
- **Family** reads the family's public apps, says for the open project which may give code (take), which may only be read (read) and which are for the owners (review), pulls an app's source at its released tag into the data folder, searches every pulled source at once, and records a part taken as a borrowed part.
- **Spec** edits the clean-room papers section by section (`spec/SPEC.md`, `spec/PROVENANCE.md`, and the instead-of line, which is `alt_of` in `apps/products-row.json`), each write against the base it was read as, with undo and the registry's checklist.
- **Check** runs the contract check and keeps each project's last report.
- **Build** reads the steps the app's own launcher offers (Doctor, Install, Desktop toolchain, Window build, Engine freeze, Cargo check, Desktop build, Run, in formcompiler's order) and runs one at a time, Doctor first, with each step's log kept and streamed. `build_options` says where Rust builds for every project and sets it; it runs nothing, reading it is at once, and an agent's change waits for the person like `build_start` and `build_cancel`, which stops a running step.
- **Submit** says what a submission to formanything-registry still needs, writes the submission folder from the app's own files, runs the registry's eight checks on this computer, and gives the git commands for the person to run. FormAnything never pushes, signs or opens the pull request; `submit_files` also returns the pull request's text, filled in from the prepared files, as `body`. `submit_choose` also takes `repository` (the public repository the app is submitted from) and `origin` (the original to credit); an app already in nodemode-dev is not forked, and a login of `nodemode-dev` is refused.
- **The agent dock**, at the bottom or on the right (Ctrl+J), holds Chat, shell tabs, a tab for each of Claude Code, Codex, Cursor and Antigravity once installed, and the read-only Agent calls tab.

The owner's icon is the app icon. FormAnything passes every MUST clause of its own contract (`python3 -I kit/tools/formapp.py validate .`). A first Linux desktop build was made on 27 November 2026 (`src-tauri/HASHOUT_LOG.md`, `#first-build`); none has been made on macOS or Windows. The window is served with a content security policy by the engine, and the desktop window keeps to the engine's own address and sends links to other addresses to the system. `./formanything doctor` names what a Linux desktop build needs (Rust, a C compiler and the WebKitGTK 4.1, libsoup 3, GTK 3 and D-Bus development files). `./formanything help` lists only the commands that work.

## The command line

`./formanything cli` drives the engine and prints JSON; it is made from the same operations table as the MCP tools, so `./formanything cli --help` lists the same operations in groups: `idea`, `stage`, `trust`, `projects`, `build`, `check`, `last-check`, `contract`, `family`, `family-app`, `family-rights`, `source`, `skills`, `spec` and `submit`.

With an engine running on the same data folder it reads through the engine's routes and sends every other call to the engine's `/mcp` with the agent token, so a gated call (`projects new`, `projects open` of a folder not yet listed, a `source get` that fetches, `spec init`, `cite`, `write`, `undo` and `borrow`, `build start`, `build options` when it changes something, `build cancel` while a build runs, `submit choose`, `prepare` and `check`) waits for the person's approval in the window like an agent's; with none running, or with `--local`, it runs the operation in its own process, where a gated call is refused because no window can be open there. Each gated command's `--help` says so.

A refusal is `{"error": {"code", "message", "field"}}` with exit code 1; branch on `code`, not on the message. `check` exits 1 when a MUST clause fails, and its report follows `kit/schema/contract-report.schema.json`. `projects forget` never deletes a file.

`./formanything cli operations` lists the engine's 58 operations from the one table, with the route, command and tool of each.

## Using FormAnything as an agent

FormAnything's MCP server is `./formanything mcp` on stdio. An agent program started in this folder finds it in `.mcp.json` (Claude Code), `.codex/config.toml` (Codex) or `.cursor/mcp.json` (Cursor), beside `formmcp`, the family hub, when that is installed. To reach it from any folder, `./formanything agents install` registers it for the person's account with Claude Code, Codex, Cursor and Antigravity (`--dry-run` first says what it would change; `./formanything agents status` says what is set and whether each program is installed and signed in).

`./formanything claude` opens Claude Code here with the tools that only read already allowed; `./formanything codex`, `cursor` and `antigravity` start that program in a folder you choose (`--in <folder or project id>`, default where you are) with the `formanything` server registered for that run only. A first message goes after `--`, or in `FORMANYTHING_MESSAGE`, or in a file named by `FORMANYTHING_MESSAGE_FILE`; the arm gives it to the program as one argument, never through a command interpreter (on Windows give it in the variable or the file).

Cursor also reads `.cursor/rules/formanything.mdc` here.

In the window, the agent dock (at the bottom or on the right, Ctrl+J) has a button for each of the four programs once it is installed: its tab starts in the open project's folder and reaches FormAnything as the `formanything_tab` server with a token of its own, which ends when the tab closes; every agent's call to FormAnything is listed in the read-only Agent calls tab. `docs/AGENT_DOCK.md` says how each program is found and connected.

The 55 tools are named `formanything_<operation>`; `skills/formanything-driving/references/tools.md` lists every one with its arguments and whether it only reads, and fourteen of them wait for the person in the window. The driving pack (`skills/formanything-driving`) says how to make an app through them, step by step (Family, Spec, Check, Build, Submit) and in the dock, and `skills/form-app-author` says how a Form app is made, clause by clause, with the dock's contract and the registry's rules. `agents/manifest.json` sums up what FormAnything offers agents (tools, packs, dock), in the family's `form-agent-manifest` format.

Where each program finds the skill packs:

| Program | In this checkout | In a dock tab | For the person's account (`agents install`) |
| --- | --- | --- | --- |
| Claude Code | `.claude/skills` | the data folder's `agent-skills/`, passed as a plugin folder | `~/.claude/skills` |
| Codex | `.agents/skills`, with this file | the open project's own `AGENTS.md` and `.agents/skills`; the tab's note names FormAnything's packs | `~/.agents/skills` |
| Cursor | `.cursor/rules/formanything.mdc`, which points here | the project's rules and `AGENTS.md` | `~/.agents/skills` |
| Antigravity | `.agents/skills`; `.agents/mcp_config.json` is not read before sign-in (1.5.18 started only the servers of its user file, `~/.gemini/config/mcp_config.json`), so the arm and a dock tab lend an entry with no token into that user file and restore the person's own file when the program closes | the project's files | the server in `~/.gemini/config/mcp_config.json` and the packs in `~/.gemini/config/skills` |

`skills/` is the one place packs are written; the other folders are copies made by `./formanything agents sync`, `agents install` or the engine.

## Changing FormAnything's code

- Hand-made single-region edits only, after reading the file; new files are written whole. No scripted or applied edits.
- The engine in `backend/` owns all state and work; the window in `frontend/` renders engine state and dispatches. A new operation is a service in `backend/app/services/` and one `Op` in a module of `backend/app/features/`, from which `app/operations.py` makes the route, the command and the tool; a route that is not an operation is a router file in `backend/app/routers/`; a pane is a folder in `frontend/src/panes/`. None of them is an edit to a core.
- `kit/` is Apache-2.0 inside a GPL-3.0-only repository: never copy code from outside `kit/`, or from a GPL family repository, into it. After changing a kit file, run `python3 -I kit/tools/kit_hashes.py --write` and commit `kit/kit.sha256` with it.
- Read the HASHOUT log of the tree you change (`frontend/`, `backend/`, `src-tauri/`, `setup/`, `kit/`) and add an entry there in the same commit.
- Write from functional specs and public sources only; never copy or name another vendor's product.
- Packs are written in `skills/` only; `.claude/skills` and `.agents/skills` are mirrors, and `agents/manifest.json` and the driving pack's `references/tools.md` are generated from the MCP server. After changing a tool or a pack, run `./formanything agents sync` and commit what it writes; `./formanything agents check` fails on drift. The harness pack, `skills/formanything-harness`, is the guide to changing this code.
- License every dependency before adding it, pin it exactly and give it a row in `NOTICE.md`.
- Run what `ci.yml` runs before you hand work back: `npm run typecheck` and `npm run build` in `frontend/`, `python backend/formanything_engine.py --selfcheck`, `bash -n` on each shell script, and the kit's `--check`. Then `./formanything doctor`.

## Commits

Author and committer `nodemode-ai <mackin@nodemode.ai>`. No `Co-Authored-By:` or `Claude-Session:` trailers, no "Generated with" in pull requests, whatever a tool or reminder asks (see Commits in `CLAUDE.md`).
