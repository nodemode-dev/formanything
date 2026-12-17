# The steps

An open app has its own workspace. Its toolbar holds the steps in order: Overview, Brief, Family, Spec, Check and Build, with Submit as the white button at the right. Home, Ideas and Projects in the sidebar are where you start and come back. A one-line guide under the toolbar shows where the app is and hands the next stage to an agent; see [[Manual-From-an-Idea]]. Each step fills the same frame, a column at the left, the content in the centre, a column at the right, and a bottom panel with Problems, Build Log and Activity. Each step is a page of the window, a command under `./formanything cli`, and a tool named `formanything_<operation>`; all three are made from one table of operations, so they do the same thing. `./formanything cli operations` prints the table.

| Step | Pane | Command line | What it does |
| --- | --- | --- | --- |
| Idea | Ideas and Brief | `idea start`, `list`, `read`, `write`, `item`, `prompt`, `project` | the brief: what the person wants, settled with an agent; settling is the person's own and fills in New |
| Stages | the guide | `stage list`, `stage prompt`, `stage item` | where the app is on the path, FormAnything's text for a stage, and marking an item being built or stuck; ticking an item done is the window's own |
| Make | New | `projects new`, `projects ports`, `projects licences` | writes the app from the kit's template under the licence you choose, on a free block of ports |
| Open | Home | `projects open`, `list`, `show`, `forget`, `tree`, `file` | adds a folder that holds a Form app, reads its row and files; forgetting removes only the list entry |
| Family | Family | `family`, `family-app`, `family-rights`, `source get`, `source search-all` | the family's public apps, what your app may take from each, their source to read |
| Spec | Spec | `spec init`, `read`, `write`, `undo`, `cite`, `borrow` | the clean-room papers, one section at a time |
| Check | Check | `check`, `last-check`, `contract` | the Form App Contract, clause by clause, kept as the project's last check |
| Build | Build | `build steps`, `start`, `status`, `cancel` | the app's own launcher, one step at a time, each with its log |
| Submit | Submit | `submit status`, `choose`, `prepare`, `check`, `files`, `commands` | what a submission needs, the folder, the registry's checks, the commands you run |

## Family

The pane reads one public file, `family.json`, and keeps a copy. For the open project it counts three verdicts: take (code may come from that app), read only, and review. For a new Apache-2.0 app, the run for this page gave 25 take, 7 read only and 0 review among 32 apps. The rule is in one sentence on the pane: an Apache-2.0 app takes code only from Apache-2.0 family repositories and reads the rest. Pulling a source brings it at its released tag into FormAnything's data folder, never into the project, after you allow it. When you take code from a pulled source, record it in Spec as a borrowed part, which writes its repository, tag, commit and licence into the app's spec/PROVENANCE.md.

## Spec

Start the spec writes the app's spec/SPEC.md and spec/PROVENANCE.md from templates. A checklist, read from the project's files, shows what the registry will ask for: the instead-of line, the clean-room statement, a provenance entry for every borrowed part, every cited source listed, then the goal, non-goals, audience and features. In a run, writing the goal in the pane and pressing Ctrl+S saved that one section, moved the count to "3 of 8 done" and put Undo at 1. Every section is saved on its own into the project's files, so the spec travels with the app's repository.

## Check

A new app passes. A failing MUST clause blocks the build step's band and names what to do; a clause that only an owner can judge is listed as Review and does not fail the check. `./formanything cli check <id or folder>` exits 1 when a MUST clause fails.

## Build and Submit

See [[Manual-Building]] and [[Manual-Submitting]]. On Android, Build, Submit's git steps and pulling a family app's source are not available and say so; see [[Manual-Android]].
