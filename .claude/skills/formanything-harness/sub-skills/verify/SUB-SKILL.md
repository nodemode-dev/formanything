---
name: verify
description: "Proving a change to FormAnything before reporting it: the doctor, compileall and the engine's self-check, the window's type check and build, looking at the window headless under 4x CPU and network throttling with a layout-shift observer, the command line and MCP server as end-to-end checks, ./formanything agents check, the kit's hash check and its contract checker, and the skill gates. Use before saying any change to FormAnything works, and before every commit."
---

# verify

## Purpose

Turn "it should work" into output you have read. Hands back each check run, its result, and what could not be run here and why.

## Preconditions

The checkout is installed and, for the window and end-to-end checks, an engine of your own is running (`install-and-boot`, on a shared machine with your own `FORMANYTHING_PORT` and `FORMANYTHING_HOME`).

## The checks ci.yml runs, in one command

```bash
python3 skills/formanything-harness/scripts/verify.py              # every step
python3 skills/formanything-harness/scripts/verify.py --only selfcheck,agents,contract
python3 skills/formanything-harness/scripts/verify.py --list       # the step names
```

It runs from anywhere inside the checkout and prints `pass` or `FAIL` per step, with the failing lines:

| Step | What it runs | What a failure means |
| --- | --- | --- |
| `doctor` | `./formanything doctor` | a FAIL line: a missing tool, file or install |
| `compile` | `python -m compileall -q backend/app backend/formanything_engine.py` | a syntax error in the engine |
| `selfcheck` | `backend/formanything_engine.py --selfcheck` | a router, the command line or a library failed to import |
| `shell` | `bash -n` and the executable bit of every tracked shell script | a script that will not parse, or lost its mode |
| `typecheck`, `build` | `npm run typecheck`, `npm run build` in `frontend/` | the window does not type-check or bundle |
| `agents` | `./formanything agents check` | the manifest, the tool reference or a skill mirror drifted from the MCP server and `skills/`, or a pack broke a format gate |
| `kit-hashes` | `python3 -I kit/tools/kit_hashes.py --check` | a kit file changed without `kit.sha256` (`change-the-kit`) |
| `checker` | `python3 -I kit/tools/formapp.py --version` | the checker does not start |
| `contract` | `formapp.py validate . --json` on this checkout, MUST findings only | FormAnything breaks its own contract |
| `text` | changed and new text files scanned for em and en dashes and pictographs | a law 4 breach in your change |

A step's failure that belongs to another agent's unfinished work is reported as theirs, not fixed by you. Run the steps your change touches before each commit, and the whole set before handing back.

## The engine end to end

The command line runs the engine's operations in its own process when no engine of its data folder is running, so it checks an operation with no server at all:

```bash
export FORMANYTHING_HOME=/tmp/fa-check-mine
./formanything cli projects new CheckDemo --id checkdemo --folder /tmp/fa-check-apps --window-port 6390 --engine-port 8390
./formanything cli check checkdemo            # exit 0, must_failed 0
./formanything cli projects forget checkdemo  # files_deleted 0
```

With your engine running on your port, the same commands read from it over HTTP, and `curl -s http://127.0.0.1:$FORMANYTHING_PORT/api/health` names every router and any `router_errors`. A write over plain HTTP without the window key must answer 403 with the code `window_key`; check that for every new write route.

For an MCP change, drive the server over stdio:

```bash
python3 skills/formanything-harness/scripts/mcp_check.py --tool formanything_check --args '{"id": "checkdemo"}'
```

It runs `initialize`, `tools/list` (every name starts `formanything_`, every tool carries `readOnlyHint`, the approval-gated ones are named), `formanything_projects_list`, a refused call (an unknown project must come back with `isError` and `not_found`) and an unknown tool (a protocol error), then each `--tool` you add. With your engine running it goes through the engine's `/mcp`; `--local` runs the tools in the server's own process. Then `./formanything agents check`, which starts the server and compares its tool list with the manifest and the driving pack's reference; that is the minimum after any change to the table.

## Looking at the window

Any change to the window is looked at, not assumed. `./formanything serve` on your own port (`install-and-boot`) builds the window when it is missing and serves it from your engine's own address, so no second Vite is needed; after a window change run `./formanything build` first:

```bash
python3 skills/formanything-harness/scripts/look_window.py --url http://127.0.0.1:$FORMANYTHING_PORT/ \
  --chrome /usr/bin/google-chrome --shot /tmp/fa-look.png --click 'text=New' --click 'text=Check'
```

It opens the page headless with 4x CPU throttling and a slowed network through the DevTools protocol, hard-reloads it, records layout shift with a `PerformanceObserver` on `layout-shift` (on load and after each `--click`), collects console errors, and writes a screenshot. Read the screenshot with the image reader; say what you looked at. A shift above 0 on load or on any interaction you built is a defect to fix, as is any console error. `--light` looks at the light theme. The script launches Chrome with software WebGL (`--use-angle=swiftshader`), so a WebGL context works headless.

Look against a freshly started engine, opening the address with `#claim=` that the launcher printed (without it the window gets no key). The window claims its key once; a second page on the same engine is refused the key (409 on `/api/window/key`, two console errors) and shows its notice, which moves the layout slightly. That is the second-window refusal working, not your change: restart your engine (by its own process id) and look again.

Scripts and screenshots stay under `/tmp`, never in the repository.

## The kit

After any change under `kit/`: `python3 -I kit/tools/kit_hashes.py --check` (and `--write` when you meant the change), then `formapp.py validate` on this checkout and on a new app made from the template, which must report `must_failed: 0` (`change-the-kit`).

## The skill packs

After editing anything under `skills/`, run the skill creator's validator on each pack you changed (zero FAIL), then `./formanything agents sync` to rewrite the mirrors, and `./formanything agents check`.

## What cannot run here

Say so in the report rather than skipping silently: no Tauri or Rust desktop build without Rust and the WebKitGTK development files (`./formanything doctor` names what is missing), no desktop build on macOS or Windows, no `.bat` script without Windows, no macOS, no workflow on GitHub.

## Gate

Every check that covers the change ran and its output was read; every failure is fixed or named as another lane's; the window, if touched, was looked at with a shift of 0 and no console errors.

## Hands back

A list: each check, pass or fail, the lines that matter, and what was not run with the reason.
