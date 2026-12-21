---
name: formanything-driving
description: "Drives FormAnything, the Form family's app studio, through its formanything MCP tools or ./formanything cli to help a person make a whole Form app. Use whenever the person has an idea for an app or wants a new Form app started or opened, what it may take from the Form family, a released Form app's source read, its spec sections written, its Form App Contract check run and fixed, its build steps run, or its submission to formanything-registry prepared and checked. Covers the brief and the stage texts, the steps Family, Spec, Check, Build and Submit, tools such as formanything_idea_write, formanything_stage_item, formanything_projects_new, formanything_spec_write and formanything_submit_prepare, the dock's four program tabs, the person's approval and Always allow, and refusal codes. Not for changing FormAnything's own source code (use formanything-harness) and not for how a Form app's engine, window, commands or skill packs are written (use form-app-author)."
license: GPL-3.0-only
metadata:
  product: FormAnything
  pack-version: "0.13.0"
  audience: operating agent
---

# Driving FormAnything

FormAnything is the Form family's app studio. Its engine keeps a list of projects in its data folder, makes a new Form app from the kit's template, checks an app against the Form App Contract clause by clause, reads the family's released apps, keeps the app's clean-room papers, and runs the app's own build. The window, the command line and the MCP server are three surfaces over that one engine, so what an agent does the person sees in the window at once.

This pack is for an agent that uses FormAnything to help a person make an app. It never touches FormAnything's own source, kit or checker: every change lands in the person's project folder. To change FormAnything itself, load `formanything-harness` instead.

## Layout

```
formanything-driving/
  SKILL.md               this file: the loop, the routing, the rules
  references/tools.md    every tool and command with its arguments, written by ./formanything agents sync
  references/errors.md   every refusal code and the next step
  sub-skills/[name]/SUB-SKILL.md
  evals/                 the pack's own evaluations, for maintaining it
```

Paths that start with `references/` resolve from this pack's root, also when a sub-skill names them.

## Start every job

1. Connect (`sub-skills/connect/SUB-SKILL.md`): one `formanything_projects_list` call, or `./formanything cli projects list`. Know which data folder is in use, and ask the person to keep the FormAnything window open for the tools that need their approval.
2. Read `references/tools.md` once per session for the exact tool and argument names. The live tool list wins over it; never guess a name.
3. Find or make the project (`make-a-project`), then check it (`check-and-fix`) before and after every piece of work.

## The loop

The window's sidebar has the same order: Idea, Home, New and Project under Studio, then the steps Family, Spec, Check, Build and Submit.

0. **Idea:** a person with only an idea settles a brief with you (`idea-step`): who it is for and an ordered list of what a person must be able to do. Only they settle it. From then on FormAnything hands you one stage at a time as a text it writes from the brief (`stages`), and the person tries each item and ticks it.
1. **Make or open** the project, with the names, id, ports and folder agreed with the person (`make-a-project`).
2. **Family:** what the project may take from the family, and how a released Form app does the thing, read live from its source at its tag (`family-step`, `read-the-family`).
3. **Spec** what the app does and where each behaviour came from, section by section (`spec-step`, `write-the-spec`).
4. **Write** the app's code in the project. How a Form app is written belongs to the `form-app-author` pack: load it for the engine, the window, commands, the MCP server and the app's own skill packs.
5. **Check** until no MUST clause fails (`check-and-fix`).
6. **Build** with the app's own launcher, Doctor first, one step at a time (`build-step`, `build-the-app` for a failed log).
7. **Submit:** prepare and check the folder for formanything-registry, and give the person the commands (`submit-step`, `submit`).

## Routing

| The job involves | Load |
| --- | --- |
| The MCP server or the command line, which engine answers, the data folder, approvals, a tool that is missing or a call that fails | `sub-skills/connect/SUB-SKILL.md` |
| A person with only an idea, the Idea pane, writing or changing a brief, its list of what a person must be able to do, settling | `sub-skills/idea-step/SUB-SKILL.md` |
| A text FormAnything handed you (the specification, an item, continue, a fault, a failed check or step, the papers, what Submit lacks), where the project is on the path, marking an item doing or stuck | `sub-skills/stages/SUB-SKILL.md` |
| Running in a dock tab, the agent programs (Claude Code, Codex, OpenCode, Grok Build, Cursor, Antigravity, Ollama) and what each gets, the Install buttons, a missing program button, inside against outside | `sub-skills/agent-dock/SUB-SKILL.md` |
| FormAnything on Android (tablet, phone, DeX, Chromebook), Termux agents, a language model provider or its key, the Assistant, the menus and titlebar on Linux, Windows or macOS | `sub-skills/android-providers-menus/SUB-SKILL.md` |
| Starting a new app, choosing its name, id, identifier, kind, ports or folder; opening, listing or forgetting a project; reading its files | `sub-skills/make-a-project/SUB-SKILL.md` |
| What the project may take from the family, take, read and review verdicts, searching every pulled source, recording a borrowed part | `sub-skills/family-step/SUB-SKILL.md` |
| Which Form apps exist, how a released app does something, pulling its source or reading its skills | `sub-skills/read-the-family/SUB-SKILL.md` |
| Writing or changing a spec section, the instead-of line, the registry's checklist, undo, a write refused on `base` | `sub-skills/spec-step/SUB-SKILL.md` |
| What the app should do, the clean-room rule, what belongs in `spec/SPEC.md` and `spec/PROVENANCE.md` | `sub-skills/write-the-spec/SUB-SKILL.md` |
| Running the contract check, reading the report, what a clause means, fixing until the check passes | `sub-skills/check-and-fix/SUB-SKILL.md` |
| Running Doctor, Install, the builds, the freeze or Run; a step that will not start; following a step's log | `sub-skills/build-step/SUB-SKILL.md` |
| Why a step failed, a pasted build log | `sub-skills/build-the-app/SUB-SKILL.md` |
| What is still missing for the registry, the registry clone and credit, Prepare, Check, the pull request commands | `sub-skills/submit-step/SUB-SKILL.md` |
| What the registry asks for and checks, its review, and what happens after approval | `sub-skills/submit/SUB-SKILL.md` |
| Writing the app's own code: commands, routes, panes, tokens, the dock, its MCP server and skill packs | the `form-app-author` pack |
| Changing FormAnything's own engine, window, launcher or kit | the `formanything-harness` pack |

