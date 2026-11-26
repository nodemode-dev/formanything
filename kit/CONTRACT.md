# Form App Contract, version 1

One contract for every whole app that joins the Form family. An author makes the app to it, FormAnything checks a project by it, formanything-registry checks a submission by it, and the owners review what no tool can judge. It describes what the family's released apps (FormCAD 0.31.0, FormVis 2.8.1, FormSculpt 1.27.0, FormDeck 0.46.3) already do; where they differ, it says which form it chose, and `HASHOUT_LOG.md` says why.

How to read a clause:

- **MUST** clauses are kept by every app. One MUST that fails stops a submission.
- **SHOULD** clauses are kept unless there is a reason, which the author gives in the submission's `README.md`. A SHOULD that does not hold is reported and does not stop anything.
- **tool** means `tools/formapp.py validate` checks the clause and names the file and line. **review** means an owner checks it when the submission is reviewed. Some clauses are both: the tool checks what it can read, the owner the rest.
- `<app>` is the app's registry name: the file name of its launcher, of its registry entry and of its releases. `<id>` is `<app>` in lower case.

The checker reads files only. It never runs, imports or builds anything of the app it checks.

## 1. What a Form app is

A Form app is a desktop program for one kind of work, built and released by the family's own pipeline. It has one engine that owns all state and work, one window that shows the engine's state and sends it commands, a launcher that installs, boots and builds it the same way on macOS, Linux and Windows, a command catalogue that agents reach through an MCP server and skill packs, and the family's laws written where its agents read them.

- **1.1** MUST, tool. The app has one registry name, `<app>`: the file name of its launcher at the root and of `<app>_oc_install`. It matches `^[A-Za-z][A-Za-z0-9.-]{1,40}$`.
- **1.2** SHOULD, tool. A new app's registry name is lower case, matches `^[a-z][a-z0-9-]{1,31}$`, and is also its catalogue id, so one word names the app everywhere. Older apps that differ keep their names.
- **1.3** MUST, review. The app does one kind of work well, says plainly what it sends over the network if it sends anything, keeps no tracking, and looks and behaves like a member of the family.
- **1.4** MUST, review. The app is built from its own source by formcompiler with the `contract` build mode (clause 2.4), on macOS, Linux and Windows, from a public repository that the family forks into `nodemode-dev` on approval (section 11).
