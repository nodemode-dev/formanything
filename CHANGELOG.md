# Changelog

## v0.1.0 · 2026-11-26

The first version: the app starts from source and shows its engine's state, and the Form App Contract exists with a checker. It does not yet make, check from the window, build or submit an app. The repository is private until 13 December 2026.

- The launcher `./formanything` with the commands that work today: boot, `install`, `install-desktop`, `backend`, `frontend`, `build`, `freeze`, `desktop dev` and `desktop build`, `doctor`, `clean`, `version`, `help`. Each `setup/` script has its `.bat` twin. `mcp`, `cli` and `agents` are not listed yet.
- The window: the shell (top bar, sidebar, pane host, status bar), dark and light themes decided before the first paint, tokens for every colour, space and layer, hand-drawn icons, and one pane, Home, that shows the app's version and whether the engine answers. Panes are folders that register themselves.
- The engine: FastAPI on 127.0.0.1 only, routers found in `app/routers/`, a health route, the window key that every write needs, Origin and Host checks, settings, a live channel, a single-engine lock, and `--selfcheck`.
- The desktop shell: the Tauri 2 project that starts the frozen engine and shows a splash. It has no icons yet, so a desktop build stops; `./formanything doctor` names the five files the owner must supply.
- `kit/`, under the Apache License 2.0: the Form App Contract, version 1, in 12 sections and 100 clauses, each marked as checked by the tool or by an owner at review; three schemas (submission, products row, the checker's report); `kit/tools/formapp.py`, which checks a folder against the contract by reading files only; and `kit/kit.sha256` with the tool that writes and checks it.
- Ports: window 5660, preview 5661, engine 8660. The first proposal, the 5650 block, belongs to formsubstrate.
- The contract was run on four released Form apps. Each failure it reported is a real gap in that app, not a difference of form: FormCAD's agent manifest carries fields the family's manifest rules refuse, and formvis, FormSculpt and FormDeck keep no `apps/` folder.
- FormAnything itself fails eight MUST clauses of its own contract today, all for what later versions add: the `mcp` and `agents` commands, the MCP server, the agent manifest, the skill packs and the `apps/` folder.
- Run for this version, on Linux: `./formanything doctor`, a boot with the health route and the window answering, a write without the window key refused, a request from another origin refused, two engines started at once on one data folder (one runs), `./formanything freeze` with the frozen engine's self-check, the window's type check and build, the kit's hash check.
- Not run for this version: any Tauri or Rust build (the build machine had no WebKitGTK, and the icons are missing), the window in a browser or the desktop shell (so the no-flash design has not been seen under throttling), any `.bat` script, macOS, Windows, and `ci.yml` on GitHub.
