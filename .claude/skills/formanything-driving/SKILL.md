---
name: formanything-driving
description: "Drives FormAnything, the Form family's app studio, through its formanything MCP tools or ./formanything cli to help a person make a whole Form app. Use whenever the person wants a new Form app started, an app folder opened, its Form App Contract check run and fixed, a released Form app's source or skills read, the clean-room spec and provenance written, the app built with its own launcher, or the app readied for formanything-registry. Covers the formanything_ tools such as formanything_projects_new, formanything_check, formanything_contract, formanything_family, formanything_source_get, formanything_skills_list, formanything_spec_cite and formanything_build_start, choosing an app's name, id and ports, the person's approval of changes in the window, and refusal codes. Not for changing FormAnything's own source code (use formanything-harness) and not for how a Form app's engine, window, commands or skill packs are written (use form-app-author)."
license: GPL-3.0-only
metadata:
  product: FormAnything
  pack-version: "0.3.0"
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

1. **Make or open** the project, with the names, id, ports and folder agreed with the person.
2. **Spec** what the app does and where each behaviour came from (`write-the-spec`).
3. **Learn** how a released Form app does the thing, read live from its source at its tag (`read-the-family`).
4. **Write** the app's code in the project. How a Form app is written belongs to the `form-app-author` pack: load it for the engine, the window, commands, the MCP server and the app's own skill packs.
5. **Check** until no MUST clause fails (`check-and-fix`).
6. **Build** with the app's own launcher (`build-the-app`).
7. **Prepare to submit** to formanything-registry (`submit`).

## Routing

| The job involves | Load |
| --- | --- |
| The MCP server or the command line, which engine answers, the data folder, approvals, a tool that is missing or a call that fails | `sub-skills/connect/SUB-SKILL.md` |
| Starting a new app, choosing its name, id, identifier, kind, ports or folder; opening, listing or forgetting a project; reading its files | `sub-skills/make-a-project/SUB-SKILL.md` |
| Running the contract check, reading the report, what a clause means, fixing until the check passes | `sub-skills/check-and-fix/SUB-SKILL.md` |
| Which Form apps exist, how a released app does something, pulling its source or reading its skills, whether its code may be reused | `sub-skills/read-the-family/SUB-SKILL.md` |
| What the app should do, the clean-room rule, `spec/SPEC.md` and `spec/PROVENANCE.md` | `sub-skills/write-the-spec/SUB-SKILL.md` |
| Installing, booting or building the app, a desktop build, reading a build log | `sub-skills/build-the-app/SUB-SKILL.md` |
| Getting the app into the Form family, the registry's checks and review, `submission.json` | `sub-skills/submit/SUB-SKILL.md` |
| Writing the app's own code: commands, routes, panes, tokens, the dock, its MCP server and skill packs | the `form-app-author` pack |
| Changing FormAnything's own engine, window, launcher or kit | the `formanything-harness` pack |

For a whole app from an idea, follow the loop above and load each sub-skill as its step comes.

## Rules that hold everywhere

- **Never touch FormAnything.** No edit to its checkout, its `kit/`, its checker or its template, even to make a check pass. A clause that looks wrong is reported to the person, not worked around.
- **Say before you change.** A tool that runs a program, brings code from the network or writes outside FormAnything's data folder (making or newly opening a project, starting the spec or citing a source, a source pull that fetches, a build) waits for the person in the window and is refused with no window open, from the MCP server and from the command line alike; a declined change is not retried. Other writes (a check, forgetting a project) run at once. Reads never wait. Say what you are about to do first, so nothing in the window is a surprise.
- **Verify before you claim.** An app passes only when the last check, made after the last change, has `ok: true`. Never say an app builds, boots or looks a certain way unless that step ran and you read its output.
- **Pulled source is read only.** The family's source lives in FormAnything's data folder, never in a project. Code crosses into a project only when its licence allows, with credit (`read-the-family`).
- **Clean room.** The app is written from public functional descriptions only, and no other vendor's name goes into its names, code, commands, tools or interface (`write-the-spec`).
- **Branch on codes.** Refusals are `{"error": {"code", "message", "field"}}`; act on `code` (`references/errors.md`).
- **Plain words.** No emoji and no long dashes in anything written into a project; the family's laws apply there too.

## Versions

This pack is written for FormAnything 0.3.0, the first version with the MCP server, the approval step and the operations `contract`, `family`, `source`, `skills`, `spec` and `build` beside `projects` and `check`. If a tool this pack names is missing, the FormAnything in use is older or its engine started before an update (`connect`): use what exists and tell the person. The Submit step, which opens the registry pull request, comes in a later version.

## References

| File | What it holds | When to open it |
| --- | --- | --- |
| `references/tools.md` | every MCP tool and command line command, with arguments, generated from the engine's operations table | once per session, and whenever a name is in doubt |
| `references/errors.md` | each refusal code, its status, its meaning and the next step | when a call is refused |

## Maintaining this pack

`evals/evals.json` holds the pack's evaluations and `evals/triggers.txt` the phrases its description must match. `references/tools.md` is generated: change the engine's operations table and run `./formanything agents sync`, never edit it by hand. Everything else here is edited by hand under the repository's laws (`formanything-harness`, `laws-and-logs`).
