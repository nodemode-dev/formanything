# Glossary

The words this pack uses, one meaning each. Family repositories are named as the family names them.

| Word | Meaning |
| --- | --- |
| Form app | A desktop program of the Form family for one kind of work: one engine, one window, a launcher, a command catalogue, an MCP server, skill packs, the laws in `CLAUDE.md`. Built and released only by formcompiler. |
| the contract | The Form App Contract, version 1: `kit/CONTRACT.md` in FormAnything. Twelve sections of numbered clauses. |
| clause | One numbered rule of the contract, such as 6.11. Marked MUST or SHOULD, and tool or review. |
| MUST | A clause every app keeps. One that fails stops a submission. |
| SHOULD | A clause kept unless there is a reason, which the author writes in the submission's `README.md`. Reported, never blocking. |
| tool, review | Who checks a clause: `formapp.py validate` (tool), or an owner reading the app (review). Some clauses are both. |
| the kit | FormAnything's `kit/` folder, Apache-2.0: the contract, the schemas, `tools/formapp.py`, `tools/kit_hashes.py`, `kit.sha256` and the template. The registry keeps an unchanged copy. |
| the checker | `kit/tools/formapp.py validate`. Reads files only, never runs anything of the app. |
| the template | `kit/template/`, the app FormStarter: id `formstarter`, ports 6280, 6281 and 8280, kind `starter`. |
| FormStarter | The template as an app. A new app is FormStarter copied and renamed by `formapp.py new`. |
| id | The app's catalogue id, launcher and registry name, `[id]`: lower-case letters and digits, `formdemo`. |
| display name | The app's name as people read it, `[Name]`: one word of letters and digits, `FormDemo`. |
| identifier | The bundle identifier, reverse domain: `ai.nodemode.[id]` by default. |
| kind | The catalogue group FormPortal lists the app under, such as `cad` or `bricks`. |
| engine | The Python and FastAPI service in `backend/`, bound to 127.0.0.1. Owns every document, process and piece of state. |
| window | The vanilla TypeScript and Vite interface in `frontend/`. Renders engine state and dispatches commands; keeps no truth of its own. |
| shell | Two things, kept apart by context: the Tauri 2 desktop shell in `src-tauri/`, and the window's frame of hosts written by `app.ts` (top bar, panel, main area, status bar). |
| document | The state the engine owns for the person's work, with a revision that rises on every change. The starter's is a list of notes. |
| revision | The document's change counter. The live channel announces it; the window reloads when it differs. |
| command | One action in the catalogue: id `area.verb`, title, one sentence, typed parameters, read-only or not. |
| catalogue | The one list of commands, in `backend/app/cmd/`. The palette, the MCP tools, the command line and the skills' references are made from it. |
| live channel | The engine's WebSocket at `/api/live`, which tells the window the document changed. |
| window key | The token every engine write needs in the `x-[id]-token` header; given to the window at start. |
| outside agent | An agent program that reaches the app through MCP, not through the window. Its changes wait for the person's approval. |
| MCP server | `./[id] mcp` on stdio and `POST /mcp` on the running engine: six fixed tools named `[id]_...` and one `cmd_` tool per command. |
| read-only tool | A tool that changes nothing; it never asks the person. |
| approval-gated tool | A tool that changes the person's work; an outside agent's call waits for the person in the window. |
| manifest | `agents/manifest.json`, format `form-agent-manifest`, written by `agents sync` and never by hand. |
| agents sync | `./[id] agents sync`: writes the manifest and the command reference and mirrors the packs. `--check` (or `agents check`) only checks. |
| skill pack | A folder in `skills/` with a `SKILL.md` that routes to `sub-skills/[name]/SUB-SKILL.md`. |
| harness pack | `skills/[id]-harness`: for an agent changing the app's code. |
| driving pack | `skills/[id]-driving`: for an agent using the running app through MCP. |
| mirror | The generated copies of `skills/` in `.claude/skills` and `.agents/skills`. Never edited. |
| dock | The family's shared agent dock module in `frontend/src/dock/`: terminal, agent program and chat tabs. Copied unchanged. |
| adapter | `frontend/src/dock-adapter.ts`, the app's own file that connects the dock to its engine. |
| tokens | The custom properties in `frontend/src/styles/tokens.css`: every colour, space, size and `--z-*` layer. |
| zero DOM flash | Every container in its final layout before the first paint, filled and patched in place, never rebuilt. |
| HASHOUT log | `HASHOUT_LOG.md` beside the code: why a thing is the way it is, newest entry first, in the same commit. |
| SEDO | Hand-made single-region edits only, after reading the file; new files written whole. |
| clean room | Writing an app from functional specs made from public sources, never from another product's code, text, art or data. |
| spec | `spec/SPEC.md`: what the app does, as outcomes a person can observe, each line with its source. |
| provenance | `spec/PROVENANCE.md` in the app, and `PROVENANCE.md` in the submission: the public sources and what each established. |
| version | `x.yy.z`: single digits around a middle of 0 to 99, carried like a counter (2.40.9 then 2.41.0). |
| version sites | The eight places a version is written by hand in one commit (contract section 7). |
| registry entry | `apps/[id].json`, the app's proposed file for formcompiler's `apps/`. |
| products row | `apps/products-row.json`, the app's proposed row in FormPortal's `catalog/products.json`. |
| submission | `submissions/[id]/` in formanything-registry: `submission.json`, `README.md`, `PROVENANCE.md`, `CHANGELOG.md`, a screenshot. Points at one commit of a public repository. |
| the eight checks | The registry's `tools/check.py`: shape, repository, contract, entry, dependencies, refusals, names, block list. |
| the fork | `nodemode-dev/[repo]`, the family's fork of an approved app; what formcompiler builds. Later changes are pull requests to it. |
| formcompiler | The family's one build and release pipeline. |
| FormPortal | The family's installer and catalogue. |
| formadaptor | The family's description of its apps for agents (`spec/ids.json`). |
| form.ext | The family's extension studio; its Apache-2.0 `contract/` kit says how an app hosts extensions. |
| extension | A `.formpkg` package that runs in a sandboxed frame inside a host app, through the Form Extension Contract, API 1. |
| sidecar | The planning folder kept outside the repository: `DEV_PLAN.md`, `BUILD_NOTES.md`, the root HASHOUT log. |