For a whole app from an idea, follow the loop above and load each sub-skill as its step comes.

## Rules that hold everywhere

- **Never touch FormAnything.** No edit to its checkout, its `kit/`, its checker or its template, even to make a check pass. A clause that looks wrong is reported to the person, not worked around.
- **Some steps are only the person's.** Settling or reopening a brief and ticking an item done are theirs: an agent's call is declined or has no tool. Mark an item `doing` or `stuck` with `formanything_stage_item` and say what you changed so they can try it.
- **Trust is theirs too.** The person may answer Always allow in this project for your program, and then your gated calls in that project run at once from a dock tab. Making a new app, every Submit step and stopping a build you did not start still ask, and nothing outside the dock is ever trusted. You cannot grant it. Never treat it as leave to decide for them (`agent-dock`).
- **Say before you change.** A tool that runs a program, brings code from the network or writes outside FormAnything's data folder (making or newly opening a project, any spec write, a source pull that fetches, a build step, stopping a running build step, a change to where Rust builds, the Submit step's choose, prepare and check) waits for the person in the window and is refused with no window open, from the MCP server and from the command line alike; a declined change is not retried. Other writes (a check, forgetting a project) run at once. Reads never wait. Say what you are about to do first, so nothing in the window is a surprise.
- **Verify before you claim.** An app passes only when the last check, made after the last change, has `ok: true`. Never say an app builds, boots or looks a certain way unless that step ran and you read its output.
- **Pulled source is read only.** The family's source lives in FormAnything's data folder, never in a project. Code crosses into a project only when `family_rights` says take, recorded as a borrowed part with credit (`family-step`).
- **The pull request is the person's.** FormAnything never pushes, signs or opens a pull request, and neither does an agent following this pack: give the commands (`submit-step`).
- **Clean room.** The app is written from public functional descriptions only, and no other vendor's name goes into its names, code, commands, tools or interface (`write-the-spec`).
- **Branch on codes.** Refusals are `{"error": {"code", "message", "field"}}`; act on `code` (`references/errors.md`).
- **Plain words.** No emoji and no long dashes in anything written into a project; the family's laws apply there too.

## Versions

This pack is written for FormAnything 0.14.0: 62 tools, fourteen of them waiting for the person, with ideas and their rounds, the stage texts with the review, the project workspace's steps (Overview, Brief, Family, Spec, Check, Build, Submit) in the window, the agent dock's seven programs and its Assistant, and the Android app. 0.14.0 added `stacks_list` and `stacks_suggest` (the starter kits) and the `stack` argument of `projects_new`; 0.13.0 added no tool and had 60. 0.10.0 changed the window's layout and look, not the tools; 0.9.0 had the same 60. 0.8.0 had 55 tools, without `idea_propose`, `kit_fixes`, `missed_list`, `icon_state` and `build_tools`. 0.7.0 and 0.6.0 had 42 tools, without the `idea_`, `stage_` and `trust_` tools. 0.5.0 had 41 tools, without `build_options`. 0.4.0 had 40 tools, without `projects_licences`; 0.3.0 had 27 tools and no `family_rights`, `source_search_all`, `spec_write`, `spec_undo`, `spec_borrow`, `build_steps` or `submit_` tools, and ran a build as one job. If a tool this pack names is missing, the FormAnything in use is older or its engine started before an update (`connect`): use what exists and tell the person.

## References

| File | What it holds | When to open it |
| --- | --- | --- |
| `references/tools.md` | every MCP tool and command line command, with arguments, generated from the engine's operations table | once per session, and whenever a name is in doubt |
| `references/errors.md` | each refusal code, its status, its meaning and the next step | when a call is refused |

## Maintaining this pack

`evals/evals.json` holds the pack's evaluations and `evals/triggers.txt` the phrases its description must match. `references/tools.md` is generated: change the engine's operations table and run `./formanything agents sync`, never edit it by hand. Everything else here is edited by hand under the repository's laws (`formanything-harness`, `laws-and-logs`).
