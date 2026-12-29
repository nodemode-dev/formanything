# HASHOUT_LOG · backend · FormAnything

Living log for the engine (Python, FastAPI). Source files stay comment-free; what they would have said lives here, newest entry first.

Current build version: v0.15.2

## Map

```
backend/
├── requirements.txt          exact pins, purpose and licence per line
├── boot_backend(.bat)        development engine: venv, then uvicorn on 127.0.0.1:8269 with reload
├── formanything_engine.py    the frozen sidecar's entry: --version, --selfcheck, cli, run mcp, serve
├── engine_start.py           the family's first step of an engine: no WMI question, the MCP words, --check
└── app/
    ├── __init__.py           __version__
    ├── main.py               the app, CORS, the two guards, every router found, the built window
    ├── operations.py         the one operations table: Op, Param, register, load, arguments, call (#operations)
    ├── op_routes.py          a feature's routes made from the table
    ├── features/             one module per feature declaring its operations: projects, project_files, check,
    │                         contract, family, source, skills, spec, build, catalogue, stacks
    ├── templates/spec/       SPEC.md and PROVENANCE.md, filled by spec_init
    ├── cli.py                the command line made from the table; writes go through a running engine's /mcp
    ├── mcp.py                the MCP server made from the table, on stdio (#mcp)
    ├── routers/              health, window, settings, live, consent, mcp (POST /mcp and /api/mcp), manual
    │                         (GET /api/manual), prefs (the data folder's size, the settings' choices), and one
    │                         two-line router per feature made by op_routes
    └── services/             paths, bus, origin, window_key, settings, startup, runtime, errors, kit_tool,
                              projects, project_files, contract, family, sources, source_read, skills, spec,
                              build (one launcher step at a time, kept logs, Run), build_steps (the steps,
                              ports and this computer's needs, read with the kit's own parser),
                              consent (#consent), agent_token, agent_feed

the dock's engine (contract clauses 1 to 16 of frontend/src/dock/CONTRACT.md):
    routers/terminal.py       /api/terminal: list, open, resize, restart, close, the stream socket; the window-key-only guard
    routers/claude.py         /api/claude/tab: Claude Code in a tab
    routers/agents.py         /api/agents/status and /api/agents/tab: the four programs, Codex, Cursor, Antigravity tabs
    routers/chat.py           /api/chat/*: Chat on claude -p, its stream socket
    services/terminal.py      sessions on pseudo-terminals, scrollback, tab tokens (tab_of), refusal codes
    services/agent_programs.py  finding and checking the four programs, the child environment, the other tabs
    services/claude_code.py   the 0600 MCP config file with formanything_tab and formmcp, the Claude Code tab
    services/chat.py          the stream-JSON conversation, permission answers, replay
```

---

## A kit fix can concern some apps only · 0.15.1 (app/services/kit_fixes.py)

About's wrong licence is a fault in an MIT app and the truth in an Apache-2.0 one, and a probe could not tell them apart. A probe's `when` is read by the same `_present`; an app in which it does not hold is passed over.

---

## The source search's limit counts matches · 0.15.1 (app/services/source_read.py)

`_scan` compared the limit with the number of files that had a match, since `found` holds one entry for each file, so a limit of 60 gave up to 500 lines a file and `truncated` said false. It counts the matches of the finished files now.

---

## A whole spec section fits in the question · 0.15.1 (app/operations.py, app/services/consent.py, app/features/spec.py, app/services/spec.py, frontend/src/styles/approval.css, frontend/src/styles/missed.css)

The person must see every argument in full, so a question refused any argument over 2000 characters, and a Features section, which is always written whole, never fitted. The limit stays for every other argument; a parameter may now say how much of it is shown (`Param.shown_max`), and `spec_write`'s text says 60000, the section's own limit. In such a text line breaks are shown as line breaks, since a page of `\u000a` cannot be read; a gap of two or more empty lines still shows its `\u000a` marks, so nothing can be pushed out of sight. The details already scroll inside a fixed height, and a missed question's arguments do now too. `write_ready` checks the text before the person is asked: a text the section would refuse was refused only after they had read and allowed it. The window's own routes took 64 KB, so a section an agent may write in accented letters or Chinese could not be saved again from the window: `BODY_MAX` in `op_routes.py` is 256 KB, four bytes for each of the 60000.

---

## A code block left open cannot take in the sections after it · 0.15.1 (app/services/spec.py)

Headings inside a code block are not sections, and a block counted as open until the next line of backticks, so one fence without its end put every later section inside the one being edited: the pane showed them empty, and the next save wrote the file without them. A section with such a block is refused now, before anything is written. A paper that already has one is read with the block ending at the next section: `_code_lines` pairs the fences, and a section's title that stands only inside a block ends that block, over and over until every title is found. A title that is also there outside the blocks stays code, so an example that shows `## Goal` is left alone. A line such as three backticks, a word and three backticks opens nothing; the preview reads it the same way. `spec_undo` keeps a step it refuses: it was dropped, so trying once lost it.

---

## A brief is never larger than its reader takes, and one rule for the summary · 0.15.1 (app/services/brief.py, app/services/summary_rule.py, app/services/projects.py, app/services/idea_prompt.py, app/features/idea.py, app/features/projects.py)

- The writer allowed 100 reviews of 4000 characters and 40 items, the reader refused a file over 256 KB: a brief with many long reviews was written once more and then gone from the guide, Brief and Ideas. `FILE_MAX` is 4 MB, above the 2 MB the limits come to at four bytes a sign, and `_write` measures before it writes, so nothing that is kept can be too large to read. A brief that was already past the old limit opens again as it is. Its person may have written a second one for the same project meanwhile, so a project's brief is the one started last (`_tied`): the one they see now stays, and the older one is in Ideas again.
- The summary had three limits: 200 in the brief and in `validate_new`, 160 in the kit, New and the submission, and only the kit refused long dashes and pictographs. `summary_rule.check` holds the kit's rule for both, so an agent hears it at `idea_write` and not after the person has approved New. A brief kept with a longer summary still opens; it is asked to be shortened when it is settled for New, not when it belongs to an app already made.

---

## The projects lock lets go when its file cannot be made · 0.15.1 (app/services/projects.py)

`_FileLock` takes the thread lock first and then makes `projects.lock`. Any error but "it exists" left the method with the thread lock held, so a full disk or a data folder that cannot be written once stopped every reader of the list until a restart. Whatever goes wrong now frees the thread lock, a lock file that could not be written is taken away again, and the refusal names the folder and the reason. On Windows opening a file that another process is just deleting is "access denied", so that is waited on like a held lock. A stale file that cannot be removed used to be tried again without a pause and without an end; it now meets the same five seconds.

A damaged `projects.json` read as an empty list, and the next project opened was saved over it. `_save` looks at the file first (`_keep_unread`): one that is no projects list is renamed to `projects.json.unreadable-<time>`, and one that cannot be read or moved stops the change with a sentence.

---

## The guide reads the submission check's own word, and lets an old failure go · 0.15.1 (app/services/stages.py)

`_submit` looked for `ok` in the kept check, whose field is `passed`, so the last stage was never done and the sentence about the commands and the pull request was never shown.

A desktop step that failed held the guide on "A desktop step failed" even after a desktop build that passed: the freeze of every Web app left such a record. `_desktop` counts only failures that started after the last desktop build that passed.

---

## One search for Python, and one environment for programs outside · 0.15.1 (app/services/kit_tool.py, app/services/runtime.py, app/services/tool_paths.py, app/services/build_steps.py, app/services/submit_check.py, app/services/submit_git.py, app/services/submit_handoff.py, app/services/sources.py)

- The packaged engine ran the kit's tool with the first `python3` of its own path. From the Dock on a Mac that is Apple's, too old for `tomllib`, so New and Check failed while Build had found a good one. `kit_tool.python` asks `tool_paths` as Build does, so the version is checked and the person's choice counts; the answer is kept until the folders searched change or the file goes. `checker_python` looks through the same names and folders, and still takes only a Python that has `jsonschema`. A source run keeps its own interpreter.
- `runtime.outside_env()` is what a program that is not FormAnything's starts with. The one-file bootloader points `LD_LIBRARY_PATH` at its unpacked folder, and an AppImage's own launcher adds the folders under `APPDIR` before that, so the system's npm, git, cargo and Python loaded the package's OpenSSL and libstdc++. The value from before the bootloader comes back without the AppImage's folders, or the variable goes; the bootloader's `_PYI_` names go too. A source run keeps the person's own value. The dock's terminals and agents have their own functions and are not changed here.

Checked with `sys.frozen` set in a source run; no packaged app was run.

---

## Run's address carries the app's key, and a step ends with its command · 0.15.1 (app/services/build.py, app/features/build.py, app/features/projects.py)

- Since kit 0.11.0 a made app's window needs the one-time code its launcher prints, and Build gave an address of its own making, so the app opened with nothing in it. `_opens` takes the address with `#claim=` from the step's own lines, and falls back to the plain one (older apps, and Web apps, which have no engine). It is `Job.opens`, held in memory while Run serves; `steps.json`, the log's own line and the summary keep the plain address, because the code is worth nothing after the run.
- `_spawn` read the output until every holder of the pipe closed it, so a tool that leaves a server behind in a session of its own (a compiler cache, a build daemon) kept its step running for ever, and a cancel could not reach it. A thread reads now and the step waits for its command: two seconds more for the last lines (five after a cancel, so the hard stop comes first), then the group is signalled, one second more, and the step goes on. The thread keeps reading and drops what comes, so the process left behind meets neither a closed nor a full pipe. The log and the sentence say that it is still running.
- The Web kit has nothing to freeze, so the self-check is skipped for it when no engine was made; every other kit still fails there.
- Forget is refused while a step or Run is going, before anybody is asked: the row is what `cancel` and `status` found the project by. Both now look at the running job first, so a row lost another way (the app's id changed on disk) still leaves a Stop.

---

## Four starter kits to choose from · 0.14.0 (app/services/stacks.py, app/features/stacks.py, app/routers/stacks.py, app/services/projects.py, app/services/build_steps.py, app/services/build.py, app/services/build_evidence.py, app/services/kit_fixes.py, app/services/tool_paths.py)

`stacks_list` and `stacks_suggest` run the kit's own `formapp.py stacks`, so the words, the reasons and the list exist once, in the kit, and an installed engine says what its kit says. The suggestion is a plain match of words with its reason in a sentence, never a model: it must work with no account, and the person has to be able to see why. `projects_new` takes `stack`, python when it is left out, and passes it to `new`.

A made app says what its engine is in `setup/stack.json`; `build_steps.stack` reads it through the kit's `App`, so there is one reader. From it, each step that needs Python also needs Go or Rust (`needs`), Run and Engine freeze stop asking for `backend/venv` in an app that has none, and a kit fix that looks into `backend/` is passed over. Go is probed always but shown only for a Go app (`machine_for`), because a machine line that turns red over a tool no open project needs would send people to install it for nothing. The scripts in `setup/` stay Python in every kit, so Python stays a need of each.

---

## The provider keys moved into the system's password store · 0.14.0 (app/services/form_secrets.py, app/services/key_index.py, app/services/provider_keys.py, app/services/providers.py, app/routers/providers.py, app/main.py, formanything_android.py)

0.13.0 kept them in `provider-keys.json`, mode 0600, because FormAnything had no key store; any program or backup that copied the data folder had them in plain text. They now go where FormVis and the rest of the family keep theirs: `form_secrets.py` (the family's file, unchanged) puts a key in the system's password store and, where there is none or it does not answer, into `secrets.sealed`, sealed with AES-GCM under a key in the user's config folder. `key_index.py` keeps `keys.json`, the names and last four characters, so Preferences, Providers never opens the password store and never raises its password question; a key is read the first time a request uses it and held for the session. `provider_keys.get` looks in that index first, so asking a local Ollama that has no key does not reach the store either. The index can be missing or older than the store (a key saved by a build without it, a data folder put back from a backup): the first question of a run then reads the store's list of names, never a key, merges it in once and marks the file (`.adopted`), so a saved key never looks lost.

The old file is moved at the first start, before the engine serves, and deleted only when every key in it is kept (`_move_plain`); if the store refuses, the file stays, the log says so without naming a key, and the next start tries again. `GET /api/providers` says which store is in use (`store`: system or file). On Android the sealing key comes from the Android Keystore through `SecretKey.kt`, handed to `start`. Checked with keyring's fail backend: the plain file goes, no file in the data folder holds the key, the key still reads back, saving and removing work. Not checked here: a real Keychain, Credential Manager or Secret Service.

---

## Android: kept settings, a copy out of the app, and a start that says why it failed · 0.15.0 (formanything_android.py, app/services/window_store.py, app/routers/window_store.py, app/services/outbox.py, app/routers/outbox.py, app/services/projects.py, app/main.py, requirements_android.txt)

**Settings.** A WebView keeps localStorage by address, and each start took a new port, so the panel sizes and the projects view were lost. `_steady_port` takes the last start's port when it is free (`window-port.txt`). `window_store.py` also keeps the entries in `window-store.json` (0600, 8 MB at most, replaced in one move), and `window_script()` puts them back before the page's first script and sends later changes to `PUT /api/window/store`. Entries with a secret-looking name, or holding the window key, the agent token or a tab's token, are left out. The route answers 404 off Android.

**A copy out.** The app's private folder had no way out. `POST /api/android/outbox/projects/{id}` copies a project to `Outbox/<random>/<folder name>` for the shell's folder sheet, without symbolic links, one copy at a time; the outbox is emptied at each start. A new app always goes into `FormAnything/Projects` there, whatever folder is given, because a person cannot know a path inside the app.

**Start.** `start` carries the lifespan's real error instead of exit code 3, answers the kept address only while the engine lives, and waits for a closing engine, so closing and opening the app in one process works. It takes no engine lock, so a kill leaves none behind. click and pycparser are now listed; they came in unlisted.

Run: the Android packages' Python with Chaquopy's file placement and headless Chromium. Three starts with a kill between them, the second with its port taken: every entry back. A saved copy equal to the project by `diff -r`. pytest: 17 passed. Not on a device.

If the kept port is taken between the check and the engine's own bind, that start fails and Try again picks a new one.

---

## The engine asks Windows nothing that can hang, and run mcp is its MCP command · 0.14.0 (engine_start.py, formanything_engine.py)

**The pipe from the window (2026-12-21).** `own_stdin()`, called by `prepare()`, here and in the Python starter kit, moves stdin to a private descriptor and gives 0 the null device before anything loads. On Windows the C runtime locks descriptor 0 while a read waits; NumPy's OpenBLAS (its Fortran runtime looks at stdin as it loads), or a program that inherits the pipe, then waits for ever. This, not WMI, is what stopped FormWav 2.48.5: no report has shown the WMI hang described below, so that part is a precaution. GFORTRAN_STDIN_UNIT=-1 is set with `os.putenv`, so programs given a copy of `os.environ` do not get it. Checked on Linux with a shim that adds Windows' lock; not run on Windows.

On Windows, Python 3.12's `platform` module asks WMI with no time limit, and on a PC whose WMI never answers an engine hung before it opened its port (FormWav 2.48.5). `engine_start.prepare()`, the family's file unchanged, is now the first call of `main()`: it turns that question off before any import of the app, and reads `run mcp`, `mcp` and `--mcp` as one command. `run mcp --check` starts the server the way an agent program does, asks it for its tools and prints one line. `watch_start` writes the place in the code to the log when the start takes more than 30 seconds, so the window's own message has something to show.

---

## The engine on Android · 0.13.0 (formanything_android.py, requirements_android.txt, app/services/paths.py, app/services/kit_tool.py, app/services/errors.py, app/services/build_steps.py, app/services/terminal.py, app/services/sources.py, app/services/submit_git.py)

`formanything_android.py` is FormPDF's entry with FormAnything's names: it picks a free port, sets `FORMANYTHING_HOME` to the app's private storage, `FORMANYTHING_PLATFORM=android` and `FORMANYTHING_RESOURCES` to the extracted resources, starts uvicorn on h11 and wsproto in a thread and answers the address and the window key. `requirements_android.txt` pins the engine's packages at the desktop's versions, without the PTY, websockets and uvloop parts that have no Android build.

`paths.android()` is the one test. With it the kit's tool runs in the engine (`kit_tool._inline`: `runpy` with the tool's own `argv`, its output captured, one call at a time, since there is no Python executable to start), so New, Check and the kit's fixes work. What needs a program Android lacks answers the new code `not_on_android` (409) with `paths.ON_ANDROID`, one sentence that says to do that step on a computer: terminal tabs (and `available()` is false, so the dock offers none), source pulls, Submit's git steps. Build's steps are refused by `build_steps.blocked` before anything is asked, as every other missing tool is.

---

## OpenCode's address follows OpenCode's current documentation · 0.13.0 (app/services/providers.py)

The OpenCode preset (id `opencode-zen`, kept so stored settings still match) is labelled "OpenCode" and its address is `https://opencode.ai/inference/openai/v1`. Its model list is read from `https://opencode.ai/inference/v1/models` and its Anthropic-native models are sent to `https://opencode.ai/inference/anthropic/v1/messages`, by `_endpoint`, which maps those two paths only for that address; `gpt-` models still use `/responses` and the rest `/chat/completions` under it. A stored `/zen/v1` address is replaced by the preset's own when it is read, as every hosted preset's is, and the old address still answers. OpenCode Go stays at `https://opencode.ai/zen/go/v1`.

---

## OpenCode and Ollama join the dock's programs, and Grok is Grok Build · 0.13.0 (app/services/agent_programs.py, app/services/terminal.py, app/routers/agents.py, app/services/follow.py, app/services/trust.py, setup/agents.py)

The family's dock list (sprint contract C3) adds OpenCode (`opencode`) and Ollama (`ollama`) and names xAI's program Grok Build. The shared finder `agent_lookup.py` is held to its hash, so the two programs are added with its own `register` from `agent_programs.py`, with their install commands and folders, and Grok's title is set there; nothing in the shared file changes.

An OpenCode tab reaches the engine as `formanything_tab`, as every other tab does, but OpenCode reads MCP servers from `mcp.servers` in its own settings shape, not from an `mcpServers` file the lending code knows. Writing into the project's `opencode.json` would change a file of the person's app, so the tab gets a private settings file instead: `AgentTokens/opencode-<random>.json` in the data folder, mode 0600, named by `OPENCODE_CONFIG` in the tab's environment. It holds no token: the server's environment refers to the tab's own variables (`{env:FORMANYTHING_TAB_TOKEN}` and the two addresses), which only that tab has. The file goes when the tab closes or fails to start. OpenCode gets a first message typed once it is ready, as Grok Build does.

An Ollama tab runs `ollama run` with the model chosen for Ollama in Preferences, Providers, or the first model `ollama list` shows, or `ollama list` when there is none; it needs no MCP entry and no token. When the program is not on this computer but an Ollama server answers at the Ollama provider's address, its status note says so and points at Providers, since Ollama on another computer or in Termux is reached by its address.

`./formanything agents install` also registers the formanything server (and formMCP) for OpenCode, in `~/.config/opencode/opencode.json` under `mcp.servers`, leaving a server of the same name it did not write alone. OpenCode is not an arm of the launcher (`./formanything opencode`), because every arm needs its scripts and its `.bat` twin; the dock starts it.

---

## Language model providers and the assistant's turns · 0.13.0 (app/services/providers.py, app/routers/providers.py, app/services/settings.py)

FormAnything had no language model of its own: Chat runs Claude Code. The family's provider setting (sprint contract C2) gives it one, for the assistant only. The setting is kept in `settings.json` under `providers` (`active` and `list`, every preset plus the person's own entries, each with `key_ref` `provider:<id>`) and `assistant` (`enabled`, false until the person turns it on). `settings.update` now keeps those two sections when it writes the window's own settings, which it used to drop as unknown keys, and `set_section` writes one section and emits `providers.changed` or `assistant.changed` with no values in it.

The nine presets and their addresses are the contract's. Ollama and LM Studio are the local presets: their address can be changed, to any `http://` or `https://` address, so an Ollama on another computer or in Termux on a phone works. Every other preset keeps its own address. A provider of the person's own must have a name and an `https://` address, or `http://` on their network. `normalised` repairs whatever is stored: unknown ids and duplicates are dropped, missing presets come back, an `active` that names nothing falls back to OpenCode Zen.

Keys: FormAnything has no keychain use and no encrypted secrets file. Its secrets (the agent token, a dock tab's MCP file) are files in the data folder that only the person's account can read, so the keys are kept the same way, in `provider-keys.json`, mode 0600, written through a temporary file and a rename. That works unchanged on Android, where the data folder is the app's private storage. A key is never returned to the window (only whether one is saved and its last four characters), never logged, and sent only to its provider's address, and only over https or to this device.

The endpoint per model follows the contract: OpenCode Zen sends `gpt-` models to `/responses`, models its list marks as Anthropic-style to `/messages`, everything else to `/chat/completions`; Anthropic uses its Messages API; every other preset uses chat completions. The model list is asked once per address and kept for the engine's life.

Every route is the window's alone (`window_key.require`, reads included, since the model list sends the key). The assistant is a loop between the engine and the window: `POST /api/assistant/ask` takes the question and the window's own command list, gives the model one tool, `run_command`, whose `id` is one of those commands, and answers with the model's text and the commands it asked for; the window runs them through its command list and `POST /api/assistant/answer` sends what each one said. A conversation lives in the engine's memory for at most 12 steps and 30 idle minutes, eight at a time. The engine never runs a command itself, so the assistant can do nothing the person could not do from a menu, and every command that asks for consent still asks.

---

## formMCP is found where FormPortal installed it · 0.13.0 (app/services/formportal_paths.py, app/services/claude_code.py, setup/agents.py)

FormAnything starts one other Form app: formMCP, the family's hub, which every agent tab and `agents install` adds beside the formanything server. It looked on PATH and in a few home folders only, so a formMCP that FormPortal installed into a custom apps folder (formVFX #57) was never found and the hub was left out without a word.

`formportal_paths.py` is the family's one reading of FormPortal's records (sprint contract C1): `portal_root()` (`FORMPORTAL_ROOT`, then the system's place, with the old macOS identifier read while FormPortal has not moved it), `apps_folder(product)` (`app_folders[product]`, then `apps_folder`, then `<root>/apps`, blanks skipped), `install_path(product, channel)` (what `installed.json` records as `installs[].current.path`) and `is_portal_install`, which compares against the chosen folder plus the product and never against `<root>/apps` alone. FormAnything adds `program(product, names)`: the recorded install for stable, then beta, then nightly, and the named executable in it (the path itself, or a file of that name up to four folders down, for a folder install or an app bundle). Both `hub_command` functions ask it last, after the places they already knew, so nothing that worked before changes. The setup script loads the same file by its path, so there is one copy.

---

## Credit asks an outside author for their name · 0.12.1 (app/services/submit_status.py, app/services/submit_rules.py)

An app made with New starts with the template's `NOTICE.md`, whose copyright line names NodeAgentc, Inc., and Submit reads the author from that line. For a person outside the organisation who made an app and changed nothing in `NOTICE.md`, Credit was Ready with "Author NodeAgentc, Inc.", Prepare wrote `"author": "NodeAgentc, Inc."` into `submission.json` twice (`author` and `origin.author`), and the registry's eight checks passed, since no check can know who made an app. The registry would then have credited the wrong author in the fork and in the family's lists.

Found by taking an app made with New, in a repository of `example-person`, through Submit against a clone of the registry with formcompiler, formadaptor and FormPortal beside it.

`_credit` now answers with a note (`warn`, which does not block Prepare) when the three hold together: the repository is not in `nodemode-dev`, the author's source is `NOTICE.md`, and the author is `rules.TEMPLATE_HOLDER`. The sentence says where the name came from and asks for the name to be credited by under Author, then Save credit; once a name is saved its source is "given in the Submit step" and the item is Ready. An app already in `nodemode-dev` is not asked, so the family's own submissions read as before.

`TEMPLATE_HOLDER` repeats the `holder` of `kit/template/TEMPLATE.json`. It is a constant here and not read from the kit, because Submit also runs on apps made by an older kit or by hand; if the template's holder ever changes, both change.

Not decided here: whether New should ask who is making the app and write that name into the made app's own copyright lines. That is a change to the kit and to what a made app's notice says, and it is the owner's to make.

Run: the engine's tests (17 pass), its self-check, `./formanything agents check` (in step, no operation's text changed), and the status route on the example app before and after saving a name.

## The plain square takes the app's hue · 0.11.0 (app/services/app_icon.py)

`accent()` read `--accent-color: #rrggbb` from the app's `tokens.css`, and since the 0.11.0 template that line is `--accent-color: var(--app-hue)`, with the colour on `--app-hue`. Every app made with the new kit therefore got a grey (`#808080`) plain square in Overview's Icon card. `accent()` now reads `--app-hue` first and falls back to a literal `--accent-color` for apps made before. Found while taking the README screens: three made apps, three grey squares; after the change each square is the app's own hue.

## New's ports and hue come from the kit's family.json · 0.11.0 (app/services/projects.py, app/features/projects.py)

`FAMILY_PORTS` was a list written into the engine in 0.6.0 and had gone stale: 8300 is FormShot's engine and New proposed it first. `family_ports()` reads the kit's `family.json` (every family app's ports, and the reserved ones) each time ports are proposed, so a new family app reaches New when the kit is updated, without an engine change. `projects_new` takes `hue` (#rrggbb) and passes it to `formapp new --hue`; left out, the kit picks one far from every family app's hue, and the kind, left out, is the id without `form`.

## A Windows terminal tab starts the person's shell · 0.11.0 (app/services/terminal.py)

A shell tab on Windows started `COMSPEC` or the bare word `cmd.exe`. It now starts `COMSPEC` only when it names a file that exists, else PowerShell (`-NoLogo`) found on the path, else `cmd.exe`; the tab's folder is the process's working folder, never a word on its line, so a folder with spaces reaches no command interpreter.

---

## The theme setting takes the family's 26, and the accent is a setting · 0.11.0 (app/services/settings.py)

`theme` is one of the 26 theme ids, default `form-dark`; `dark`, which every saved setting before 0.11.0 holds, is still accepted and means Studio Dark to the window, so a saved choice is never refused or changed. `accent` is new: `spectrum` (the default, FormAnything's colour) or a colour written `#rrggbb` in lower case. Both are kept in the settings file and sent to every window by `settings.changed`.

---

## Every program start keeps its note and settings off a refused command line · 0.11.0 (app/services/claude_code.py, app/services/idea_tab.py, app/services/chat.py, app/services/agent_programs.py)

The family's Windows launch rules. Connection settings already went to Claude Code in a private 0600 file (`token_file`), and Chat already sends every message on standard input as stream-JSON. What changes: when the finder refuses the words (`cmd_safe`, a batch-file start), Claude Code's note moves from `--append-system-prompt <text>` to `--append-system-prompt-file` with a 0600 `note-<hex>.txt` beside the settings file, in the dock's Claude Code tab, the idea tab and Chat, and only when that is still refused is a first message typed into the tab once it is ready. A Codex tab whose `developer_instructions` would be refused starts without them rather than not at all. Note files go when their tab closes or Chat stops, and the first token file of a run sweeps any left by a crash. A restarted tab keeps its files, which are removed only on close, so a restart never names a deleted file.

---

## Install buttons run the maker's install command in a dock tab · 0.11.0 (app/routers/agents.py, app/services/agent_programs.py, app/services/terminal.py)

`POST /api/agents/install {kind, cols, rows}`, window key only, opens a shell-kind tab titled "Install <Program>" in the home folder running `agent_lookup.install_argv(kind)`: PowerShell `-Command` with the maker's line on Windows, the login shell `-l -c` elsewhere, in the person's view. A second click while that tab still runs answers the running tab; a kind with no line for this system is refused as `no_install` (404). When the tab ends, the finder's memory and the kept status are dropped, so the dock's next `agentStatus()` sees the program and opens it. Nothing here runs an installer on its own.

---

## Grok is the fifth agent program {#grok} · 0.11.0 (app/services/agent_programs.py, app/services/terminal.py, app/routers/agents.py, app/services/idea_tab.py, app/services/trust.py, app/services/follow.py, app/features/trust.py)

xAI's `grok` (Grok Build) joins Claude Code, Codex, Cursor and Antigravity everywhere they are listed: the status (`KINDS`), the tab kinds the terminal accepts, `POST /api/agents/tab` and `/api/idea/tab`, trust and the activity names. A Grok tab works where Codex's does, in the project's folder, and Grok reads that folder's `.mcp.json` in Claude Code's format, so the tab lends `formanything_tab` into it the way a Cursor tab lends into `.cursor/mcp.json`: the entry names FormAnything's own stdio server with no `env` (the server inherits the tab's token from Grok's environment, so no token is written into the project), carries the lease, and the file is given back byte for byte when the tab closes, or by the sweep after a crash; Submit already refuses while an entry is lent (`lent_in`). Grok takes no first message on its command line that is known to work, so a first message is typed into the tab once it is ready (`TYPED_FIRST`), as a refused one already was. Grok shows its own sign-in in the tab (it needs a SuperGrok or X Premium+ plan); FormAnything asks Grok nothing about sign-in, so its status says "not known" there.

---

## The family finder 1.2.0 finds, checks and starts every program · 0.11.0 (app/services/agent_lookup.py, app/services/agent_programs.py)

FormAnything found and started its agent programs with code of its own, written before the family's finder existed: its own table, folders, shell PATH question, shim reader and batch-file rule (`cmd_reads_literally`, which let a quoted word with `&` or `(` through `cmd.exe`, and called every other batch file through it). `services/agent_lookup.py` is now the family finder 1.2.0 byte for byte (SHA-256 `83cce4f6826747d70ade7f0340e69602187ca27b8e386e0f913ac06b5bfd911b`), and `agent_programs.py` keeps its names (`find`, `check`, `located`, `usable`, `sentence`, `child_env`, `start_argv`, `run`, `folders`, `shell_path`, `install`) as one-line calls into it, so no caller changed. What that brings: the finder's table with Grok and Cursor's Windows install line, `install_argv`, the shell PATH asked once per minute with its own note, `cmd_safe` (no `& | < > ^ ( ) ! % "` or control character in a word that would reach `cmd.exe`), 8.3 short names when a spaced program path meets another spaced word, and npm, pnpm and bun `.cmd` shims started as node plus script. `Unsafe` is now the finder's `CommandLineRefused`, an `OSError`, so every `except (OSError, Unsafe)` still reads the same; `Found.kind` became `Found.program`. `windows_argv`, which `setup/agents.py` calls only on Windows, is the finder's start with the platform named. `FORMANYTHING_<PROGRAM>_BIN` stays the development override. `KINDS` lists the five programs; Grok's own wiring is #grok.

---

## Arguments shown in full, and the checks in CI · after 0.10.0 (app/services/consent.py, tests/, requirements-dev.txt)

A question showed a long string cut at 200 characters and an object as "(an object)", so the person could allow what they could not see. `_shown` now gives strings whole and objects as JSON, and a call with an argument longer than 2000 characters is refused before anything is asked. A character that draws nothing or reorders the line (a control, a direction mark, a zero-width or blank filler, the `BLANK` set) is shown as its `\uXXXX` escape. The window authority and MCP checks live in `backend/tests` (and the template's in `kit/template/backend/tests`) and run in `ci.yml` with pytest and httpx from `requirements-dev.txt`, which never reach a build. Always allow in this project stays as it was: it is kept by the engine for a dock program, which the engine knows from the tab's token, in one project, never by a name an agent gives.

---

## The window key only with the launcher's code · after 0.10.0 (app/services/window_key.py, app/routers/window.py, app/services/terminal.py)

Giving the key once per run still gave it to whichever local program asked first after a start. `POST /api/window/key` now answers 403 unless the request carries `x-formanything-claim` equal to `FORMANYTHING_WINDOW_CLAIM` (constant-time) and no window key or bearer token. The code is made by `setup/boot_all` or `setup/serve`, passed to the engine only, popped from its environment at import, dropped from dock terminals, and reaches the window in the fragment of the address the launcher prints; `frontend/src/engine.ts` sends it and removes it from the address. The desktop shell's standard output handoff is unchanged.

---

## The window key once per run, window-only reads, refusing hints · after 0.10.0 (app/services/window_key.py, app/routers/window.py, app/routers/consent.py, app/routers/mcp.py, app/services/consent.py, app/mcp.py, app/operations.py, app/features/check.py, app/features/source.py, app/features/projects.py, app/features/build.py, app/features/submit.py)

In the browser and development windows `POST /api/window/key` gave a new key whenever no window had been seen for a while, so any local program could wait for the window to close, claim the key and answer a question it had asked itself. The key is now given once per engine run; a later claim is 409 and says to use that window or restart FormAnything. A reload of the same tab keeps its key in session storage. The desktop app is unchanged: its key comes over standard output and the claim route is 404 there.

Reads skipped the key, so any local program could read the questions waiting in the window (`GET /api/consent/pending`) and the feed of agent calls (`GET /api/mcp/calls`), with their arguments. Both now need the window key; the window reads them keyed.

A question waits 90 seconds, the family's time. Tools take their hints from `mcp.hints`, which needs a title and four booleans and refuses read-only with destructive; an `Op` may declare `idempotent`. `register` refuses an operation marked read only that is destructive, always asks, or has a DELETE route, because `read_only=True` is the dataclass default and a forgotten flag would make a change look like a read and skip the question. An unknown argument is a tool error naming what the tool takes. Removing pulled source and forgetting a project now ask an agent first and are destructive, as are build options, where tools are, cancelling a build and choosing the registry clone (settings and stops nothing can undo). `check_folder` reads any folder and quotes its files, so for a folder outside the listed projects an agent's call asks the person first. A question is refused at once when four already wait (`MAX_WAITING`), so a flood of agent calls cannot hold every worker thread while the person is meant to answer.

---

## Integration review: guards removed, the person's own choices kept the person's · 0.9.0 (app/services/stages.py, app/services/app_icon.py, app/routers/kit_fixes.py, app/features/build.py, app/services/consent.py, app/services/missed.py, app/mcp.py, app/operations.py)

The guide and the icon tool were written while `build_evidence`, `kit_fixes` and `tool_paths` were unfinished, so they imported them inside guards that caught ImportError and AttributeError. With all three in place a guard could only hide a fault, so they are called directly; the guide still answers when a project's folder is gone. `kit_fixes` declared a GET route that no router built: a router module like every other feature's now builds it.

`build_tools` let an agent change, with the person's approval, which Node and Python every later build runs for every project. The design keeps that choice the person's, so an agent's or the command line's change is refused before any question, through its `asks` hook, and reading stays open. Choosing a path still runs that file once with `-v` (or Python's version line) to refuse a wrong or too old one: that run is the person's own save in Preferences.

A missed question for one of the three kinds that always ask (a new app, a Submit step, stopping a build the tab did not start) cannot be allowed ahead: the allowance would have let the next such call run without the question the brief says they always get. The row keeps `always`, Allow is refused with a sentence, and the consent check never looks for an allowance for these.

An array parameter can carry an `items` schema, and `idea_propose` gives one (title required, detail, nothing else), so an MCP client knows the shape it will be held to.

## Missed questions, and an app's icon · 0.9.0 (app/services/missed.py, app/features/missed.py, app/services/consent.py, app/services/app_icon.py, app/features/app_icon.py, app/services/submit_status.py)

- A question whose two-minute wait runs out is kept in engine memory only, per project (`missed.py`), with the dialog's own words, the operation, the full arguments, who asked and when. Nothing is written to disk, so an engine restart forgets every missed question and every allowance: an allowance must never outlive the person's sight of it.
- The one-use allowance matches four things exactly: the project (the id the call concerns, else the tab's project), the caller (`tab:<program>` for a dock tab, whose program the engine knows from the tab's token; `outside:<name>` for anything else, where the name is what the client called itself, so two outside clients with one agent token and the same name are not told apart), the operation, and the arguments as canonical JSON (sorted keys, no spacing), so `1` and `true` or a changed byte do not match. It is taken out under the lock before the operation runs, so it is used once even with two calls at once. It is checked after trust and before the window count, because it is the person's answer already given; that is why it also serves the three kinds that always ask. Thirty minutes, then the row goes back to missed.
- `missed_allow` and `missed_dismiss` are `person_only` with no tool and no command line, on POST routes behind the window key; an agent's token is not the key. Only `missed_list` is offered to agents, so an agent can see what it waits for.
- An answer (allow or deny) to the same question asked again clears the missed row; an answer by the window closing or the agent hanging up keeps nothing, since the person was not asked for two minutes.
- `app_icon.state(root)` reads only files: every icon `tauri.conf.json` lists under `bundle.icon`, and `formanything-stand-in.json` beside them holding the sha256 of `icon.png`. The stand-in is the stand-in only while that digest matches, so an icon set replaced by hand stops being called the stand-in without FormAnything knowing.
- Both icon actions run the app's own Tauri icon tool as `node frontend/node_modules/@tauri-apps/cli/tauri.js icon <png> --output src-tauri/icons` (no shell, cwd `frontend`), with node found through `tool_paths` when present and the agent dock's search otherwise, so the short Mac path does not hide it. FormAnything checks the PNG itself (signature, IHDR width and height with `struct`) so a refusal is a sentence before the tool runs. The tool also writes its Android, iOS and Windows Store sizes; they are left as the tool writes them.
- The plain square is written with `zlib` and `struct` (RGB, 1024 pixels, colour from the app's `--accent-color` token, grey when unreadable) into the data folder's `icons/`, never into the app, and only the tool's output lands in the app.
- Submit's App icon item warns and never blocks: a submission is source, and the desktop build is where the icon is needed.

## Which of the kit's fixes an app lacks · 0.9.0 (app/services/kit_fixes.py, app/features/kit_fixes.py)

`kit/fixes.json` lists the faults fixed in the app template since apps were made from it, each with a probe on the app's files (see `kit/HASHOUT_LOG.md`). `kit_fixes.missing(project_id)` and `missing_in(folder)` read the list from the kit FormAnything carries and return the fixes whose probe does not find them, as `{id, since, title, sees, files, how}`, the texts joined into plain strings; the probe is FormAnything's to read and is not handed on. The app is walked once per call, leaving out installed, built and hidden folders, and each file read is capped at 2 MB, so a project with its packages installed answers in a few hundredths of a second. A fix named `kit fix <id>` in any `HASHOUT_LOG.md` of the app counts as present, which is how an app that did the work its own way says so.

Nothing is run and nothing is written. The operation `kit_fixes` gives `{id, count, missing}` to the window, the command line (`kit-fixes`) and agents alike; the `kit_fixes` stage hands the list to the agent. A missing or unreadable list gives an empty answer, never an error.

## Where tools are, and what was built outside FormAnything · 0.9.0 (app/services/tool_paths.py, app/services/build_steps.py, app/services/build.py, app/services/build_evidence.py, app/features/build.py)

Opened from the Dock on a Mac, the engine has the short path, so Build found Cargo (it looked in ~/.cargo/bin) but not Node or Python in /usr/local/bin, and refused every step, while the dock found its programs through the person's shell. `tool_paths` is now the one search: the folders chosen in Where tools are first, then the engine's own path (without its own venv), then the shell's path (agent_programs.shell_path, read once), then the usual install folders (agent_programs.folders and a few for Node, Python and Rust). It does not refactor agent_programs; it reads it, so the dock's behaviour is unchanged. `child_env`, the readiness probe and Run all take `tool_paths.path()`, so the app's own launcher and doctor get it too.

The probe records the path it used and the choices; `facts()` probes again when either differs, which also re-reads an old machine.json from 0.8.0 once. A chosen Python file puts its folder first; the launcher still takes the newest pythonX.Y in the path, so `view` says when that passes over the chosen file instead of pretending (a folder of links was rejected: a venv made through a link points at the link). Refusal sentences name the groups searched and the count; the folder list is in Doctor's log and in Preferences, because a dozen folders per step made the rows unreadable. The chosen paths are kept in builds/tools.json beside rust.json, not in settings.json, and `build_tools` asks the person when an agent changes them, as `build_options` does.

`build_evidence` reads what each step leaves (venv and node_modules, PyInstaller and the Tauri command line, frontend/dist, the frozen engine, the shell crate's Rust fingerprints in debug or release, the bundles) and runs nothing. In a shared Rust target folder only bundles named after the app's productName count. The overview carries it beside each record; the window shows it only for a step with no record of FormAnything's own. `build_steps.shell_missing` takes the icon sentence from `app_icon.state`.

## Rounds, the review and the kit's fixes · 0.9.0 (app/services/brief.py, app/features/idea.py, app/services/stages.py, app/features/stages.py, app/services/idea_prompt.py, app/templates/stages/, app/operations.py)

A made app's agent built the items it was given and stopped, and nothing asked what was still missing. A brief now has rounds: an item carries `round` (default 1) and may be `proposed`, a brief carries `round` (default 1) and `reviews`. All three are read with defaults, so a 0.8.0 brief reads as round 1 with no review, and reading never writes the file; the first change writes the new fields. `rounds` (counts, `can_start`, `blocked`, `found`) is worked out on every read and never stored, so it cannot drift from the items.

An agent proposes and the person decides. `idea_propose` only appends proposed items for the next round and a review's notes; it refuses on a draft and takes no state or round from the agent. Accept, drop, order, start a round and "tick what the agent found built" are `person_only`, and also hidden from MCP and the command line like `stage_tick`, so an agent is never offered a tool that only refuses. A proposed item is never built, counted, ticked or handed on by `build_item`. `idea_order` exists beside `idea_item move` because the latter is draft-only and the person orders proposed items on a settled brief.

`evidence` is text, not a check: the agent says where it found an item in an app that exists, and the person looks before one button ticks them. `idea_item add` accepts `todo` or `proposed` only, never done.

The guide puts the review straight after a round's last tick and before Check, then the acceptance, then Start round N+1. `kit_fixes.missing` and `build_evidence.evidence` are read inside a try, so the guide still answers while either is absent or fails. `operations` gained the `array` type for `idea_propose`'s items; text from the command line is read as JSON.

The basics are one file, `_basics.txt`, used by build_item, review and the brief of an existing app, so the list is written once. The icon paragraph goes into every text that can reach a desktop step.

## One rule for a tab's first message, one opener for the three other programs · 0.8.0 (app/services/agent_programs.py, app/services/idea_tab.py, app/services/claude_code.py)

The Idea tab kept its own `_message` and its own copy of `agent_programs.open_tab`, so a change to how a program reads its first message would have had to be made twice. `open_tab` now takes the folder and the tab's title, the Idea tab calls it for Codex, Cursor and Antigravity, and both Claude Code argv builders (`claude_code.argv` and the Idea tab's, which adds the idea operations to the allowed list) go through `with_message`. Seen with a real, unsigned tab of each program: the ideation prompt and a fault text with quotes, backticks, `$( )` and newlines arrived byte for byte as one argument, and no process held either after the tab closed.

---

## An item's state belongs to the stages, and an ideation agent may make the app · 0.8.0 (app/features/idea.py, app/services/projects.py, app/services/idea_prompt.py, app/services/idea_tab.py)

`idea_item_state` let an agent tick an item done, and `idea_item` could set any state. Done is the person's word, and the stages already hold that line in one place (`stage_item` for an agent, doing or stuck; `stage_tick`, person only), so the idea operations no longer touch an item's state: `idea_item` adds (always todo), edits, moves and removes. `brief.set_item_state` stays as the function the stages call.

The ideation prompt's sixth step lets the agent make the app once the person has settled the brief and asks: `projects_new` with the idea, the folder the person names and the brief's fields, so the one approval question names the app. A field the call leaves out is taken from the brief. In an idea's Claude Code tab `projects_new` is on the allowed list, so the program does not ask before FormAnything's window does.

---

## Every dock program's tab can start with a first message · 0.8.0 (app/services/agent_programs.py, app/routers/agents.py)

Before, `/api/agents/tab` dropped `prompt`, so a stage handed to Codex, Cursor or Antigravity arrived as an empty tab. `agent_programs.with_message` now gives the message in the form each program reads, the same forms the launcher arms in `setup/agents.py` use: after `--` for Codex, `agent -- <text>` for Cursor (`cursor-agent -- status` would run its status command), `--prompt-interactive=<text>` for Antigravity (it ends with code 2 given `-- <text>`). It is one argument of a list, never a shell line; where `start_argv` refuses to carry it through a batch file, the tab starts without it and the engine types it once the program has drawn its screen, as Claude Code's tab does. All four were seen holding the text byte for byte in their argv before sign-in; what each does with it after sign-in was not seen, so the guide offers the text to copy. The Idea tab (`idea_tab.py`) has its own `_message` with the same three forms; it can call `with_message` instead.

## Every agent call names its pane, its agent and what it does · 0.8.0 (app/services/follow.py, app/services/agent_feed.py, app/services/settings.py)

The window follows an agent by the pane of each call, and that pane comes from the operation's name by prefix in one table, `follow.PANES`, so a new operation lands on the right page with nothing registered: `idea_` Idea, `projects_new` New, other `projects_` Project, `family` and `source_` Family, `spec_` Spec, `check` and `contract` Check, `build_` Build, `submit_` Submit, anything else (`stage_`, `skills_`, `operations`) no page.

`bindsProject` is false for the projects operations that make, open or list projects, whose `id` is not the open project. The few plain words come from the operation's title: a first word that is a verb becomes its -ing form, but a word that is also a noun (Build, Pull, List, Show, Set) is a verb only alone or before an article, so Build steps reads "looking at build steps" and Build reads "building"; New something reads "making a new something"; any other title reads "looking at" it, keeping the family's capital Form. The agent's plain name comes from its client name (claude, codex, cursor, antigravity or agy), with the dock tab suffix taken off.

`agent_feed` keeps what it worked out at the start of a call until the call ends, so `agents.done` carries the same fields and a window that joins between start and end needs no lookup. `follow` is a setting (true or false, true by default) so it is remembered across reloads and windows.

## The brief, the idea operations and the idea's agent tab · 0.8.0 (app/services/brief.py, app/services/idea_prompt.py, app/services/idea_tab.py, app/features/idea.py, app/routers/idea.py, app/services/projects.py, app/features/projects.py, app/operations.py)

A project's brief is what the person wants, settled before New: `id`, `name`, `kind`, `summary`, `instead_of`, `who_for`, `items` (each `title`, `detail`, `state` todo, doing, done or stuck), `rules`, `state` draft or settled. It lives in the data folder, one folder per idea (`ideas/<idea>/brief.json`), never in the app's tree, because an idea exists before its app and the folder is also where its agent tab works. Tying it to an app writes `project` into the same file rather than moving it, so a brief has one home; `read_brief(project_id)` finds it by that field and answers `None` for a 0.7.0 project, which every reader treats as "no brief yet". Each write bumps `revision`, so the window ignores an answer older than what it shows.

Every field is bounded and plain text: control characters, line and paragraph separators and the bidirectional controls are refused, one-line fields refuse a newline, and the window only ever sets `value` and `textContent`. The idea operations write only inside the data folder, so none asks for approval; settle and reopen are the person's alone. `Op.person_only` carries the sentence an agent is answered with, and `operations.call` (the path of every MCP tool, dock tab and command line) refuses such an operation as `declined` before it runs, while the window's own route runs it: a separate route-only operation would have left the agent with "no such tool" instead of a reason. An item may be added untitled (the pane's Add one), and "a title for every item" is then among what the brief still needs.

New takes `idea`: a brief that is not settled, or already tied, is refused before the person is asked; after the kit makes the app the brief is tied to it. The tie is not rolled back if it fails after the app exists: the app is made and the brief can be written again from the Idea pane.

`POST /api/idea/tab` is a window route, not an operation, because opening a program is the window's act. It mirrors the dock's own opening of Claude Code and the other three (their helpers are called, not changed) with the idea's folder in place of a project's, and the ideation prompt given as each program reads a first message (the arm's rule in `setup/agents.py`). Claude Code is also allowed `idea_write` and `idea_item`, so the person is not asked by the program at every answer. The prompt names no app and no path; for a project without a brief it reads the README and the specification first.

---

## Trust for a dock tab in one project · 0.8.0 (app/services/trust.py, app/services/consent.py, app/features/trust.py, app/routers/trust.py, app/routers/mcp.py, app/operations.py, app/mcp.py, app/services/agent_feed.py)

In the first real run on a Mac the specification stage alone raised more than 30 Allow once questions. A question can now be answered Always allow in this project, and the engine keeps that answer in the data folder's `trust.json` (0600): the project's id, the agent program (`claude`, `codex`, `cursor` or `antigravity`, taken from the tab's own session in the engine, never from the name a client gives), the folder's real path, its device and inode, and when it was given. A data folder without the file (every 0.7.0 one) has no trust, and everything asks as before.

The same project means: the same id in the projects list, whose folder resolves to the same real path and is the same folder on disk (device and inode). A folder that was moved (the list's path no longer holds the app, or the project was opened again from elsewhere) or replaced (a copy or a fresh clone at the same path has a new inode) does not match, so the trust is shown as not in force and asks again until the person gives it anew. A new tab of the same program in the same project, and a restarted engine, keep the trust, since it names the program and the folder and not the tab.

Who can be trusted: only a call that reaches `/mcp` with the token of a live dock tab of one of the four programs (the Chat pane's Claude Code counts as `claude`), in the project whose folder the tab was opened in, about that same project. A call names its project by its `id` argument; `source_get`, which names none and writes only into the data folder, counts as the tab's own project. Everything else is outside trust and asks with Deny and Allow once only: the command line and any client with the agent token (`outside`), a tab opened outside the listed projects (`no_project`), and a call about another project or about every project (`other_project`, which is where `projects_open` of a new folder and `build_options` fall).

The rule of what always asks is one function, `trust.always_asks`: `projects_new`; any operation of the `submit` feature (so a Submit operation added later is caught without a list); and `build_cancel` unless the running build's job is the one this very tab started, which `consent.ran` records from `build_start`'s answer through the one line added to `operations.call`. The fourteen operations that ask, by side: always asking, `projects_new`, `submit_choose`, `submit_prepare`, `submit_check`, and `build_cancel` of a build the tab did not start; outside one project, so never trusted, `projects_open` (a new folder) and `build_options` (every project's builds); trusted in the tab's project, `build_start`, `build_cancel` of the tab's own build, `source_get`, `spec_init`, `spec_cite`, `spec_write`, `spec_undo` and `spec_borrow`.

Only the window gives trust: `POST /api/consent/answer` with `always`, which the window key guard holds like every write, and only for a question that offered it. No operation, route or tool grants or widens it; `trust_revoke` is a route only (no tool, no command), and `trust_list` reads. An always answer also answers allow to every waiting question with the same project and program, so a person in the middle of many questions answers once. A trusted call runs without a window and is still in the agent calls feed: `agents.done` carries `trusted`, read once per call from consent's thread-local, and the agent calls tab says done, allowed by trust. Revoking takes effect at the next call, in a tab that is already open too, since every call reads the file.

Each operation that asks has one plain sentence of what will happen and one of why it asks, in `trust.ASKS`, keyed by name, since the feature modules belong to other lanes; an operation not in the table falls back to its title. The question also carries who is asking (the program and the dock, the command line, or an outside agent with the name it gives itself), the project's name, the answers it offers and, when always is not offered, why.

Limits, said plainly. An agent that can write the person's files can write `trust.json` as it can write any file of the data folder; FormAnything does not sign it. In a browser window (not the desktop app) a program on this computer can still claim the window key while no window is present (the 0.7.0 security pass's finding), and with it answer its own question, now including always. Device numbers can change for a removable disk across a restart, which would void the trust and ask again.

Run on 9110 with the data folder in the lane's scratch: a real Claude Code tab opened by the window's dock in a project, and calls made over `./formanything mcp` with that tab's own MCP entry (its token and address), as the tab makes them; three waiting questions answered once with always, all three ran; later calls ran with no question and were marked in the feed; after an engine restart and in a new tab the trust held; taking it back in Preferences made the next three calls ask.

`projects_new`, `submit_prepare`, `spec_init` of another project and `build_options` from the trusted tab asked without always, and always was refused for them; stopping a build the window started asked, stopping the tab's own did not; the same `spec_cite` from `./formanything cli` and from an outside stdio client with no tab token asked without always; the tab token and the agent token as bearer, window key or tab header were refused 403 on `trust/revoke` and on `consent/answer`; a moved and a replaced folder were not in force.

A copy of a 0.7.0 data folder opened with no trust and its call answered `no_window` as before. Not run: macOS, Windows, a signed-in agent.

---

## The stage texts are FormAnything's own and the path is worked out, never stored · 0.8.0 (app/services/stages.py, app/features/stages.py, app/templates/stages/)

The first real run worked only because each stage had a prompt written by hand. The words now live in `app/templates/stages/`, one file per stage and one per shared block (opening, about, items, rules, session); `stages.py` only gathers facts and fills `{{field}}` in one pass, so a value (a fault report full of quotes, backticks, dollar signs and blank lines) is never read again as a field. Nothing about the path is kept: `stage_list` reads the brief, the spec's checklist, the last check, the build records and, once the earlier stages are done, Submit's items, every time.

Submit's survey runs git and is the slowest read, so it is reached only when the path gets there. With no brief (a 0.7.0 project) the texts take what the app is from the README and the specification, and the path cannot tell when the build is finished, so it keeps offering the next part and a brief. Plans stay out of the app's folder because the made app's own CLAUDE.md says planning documents live outside it; the texts say so and name no path. Items are counted from 1 in every operation. `stage_item` lets an agent say doing or stuck; done is only `stage_tick`, which has no tool and no command, so only the window's key reaches it.

## Opening a second folder with an id already listed says why and how · 0.7.0 (app/services/projects.py)

Opening a second clone of an app whose id is in the projects list (a second FormBlocks clone during the rehearsal) was refused with "The id formblocks is already used by <path>: forget that project first if this folder replaces it.", which did not say that the list keeps one folder per id, where to forget it, or that forgetting deletes nothing. The sentence now says all three. The rule itself is unchanged: ids stay unique in the list, since every route and tool names a project by its id.

---

## Submit's longest sentences are written in two pieces · 0.7.0 (app/services/submit_status.py, app/services/submit_body.py, app/services/submit_commands.py)

Five source lines written for 0.7.0 held a whole sentence of Submit's in one literal and ran to 410 to 506 characters, over the family's 400 for a source line. Each is now two adjacent literals split at a sentence's end, so every sentence Submit gives is the same text as before, character for character.

---

## An argument out of its list or its range is told what to give · 0.7.0 (app/operations.py)

The argument checks every operation shares said what a value is ("steps is one of all, doctor, ...", "lines is a whole number from 1 to 5000") and stopped, where every other refusal of this version ends with what to do. The list refusal now adds "give one of these, written as here" and the range refusals "give one in that range", "give one that large or larger" or "give it in digits". The code stays `bad_request` with the argument's name as its field, so nothing that reads the code changes. Read back for every operation with a list or a range (eight arguments of `projects_list`, `projects_new`, `build_start`, `build_options` and `build_status`); nothing quotes the old words.

---

## The window key's refusal says which window holds the engine and what to do · 0.7.0 (app/services/window_key.py)

`REFUSED` was "Only the FormAnything window can do this", which a person in a second window read without knowing which window was meant or what to do. It is now "Another FormAnything window holds the engine. Use that one, or close it to work here", matching the window's own top line (frontend log). It is the refusal of a write that lacks the window key, so it reaches only a window or a script without the key; an agent's calls go through `/mcp`, which never gives it. Nothing reads the old text. Checked on the built window: a theme change in a second page was refused with this sentence.

---

## Left open: with no window present, any local process can claim the window key of a browser-served engine · 0.7.0 (app/services/window_key.py, app/routers/window.py)

Found in the 0.7.0 security pass and tried again after the other fixes: with no FormAnything page present, `POST /api/window/key` from any program on this computer (no `Origin` header, or a forged one) gets the key, and with it can answer its own consent questions and make every write the window can. The desktop app is not affected: it never claims (the shell injects the key, and the route answers 404 there). While a window is present a claim is refused 409, and tokens are never accepted for the key, as before.

The smallest fix found: the engine makes a launch secret in memory at start and prints one address carrying it; `GET /api/window/open?k=<secret>` sets an `HttpOnly`, `SameSite=Strict` cookie scoped to `/api` and sends the page to `/`, and a claim is answered only with that cookie. Vite proxies `/api`, so the development window gets the cookie the same way and the window's code needs no change; a reload and a second window in the same browser keep the cookie. Not built before the freeze, for three reasons: every plain address (the README, the manual, `serve`'s printed line, and the headless checks every lane runs this turn) would open a window that cannot write, which changes what 0.6.0 does; with `--reload` the secret is made again on each reload, so the development launcher would have to pass it in the environment, where any process of the same account reads it in `/proc`; and the sentence a refused claim needs is the window's, outside this lane. Reported for `SECURITY.md`; the code is unchanged.

---

## Every refusal of projects, build, check and the contract ends with what to do · 0.7.0 (app/services/projects.py, app/services/build.py, app/services/build_steps.py, app/services/contract.py, app/features/projects.py, app/features/check.py)

Read against the rule that a refusal says what to do, many of these only said what was wrong ("path must be an absolute path", "no project has the id x", "the window and the engine need different ports", "the kit's contract is not here"). Each is now one sentence, capitalised, that names the fault and then the fix after a colon: give a full path or start it with ~/, use an id from the projects list or open the folder first, put a folder back or forget the project, forget the other project or choose another id, give the engine another port, make the parent folder first, chmod +x the launcher, add a missing launcher command as the kit's template has it, reinstall when the kit is missing. Codes, fields and statuses are unchanged, so nothing that reads them moves. One wrong sentence is fixed with it: a step that was not ready (Run before Install, the freeze before the Desktop toolchain) was refused as `cannot_run_here` with "Run Doctor again once it is installed" after "run Install first"; it now says "<step> is not ready: <what to do>." and keeps Doctor's sentence for a missing tool. Checked through the window's routes on an engine on 9120: 22 refusals read back with the new sentences, among them a relative and a missing folder, a folder that is not an app, an id taken, a launcher without freeze, the freeze before PyInstaller, a held port for Run, bad Rust folders, an unknown clause, a bad name, equal ports and a missing name. Two refusals that are not written here still read the old way: the operations layer's "steps is one of ..." and "jobs is a whole number from 0 to 256", from the declared enum and bounds.

## A cut file tree keeps the shallow entries, and a file refusal says what to do · 0.7.0 (app/services/project_files.py)

The tree stops at 5000 entries. It walked depth first and then sorted by path before cutting, so in a made app with 6000 notes under `data/` the cut fell on everything after `data` in the alphabet: `docs`, `frontend`, `setup`, `skills` and `src-tauri` were missing from Project with nothing said. It now lists the folder level by level (each folder's entries sorted, links never entered, the skipped folders left out as before), cuts in that order, then sorts what is kept, so every top-level entry and the shallow folders stay and only the deepest are left out; `truncated` is still true. Checked on that app: 5000 entries, every top-level entry present, 4786 of the 6000 deep notes; FormAnything's own tree (1115 entries) is unchanged and uncut. A file refusal is now a sentence that ends with what to do: give a path inside the project, open a linked file from where it is (a link is named as a link, or as a folder the path goes through), open a file that is not text with its own program, save a file as UTF-8 to read it here, choose a file inside a folder.

## An Antigravity tab lends a tokenless entry into the person's agy file, never a token into the project · 0.7.0 (app/services/agent_programs.py, ../setup/agents.py)

Until now an Antigravity tab wrote its `formanything_tab` entry, token included, into the project's `.agents/mcp_config.json` at 0600, as the dock module's clause 11 asks. A project tracks that file in git, so a commit made while the tab was open could carry the token; and the real agy 1.5.18 never read it, starting only the servers of `~/.gemini/config/mcp_config.json`, interactive, with `-p` and with `--add-dir`. agy hands its own environment to the servers it starts and does not expand `${env:...}`, so the entry is now lent into that user file with an empty `env` but for the lease, and the relay takes the token, the address and the engine's address from the tab's environment, as Codex's and Cursor's do. The arm lends `formanything` into the same file. The lease record now also keeps the file's original bytes (in the 0600 record in the 0700 `AgentTokens/`, removed when the entry is given back), so the sweep after a crash writes them back exactly when nothing but our entry changed, for Cursor's file too. Run on 27 November 2026 with the real agy (`../docs/AGENT_DOCK.md`): no token in any file, the relay started by agy with the tab's token, and the person's compact 0644 file back byte for byte after a close, after SIGKILL and a new start, and after the arm. The clause 11 wording is the module's; its owner is told.

---

## An engine started on its own opens an app that can start its own engine · 0.7.0 (app/services/startup.py)

A frozen engine started without its app (double-clicked, or run from a terminal) opens the app beside it and stops. It handed the app its whole environment, which held the one-file bootloader's `_PYI_*` variables naming this engine's archive and its unpacked folder under the temporary folder. The app's own engine is the same file, so its bootloader took itself for a child of the first one and looked for Python in that folder, which the first engine had removed when it stopped: the app showed "its engine stopped with code 255" with `Failed to load Python shared library '/tmp/_MEI.../libpython3.13.so.1.0'`. `open_app` now leaves every `_PYI_` variable out, so the app's engine unpacks itself as a first start. Seen and fixed on 27 November 2026 in the `.deb` from formcompiler's Linux sequence, unpacked under Xvfb: before, the dialog above every time; after, with the engine frozen again from this change beside the same shell, the window opened on Home with health `frozen: true`. The bootloader is the same on macOS and Windows; not run there.

---

## A hung-up engine stops its build first, and waits for the step's record · 0.7.0 (app/services/build.py)

Closing the terminal that runs `./formanything` sends the engine SIGHUP, whose default ends the process without the release hooks, so a Run (the app's engine and window) and any long step outlived it in their own sessions. Seen with `kill -HUP` on an engine started without nohup during a Run of a made app and a 60000-line step of another: five processes of the app were left. The build service now turns a SIGHUP into the engine's own SIGTERM when nothing else has claimed the signal (nohup's ignore is kept), so uvicorn shuts down and `stop_all` ends every process group. `stop_all` also waits up to two seconds for each step's thread after its processes end, so the step's record is written: a Run stopped with the engine says "Ran at ... then stopped with the engine" instead of the generic "the engine stopped while this step ran". Checked with SIGTERM and SIGHUP: nothing of either app left after five seconds, both records written. A SIGKILL still leaves a Run's app running, since nothing in the engine runs after it.

## The built window's fonts and pictures answer 304 when unchanged · 0.7.0 (app/main.py)

The engine serves the built window's files outside `assets/` (the four preloaded faces, the mark, the favicons, the splash) with `Cache-Control: no-cache`, which tells the browser to ask again each time, and the browser asks with `If-None-Match`. Starlette's `FileResponse` sends an ETag but never answers that question, so every load of the window downloaded the faces again in full, about 95 kB, and on a repeat load Chrome called the preloads unused (by its resource timing, the style sheet never fetched the faces itself, so it most likely took them from the memory cache while the preloads were still downloading). The route now builds the response with the file's stat, so the ETag is known before anything is sent, and answers 304 with the same headers when the browser's ETag matches; `index.html` is always sent whole, since it carries the window's content security policy. `no-cache` stays: a new build's fonts are still seen at once. Checked against the built window on port 9130: a font asked with its ETag answered 304 with no body, with another ETag 200 and 23664 bytes; in headless Chrome a reload fetched the four faces as 304s of 300 bytes each where it had fetched 21 to 25 kB each. Chrome still prints its "preloaded but not used" note on a reload in the same tab, for the same reason; nothing is downloaded twice any more, and a first load prints nothing.

---

## A registry clone whose tools differ from main is a note, not Ready · 0.7.0 (app/services/submit.py, app/services/submit_status.py)

In the final rehearsal the registry clone was on its working branch, ahead of `origin/main` with the registry's 0.7.0 tool changes. Registry clone said Ready ("up to date with origin/main", since HEAD held main), Check and the hand-off preview ran the branch's `tools/`, and then the printed commands put the submission on a branch from `origin/main`, where the reviewer's `handoff.py` was main's: its FormPortal row kept an empty `"windows": ""` that the preview's newer hand-off left out, so the two were not byte for byte the same. `behind` only caught a HEAD missing main's commits. `registry_info` now also lists the files under `tools/`, `kit/`, `schema/` and `registry/` where HEAD and `<upstream>/main` differ (`differs`), and the item is a note naming them with the fetch and `switch -c ... --no-track <upstream>/main` that the pull request commands use, so Check runs main's tools before the report is posted. A HEAD that is main plus the submission's own commit differs in none of them. Checked on the scratch clone: the note on the working branch (four files of `tools/`), Ready with `origin/main` set to the same commit; and with both at one commit the three family files were byte for byte the preview.

## Submit finds the changelog's version heading as the registry does, as markdown reads it · 0.7.0 (app/services/submit_sources.py, app/services/submit_check.py, app/services/submit_status.py)

The registry's Shape now finds the version's heading as markdown finds headings: up to three spaces of indent, one to six `#`, underlined headings, a byte order mark, fenced blocks skipped, and the version standing alone (a `v` before it, and after it no digit, no `.` and digit, no `-` suffix). Submit still matched `^#{1,4}\s` with the version between non-digits, so it disagreed both ways: an indented `   ## v0.6.0` or a `##### 0.6.0` heading made the changelog item Missing and Prepare leave CHANGELOG.md out while the registry would pass it, and `## v0.6.0-rc.1` or a heading inside a code block was taken as the entry while the registry refuses it. `md_headings` and `VERSION_AT` now read headings the same way, written here from the markdown rules and the registry's log entry; `changelog_entry` takes the section to the next heading of the same or a higher level, `changelog_newest` and the own-check Shape use the same reader. Checked on the sixteen changelogs below with about 180,000 characters each, Submit's answer equal to the registry's `markdown_headings` on every one (plain, `v` and date, indented, level five, underlined, byte order mark, "Version 0.6.0.", bracketed, Unreleased first, found; `-rc.1`, fenced, level seven, no space, `10.6.0`, a list item over dashes, an unclosed fence, not found), and end to end on a scratch FormBlocks whose 0.6.0 heading was indented and whose section held 220 entries of 958-character lines: Ready, Prepare wrote it whole (196,567 characters) and the registry's head passed all eight.

## Commit to review names an archive in the tree, and an address of . or .. is refused · 0.7.0 (app/services/submit_status.py, app/services/submit_rules.py)

The registry's check 6 now refuses a file named as an archive or a package anywhere in the submitted tree (`refusals.archive`, by the name: `.zip`, `.tar`, `.gz`, `.7z`, `.whl` and the like), and Shape refuses a repository address whose name is `.` or `..` or that still ends in `.git`. With a zip committed in a scratch FormBlocks, Submit's twenty items were all as before and only a registry Check showed it. The Commit to review item now lists the commit's files (`git ls-tree`) and is Missing when one ends in a suffix of `ARCHIVE_EXT` (the registry's list, kept beside the other registry rules), with the registry's own advice. `parse_repository` no longer accepts `.`, `..` or a name still ending in `.git` after one `.git` is taken off, so the Submitted and Original repository fields refuse them. Checked on the scratch layout at the registry's head: the zip made the item Missing and check 6 FAIL with the same advice; `https://github.com/nodemode-dev/..` was refused on its field.

## Each missing Submit item ends with what to do · 0.7.0 (app/services/submit_status.py)

The registry now ends every refusal with what to do, and Submit's checklist is the first place a first-time submitter reads the same problems. Eight sentences said only what was wrong: no version, a version outside the rule, a broken entry, a products row that disagrees, a LICENSE that reads as another licence, names taken or holding the instead-of product, no README, no plain section, no network section. Each now ends with the change to make and "commit and push", since the submission names a commit. No state or rule changed. Read against the registry's own sentences in its commit "fix(check): end each refusal with what to do".

## A source id written as code in another spec page is not a citation · 0.7.0 (app/services/spec.py)

On FormBlocks with its two papers made fresh, Spec's "Every cited source is listed" failed with "Cited in SPEC.md but not in Sources: S13". The id came from `spec/README.md`, which explains the ids with an example in backticks ("such as `[S13]`"). `cross` already left code spans and fenced blocks out of SPEC.md's own lines, but read the other pages of `spec/` whole. It now leaves code spans and fenced blocks out of those too, and the sentence says "Cited in spec/", since the citation may be in any page of the folder. Checked: the item is To do ("No public source is listed yet") on that fresh spec, and the real FormBlocks spec still counts its sources.

## Saving the instead-of line changes only alt_of in apps/products-row.json · 0.7.0 (app/services/spec.py)

Spec's Instead of wrote `apps/products-row.json` by loading it and dumping it again, with `alt_of` moved after `name`: on FormBlocks one save moved `alt_of` up four lines and spread `"project_extensions": [".fblk"]` over three, and Undo put the value back but not the file, so the app's repository showed a change after a write and its undo. The row is the app's own file, committed and read by the registry, so a write should be the one value. `_row_text` now replaces the value in place when `alt_of` is there once, inserts it on the line after `name` (with that line's indent) when it is absent, and removes its line when an undo takes it away; the result must parse to the same object the old code would have written, or the old dump is used. Checked on a scratch FormBlocks: write then undo is byte for byte the committed file, with `alt_of` present, saved empty, and absent at first. (This entry lands one commit after the code: the log changed under the first edit.)

## A step that cannot run here names the missing tool and where to get it · 0.7.0 (app/services/build_steps.py)

Until now "Cannot run here" had never been seen on a computer that has every tool. Seen with the engine started from a PATH without cargo (and an empty HOME, since the probe adds ~/.cargo/bin), and again without node: the rows said "Rust is not installed", which is wrong when cargo is installed for another user or is a rustup proxy with no toolchain. Each reason is now one clause naming the program as the person types it and the address to get it from: Node 22.12 or newer from nodejs.org, Python 3.12 or newer from python.org, cargo from rustup.rs, pkg-config and libwebkit2gtk-4.1-dev from the system's package manager. A cargo that is found but does not answer `cargo --version` gets its own sentence with its path and `rustup default stable`. The same words reach the rows, Doctor's log and an agent's `cannot_run_here` refusal, which still comes before the person is asked.

## Family's offline sentence speaks plainly · 0.7.0 (app/services/family.py)

With the network blocked and a kept list, Family's note read "family.json could not be reached ([Errno 111] Connection refused), so this is the copy fetched 2026-11-28T03:24:35Z": an errno and a UTC stamp, under a Fetched row that already gives the time in the person's own zone. The reason now drops the `[Errno n]` prefix and the sentence says the copy kept on this computer from its last fetch is shown; `fetched_at` still carries the time for an agent. Checked with `https_proxy` pointed at a closed port, with and without a kept list.

## Submission files shows a long changelog whole · 0.7.0 (app/services/submit_prepare.py)

0.7.0's changelog section is long and written for a first-time reader. A rehearsal section of 220 entries (219,852 characters, lines up to 958) went through Prepare and all eight checks, but the Submission files tab read each file back cut at 200,000 characters, silently, so the end of the changelog was not there to read. The read-back limit is now `TEXT_MAX` (2 MiB), the same limit at which Prepare reads a source file at all, so whatever Prepare wrote is shown whole.

## The private-repository sentence gives both of the owners' paths · 0.7.0 (app/services/submit_status.py, app/services/submit_body.py, app/services/submit_commands.py)

Decision 35 is open: while FormBlocks is private the owners either approve on the local `--source` report, posted in the pull request with the reviewing owner's own run beside it, or wait until the repository is public and run `verify` again. Both stay built and neither is the default. The repository item and Check's note said the local report "is the one that counts until the repository is public: give it in the pull request", and the report command called the comment "the record the owners read", which chose the first path for them. The three sentences now name both paths as the owners' choice, and say what `verify` shows meanwhile (check 2 `repository.access`, checks 3 to 6 not run), as a `--source`-less run of the registry's checker on the scratch clone showed. Nothing a button does changed.

## A registry clone with local changes to what the registry judges by is not ready · 0.7.0 (app/services/submit.py, app/services/submit_status.py, app/services/submit_check.py, app/services/submit_body.py)

The rehearsal changed one line of the clone's `tools/check.py`: the Registry clone item stayed Ready, all eight checks passed, and the pull request's text ticked "`tools/check.py` passes", while the registry's own report said "with local changes to tools/check.py: these are not the registry's own rules". `docs/REVIEWING.md` says such a report is not the registry's judgement. `registry_info` now lists what `git status` shows changed or added under `tools/`, `kit/`, `schema/` and `registry/` (the four folders the registry's report names, `JUDGED`); the item is then Missing with the files and `git -C <clone> status`; Check still runs, its first note says the report is not the registry's judgement, the result carries `changed`, and the text leaves the box for the person. A change elsewhere in the clone (another submission's folder) is not counted: the commit adds only `submissions/<id>`. Checked in a scratch clone with and without the changed line.

## Commit pushed warns when an app in nodemode-dev submits a commit that is not on main · 0.7.0 (app/services/submit_status.py)

The pushed item was Ready for a commit on any remote branch. For an app already in nodemode-dev nothing is forked: formcompiler builds the repository's `main` (its `compile_v*` branch is made from main), so a submitted commit that is only on a working branch is not what would be built, and the runbook's first condition is the release commit on `main`. The item is now a warn when the remote's `main` is known to this computer and does not hold the commit, saying to merge the release and pull. For an app from elsewhere the fork is made from the approved commit, so nothing changes there. Checked with a scratch commit on `origin/side` only (warn) and with HEAD on `origin/main` (Ready).

## The changelog item warns when a newer version heads CHANGELOG.md · 0.7.0 (app/services/submit_sources.py, app/services/submit_status.py)

The rehearsal put "## Unreleased" and "## 0.7.0" above "## v0.6.0" while `tauri.conf.json` still said 0.6.0. The item said Ready and Prepare took the 0.6.0 entry, which is right for 0.6.0 but hides the likely mistake on the day: the changelog's release section written and a version site not bumped. `changelog_newest()` finds the first heading (levels 1 to 4) holding an x.y.z; when that is above the submitted version's heading and names another version, the item is a warn naming both lines, and Prepare still takes the submitted version's entry. A heading with no version ("Unreleased") is passed over, as the registry's own Shape check passes over it. Checked in a scratch clone with both orders.

## The screenshot item says why a screenshot in the app is not taken · 0.7.0 (app/services/submit_sources.py, app/services/submit_status.py)

In the rehearsal, `assets/screenshot.png` made 6.6 MiB, then given a JPEG's bytes, then a GIF's, each time made the item say "No screenshot: put one image...", while the file was plainly there. `screenshot()` skips a file the registry would refuse, which is right (Prepare must not copy it), but the item gave no reason. `screenshot_refused()` now finds the first such file in the same places and the item names it with the registry's own reason: over 5 MiB (with its size), a PNG, JPEG or WebP whose name ends otherwise (with the name to rename it to), or not one of the three by its first bytes. A file named "screenshot" that is not an image at all (a `.txt`) is still passed over. Checked on the three cases in a scratch clone.

## Prepare takes no uncommitted words, and a second Prepare clears the screenshot the first one wrote · 0.7.0 (app/services/submit_prepare.py, app/features/submit.py)

Found in the 0.7.0 rehearsal of the first submission. Prepare reads README.md, CHANGELOG.md, spec/PROVENANCE.md, NOTICE.md, the entry and the screenshot from the app's folder, but `submission.json` names HEAD: with an uncommitted line in README.md the prepared README carried it, Shape passed, and only check 2 caught the folder. Prepare is now refused (`invalid_folder`, a sentence naming the files) while a file it reads is changed and not committed; an untracked file, or a change to a file it does not read, still lets it run, since the clean-tree item and check 2 speak for those. Reading every word from the commit instead would mean a second reader for every source; refusing says the same thing with one list (`READS`).

When the app's screenshot moved from `assets/screenshot.png` to `docs/screenshot.jpg`, a second Prepare into the same folder left the first one's `screenshot.png` beside the new `screenshot.jpg`, listed as extra, and the registry's Shape failed on two screenshots. A file the previous Prepare recorded as written into the same folder, and this one does not write, is now removed and listed in `removed`; nothing it did not write itself is touched. Checked in a scratch layout: refused on a changed README.md, runs with only an untracked file; png then jpg gave `removed: ["screenshot.png"]` and Shape PASS.

## A failed window build's sentence names the file and line · 0.6.0 (app/services/build.py)

The type checker prints `src/main.ts(11,23): error TS1109: Expression expected.`, and the step's one sentence kept only `TS1109: Expression expected.`, so the person had to read the log to learn where. The pattern now keeps the file and position when the line has them, and `said` joins a pattern's groups. Checked by calling `said` on that line (now "Window build failed: src/main.ts(11,23): TS1109: Expression expected. It ended with exit code 1."), on a type error with no position, an npm 404 and a Rust error, which read as before; the window showed the old sentence on an app with a broken main.ts before the change.

## An engine started from source stops its builds when it stops, and says so · 0.6.0 (app/main.py, app/services/runtime.py, app/services/build.py)

`runtime.release`, which runs the stop hooks (the build service's `stop_all`), is called by the frozen entry and `formanything_engine.py serve`, but `./formanything serve`, `backend` and `dev` start uvicorn on `app.main:app` directly, and the app's shutdown closed only the terminals. So an engine from source that stopped left a running step behind with nobody to read or end it: a Run kept serving the app on its ports, and a desktop build kept the shared cargo lock (lane A2's 50 minutes came from this). The hooks now run in `runtime.stop_work`, which `release` calls and the app's lifespan calls on shutdown too (in a worker thread, since `stop_all` waits up to five seconds); each hook runs once. A step stopped this way writes "the engine is stopping, so this step and every process it started are stopped with it" into its log, and its summary says it was stopped because the engine stopped; when the engine is gone before the row is written, the next engine's reading of the kept record already says "The engine stopped while this step ran". Checked on 9170 started by `./formanything serve`: Run serving an app made in New on 9174 and 9176, then SIGTERM to the engine: before, the app's boot script, engine and Vite kept running; after, none was left, and the restarted engine showed Run as cancelled with that sentence and the line at the end of its log.

## The frozen engine's manual gives its version, not a change time · 0.6.0 (app/services/manual.py, ../frontend/src/panes/docs/index.ts, ../frontend/src/strings.ts)

In the desktop app the manual is a file PyInstaller unpacks at every start, so its modification time is the start, and Docs said "changed just now" every time. When the engine is frozen, `GET /api/manual` now gives `modified: null` and `packed` with the engine's version, and Docs says "docs/MANUAL.md · 39 kB · as built into FormAnything 0.6.0" instead of a time. From source it still gives the file's time, since there the manual is edited. Checked by calling the service with `sys.frozen` set and unset (`modified` null and `packed` 0.5.0, then the file's time); the frozen desktop app itself was not built or run by this lane.

## Check names the app's uncommitted files when the registry will refuse them · 0.6.0 (app/services/submit_check.py)

The registry's `--source` now refuses a checkout with uncommitted changes, and Submit passes the person's own working folder, so an app with one changed file failed check 2 with only the registry's long sentence about checkouts. When a clone is chosen and git lists changed tracked files (untracked ones aside, which the registry only notes), the result now starts its notes, and check 2's, with one sentence that names the files (up to the usual count, then "and N more") and the commit, and says Repository fails until they are committed and pushed, or set aside. The window says the same before Check (frontend log). Checked on 9170 with a scratch clone of FormBlocks at main and a scratch copy of the registry with the three family checkouts beside it: with README.md changed, check 2 failed with the sentence naming README.md first; with it put back, all eight passed.

## An agent's change to where Rust builds, or its stop of a build, waits for the person · 0.6.0 (app/features/build.py, app/services/build.py)

`build_options` was a write without `approval`, so an agent's token could point the Rust target folder at any folder whose parent exists; the next desktop build or cargo check then wrote there, and a person who starts a step in the window is not asked, so nothing ever showed them the change. `build_cancel` also took an agent's stop of a build the person had started. Both now carry `approval`, and both use `asks` so that only a real effect waits: `build_options` with neither argument is a read and answers at once, and `build_cancel` asks only while a step is running. The question names what would happen (`target=options_asked`: "Rust to build in <folder> for every project", or the jobs; `cancel_asked`: "stopping the <step> step and every process it started"). The window's own routes still never ask. Checked on 9170: `cli build options --target-dir /tmp/a7x` with no window was refused as `no_window`, with the window open it showed the question with the folder and Deny answered `declined`; `cli build options` alone read at once; `cli build cancel` with nothing running answered `cancelled: false` without asking. 42 tools, now fourteen of them waiting for the person.

## A ready registry clone says how to make "up to date" true · 0.6.0 (app/services/submit_status.py)

The item reads the clone without the network, so "up to date with origin/main" is as of the clone's last fetch, which on the day may be days old while the registry's checker changed since. A ready clone's sentence now gives the one fetch that makes it true (`git -C <clone> fetch <remote>`) and says to Read again before Prepare and Check, since the pull request commands fetch only after the check has run. Run in-process on the rehearsal's layout.

---

## The pushed item names the branch that matters first · 0.6.0 (app/services/submit_git.py)

On FormBlocks' `main` the item said the commit is on `origin/feat/pins-and-stud-seating-0.6.0, origin/main`: every later working branch holds the release commit, and git lists branches by name, so the value column, cut to its width, showed a feature branch and the reader had to open the row to learn the commit is on `main`. The branches are now ordered with the one HEAD tracks first, then the remote's `main` (or `master`), then the rest by name. Run in-process on the rehearsal's clone: `origin/main, origin/feat/pins-and-stud-seating-0.6.0`.

---

## The submission's branch does not follow the registry's main · 0.6.0 (app/services/submit_commands.py, submit_status.py)

`git switch -c submit/<id>-<version> origin/main` made the new branch track `origin/main`, and git said so ("set up to track 'origin/main'"), which in the rehearsal read as if the next push might go to the registry's `main`. The push that follows sets the branch's real upstream with `-u`, so the tracking was never wanted. The command, and the same one in the registry item's advice, now carries `--no-track`, and its sentence says why. Checked in a scratch repository (`git switch -c ... --no-track origin/main` left no upstream) and in-process on the rehearsal's layout; the runbook's commands follow.

---

## The pull request's report is headed by who ran it · 0.6.0 (app/services/submit_body.py)

Without a registry clone Submit runs FormAnything's own checks, four of which cannot run, and the pull request's text still headed them "The registry's checks". A reviewer must not read FormAnything's partial checks as the registry's judgement, so that section is now "The checks run before this pull request" unless the registry's own checker ran; the sentence under it already named which. Run in-process with no clone on a scratch FormBlocks clone: Shape, Repository, the contract and Dependencies passed, four not run, under the new heading.

---

## The registry's own report goes to the pull request, not a copy made here · 0.6.0 (app/services/submit_check.py, submit_body.py, submit_commands.py)

The registry's checker now writes its report as markdown (`--markdown FILE`), the form `docs/REVIEWING.md` asks an owner to post while an app's repository is private: the registry's commit and whether its tools were changed, the kit copy, the three family commits, where the app was read from and the eight results with every note. Check passes `--markdown` into the data folder (`submit/<id>.report.md`) whenever the clone's `check.py` knows the option, and keeps the text with the result, so the pull request carries the registry's own words rather than FormAnything's reformatting of them. The report with every note was about 9000 characters, too long for the compare address once encoded, so it does not go into the pull request's text: that keeps the eight results and says the report follows as a comment, and a new last command shows it (`cat`) for pasting, with its `gh pr comment <branch> --body-file` form. The copy for posting (`submit/<id>.pull-request-report.md`) has this computer's folders taken out, since the checker names the local checkout and the family checkouts by path; Prepare removes it, so a report from an older check is never offered. The text also starts with an HTML comment, which GitHub keeps out of the rendered pull request, saying what is the person's to add and tick. Run in-process on the day's scratch layout with a fresh copy of the registry: the check passed, the address was 4006 characters, eight commands, and neither file held a path of this computer.

---

## Untracked files are a note, as the registry's check makes them · 0.6.0 (app/services/submit_git.py, submit_status.py)

The clean item counted an untracked file like a change to a tracked one and blocked the submission. The registry's checker, reading the folder with `--source`, refuses a checkout whose tracked files differ from the commit but only notes untracked ones, since they are not in the commit and change nothing that is reviewed. A person with a log, a scratch file or a build folder their `.gitignore` misses would have been stopped by Submit for something the registry lets through. `submit_git.facts` now also answers `untracked` (the `??` entries of the same `git status`), and the item is missing only for changed tracked files; with untracked files alone it is a note that names them and says to commit any that belongs to the app. Run in-process on a scratch clone of FormBlocks: an untracked `notes.txt` gave the note, an edited `README.md` beside it gave missing.

---

## Check shows what approval writes, from the registry's own hand-off · 0.6.0 (app/services/submit_handoff.py, submit_check.py)

After approval the registry's `tools/handoff.py` writes one file for each family repository: formcompiler's `apps/<app>.json` with `repository` set to the fork (or, for an app already in nodemode-dev, the repository itself) and `release` draft, FormPortal's row for `catalog/products.json` with the credit's `note` when a fork is made, and formadaptor's row for `spec/ids.json`. The person should see those before opening the pull request, and Submit must not compute them itself: FormAnything is GPL-3.0-only and the registry Apache-2.0, and a second implementation would drift from the one the owners run. Submit already runs the clone's checker, so Check now also runs the clone's hand-off with `--preview <dir>`, the registry's read-only mode that writes only the three family files into a new folder and nothing else (no approved row, no record, no pull request text, nothing under `dist/`), with `--folder` set to the prepared folder, `--source` to the app and `--formcompiler` to the checkout beside the clone when there is one, so formcompiler's own registry check runs on the entry. The folder is a temporary one inside the data folder's `submit/`, removed once the three files are read back; the files go into the check's result as `handoff`, with the tool's own lines and whether it succeeded. It runs only when Shape passed, since the hand-off refuses a submission that does not follow the schema, with the same Python as the checker, the same environment without `GH_TOKEN`, and from the clone. A clone whose hand-off has no `--preview` (asked with `--help`) shows nothing and says to bring the clone up to date, rather than a guess. Run in-process on the day's scratch layout: the preview took about 30 seconds with the check on this loaded machine, formcompiler's check accepted `apps/formblocks.json` ("38 entries, 38 valid"), and the three files matched the ones the full hand-off wrote into a scratch folder; the data folder held no leftover.

---

## The pull request's text is filled in from what Submit already knows · 0.6.0 (app/services/submit_body.py, submit_prepare.py, submit_check.py, submit_commands.py, ../frontend/src/panes/submit/)

The last command opened the registry's compare page with its template, and the owner then had to type what the app does, its repository and commit, what it sends over the network and its licence, every one of which Submit had just written into the prepared folder, and had nowhere to put the report of the local check that counts while the repository is private. `submit_body` now fills the template in: it reads `.github/pull_request_template.md` from the registry clone (so a changed template is followed; with no clone, a short form of the same four questions), ticks "A new app" (or "A change" when `registry/approved.json` already holds the id), answers "What it does" with the first paragraph of the README section the submission's README starts with, "Repository and commit" with both and the version, the network question with the first paragraph of the network section, and the licence with its id, leaving the reason for the person. It ticks only the boxes that are facts: the registry's checker passed at this commit with all three family checkouts, and the commands commit only the app's folder; the provenance and policy boxes are the person's. Then a section with the eight checks at the commit, the registry's own notes, and for an app in nodemode-dev the sentence that `verify` cannot fetch a private repository and that this report was made from a local checkout. Local paths are taken out of everything it copies (the notes name the app's folder and the family checkouts), so no folder of the person's computer is published. The text is written into the data folder (`submit/<id>.pull-request.md`) by Prepare and again by Check, both operations that already write state; `submit_files` answers it as `body` and the pane shows it as a fifth tab, Pull request text. The compare address now carries `title` and `body` when it stays under 7000 characters (GitHub's page fills both in), else the note says to paste the text; the `gh` form passes `--body-file`. Run in-process on the day's scratch layout: the text answered all four questions, ticked two boxes, listed eight PASS lines and held no `/home` path; the address was 3905 characters.

---

## PROVENANCE.md's links point at the repository too · 0.6.0 (app/services/submit_prepare.py)

Relative links in the README sections already became links to the repository at the submitted commit, since inside `submissions/<id>/` they would point into the registry. `PROVENANCE.md` is copied from `spec/PROVENANCE.md` with `NOTICE.md`'s third-party section under it, and kept its relative links, which in the registry lead nowhere; a link in `spec/PROVENANCE.md` is also relative to `spec/`, not the root. `absolute_links` now takes the folder the text came from and joins the target to it (`spec` for the provenance, the root for the notice), leaves a link that climbs above the root as it was, and links a bare folder at the root. Checked on sample text (`SPEC.md`, `../NOTICE.md`, `./LDRAW.md#units`, a web address, `.`), and in-process on the day's layout, where FormBlocks' provenance has no relative link and came out unchanged.

---

## The submission's README carries the app's licensing section · 0.6.0 (app/services/submit_sources.py)

SUBMITTING.md asks the submission's README for anything the app downloads on first run, from where and under which licence, and the pull request template asks for the licence. FormBlocks' README says where the parts library comes from in its network section and whose work it is and under which licence only in its Licensing section, which Prepare did not take, so a reviewer reading the submission saw the download but not its CC BY licence. A `##` section whose heading names the licence or licensing is now taken with the network, first-run and download sections, in the README's own order, its relative links pointed at the repository at the commit like the others. Run in-process on the day's scratch layout: the prepared README ended with FormBlocks' Licensing section and the registry's eight checks passed on it.

---

## The desktop window keeps its address from one start to the next · 0.6.0 (formanything_engine.py, app/services/startup.py)

The desktop shell asks the engine for any free port (`FORMANYTHING_PORT=0`), so the window's origin, `http://127.0.0.1:<port>`, changed at every start, and the web view keeps the window's own storage per origin. Everything the window remembers there was lost each time the app was opened: the dock's side, size, open state and last tab (`formanything.dock`), the theme the page paints before the engine answers, and that the dock's guide was closed. Seen in the unpacked `.deb` under Xvfb on 27 November 2026: the dock left open and the guide closed in one run came back closed, and the guide showed again, in the next. FormCAD, FormVis and form.ext start their engines the same way. Now, when the port asked for is 0, the engine first tries the port it served on last time, kept in `window.port` in the data folder, and takes any free port only when that one cannot be bound; a port the person or the launcher names is used as before and never remembered. The probe binds with `SO_REUSEADDR` on macOS and Linux, as the server itself does, because the last run's connections keep the port in TIME_WAIT for a minute and a plain bind is refused then (the first try without it got a new port on the very next start). Checked: from source, two starts on port 0 got the same port and a start with that port held by another listener got a free one; in the `.deb` with the engine frozen from this change, three starts kept port 41571, the dock opened at start as it was left and the guide stayed closed. Not run on macOS or Windows; on Windows the probe binds without `SO_REUSEADDR`, which there would let a bind share a port in use.

---

## A frozen engine's self-check fails without its window, its kit or its terminal · 0.6.0 (formanything_engine.py)

`--selfcheck` is what the freeze runs before it hands the engine to the desktop build, so a frozen engine that passes it is what a person gets. It failed only on a library, a router, an operation or the manual: an engine frozen without the built window, the kit or the dock's terminal module (`app/services/terminal.py` imports `winpty` or `ptyprocess` inside a `try` and goes without terminals when that fails) passed and reached a person as a blank window, a New pane that cannot make an app, or a dock with Chat only. It now reports `terminal` (the module was found) and, when frozen, fails on any of `kit`, `frontend` and `terminal`. From source it stays as it was, since `ci.yml`'s backend job runs it without a built window. Checked: the source self-check (exit 0, `"terminal": true`) and a freeze whose self-check reported `"kit": true`, `"frontend"` and `"terminal": true` and passed.

---

## An open tab's entry in a file of the commit blocks the registry's check · 0.6.0 (app/services/submit_status.py)

The clean item counted an open Antigravity tab's lent entry as the dock's, not the person's, and stayed ready. The registry's checker now refuses `--source` on a checkout whose tracked files differ from the commit, and FormBlocks tracks `.agents/mcp_config.json`, so with such a tab open Submit's Check would fail check 2 with the item green beside it. When a registry clone is chosen and a lent file is tracked (`git ls-files --error-unmatch`), the item is now missing and says to close the tab before Check. An untracked lent file (one the lend made) is only a note to the registry, and FormAnything's own checks read the commit out of git, so both stay as they were. Run in-process on a scratch clone of FormBlocks with the lend simulated in the engine's own table: the item was missing with the sentence, and the registry's check 2 failed naming `.agents/mcp_config.json`; the file was put back and `git status` was clean.

---

## Submit says what a private repository does to the pull request's checks · 0.6.0 (app/services/submit_status.py, submit_check.py)

FormBlocks stays private until 13 December and is submitted on 8 December. Submit's check passes because it runs the registry's checker with `--source` on the app's own folder, while the registry's `verify` workflow fetches the commit from GitHub with the registry's own token, which cannot read another private repository: run here without `--source`, check 2 failed with "could not read Username" and checks 3 to 6 did not run. Nothing in the pane said so, so the owner would have seen a green check in the window and a red one on the pull request. For a repository in nodemode-dev the repository item and the check's notes now say it in one sentence (`PRIVATE`): while the repository is private, check 2 fails on the pull request and the checks that read the app do not run, the check here read the commit from the folder, and its report is the one to give in the pull request until the repository is public. Submit cannot tell whether a repository is private without the network, so the sentence says "while" rather than claiming it. Run in-process on the day's scratch layout: the item and the last note of a passing check carried the sentence with `nodemode-dev/formblocks`.

---

## The registry item says how to make the clone usable · 0.6.0 (app/services/submit.py, submit_status.py, submit_commands.py, ../frontend/src/panes/submit/)

Three places on the day where the owner would have stopped. A clone of the registry beside the app (`<parent>/formanything-registry`, the layout the registry's README gives) is now found and put in the Registry clone field, and the item says Use chooses it; nothing is chosen without that press. When formcompiler, formadaptor or formportal is not beside the clone, the item names which and gives the one `git clone --depth 1` line (a loop for several) that puts them there, as `verify` clones them; without formcompiler the item is a note, since checks 4 and 7 then do not run and a check that does not run does not pass. When the clone's `HEAD` does not hold `<remote>/main` as last fetched (the remote whose address is the registry's), its checker may be older than the one `verify` runs, so the item is a note with the fetch and the `switch -c submit/<id>-<version> <remote>/main` that the pull request commands would make anyway; when the clone is already on that branch, the commands leave out their own fetch and branch steps, which would otherwise fail on a branch that exists. Run in-process on scratch layouts: a clone with nothing beside it (the loop of three), one with all three (ready), one on an older commit (the note with the two commands), and the day's layout with the registry beside FormBlocks and none chosen (found, in the field).

---

## No version tag is asked of an app already in nodemode-dev · 0.6.0 (app/services/submit_status.py)

The tag item was a note on FormBlocks with the advice `git tag v0.5.0`. For a repository formcompiler releases from directly, that advice is wrong: formcompiler's draft release makes the tag `v<version>` itself at the commit its gate built, and a tag of that name pushed by hand beforehand could point at another commit, which the release would then name. For an app already in nodemode-dev the item is now ready with the value "none needed" and says why; for an app the family forks, the tag on the author's own repository stays the harmless note it was. Run in-process on the scratch FormBlocks clone: the item read ready, "none needed".

---

## The credit's login is offered from the newest commit's author, to be confirmed · 0.6.0 (app/services/submit.py, submit_status.py, ../frontend/src/panes/submit/)

For an app already in nodemode-dev the login cannot come from the repository's owner (an organisation cannot be a maintainer), so the owner had to type `nodemode-ai` on the day although every commit of FormBlocks carries it. The login is now offered from the author of the newest commit that is not a merge: the login in a GitHub no-reply address when there is one, else the author's name when it is shaped like a login and is not `nodemode-dev`. Merges are skipped because a merge commit made on GitHub carries whoever pressed the button, which on FormBlocks' `main` is not the credited login. It is a guess, so it is never ready on its own: the credit item is a note that says where it came from and asks the person to Save credit to keep it, and the field's source line says to make sure it is the GitHub login. Save credit now sends a login in that state even when it was not typed, which is the confirmation; nothing found is written back without that press. The contact follows the login's GitHub page as before. Run in-process on a scratch clone of FormBlocks at `main` with a fresh data folder: the login came out `nodemode-ai` (the merge at `HEAD` carries a person's account), the item was a note, and `submission.json`'s `origin.login` was `nodemode-ai`.

---

## What running every step from the window showed · 0.6.0 (app/services/build.py, build_steps.py)

Run on 27 November 2026 from the Build pane of the built window served by an engine on 9120 (data folder `/home/claude/v6/scratch/A2/home`), on an app made by `python3 -I kit/tools/formapp.py new --id fabuild --name FaBuild` in scratch, with FormAnything's own icon files copied in as a stand-in (a made app brings its own; nothing of it is committed), the Rust folder set with `build options --target-dir /home/claude/w/scratch/cargo-target --jobs 2`, and the engine started under the shared cargo lock for the two Rust steps. Headless Chrome with the processor four times slower and the network at 400 ms and 50 kB/s throughout.

- Doctor passed in 3 s, Install in 1 min 39 s, the desktop toolchain in 34 s, the window build in 8 s, the freeze in 3 min 3 s (then 2 min 24 s) with the frozen engine's self-check printing `"modules": "ok"`, cargo check in 1 min 25 s in the shared folder, and the desktop build in 18 min 23 s: a release compile of 8 min 27 s and a deb (29.5 MB), an rpm (29.5 MB) and an AppImage (102.3 MB), listed with their paths and copied out of the shared folder at once.
- The page was reloaded 200 s into the desktop build: it came back on the running step with its log, line count and running time, and followed the build to its end.
- Stop: a freeze stopped after 47 s, and a desktop build stopped after 4 min 21 s while `rustc` compiled the shell under `cargo`, `tauri build` and the app's `desktop_build`; `ps` listed none of the four afterwards, nor any process of the freeze. Run answered at http://localhost:9121/ and Stop ended it the same way.
- A second start while the desktop build ran (`./formanything cli build start fabuild --steps doctor`) was refused before anyone was asked: "One build at a time: Desktop build is already running for fabuild. Stop it, or wait for it to end, then start again."
- An agent's start (the command line counts as one) raised the question in the window naming the step; Allow once ran Doctor, Deny refused the window build.
- With the made app's window broken on purpose (a string given to a number), the window build failed and its sentence named the second TypeScript error of the line, which led to taking a compiler's first error (the entry before this one). The log showed the failing lines at its end.
- What was changed from this: the passed freeze says the frozen engine answered its self-check; a bundle whose file has gone is marked, since the next app's bundling empties the shared `release/bundle` tree.

Layout shift was 0 on every load and through each run, the streaming logs included.

---

## The Build step is what formcompiler does with the app, in its order · 0.6.0 (app/services/build.py, build_steps.py, app/features/build.py)

The steps are now doctor, install, install-desktop, the window's build, the freeze, `cargo check`, the desktop build, then Run: formcompiler's contract build runs `install`, `install-desktop` and `desktop build --config <file>`, and the family's workflow type-checks the shell with `cargo check --locked`, so the step walks the same road a release will and fails where a release would. The desktop toolchain moved before the window's build because the freeze needs the PyInstaller it installs.

- Cargo check is the one step that is not the launcher's: there is no launcher arm for it, so it is `cargo check --locked` run in `src-tauri` with a fixed argument list, offered when `src-tauri/Cargo.toml` is there (clause 3.3). It is not ready until what the shell's build script reads exists: the icons `bundle.icon` names, the built window (`build.frontendDist`) and every `bundle.resources` path, which is the frozen engine in a made app. The desktop build checks only the icons, since it builds the window and freezes the engine itself.
- The freeze ends with the frozen engine's own `--selfcheck`, run by FormAnything as the desktop app will start it (`src-tauri/engine/*-engine` or `src-tauri/binaries/*-engine-*`, the newest), stopped after two minutes without an answer. The launcher's freeze already runs it; running it again from outside the app's script proves the file the bundle will carry, not the script's view of it.
- The desktop build is for this computer's own system, unsigned, with the updater's files off: FormAnything writes `builds/<id>/desktop.tauri.json` (`createUpdaterArtifacts` false; on macOS no signing identity, on Windows no thumbprint and no sign command) and passes it as `--config` when the launcher or `setup/desktop_build` takes one. Every variable a signed or notarised build reads (names with `_SIGNING_`, `_CERTIFICATE`, `CERT_THUMBPRINT`, notary words, a team id, an API issuer or key path, a client secret, a tenant id, or ending `_PASSWORD`) is removed from every step's environment; the proxy's `SSL_CERT_FILE` and `NODE_EXTRA_CA_CERTS` are kept. After it passes, the bundles newer than the step's start are listed from `<target>/release/bundle/<kind>/` by name, kind, size and path, in the log and in the step's record, because a shared target folder holds other apps' bundles too.
- Where Rust builds: `build_options` keeps a target folder and a job count in `builds/rust.json` for every project, or takes `CARGO_TARGET_DIR` and `CARGO_BUILD_JOBS` from the engine's environment. A made app's `app_rust_env` unsets `CARGO_TARGET_DIR` and reads `<APP>_CARGO_TARGET_DIR`, so the engine finds that prefix in the app's `setup/lib.sh` (or `desktop_build`, or their `.bat`) and sets both; without it the log says the app's scripts may build in `src-tauri/target`. Before this the step had no way to be told, and every made app compiled the whole shell into its own 6 GB folder.
- `all` no longer drops a step that is not ready when the run starts, because an earlier step in the same run makes what it lacks (the freeze needs install-desktop's PyInstaller, cargo check the frozen engine); a step still not ready when its turn comes ends the run as failed with the reason as its sentence.
- One build at a time per project is unchanged; the refusal is now a sentence that names the running step and says to stop it or wait.
- `build_steps` also answers `rust` (the folder, jobs, where bundles are looked for, the app's prefix) and `limits`, three sentences on what the step cannot do on this computer: other systems' bundles, signing and notarising, and that a release for every system is made by formai-build, which FormAnything never pushes, signs or starts.

Checked against an engine on 9120 with `/home/claude/v6/scratch/A2/home` and an app made by `formapp.py new` in scratch: the catalogue in order with cargo check offered, its readiness naming the missing icons, the prefix `FABUILD` found, `build options` set, read and a relative folder refused. The runs are in the entries after this one.

---

## A new copyleft app is told it is copyleft once · 0.5.0 (app/services/projects.py)

`projects_new` answers the engine's licence note and the kit's own notes, and the Project pane lists both. For a copyleft licence both said that the app cannot share code with the family's Apache-2.0 apps, so a GPL-3.0-only or EUPL-1.2 app showed the sentence twice, once in each wording. When the kit's notes already carry the copyleft sentence the engine's note keeps only its first sentence (on the list and weighed at review, or outside the list and marked); with no kit note it still says both. Checked in the built window on 9170: GPL-3.0-only, EUPL-1.2 and Apache-2.0 apps made in New, each Project pane read.

---

## The built window is served with a content security policy · 0.5.0 (app/main.py, app/services/origin.py)

The review item open since 0.1.0 (`src-tauri/HASHOUT_LOG.md`, `#csp`) asked for a policy on the main window. The desktop shell loads that window from the engine's own address, so Tauri's `app.security.csp` never reaches it; the engine sends the policy as a header with every page of the built window (`index.html`, the fallback for any path, and any other `.html` at the top of `frontend/dist`). `origin.window_policy` builds it once at start: scripts from the engine only, plus the SHA-256 of each inline script in the built pages (the pre-paint theme script and the splash's), so no `'unsafe-inline'` for scripts and no `eval`; styles from the engine and inline (the panes set `style` attributes); images and fonts from the engine and `data:` (and `blob:` for images); connections to the engine itself, which covers `/api/live` and the terminal sockets, and to `ipc:` and `http://ipc.localhost`, Tauri 2's command channel; workers from the engine or `blob:`; no plugins, frames, `<base>` or embedding in another page; forms post only to the engine. Hashes are computed from the bytes on disk, so a rebuilt window gets a matching policy at the next start.

Checked: served on 127.0.0.1:9140 to headless Chrome, every sidebar pane and the dock opened with no `securitypolicyviolation` event and `/api/live` connected; in the built Linux app (WebKitGTK 2.52, Xvfb) the page painted, `app_ready` reached the shell, the live socket was accepted, the window key's writes answered 200, and the web inspector's console listed no policy error. Assets keep their own cache header and no policy (they are not documents).

---

## The programs' status is checked in parallel, and Cursor's slow sign-in check is left to agents status · 0.5.0 (app/services/agent_programs.py)

With the four real programs on the engine's PATH for the first time, `status` took about 19 seconds cold, one program after another: Claude Code's `--version` 0.1 s and `auth status` 2.0 s, Codex 0.2 s and 0.4 s, Antigravity 2.2 s, Cursor's `--version` 4.7 s and `status` 9.2 s (its own Node runtime starting twice on this loaded machine). The window under a 4x slower processor and a slow network then showed no Codex, Cursor or Antigravity button and empty More agents rows for as long. The four are now checked at once in a pool of four threads (the caches were already guarded by the module's lock, and each check is its own child process), and the dock's status asks only Claude Code and Codex whether they are signed in: the module shows sign-in wording for Claude Code alone (Chat and the guide), so Cursor's nine seconds bought the window nothing. `./formanything agents status` still asks Cursor, through `signed_in`, and prints the answer. Checked on port 9130 with the real four: a fresh status in 6.3 s (Cursor's `--version` is the longest part); in headless Chrome at 1280 by 800 with the processor slowed four times and the network at 400 ms and 50 kB/s, the three head buttons appeared 2.4 s after the dock opened (the status had been warmed by the tab list), each More agents row said its program is installed, an Antigravity tab opened from the menu showed the real program's sign-in screen and closed again, with no layout shift at load, on opening the dock, on the menu, on the tab or on closing it (0 entries with or without recent input).

---

## Cursor says whether it is signed in · 0.5.0 (app/services/agent_programs.py)

Cursor's sign-in state was reported as not known (null) because 0.4.0 had only stand-ins for it. The real `cursor-agent` 2026.11.22-e9042b2, installed this turn with its own installer into a scratch home, has `status` (also `whoami`), which answered `Not logged in` with exit 0, offline and at once. `cursor_signed_in` runs it through the same `run` as the version check: `not logged in` or `not authenticated` is false, any other answer containing `logged in` with exit 0 is true, anything else stays null; `CURSOR_API_KEY` in the environment counts as signed in. Antigravity still has no status command (`agy` 1.5.18 lists none), so it stays null. A program whose path the command interpreter could not be given (`Unsafe`) is now shown as found but not starting, with the reason, instead of failing the whole status. Checked: `/api/agents/status?fresh=true` on the engine at 9130 with the real four on its PATH answered Cursor `signedIn: false`, Claude Code and Codex false, Antigravity null. The window's More agents row words a Cursor row from `installed` alone, so nothing there changes. (Logged in its own commit: the commit that made the change raced another lane's edit of this file.)

---

## The pull request commands start with the app's own push when it is missing · 0.5.0 (app/services/submit_commands.py, submit_status.py)

The commands began in the registry clone, though the registry's check fetches the app's commit from its repository first, so a person who ran them in order opened a pull request whose Repository check could not find the commit. When the pushed item is missing and the app is on a branch with a remote, the first command is now `cd <app> && <push>`, the same command the pushed item names (both come from `submit_status.push_step`), with its reason. A detached HEAD or an unknown remote stays in the checklist, whose sentence says how, since its command holds a placeholder. With the fork step the list is at most nine commands, inside the pane's ten slots. Run with `cli submit commands --local` on FormBlocks (the push of its working branch first) and on a scratch clone with a local commit.

---

## A listed licence typed in another case is the listed one · 0.5.0 (app/services/licences.py, projects.py)

SPDX ids match without regard to case, but the kit matches the eight exactly, so `mit` typed into New's Another SPDX id would have been an unlisted licence with a placeholder LICENSE and a note for the owners. `licences.spelled` gives the registry's spelling of a listed id whatever its case (anything else is only trimmed); New's validation and `projects_licences` judging a typed id both use it, so `mit` is made as MIT with the MIT text and judged as listed. Run on a scratch data folder: `gpl-3.0-ONLY` judged as GPL-3.0-only, and an app made with `mit` has LICENSE "MIT License" and licence MIT everywhere.

---

## New says before Create that an unlisted licence gets a placeholder LICENSE · 0.5.0 (app/services/licences.py)

The kit writes a placeholder LICENSE for an SPDX id off the registry's list and says so in its `notes`, but the window's `projects.create` keeps only the project, so the person learned it only when Check failed clause 8.1. `projects_licences` judging a typed id now answers New's own sentence: not on the list, not refused, the owners decide, and New writes LICENSE as a placeholder to replace with that licence's full text, then the copyleft sentence when it is one. It is shorter than the general outside note (which lists the eight, already in the select beside it), so the longest case still fits the four reserved lines at 1100 wide. `note` itself is unchanged for the settings route, Family and the operation's answer. Run end to end through the engine on a scratch data folder: MIT, GPL-3.0-only and EUPL-1.2 apps made; MIT's and GPL's LICENSE and declared licence matched and the contract passed with 0 MUST; EUPL's placeholder failed 8.1 and Submit's licence item said to replace it; with a stand-in text in its place the contract passed and the licence item was a note for the owners. In the window, a GPL-3.0-only app made from New showed GPL-3.0-only in Project and passed in Check.

---

## A lent MCP entry is taken out at the next start when its engine or arm died · 0.5.0 (app/services/agent_programs.py, app/routers/agents.py)

An Antigravity tab lends its `formanything_tab` entry into the project's `.agents/mcp_config.json` (with the tab's token: module 2.2.0 says Antigravity reads its servers from the working folder), a Cursor tab into the person's `~/.cursor/mcp.json`, and the Cursor and Antigravity arms `formanything` into the folder's file; `give_back` takes each out when the last user ends. An engine or arm that was killed, or a computer that lost power, never gave it back, and nothing ever would. Now every first lend of a file writes a record of its own, `AgentTokens/lent-<lease>.json` in the data folder (mode 0600, folder 0700): the file, the entry's name, a random lease, the process id, whether the lend made the file and its folder, the file's mode and the entry it replaced. The lent entry carries the lease as `FORMANYTHING_DOCK_LEASE` in its `env`, a mark nobody else writes, and the record goes when the entry is given back. `sweep_lent` reads the records: one whose process still runs is left alone (an open tab of this engine, an arm still running); for the others, when the file still holds an entry of that name carrying that lease, the entry is taken out (or the one it replaced is put back), and a file the lend made is removed with its folder when nothing else is left in it, otherwise it is written back with the mode it had. An entry without the lease, or with another one, is the person's or a later lend's and is never touched. The sweep runs once per process: when the agents router is loaded (the engine's start) and before the first lend (an arm's start). A record per file instead of one ledger means two processes never rewrite one file. A process id taken again by another program only keeps a record longer, never removes an entry that is in use.

Why not take the token out of the file instead: Antigravity 1.5.18 (real, installed here this turn, not signed in) passes its own environment to a stdio server (a recorder entry in its user file saw `FORMANYTHING_TAB_TOKEN` from agy's environment) and does not expand `${NAME}` in an entry's `env` (the recorder saw the text `${FORMANYTHING_TAB_TOKEN}`), so an entry with no token would work for a server it reads from its user file. Whether it reads the project's `.agents/mcp_config.json` at all could not be seen: before sign-in it started the user file's server only, and its own help names the user file and `.agents/plugins/<name>/mcp_config.json`, with "MCP Servers (`mcp_config.json`)" among what a customization root such as `.agents/` may hold. Until a signed-in run shows which, the entry stays as the module describes it.

Checked here with the engine on port 9130 and stand-ins: an Antigravity and a Cursor tab open (two records, the project's file and the scratch home's `~/.cursor/mcp.json` holding the entries), the engine killed with SIGKILL (both entries left), the engine started again: no record left, the project's `.agents/` folder gone, `git status` clean, the home file holding only the person's own entry with its mode 0644. With an Antigravity tab open, the Cursor arm started in the same project swept on its own first lend and left the tab's record and entry alone; closing the tab left no record and no folder.

---

## On Windows the formanything server is the engine's own Python, not the batch launcher · 0.5.0 (app/services/claude_code.py, ../setup/agents.py)

A dock tab's `formanything_tab` entry, the arms' `formanything` entry and what `agents install` registers named `formanything.bat mcp` on Windows. Claude Code and Cursor are Node programs, and Node refuses to start a `.bat` or `.cmd` without a shell (the change made for the batch file argument advisory of April 2024: the call fails with EINVAL), so on Windows those two could not have started the server at all; Codex and Antigravity would have reached it through the interpreter. `claude_code.own_command` and `agents.own_server` now give `backend\venv\Scripts\python.exe backend\formanything_engine.py mcp` when that venv exists: an executable that takes its arguments without any interpreter, and the same entry the launcher's `mcp` arm ends in (the script puts `backend` on its own import path, so the folder it starts in does not matter). Without the venv the launcher stays, as before; the frozen engine was already its own executable. macOS and Linux are unchanged. Checked here: `agents.own_server` with the platform set to Windows against a scratch tree holding the venv's `python.exe` gave the Python and the engine script, and on Linux the launcher; the tab path reads the same two lines. Not run on Windows.

---

## A program is started with the person's words exactly, and never through the command interpreter with them · 0.5.0 (app/services/agent_programs.py, claude_code.py, chat.py, terminal.py)

The 0.4.0 start put `cmd.exe /c` in front of a `.cmd` or `.bat` program on Windows and gave it every word, so a first message, the tab note (which names the folder) or a Codex `-c` value holding `&`, `|`, `%`, `^`, `"` or `!` was read by the interpreter: run as a second command, expanded or mangled. pywinpty joins the words with `subprocess.list2cmdline`, which quotes for a program's own parser and writes an inner quote as `\"`, a sequence the interpreter does not know, so a quote in the text turned the rest of it into the interpreter's syntax. What a program receives is now decided in `start_argv`:

- A `.cmd` or `.bat` that is a package manager's shim (npm's two layouts and pnpm's: a line that runs `"%dp0%\<script>" %*` or `"%~dp0\<script>" %*`) is started as what the shim would start: the script with the `node.exe` beside the shim or the `node` on the tab's PATH, or the `.exe` it names. This is how Codex from npm (`codex.cmd`) and Claude Code from npm are installed on Windows, so they never meet the interpreter. A program found as an `.exe` (Claude Code's own installer) never did.
- Any other batch file still needs the interpreter. It is started as `cmd.exe /d /v:off /c call <file> <words>` only when every word is one the interpreter reads literally: none holds `"`, `%`, `^`, `!`, a line break or a NUL, and a word with `&`, `|`, `<`, `>`, `(` or `)` also holds a space or a tab, so `list2cmdline` quotes it. `/d` skips AutoRun, `/v:off` keeps `!` plain whatever the registry says, and `call` makes the first character after `/c` a letter, so the interpreter's rule that strips the first and last quote of the line never applies. `call` expands `%` a second time and doubles `^`, which is harmless because neither can be in a word. Otherwise `Unsafe` is raised and the tab is refused with a sentence naming the batch file; nothing starts.
- A Claude Code tab whose first message cannot go to a batch file starts without it and the engine types it into the tab once the program has drawn its screen and been quiet for 1.5 seconds (`terminal.type_when_ready`), the same way a message reaches a Claude Code tab that is already running.
- On macOS and Linux the program is started through the login shell as `exec "$0" "$@"` with the words as the shell's own arguments, so they are never quoted into a script, and a shell that is not of the `sh` family (fish, csh, tcsh, nushell) is not asked to parse anything: `/bin/sh` starts the program instead, with the login shell's PATH already in the environment from `child_env`. The old quoting was right for `sh` but not for fish (a backslash before a closing quote) or csh (`!` inside single quotes).
- The first message to Claude Code follows `--`. Claude Code reads a first message that starts with a dash as an option: `claude -p "--version"` printed the version, `claude -p -- "--version"` sent it as the message (Claude Code 2.1.332 here). A message such as `--dangerously-skip-permissions` would have turned that option on.

Checked here on Linux: the four kinds opened through the engine on port 9130 with stand-ins in a project under a folder named `weird & 100% !x`, and a Claude Code message holding quotes, `&`, `|`, `%PATH%`, `^`, `!`, a newline and a leading `--dangerously-skip-permissions` arrived as one argument after `--`, byte for byte; `start_argv` through bash, dash and the `/bin/sh` fallback delivered words with `$(id)`, backticks, quotes, a newline, a trailing backslash and an empty word unchanged; `windows_argv` was called with npm 7, npm 6 and pnpm shims written as those tools write them (the script and node found, the message untouched) and with another batch file (a folder with spaces, parentheses and `&` passed, quoted; `100%`, `a&b` and the message refused). The Windows start itself was not run: there is no Windows here.

---

## FormAnything's own checks follow the registry's licence and fork rules · 0.5.0 (app/services/submit_check.py)

Without a registry clone, Submit runs its own Shape and Repository. Both lagged the registry: Repository failed any licence off the list and any LICENSE text it could not read as a listed one, and Shape knew only the outside fork rule. Now, as POLICY.md says, a declared licence off the list is a note marked for the owners (with the copyleft note when it is one), a LICENSE that reads as a listed licence must be the declared one, LICENSE still the kit's placeholder fails, and an unlisted licence's own text is left to the owners. Shape words `origin.fork` for an app already in nodemode-dev as naming the repository itself and applies `rules.origin_problems`; Repository notes that no fork is made and that such a repository may stay private until its release. Run on a scratch clone of FormBlocks with no registry clone: Shape, Repository, the contract and Dependencies passed, with the organisation note.

---

## The checklist says what to do: the push command, the organisation, an unlisted licence, the dock's entry · 0.5.0 (app/services/submit_status.py)

"Push it" did not say how. The pushed item now names the commit and the one command for this repository's state, to run in the app's folder: `git push` when the branch tracks a branch of the remote that lacks the commit (with how many commits ahead), `git push -u <remote> <branch>` when it tracks none there, `git switch -c <branch>` first when HEAD is detached, `git remote add origin <url>` first when there is no remote, and `git remote add submit <url>` when the repository given in Submit is no remote's; then Read again, since the item reads the remote branches this computer knows. The repository, entry and credit items say, for an app already in nodemode-dev, that no fork is made, that the repository is what the family builds and may stay private until its release, and who is credited as its maintainer; the credit item asks for a person's login when the owner is the organisation, and refuses an original repository in nodemode-dev that is not the submitted one, with the registry's own sentence. A declared licence off the registry's list is now `warn` (not refused, marked for the owners' decision, with the copyleft sentence when it is one), as the owners ruled; it was `missing`. LICENSE still holding the kit's placeholder (`LICENSE PLACEHOLDER`, written by `new` for an unlisted id) is `missing` with "replace the whole file". The clean item's sentence for an open Antigravity tab's lent entry said it was "never part of the commit", which is only true if the person does not commit it: it now says do not commit it, close the tab first or commit only your own files, and the sentence also appears beside real changes. A commit that already holds `formanything_tab` in `.agents/mcp_config.json` or `.cursor/mcp.json` (read with `git show`) makes the item `missing`, since a tab's token must never be submitted. Each state of the pushed item was run on a scratch clone of FormBlocks: ahead of its upstream, a new branch, a detached HEAD, and a given repository no remote names.

---

## Submit takes the credit login, the submitted and the original repository, and knows an app already in nodemode-dev · 0.5.0 (app/services/submit.py, submit_rules.py, submit_commands.py, app/features/submit.py)

For FormBlocks, 0.4.0 named the credit login as the repository's owner, `nodemode-dev`, an organisation that cannot be made a maintainer, and offered no way to say which repository is submitted or credited. `submit_choose` now also takes `repository` (the public repository, when it is not the git remote's) and `origin` (the original repository to credit, when the submitted one is a fork of it), each normalised to `https://github.com/<owner>/<repo>` and kept, like the login, in the data folder's `submit/<id>.json`; an empty value forgets it. A login of `nodemode-dev` is refused with the reason, a leading `@` is dropped, and the login is no longer guessed from a repository owned by `nodemode-dev`, so the credit item asks for a person. The fork is never given: it is `nodemode-dev/<repo>` after the submitted repository, which for an app already in the organisation is that repository itself, the registry's rule since its "hold the fork rule for an app already in nodemode-dev" commit; `rules.origin_problems` holds that rule's second half (an original repository in nodemode-dev must be the submitted one). `credit` answers `repository`, `origin` and `fork` with their sources beside author, contact and login. With a given repository, the remote pointing at it decides whether the commit is pushed; with none, pushed is unknown, not a guess from another remote. The pull request commands for an app in the organisation push a branch of the registry itself, as a member would, instead of a personal fork. Run on FormBlocks (read only) against a scratch copy of the registry: login `nodemode-dev` refused, `@nodemode-ai` kept as `nodemode-ai`, a foreign `origin` in nodemode-dev flagged, then Prepare wrote the four files and the screenshot and the registry's own `tools/check.py` passed Shape, Repository, the contract, Dependencies, Refusals and the Block list with the note that no fork is made; 4 and 7 not run without formcompiler and formportal beside it.

---

## New offers the licence from the one list, and says what a choice means · 0.5.0 (app/services/licences.py, projects.py, app/features/projects.py)

The kit's `new` now writes any of the eight accepted licences, and a placeholder LICENSE for another SPDX id, so the engine had to offer the choice everywhere it makes an app, from `licences.LICENCES` alone. `projects_licences` (GET `/api/new/licences`, `cli projects licences`) answers the eight with the default, whether each is copyleft and its sentence, and with `licence` judges a typed id the same way, so the window never keeps a list or a sentence of its own. `licences.notes` gives the sentences in order: the review sentence for a listed licence that is not Apache-2.0 (naming it), the outside sentence for an unlisted one, and for a copyleft licence a second sentence that the app cannot share code with the family's Apache-2.0 apps. Copyleft is the three listed ones (MPL-2.0 counts: a file under it cannot go into an Apache-2.0 app as Apache-2.0) and, for typed ids, the GPL, LGPL, AGPL, MPL, EPL, EUPL, CDDL, OSL and CC-BY-SA families by prefix; anything else is not called copyleft, which errs toward the owners' review sentence rather than a wrong claim. `projects_new` names the eight in its `licence` help, trims the value, and answers the licence the kit says it wrote, `copyleft`, the engine's `note` and the kit's own `kit_notes` (such as that LICENSE is a placeholder to replace). `note` keeps its old shape, a string or null, for the settings route and Family.

---

## No source line of a feature module is over 400 characters · 0.5.0 (app/features/build.py, family.py, spec.py, submit.py)

Eleven operation summaries were single source lines of 429 to 948 characters. The registry treats a line over 1000 characters as generated, and the family's rule for code written by hand is under 400, so each summary is now adjacent string pieces inside the call, broken at a sentence or a clause, with the rest of the declaration on its own line where the last piece would have pushed it over. Python joins adjacent strings at compile time, so the text is the same: a SHA-256 over every operation's title, summary and parameters, taken from the loaded table, was unchanged after each module, and `./formanything agents check` stayed in step with the generated tool reference and manifest. A new summary is written this way from the start.

---

## The settings' choices come from the engine, and a setting that does not change is not written · 0.5.0 (app/services/settings.py, app/routers/prefs.py)

Preferences offers the themes and licences the engine accepts, so the window never keeps its own list: `GET /api/prefs/choices` answers `settings.THEMES`, `licences.LICENCES` (the registry's eight, the one list) and the defaults. A licence outside the list is still accepted by `PUT /api/settings` when it is shaped like an SPDX id, as New accepts it; the pane offers it as Other. Preferences saves each change at once, so the same value can arrive twice (a select changed and changed back, or two windows); `update` now compares with what is stored and, when nothing changes, writes no file and emits no `settings.changed`, so a window does not repaint for its own echo. Checked with curl on 9150: a theme set twice wrote the file once, and a PUT without the window key was refused 403.

---

## The data folder's size · 0.5.0 (app/services/data_folder.py, app/routers/prefs.py)

Preferences shows where FormAnything keeps its data and how much it holds, so pulled sources and kept logs can be seen growing. `GET /api/prefs/data` walks `FORMANYTHING_HOME` (or the system's app data folder) once per call: the total, the file count and each top-level folder's share, largest first. Links are never followed, so a pulled source that links outside is not counted twice or counted at all; an entry that cannot be read is counted in `skipped`. A walk stops after 400 000 entries or 8 seconds and says `partial`, so a huge folder cannot hold a request thread. It is computed on demand, never kept, since nothing else needs it. Checked on a made-up folder with a file, a settings file and a link to `/etc`: 5003 bytes in 2 files, the link left out.

---

## The manual is read through the engine · 0.5.0 (app/services/manual.py, app/routers/manual.py)

The window's Docs pane shows `docs/MANUAL.md`, and the engine owns files, so the window asks `GET /api/manual` instead of bundling a copy: a manual edited while FormAnything runs is read again by the pane's Read again, and a window and engine from different commits cannot show different manuals. The route answers `found`, the text with line ends made `\n`, its size, its time and the first 16 hex digits of its SHA-256 (the pane redraws only when that digest changes), or `problem` with the reason (missing, a symbolic link, over 2 MB, not UTF-8). The frozen engine looks for `docs/MANUAL.md` beside its resources first, then in the repository; `setup/freeze_backend` does not yet carry the file, so a frozen engine answers `found: false` until it does. A read route needs no window key.

---

## A dock tab's entry no longer reads as the person's change · 0.4.0 (app/services/agent_programs.py, submit_status.py, submit.py, app/features/submit.py)

Cursor and Antigravity tabs lent their `formanything_tab` entry into the open project's `.cursor/mcp.json` or `.agents/mcp_config.json`, so while a tab was open the project's tree was not clean and Submit said so. FormBlocks starts its Cursor tab in a folder of its own, but a FormAnything tab must work in the app being made, so the equivalent here is to keep the entry out of the project: a Cursor tab's entry (only `${env:NAME}` references, no token) is lent into the person's `~/.cursor/mcp.json`, which Cursor reads beside the project's, and given back byte for byte. Antigravity reads its servers only from the working folder (module 2.2.0), so its entry stays there; `agent_programs.lent_in(root)` names each lent file inside a project whose content differs from what was there only by that entry, `submit_status` answers it as `dock_entries`, and the clean-tree item leaves it out and says it is the dock's own, temporary, and removed when the tab closes. A real change beside it still counts. Checked with stand-ins named `cursor-agent` and `agy` on 8297 with a scratch HOME: with both tabs open the project showed only `.agents/mcp_config.json` changed and Submit's clean item was ready with that sentence; the Cursor stand-in found its entry in the scratch `~/.cursor/mcp.json` and reached `/mcp` (initialize 200, `/api` with its token 403); after both tabs closed the project was clean and the home file had its first SHA-256 again; a stray file still made the item missing.

---

## New gives every app its own block of ports · 0.4.0 (app/services/projects.py, app/features/projects.py)

New left the ports to the template, so every made app came out on 6280, 6281 and 8280 and two of them could not run at once. `projects.propose_ports` takes the first block (window W, preview W+1, engine E) from 6300 and 8300 in steps of ten where no family app's known port (FormAnything, FormBlocks, the template, FormCAD, FormVis, FormSculpt, FormDeck and the rest, read from their configs into `FAMILY_PORTS`), no port of a project FormAnything remembers, and nothing listening on this computer is in the block. `validate_new` uses it when neither port is given, so the command line and an agent get the same; the read-only `projects_ports` (GET `/api/new/ports`, not under `/api/projects/` where `{id}` would catch it) lets the window show the block before Create. Checked on 8297: the first app got 6300/8300, the next 6310/8310, and 6330 was skipped for FormBlocks' 8330.

---

## An unlisted licence is marked, not refused, and licences.py is the one list · 0.4.0 (app/services/licences.py, projects.py, settings.py, submit_rules.py, app/routers/settings.py)

The owner's rule is that a licence outside the registry's eight is allowed and marked for the owners' decision. New (`projects.validate_new`) and the settings (`settings.update`) refused it; they now refuse only a value that is not shaped like an SPDX id (the registry's submission schema pattern) and say why. New already answers `licences.note`, and the settings routes now answer `licence_note` beside the values (read-only, dropped from a PUT body). `submit_rules.ACCEPTED` keeps the registry's text markers but takes its ids from `licences.LICENCES`, and the outside note lists that same tuple, so a change to the list is one edit. The kit's `new` still writes only Apache-2.0 text, so New with any other licence is refused by the kit, not by the engine.

---

## A consent question names what was asked for · 0.4.0 (app/operations.py, app/services/consent.py, app/features/build.py, frontend/src/dock-adapter.ts)

The question showed only the operation's title and summary, so "Build" read the same for Doctor and for the desktop build. A pending question now carries `target`: an `Op` may name it with its own `target` function (build_start says "the Window build step" or "every step this computer can run, up to the desktop build"), and any other gated operation lists its short arguments other than `id` (a value over 80 characters, such as a spec section's body, is left to the summary). The adapter puts it in brackets after the title: "run Build (the Window build step) in the project formtrial".

---

## A question is withdrawn when its agent hangs up · 0.4.0 (app/routers/mcp.py, app/services/consent.py)

Dock contract clause 15 asks the engine to say when a waiting request is gone because its caller hung up. A call to `/mcp` now runs in the thread pool beside a half-second watch on the HTTP connection; each call carries a key that `consent.ask` records through a thread-local, and when the connection drops `consent.hang_up(key)` answers that call's questions as `gone` and emits `consent.answered` with reason `gone`, which the adapter already turns into `withdraw(id)`. The stdio server forwards over HTTP, so an agent program that exits closes that connection too. Checked with a curl that gave up after four seconds: the question was waiting at 1.5 s and gone at 5.5 s, and no folder was made.

---

## One table of refusal codes · 0.4.0 (app/services/errors.py, build_steps.py, build.py)

Build's refusals `not_offered`, `cannot_run_here` (422) and `port_busy` (409) had their own table and an `OpError` subclass that overrode the code after the base class had replaced it with `bad_request`. They are now rows of `errors.STATUS` and build raises plain `OpError`, so the command line, the MCP tool and the route all read one table and no code can fall back to 400 unnoticed.

---

## What the first real runs of Submit changed · 0.4.0 (app/services/submit*.py)

Running Submit on FormBlocks and on a project made with New, against scratch copies of the registry, changed five things. The instead-of line is read first from `alt_of` in `apps/products-row.json`, where the Spec step keeps it, and otherwise only in the tagline form "instead of <Name>:", README first, because a sentence in FormBlocks' `SPEC.md` ("copies instead of moving") had been read as the product's name. The screenshot follows the registry's newer rule: one PNG, JPEG or WebP whose name agrees with its first bytes, at most 5 MiB. Relative links in the README sections become links to the repository at the submitted commit, since inside `submissions/<id>/` they would point into the registry. Without a clone the copy command makes `submissions/<id>/` and copies the folder's contents, so running it twice does not nest a second folder, and it says the commands are bash (Git Bash on Windows). `submit_status` answers `stale.prepared` and `stale.check` when HEAD or the target folder moved since, so an old green check is never read as the commit about to be submitted.

---

## The pull request is the person's: commands as text, never run · 0.4.0 (app/services/submit_commands.py, app/features/submit.py)

The plan had Submit fork the registry with `gh`, push and open the pull request the way form.ext's `registry_pr.py` does. For apps the task for 0.4.0 says otherwise: FormAnything never pushes and never signs, so `submit_commands` only answers the commands, in order, for the person to read and run. With a clone: enter it, add a `fork` remote when none points at `<login>/formanything-registry` (or use the `nodemode-dev` remote when the login is nodemode-dev's own), fetch the registry's main when a remote points at it, a branch `submit/<id>-<version>` from it, `git add` and `git commit` of `submissions/<id>` alone, `git push -u` to the fork, and the compare address that starts the pull request. Without a clone: clone the fork, copy the prepared `dist/submission/<id>/` in, then the same. When `gh` is on the path each step that has one also carries its one-line `gh` form (`gh repo fork`, `gh pr create --web`), as text; the engine never calls `gh`. Values are quoted with `shlex.quote`. The commit is the person's own git, so whether it is signed is theirs. Checked with `./formanything cli submit commands formblocks --local`.

---

## Check runs the registry's own checker, offline · 0.4.0 (app/services/submit_check.py, app/features/submit.py)

With a registry clone chosen, `submit_check` runs that clone's `tools/check.py --json --source <project> <folder>`, so the person sees the same eight checks the `verify` workflow will run, judged by the registry's code at the clone's commit rather than a copy inside FormAnything that could drift. `--source` makes check 2 read the commit from the project's own git, so nothing is fetched and nothing leaves the computer; whether the repository is public is then not asked, and the report says so. formcompiler, formadaptor and formportal are passed only when their checkouts sit beside the clone, the layout the registry's README gives; without them checks 4 and 7 come back NOT RUN, which the registry counts as a failure, and the status item for the clone says so. The checker needs `jsonschema`, which the engine does not carry, so the Python is the first of `FORMANYTHING_PYTHON`, the clone's `.venv` or `venv`, the engine's own and `python3` on the path that imports it; with none, the refusal names the requirements file to install. It runs isolated (`-I`), with a fixed argument list, no shell, no `GH_TOKEN`, from the clone's folder. With no clone, FormAnything runs its own Shape (the kit's submission schema through a small validator of the keywords that schema uses, and the registry's README, changelog and provenance rules), Repository (the licence at the commit), the contract at the commit, the entry and Dependencies, and reports Refusals, Names and the Block list as NOT RUN with the reason. Running a program means agents are asked first. Checked in-process on FormBlocks against a scratch copy of the registry: Shape failed on the missing screenshot, 4 and 7 not run, the rest passed, in under a second.

---

## Prepare writes four files and a screenshot, and leaves out what has no source · 0.4.0 (app/services/submit_prepare.py, app/features/submit.py)

`submit_prepare` writes `submissions/<id>/` in the chosen registry clone, or `dist/submission/<id>/` in the project when none is chosen. `submission.json` keeps the schema's key order and leaves out a field with no source, so the registry's Shape check names the gap instead of FormAnything guessing it; `alt_of` alone is written empty when there is no instead-of line, since empty is its rule. The README is the name, the catalogue summary, the screenshot, one line with the repository, commit, version and licence, then the README's own sections as found. `PROVENANCE.md` is `spec/PROVENANCE.md` whole with `NOTICE.md`'s third-party section under "Third-party code", which is what the registry asks for in that file. `CHANGELOG.md` is the version's own section. Each file is written through a temporary file and a rename, never through a link, and no folder on the way may be a link. Nothing is deleted: a file in the folder that Prepare did not write is reported as `extra`, because the registry refuses anything beyond the four files and screenshots. Agents are asked first, since the folder is outside the data folder. Checked in-process on FormBlocks into a scratch copy of the registry under /tmp: four files, the screenshot reported missing.

---

## Submit status: twenty items, each with what fixes it · 0.4.0 (app/services/submit.py, app/services/submit_status.py, app/features/submit.py, app/routers/submit.py)

`submit_status` answers one fixed list of twenty items in a fixed order (repository, commit, clean, pushed, tag, version, contract, entry, products_row, notice, instead_of, clean_room, provenance, licence, names, readme, screenshot, changelog, credit, registry), so the window can draw every row before the engine answers and patch it in place. Each item has a state: `missing` blocks the submission, `warn` is allowed but worth seeing (no tag, no instead-of line, no registry clone), `unknown` is what cannot be told here (whether a name is taken when there is no formcompiler checkout and no kept family list). Each has a sentence and a fix: the pane (`check`, `spec`, `project`) and the file and line to open. The contract is checked on the commit read out of git, not on the working tree, and kept per commit in the data folder's `submit/<id>.json`, so asking again costs nothing until HEAD moves. The licence is matched with `registry/licences.json` from the chosen clone, or with the registry's eight when there is none. The credit (author, contact, login) is what the person gave in `submit_choose`; otherwise the author is the copyright holder of `NOTICE.md` or `LICENSE`, the login the repository's owner and the contact that login's GitHub page, each shown with where it came from. `submit_choose` writes only the data folder, but it decides where Prepare writes, so it asks the person like every other Submit write. Checked with `./formanything cli submit status formblocks --local` on a scratch data folder.

---

## Chat has the same skill packs as a Claude Code tab · 0.4.0 (app/services/chat.py)

Chat runs Claude Code as `claude -p` in the project's folder, so it had the same gap as the tabs: FormAnything's packs were not there. It now gets the same `--plugin-dir` on the data folder's `agent-skills`. Checked on 8291 with a stand-in for `claude`: `POST /api/chat/start` for the project started it in the project with the plugin folder in its arguments, its MCP entry from the 0600 file answered `formanything_projects_list`, and the token was not in its arguments. No real Chat turn was run (that would be a paid turn).

---

## A lent MCP entry is given back whatever order its users end in · 0.4.0 (app/services/agent_programs.py, app/main.py)

The first lending kept a "clean" flag and gave back only the closing tab's own entry, which failed two ways: two Antigravity tabs in one folder closed newest first left the older tab's revoked token in the file, and lending a name the file already held (the `formanything` entry the launcher's arms lend, in a folder whose file has its own `formanything`) took that entry away for good. Now the engine keeps the file's bytes and its parsed servers from before the first lending and counts the users; nothing is written until the last one ends, and then, when the file is what was there plus the lent name, the original bytes go back (or the file and the folder made for it are removed); when something else changed meanwhile, only the lent name is put back to what it was, or removed. `close_all` now also runs from the engine's lifespan after shutdown, because uvicorn re-raises the SIGTERM it caught and `atexit` never ran, which left entries behind when the engine stopped with tabs open. Checked on 8291 in a scratch project under git: two Antigravity tabs closed newest first, a Cursor arm over an existing `formanything` entry, and SIGTERM with two tabs open each left `git status` clean.

---

## Codex says whether it is signed in · 0.4.0 (app/services/agent_programs.py)

Clause 10's `signedIn` was read only for Claude Code. Codex answers `codex login status` without a network call: "Not logged in" with exit code 1 here, so that is `false`, a zero exit saying it is logged in is `true`, and anything else is `null`. Cursor and Antigravity stay `null`: Antigravity has no status command (the module's 2.2.0 section), and Cursor's could not be run on this machine, so nothing is read from text that was never seen. Checked on 8291 with the real programs: Claude Code 2.1.332 and Codex 0.172.0 (from npm, a scratch home) both `installed: true, signedIn: false`.

---

## Codex, Cursor and Antigravity tabs start in the project with the tab's own MCP entry · 0.4.0 (app/services/agent_programs.py)

Clause 11: a tab's program learns the MCP address and its token from its environment or a 0600 file, never its command line. Before this, a Codex or Cursor tab got the variables but no MCP server that would read them, and an Antigravity tab ran in a folder of the data directory instead of the project. Now every tab runs in the open project's folder (the home folder without one) with `FORMANYTHING_TAB_TOKEN`, `FORMANYTHING_MCP_URL` and `FORMANYTHING_URL` in its environment, and the server named `formanything_tab` is the launcher's `mcp` on stdio, which forwards each call to that address with that token:

- Codex reads servers only from its config, and passes a server just the variables it names, so the tab is started with `-c` overrides that hold the launcher's path, `["mcp"]`, `env_vars` naming the three variables, the time limits and `developer_instructions` (the tab note). The address and the token are named, never written, on the command line. Codex 0.172.0 from npm listed the server so made with `codex mcp list --json`.
- Cursor reads `.cursor/mcp.json` in the folder and expands `${env:NAME}`, so the entry is lent into that file with references to the three variables: the file holds no secret.
- Antigravity reads `.agents/mcp_config.json` in the folder (the module's 2.2.0 section), so the entry with the token itself is lent into that file, mode 0600.

A lent file keeps every other entry. The engine remembers the file's bytes and mode before the first tab and counts the tabs using it; when the last one closes it writes the original bytes back when nothing else changed, removes the file and the folder it made when there was none, and otherwise writes the file without the entry. Two Antigravity tabs in one folder share the name: the second's entry replaces the first's, and only the entry that is still the closing tab's own is taken out. Checked on 8291 with stand-ins for all three (and for `claude`) in a project made by the engine and committed with git: each started in the project, found its entry, called `formanything_projects_list` through the launcher's server and got the list; none had the token or the address in its arguments; the Cursor file held no token and both files were 0600. After the tabs closed, each token was refused 401 at `/mcp`, `git status` in the project was clean and `.agents/mcp_config.json` was gone.

---

## A Claude Code tab has FormAnything's skill packs at hand · 0.4.0 (app/services/claude_code.py)

A tab opened in a project starts in the app's folder, where the skills are the app's own, so FormAnything's packs for driving it and for making a Form app were out of reach. `skills_plugin()` keeps a copy of the packs an agent uses (every pack but the harness) in the data folder's `agent-skills/skills/`, with a `.claude-plugin/plugin.json`, and refreshes a pack only when its bytes differ; a Claude Code tab gets `--plugin-dir` on that folder, Claude Code's documented way to load skills for one session. The system note now names the program it is for, so the other programs' tabs can share it, and says where the packs are and which to read first. The folder is a path, not a secret; the token stays in the 0600 file. `TAB_VARS` lists the three variables a tab's MCP entry needs (token, MCP address, engine address), for the entries the other programs read. Checked on 8291 with a stand-in for `claude`: its arguments carried `--plugin-dir /tmp/a1/home/agent-skills`, which held the two packs and the plugin file.

---

## Every agent's call shows in a read-only Agent calls tab · 0.4.0 (app/services/terminal.py, app/services/agent_feed.py)

Clause 3's `agent` kind is a read-only tab showing what agents do. The feed already published each `tools/call` that reaches `/mcp` (from a dock tab, an outside agent or the command line); it now also writes a line for the call and one for its end into one terminal session of kind `agent`, made on the first call and kept like any tab's scrollback, so a window opened later replays it. The session has no program: input is ignored, restart is refused with a sentence, and closing it only ends the tab until the next call makes it again. Lines are the time, then the agent's name and the operation's title with the project, then `done` or `refused or failed (code)` with the call it ends, in the terminal's dim, green and yellow. Checked on 8291: a call to `formanything_contract` with the agent token made the tab, and the window's dock showed both lines.

---

## A page that has gone gives the window key back · 0.4.0 (app/services/window_key.py, app/routers/window.py, app/services/consent.py)

The engine handed its key to the first page and refused every later claim until it restarted, so after that page closed a reload in another tab, or a desktop window opened again, was read only and its dock said the engine was not reachable. The key now has a holder that is present while one of its live streams is admitted or it used the key within `HOLD` (15 s: any keyed request, or `POST /api/window/beat`, which the window sends every 4 s). When the last live stream closes the hold ends `GRACE` (2.5 s) later, so a reload of the same tab, which keeps its key in session storage, never loses it. A claim while the holder is present is still refused with 409; a claim after it has gone gets a fresh key, so a page that comes back from the back-forward cache with the old one is refused and shows the note rather than writing beside the new holder. Consent counts a window as open when a stream is admitted or the holder is present, and closes waiting questions only once the grace has passed with no window, so a reload no longer drops a question the person was about to answer. Checked on 8291: a second claim answered 409 while the first holder was fresh, and 200 with a new key 16 s after the first went quiet; the old key was then refused 403.

---

## A submission is drawn from the app's own files, never made up · 0.4.0 (app/services/submit_sources.py)

Every word of `submissions/<id>/` must be the author's, so `submit_sources` only finds things: the proposed entry `apps/<id>.json` (or the one file in `apps/` whose `catalog.id` is the id, as the registry finds it), `src-tauri/tauri.conf.json`, `apps/products-row.json`, the "instead of" line (searched in `spec/SPEC.md`, `spec/README.md`, then the README, tags removed, the words between "instead of" and the next colon or full stop), the README's first `##` section with text and every `##` section whose heading names the network, the first run or a download (HTML lines and images dropped, since the registry refuses a picture fetched from elsewhere), the changelog section headed with the version (the registry's own heading rule), `spec/PROVENANCE.md` with its `[Sn]` entries and a clean-room sentence (a negation, then source, code or binary, then opened, copied, used, decompiled or read, within one sentence), the third-party section of `NOTICE.md`, a file named `*screenshot*` in `docs/`, `assets/`, `spec/` or the root, the licence text and the copyright holder. What is not found is reported by the caller with the file that would hold it. Checked on FormBlocks: the product it stands in for, from README line 8, "What it is" and the network section, the 0.3.0 entry, 61 sources and the statement, Apache-2.0, NodeAgentc, Inc., and no screenshot.

---

## Submit reads git without changing it · 0.4.0 (app/services/submit_git.py)

The Submit step needs the address of the public repository, the exact commit and whether that commit can be fetched by the registry's checks. `submit_git` asks git with a fixed argument list, no shell, hooks and fsmonitor off and `GIT_OPTIONAL_LOCKS=0`, so `git status` never writes the index of an app another program is working in. The repository is the branch's remote (else `origin`) turned into `https://github.com/<owner>/<repo>` from its https, scp or ssh form. "Pushed" is only what can be told without the network: the commit is in a remote-tracking branch as of the last fetch, so the pane says "as far as this computer knows". A clean tree ignores `dist/submission/`, because that is where Prepare writes when there is no registry clone, and the template's `.gitignore` does not list `dist/`. The commit is read out with `git archive` into a temporary folder (links skipped, the `data` filter on), so the contract check runs on exactly the commit and not on the working tree. Checked on FormBlocks: 9622abe, three files changed by another lane, pushed on origin/main, no tag; 532 files exported in half a second.

---

## The spec answers its own checklist of what the registry asks · 0.4.0 (app/services/spec.py)

`spec_read` answers `checklist`, one item per question with a state (`done`, `todo`, `warn`, `fail`), a sentence and the section to open, so the window and an agent see the same list and neither decides on its own. The registry's four come first and are marked `registry`: the instead-of line (missing key: todo; saved, even empty: done; no products row: fail), the clean-room statement (warn when it does not say clean room and name code, binaries and data, the words the registry's policy uses), every borrowed part (fail when one lacks its repository, commit or licence or is code the rule says this app may only read; warn when it is for review or `NOTICE.md` does not name its repository, since Form code keeps its attribution) and every cited source listed (fail on a source cited but not listed, warn on one listed but never cited). Then the goal, the non-goals, who it is for and the features, which are todo while they hold the template's bracketed hints, and warn on feature rules with no source tag. The source check now ignores the prose sections (goal, non-goals, who it is for, open questions), whose lines are not rules and need no tag; their lines are blanked rather than cut so line numbers still point into the file. Checked on 8292 on the template project after the borrow checks: instead-of todo, statement done, borrowed fail with the GPL part and the missing credit named, sources warn on S2, the rest todo with the hint count.

---

## A borrowed part is recorded from what the engine knows of the pull · 0.4.0 (app/services/spec.py, app/features/spec.py)

The registry asks for the provenance of every part taken from family code, and the engine already knows where each pulled source came from, so `spec_borrow` takes only the app, the path inside its pulled source and what the part is used for, and writes the rest itself: the app's name and repository, the path, the tag and the first twelve hex digits of the commit, the licence (a folder's own licence file wins over the repository's, so form.ext's `sdk` records Apache-2.0) and the day. The entry is the next `[Bn]` line under Borrowed parts, a list item so `spec_cite`'s numbered `[Sn]` entries and these never mix. A path must exist in the pulled source and stay inside it, through `project_files.inside`. A part the family rule says to read only is still recorded, because the provenance file should say what happened; the answer carries the verdict and the spec's checklist fails on it. `spec_read` answers the parts as data (`borrowed`). Checked on 8292: a FormCAD file (take), form.ext's `sdk` (take, by its own licence), a form.ext engine file (read) and a path with `..` refused on `path`.

---

## A spec section is written whole, against the text it was read as, and undone by the engine · 0.4.0 (app/services/spec.py, app/features/spec.py)

`spec_read` now answers `sections`: for each of goal, non_goals, audience, instead_of, features, open_questions, statement, sources and borrowed, its title, file, text, whether it is there, whether it still holds only the template's bracketed hints, and `base`, a short hash of the text. `spec_write` replaces one section's body between its `## ` heading and the next (outside code fences); a section not there is added before the first later one, so a paper keeps its order, and the clean-room statement of a 0.3.0 paper (which had no heading) is taken from the text above Sources. A write with `base` is refused on `base` when the section changed since it was read, so the window and an agent cannot overwrite each other unseen; a write that changes nothing is not recorded. Text holding a level one or two heading is refused, since it would cut the paper into other sections; long dashes and emoji are refused as `spec_cite` refuses them. `instead_of` is the registry's `alt_of` in `apps/products-row.json`, one line of at most 60 characters, placed after `name` as the registry's own row order has it; an empty text writes `""`, which says the app stands in for nothing, and undoing back past the first write removes the key again. Every write keeps the text before and after in the engine's memory for that project (100 at most), and `spec_undo` puts back the last one, refusing when the section has since changed some other way; the journal lasts while the engine runs, which is the window's session. `spec_write` declares `checks=False` and checks its own arguments, because the table's text limit (8192 characters) is too small for a Features section; the route's 64 KB body limit and the section limit of 60000 characters hold instead. Both writes change the project's files, so an agent's call waits for the person. Checked on 8292 with curl on the template project: the nine sections, a goal write, the same base refused, an instead-of line, a long dash, a `##` heading and an unknown section refused by field, three undos back to the template's text and the key gone, the fourth refused.

---

## The spec papers carry the sections the registry reads · 0.4.0 (app/templates/spec/SPEC.md, app/templates/spec/PROVENANCE.md, app/services/spec.py)

The Spec pane edits the specification section by section, so the papers `spec_init` writes now have one `## ` heading per section: `SPEC.md` has Goal, Non-goals, Who it is for, Features (the ground rules, first use and the first area of work as `### ` parts) and Open questions; `PROVENANCE.md` has the Clean-room statement, Sources and Borrowed parts, the last for code taken from a Form family repository. The app's "instead of" line is not in either paper: `SPEC.md` never names another product, and the registry reads it from `alt_of`. With Sources no longer last in the file, `spec_cite` inserts its entry at the end of the Sources section (after the explaining paragraph, with a blank line between) and writes the whole file through a temporary file and one rename, refusing a symbolic link, instead of appending to the end. A paper made by 0.3.0 has its sources last and keeps working the same way. Checked on 8292: `spec_init` on the template project, then two `spec_cite` calls landing as S1 and S2 inside Sources with Borrowed parts still after them, and no temporary file left.

---

## A pulled source's folders can carry their own licence · 0.4.0 (app/services/licences.py, app/services/sources.py, app/features/family.py)

form.ext is GPL-3.0-only, but its `sdk/` and `templates/` carry Apache-2.0 licence files and may go into an Apache-2.0 app, which the family file's one licence per repository cannot say. At pull time the copy is walked four folders deep (no hidden, installed or built folders) for the first `LICENSE`, `LICENCE` or `COPYING` in each folder, and its first 6000 characters are named by marker phrases (`licences.identify`: the GNU licences by their titles and version line, Apache by its title and version, MPL, the two BSD forms, ISC and MIT by their grant sentences). A text no marker matches is kept with `licence: null`. The GPL title does not say "only" or "or later", so the name found is `GPL-3.0`, which the rule treats like either. `family_rights` then gives each pulled app's differing folders a verdict of their own; a folder that says the same as the repository is not listed. form.ext's `contract/` has no licence file of its own and so is not found: the folder's README is not read, because prose is not a licence. Checked on 8292: form.ext pulled again lists `sdk` and `templates` as Apache-2.0 and take for the Apache-2.0 template project while the repository stays read; FormCAD lists none.

---

## Search reads every pulled source at once, with context · 0.4.0 (app/services/source_read.py, app/features/source.py)

The Family pane searches for a symbol across everything pulled, and a hit is only useful with the lines around it, so `source_search` takes `context` (0 to 5 lines before and after; the match line itself is then also given with its indentation kept, as `shown`) and answers `files`, the matches grouped by file, beside the flat `matches` it already gave. `source_search_all` (`GET /api/source-search`, `cli source search-all`) runs the same scan over every pulled source, or over those named in `apps`, grouped by app and file, each group with the tag and commit it was read at, and one cap over all of them; `truncated` is set only when a match was left out or a source was not reached. It reads only what is already in the data folder, so it never asks. Checked on 8292 over FormCAD, form.ext and FormVis: `window_key` with two lines of context in about two seconds over 1952 files, an unknown app refused on `app`, an unbalanced regular expression refused on `query`.

---

## A source can come from a local clone, and every pull keeps its provenance · 0.4.0 (app/services/sources.py, app/features/source.py)

People who already keep the family's repositories on disk, and machines whose network reaches GitHub only partly, can point `FORMANYTHING_SOURCES_FROM` at a folder of clones named as the repositories are (`formCAD`, `form.ext`). A pull then copies that clone with `git clone --no-checkout --no-hardlinks` and checks out the released tag when the clone has it, or the clone's checked-out commit when it does not; `.git` is removed and the copy is made read only, as with a network pull. A link or a folder without `.git` is not used. Only committed content is taken, so a dirty working tree changes nothing. When the tag was not there, the entry's `tag` is `HEAD` and its folder is named by the commit, so nobody reads a local commit as the released tag, and the next pull asks again. Each entry now keeps `by` (`git`, `archive` or `local`), `origin` (the URL or the clone's folder), `release_tag`, the file count and the size, so the Family pane can show what was pulled, from where, at which commit and when. Checked on 8292 against `/home/claude/nodemode-dev`: FormCAD at `v0.31.0` (2312 files), form.ext and FormVis at their checked-out commits because those clones carry no tags.

---

## family_rights answers the licence question for one project · 0.4.0 (app/features/family.py)

The question a person brings to the Family pane is "which of these may I take code from", and the answer depends on the open project's licence, so it is an operation of its own (`GET /api/projects/{id}/family`, `cli family-rights`, the MCP tool `formanything_family_rights`), not a filter in the window. It reads the kept family list only (`cached`), so asking never reaches the network; the answer carries where the list came from and when, the rule in one sentence, the count per verdict and one row per app. It is a read, so it never asks. The command line word is `family-rights`, because `family` is already a one-word command and argparse cannot make it a group as well. Checked on 8292: the template project (Apache-2.0) gets 25 take and 7 read; an unknown id is `not_found` on `id`.

---

## A spec from the 0.3.0 template is read, and its older sections named · 0.4.0 (app/services/spec.py)

Projects whose spec was started with 0.3.0 have numbered sections (`0. Ground rules`, `1. First use`, `2. ...`) and no Goal, Features or statement heading. Nothing in them is rewritten: `spec_read` now answers `others`, every `## ` section of either paper that is not one of the nine, with its file, title and line, and the features item of the checklist warns that SPEC.md keeps sections from an older template and asks for their rules to be moved under Features, instead of saying the features are unwritten. Their bullet lines are still checked for source tags as before. The clean-room statement of such a paper is read from the text above Sources, as written in the sections entry. Checked on 8292 with the two 0.3.0 templates copied into a project made with New: three older sections named, features warn, the statement read.

---

## The source check reads the spec, not the template's hints · 0.4.0 (app/services/spec.py)

On a project whose spec had just been started, the checklist failed with "S1 cited but not listed": the `[S1]` came from the template's own example rule `(One outcome per line...) [S1]` and from the preamble's "such as `[S1]`". A line that is still a bracketed hint is now skipped by `cross`, and tags inside inline code are not read as citations. The prose sections (goal, non-goals, who it is for, open questions) are no longer blanked before the check: their citations count, and only their bullet lines are spared the "no source tag" warning, by line number. Seen in the Spec pane on a project made with New and then started, and checked with curl on 8292: the new project's sources item is todo with nothing cited, and the template project's `[S1]` in its goal counts.

---

## A licence outside the registry's list is marked, not refused · 0.4.0 (app/services/licences.py, app/features/family.py)

The owners' answer (item 6) is a list of accepted licences, and the lead settled how it is used: a licence outside it is not refused by the machine but marked for the owners' decision. `licences.accepted` says whether a licence is on the list; `note` now has three answers: none for Apache-2.0, the review sentence for the other seven, and for anything else a sentence that it is outside the list, not refused, and marked for the owners, adding that the family's rule for dependencies (no AGPL dependency in any app) is unchanged. `rights` gives a project under such a licence `review` with that reason, and `family_rights` answers `accepted` and `note` so the Family pane can say it. `LICENCES` stays the eight: `projects.validate_new` and `settings.update` still refuse anything outside it (`invalid_licence`), which those files' lane must turn into a mark if New is to accept such a licence. Checked in-process: Apache-2.0, MIT, AGPL-3.0-only and none.

---

## The family list can be read without the network, and says what each app offers · 0.4.0 (app/services/family.py, app/features/family.py)

The Family pane opens on the kept copy and fetches only when the person presses Fetch and agrees, so `family` takes `cached`: with it the network is never reached, and with nothing kept the answer is the plain "not fetched yet" state (`from: none`, `reachable: null`), apart from the "could not be reached" state (`reachable: false`). Each row now carries `offers`, read from the app's agent manifest in `family.json`: MCP and its tool count, skill packs and their count, the agent dock and its tab count, and an extension host (`extensions` is an object in the manifest). Where an app publishes no manifest the dock and the extension host are `null`, not false, because the file does not say. Checked on 8292: the cached call on a fresh data folder, the fetch (32 public apps through this machine's proxy), the cached call after it, FormCAD with no manifest, FormCut with an extension host.

---

## The licence list is the registry's eight · 0.4.0 (app/services/licences.py)

The owner settled the accepted licences on 26 November 2026: Apache-2.0, MIT, BSD-2-Clause, BSD-3-Clause, ISC, MPL-2.0, GPL-3.0-only and GPL-3.0-or-later. The engine's list still held the two AGPL licences, so New and the settings would have made an app the registry refuses at its first check. They are gone from `LICENCES`; an app already made under AGPL still opens, since `identity` reads whatever its files say. Checked in-process: `settings.update({"licence": "AGPL-3.0-only"})` is refused, `GPL-3.0-or-later` is kept.

---

## One rule says where a project may take family code from · 0.4.0 (app/services/licences.py)

`licences.rights(project, repository)` is the one place the family's rule is written, so the Family pane, the `family_rights` operation and the spec's check of borrowed parts all answer the same way. An Apache-2.0 project takes code only from Apache-2.0 family repositories and only reads the rest; a GPL-3.0-only project may take from any family repository, keeping each part's attribution and notice. Everything else is `review`: a project under any other licence, and a repository whose licence the family file does not state, because guessing there would put the decision in code instead of with the owners. Checked in-process over the seven combinations that matter (both Apache, Apache and GPL, GPL and either, MIT, a missing licence on each side).

---

## Run and the freeze say what they wait for · 0.4.0 (app/services/build_steps.py)

`unready` also covers Run before Install (no `backend/venv` or no `frontend/node_modules`: the template's boot scripts stop on either with an error a person reads only in the log) and the freeze before the desktop toolchain (no PyInstaller in `backend/venv`, found as a `PyInstaller` folder under its site-packages without running the venv's Python). Both read the family's layout, which the template, FormAnything and the released apps share: an app that keeps its engine's environment elsewhere would be held back from Run by this, and would need the rule widened here. Checked on 8293: a FormStarter app's freeze read "PyInstaller is not in the engine's environment" and, with `frontend/node_modules` moved aside, Run read that the window's packages are not installed.

## A desktop build with no icons is not started · 0.4.0 (app/services/build_steps.py, app/services/build.py)

The template ships `src-tauri/icons/` empty, since an app's icon is its owner's art, and the bundler stops on it only after the window's build, the freeze and the Rust compile. `unready` names that before the start: `build_steps` gives it as `unready` beside `blocked` (what this computer lacks), and a start of `desktop-build` is refused as `cannot_run_here` with the reason. It is kept apart from the machine's needs because it is the project's to fix, not the computer's. Checked on 8293: the FormStarter app shows both reasons on its desktop build.

## A project row carries its identifier and ports · 0.4.0 (app/services/projects.py, app/features/projects.py)

The Project pane and the Build step need the facts a build depends on: the bundle identifier from `tauri.conf.json` (or the catalogue entry) and the window, preview and engine ports. `identity` now reads the identifier, and every row's view reads the ports fresh from the app's files through `build_steps.ports`, so a port changed in the Vite config shows at once and the row never holds a stale copy. Checked on 8293: `GET /api/projects` gave `ai.nodemode.formtrial` and 16293, 16294, 18293 for an app made with those ports.

## One step at a time, each with its own kept log, and Run · 0.4.0 (app/services/build.py, app/features/build.py)

The build job ran a fixed three-step sequence into one log file that the next job overwrote, so the window could not show when each step last ran, and a reload lost everything but the last job's text. A job now runs one step (or `all`: every offered step up to the desktop build that this computer can run, stopping at the first failure); each step writes `builds/<id>/<step>.log` and its record (state, start, end, duration, exit code, one sentence on failure, line count, Run's address) into `builds/<id>/steps.json`, so `build_steps` and `build_status --step` answer for any step after a reload or an engine restart. A record left `running` by an engine that stopped reads as cancelled. Lines lose ANSI escapes and carriage-return redraws in the engine, so the log file, the live channel and the tools all carry plain text. A failure's sentence is taken from the last eighty lines: the doctor's FAIL lines, else a launcher's `[app] error:` line, the first `npm error` line that says something, a TypeScript error, a Python exception, a pip `ERROR:`, any `error:` line, else the last line, then the exit code. Run is the launcher's `boot` on the ports the app's files set: refused as `port_busy` when something already listens there, then watched until the window and the engine's health answer, when its address is sent as a `build.step` event; Stop is the same cancel, and a Run that had answered and was then stopped counts as passed. After every step the step's process group is signalled once more, so a child that closed its output and stayed behind does not outlive its step. Doctor ends with FormAnything's own reading of this computer, which is kept and decides "cannot run here" (`cannot_run_here`) for later starts; with no doctor run yet, a start probes first. Checked on 8293 with `/tmp/a3/home` and a FormStarter app made by New on 16293 and 18293: doctor passed and listed the web view as missing; desktop-build was refused as `cannot_run_here`; install cancelled after 8 s ended `cancelled` with npm's SIGTERM in the log, then ran to `passed`; the window's build passed; Run answered at http://localhost:16293/ (HTTP 200) and after cancel was `passed` with nothing left on the port; with a server on 18293, Run was refused as `port_busy` naming the engine's port.

## A project's build steps come from its launcher, read against the contract · 0.4.0 (app/services/build_steps.py)

The Build step lists what the project's own launcher offers, not a fixed table. `catalogue` loads the kit's `formapp.py` in-process (the same file `kit_tool` runs, read as a module so the engine uses the checker's own `launcher_arms`, `arm_line`, `bat_commands`, `top_level_block` and `port_number` and the contract's `LAUNCHER_MUST` and `LAUNCHER_SHOULD` lists) and, for each step a Form app has (doctor, install, build, install-desktop, freeze, desktop build, run as `boot`), says whether the launcher has that arm, the clause and level that ask for it, and the launcher's own words for it from its usage text. A missing arm is a sentence naming the clause, never a guess. `ports` reads the window and preview ports from the Vite config's `server` and `preview` blocks as clause 4.4 reads them, and the engine's from the config's `Number(process.env.X) || N` or else from `setup/lib.sh`; `clashes` tries 127.0.0.1 and ::1, since Vite with `host: false` may bind either. `probe` asks this computer for Node 22.12, Python 3.12, Rust and the platform's web view (WebKitGTK 4.1 through pkg-config on Linux) with fixed argument lists, and `blocked` turns a lack into a plain reason per step, so a desktop build is "cannot run here" before it starts rather than a failure ten minutes in. `child_env` is the environment every step gets: FormAnything's and formMCP's own names removed, the Python variables that would point a child at FormAnything's interpreter removed, FormAnything's own venv taken off PATH (the template's `app_python` would otherwise find it), Rust's `~/.cargo/bin` added as the template's `app_rust_env` does, and `NO_COLOR` set. `BuildError` carries the codes `not_offered`, `cannot_run_here` and `port_busy`, which `errors.STATUS` does not list yet. Checked in-process on the template and on FormAnything itself: all seven steps offered with the launcher's words, ports 6280, 6281, 8280 and 6269, 6270, 8269 read; the probe here found Node 22.23.5, Python 3.13.18, cargo 1.97.0 and no webkit2gtk-4.1.

---

## Cancel ends the whole step, even after its first process has gone · 0.3.0 (app/services/build.py)

Reviewing `build` for the join: the launcher is the project's own root script (not a link, executable), run with a fixed argument list, no shell and an environment without FormAnything's own names, in a process group of its own. But `_stop` returned as soon as the step's first process had ended, so after the polite signal killed the launcher, the hard signal five seconds later was never sent to the rest of its group, and a child that ignores the polite one (as package managers and build tools may) kept running with nobody to read it. On Linux and macOS the group is now signalled whether or not its first process is still there (a group's id is not given to anyone else while any member lives); on Windows `taskkill /T` still needs the first process to find the tree. Checked on 8275 with a project whose launcher starts a child that ignores SIGTERM and then sleeps: before, cancel left that child running; after, cancel left no process of the step, and the kept log ended `build cancelled`.

---

## A family app's id must be a plain name before it names a folder · 0.3.0 (app/services/family.py)

Reviewing `source_get` for the join: git runs with a fixed argument list and no shell, the URL comes after `--`, the repository must match `nodemode-dev/<name>` and the tag `[A-Za-z0-9._+-]{1,64}` (no slash, no space, no `=`), the archive path unpacks with the `data` filter, and the copy lands in the data folder's `sources/` and is never written into a project. One hole: the app's id from `family.json` was taken as any string, and it names the folders `sources/<id>@<tag>` and `.incoming-<id>-*` (also a glob pattern), so an id such as `../../x` in a hostile or broken family file would have put a clone outside the data folder. A row is now kept only when its id is lower-case letters, digits and hyphens, 2 to 64 characters, starting with a letter; all 37 ids of today's family file pass. Checked in-process: `formcad` kept, `../../evil`, `a/b`, `Form CAD` and `x;rm -rf /` dropped; tags `../x`, `--upload-pack=x`, `a b` and `$(id)` dropped as before.

---

## New refuses what the kit refuses, by field · 0.3.0 (app/services/projects.py, app/features/projects.py, ../frontend/src/strings.ts, ../skills/formanything-driving/references/errors.md)

The kit's `new` takes a display name of one word of letters and digits and an id of lower-case letters and digits with no hyphen, since the template writes the id into Python, Rust and tool names. The engine's own check still allowed hyphens and any one-line name, so "Demo App" or `demo-app` reached the kit and came back as `tool_failed` with no field, while the command line's help and the driving pack's example said hyphens were fine. `validate_new` now refuses both first, as `invalid_name` and `invalid_id` with their fields; opening an existing app keeps the older id rule, since apps made before 0.2.0 may hold a hyphen. The command line's help for the name and the id, the window's hints for the name and the folder (the app is made in a new folder inside the one given, which the hint did not say) and the pack's error example follow. Checked with `cli projects new --local`: "Demo App" refused as `invalid_name`, `demo-app` as `invalid_id`, `DemoApp` with `demoapp` passed both and reached the approval step.

---

## One rule for what asks the person · 0.3.0 (app/operations.py, app/features/projects.py, app/features/spec.py, app/features/source.py, app/features/build.py, app/mcp.py, app/cli.py)

The driving pack told agents that their writes wait for the person while only `build_start` did. One rule now decides, on both sides: an operation that runs a program (other than FormAnything's own checker, which reads the project and keeps its report in the data folder), brings code from the network or writes outside FormAnything's data folder asks the person; a pure read never asks. Gated now: `projects_new` (writes a new folder), `projects_open` of a folder not on the list (its files become readable through the tools), `spec_init` and `spec_cite` (write into the project), `source_get` when it would fetch, and `build_start`. Not gated: `check`, `projects_forget`, `source_remove` and `build_cancel`, which change only the data folder or stop a job, and `family`, which reads one public index file and keeps a copy in the data folder. `Op.asks` (a function of the call's arguments) narrows a gated operation to the calls that need it; the tool's description then states its own condition instead of the plain sentence. Each gated operation has a `precheck`, so an unknown project, a missing folder or an app with no release is refused before anyone is asked. `destructiveHint` is no longer "writes and gated" but its own flag, `Op.destructive`, set on `build_start` (it replaces the last build's output) and `source_remove`: making a folder or appending a source removes nothing.

The command line counts as an agent, as before: through a running engine a gated command asks in the window; with no engine or `--local` it is refused as `no_window`, which now also covers `cli projects new` and `spec init`. Each gated command's help says so. The window's own routes are the person and never ask.

Checked on 8275: from the command line with no window, `projects new`, `spec init` and `source get formvis` were refused `no_window` (locally and through the engine), `projects open` of a listed folder ran, a bad folder was refused by the precheck; with a window client greeting on `/api/live`, `spec init` asked and ran after allow, `spec cite` asked and came back `declined` after deny, `projects open` of a listed folder did not ask; over stdio, `formanything_projects_new` with a missing folder was refused before asking and with a real one `no_window`. `agents sync` rewrote the manifest (6 approval-gated tools) and the driving pack's reference; `agents check` in step.

---

## A dock tab's token opens /mcp · 0.3.0 (app/mcp.py, app/routers/mcp.py)

The dock lane gave each agent tab a token (`FORMANYTHING_TAB_TOKEN`, with `FORMANYTHING_MCP_URL`) and the MCP lane's `/mcp` accepted only the data folder's agent token, so a tab's server reached the engine only when it happened to share the engine's data folder, and then as an outside agent with a mark. Joined: the stdio server, when it runs with a tab token and an address, sends its calls to that address with the tab token as its bearer (and in `X-Formanything-Tab`) and never reads `agent.token`; `/mcp` admits a call whose token `terminal.tab_of` knows, as it admits the agent token. Nothing else changed: no window route takes either token (every one still asks for the window key), an approval-gated tool still asks the person, and a tab token is forgotten when its tab closes and with the engine. The entry "Calls from a dock tab say so" below describes the mark before this join.

Checked on 8275 with the data folder `/tmp/fa-data-join` and a stand-in for Claude Code (a script under `/tmp` that reads the tab's MCP config and starts the server it names): from the Project pane's Claude Code here, the stand-in's `formanything_build_start` came to the window as "stand-in in a FormAnything dock tab", Allow once ran the project's `install --lite`. With curl: the tab token answered `tools/list` 200, a changed one 401; neither the tab token nor the agent token, as the window key or as a bearer, opened `/api/consent/answer`, `/api/terminal` or `/api/projects/new` (403).

---

## Chat may read without asking too · 0.3.0 (app/services/chat.py)

Chat runs the same program in print mode, where every permission question becomes a `permission` event the person answers in the dock. Asking before each read-only FormAnything tool would bury the questions that matter, so Chat is started with the same `--allowedTools` list as a tab. Checked on 8273: Chat started for `dockdemo` in plan mode carried 17 names, took a message, came back to `ready` with a session id, and worked in the project's folder.

---

## A Claude Code tab may read without asking · 0.3.0 (app/services/claude_code.py)

form.ext starts its Claude Code tab with `--allowedTools` naming its own tools, so the person is not asked by Claude Code before every look at a project. The MCP server now marks which of FormAnything's tools only read (its `readOnlyHint`, the same flag `formanything mcp --allowed-tools` prints), so the tab is started with `--allowedTools` and each read-only tool as the tab's server names it, `mcp__formanything_tab__<tool>`. Tools that change something still go through Claude Code's own question, and through the window's consent where that lane asks. The list is read from the engine's own tool table in the same process; when the MCP module cannot be loaded the flag is left out. Tool names are not secrets, so the command line is the right place for them. Checked on 8273: a tab opened for `dockdemo` with a prompt carried 17 `mcp__formanything_tab__` names and the prompt on its command line.

---

## What the dock's tabs hand to /mcp, and what was checked · 0.3.0 (app/services/terminal.py, app/services/claude_code.py, app/services/agent_programs.py)

An agent started by the dock (a Claude Code, Codex, Cursor or Antigravity tab, or Chat) gets three names in the environment of the `formanything mcp` server it starts: `FORMANYTHING_URL` (this engine), `FORMANYTHING_MCP_URL` (its `/mcp`) and `FORMANYTHING_TAB_TOKEN`, a token made for that tab. For Claude Code and Chat they are in the 0600 config file's `formanything_tab` entry; for Antigravity in its 0600 `.agents/mcp_config.json`; for Codex and Cursor in the program's own environment. `terminal.tab_of(value)` answers which tab a token belongs to while that tab is open, and `None` after it closes. For the tab's calls to count as the tab's, the stdio server has to forward that token to `/mcp` (today it sends the engine-wide agent token from `agent_token`) and `/mcp` has to accept a value for which `tab_of` answers; whether a tab's call still asks the person in the window is that lane's decision. No dock route accepts a tab token: every one takes the window key only.

Checked on 8273 at the end: each of `GET /api/terminal`, `GET /api/agents/status`, `GET /api/chat/status`, `POST /api/terminal`, `POST /api/claude/tab`, `POST /api/agents/tab` and `POST /api/chat/start` answered 403 without the key; a live tab's token sent as the window key, and as a bearer token, answered 403; a terminal stream with a wrong key closed with 4403. A Claude Code tab resumed a Chat session by id (`--resume` on its command line), and a resume id with other characters was refused before anything ran.

---

## The programs' status is warmed when the dock first lists its tabs · 0.3.0 (app/services/agent_programs.py, app/routers/terminal.py)

The first status answer asks the person's login shell for its PATH and each found program for its version, which takes a quarter of a second here and up to ten seconds on a machine with a slow shell profile, and the dock asks for it each time it opens (clause 10 wants that cheap). The window lists the tabs when the dock mounts, at boot, so the terminal list now starts `agent_programs.warm()`, a one-time background run of `status()` that fills the cache. Measured on 8273: a cold status call took 0.24 s; with the list asked first, the status call two seconds later took 0.002 s.

---

## A tab's program says how it ended · 0.3.0 (app/services/terminal.py, app/routers/terminal.py)

Module 2.2.0 lets a tab carry a status line. When a tab's program ends, the reader thread now waits for it and keeps its exit code and the signal that stopped it, if any; the stream's binary `exit` frame carries them (`{"type":"exit","code","signal"}`), on the live end and again on every later attach, and the terminal list gives `code` and `signal` for a tab that is no longer alive. A restart clears both. The engine sends numbers only; the window words them. Checked on 8273: `exit 3` in a shell gave the frame with code 3, the list showed `alive: false, code: 3`, and after a restart the tab was alive with neither.

---

## Token files left by an engine that did not close cleanly · 0.3.0 (app/services/claude_code.py, app/services/chat.py)

A tab's or Chat's MCP config file is deleted when the tab closes or Chat stops, but an engine stopped by a signal never gets there: uvicorn shuts the app down and then raises the signal again, so Python's exit handlers do not run (seen here: the process ended "Terminated" with Chat's file still in `AgentTokens/`). Such a file names a token that died with the engine, so it opens nothing, but it should not stay. The first config file an engine writes now sweeps `AgentTokens/mcp-*.json` first, removing whatever an earlier run left. Chat also stops its program from an exit handler, which covers an engine that ends without a signal (checked by starting Chat in a Python process and letting it end: the program and its file were gone). The programs themselves do not outlive the engine: Chat's reads a pipe the engine held and the tabs' pseudo-terminals close with it; on 8273, `pgrep` found no Chat program after the engine was stopped.

---

## At most sixteen terminal tabs · 0.3.0 (app/services/terminal.py)

Each tab is a program, a reader thread and up to 256 K of kept output, and nothing else bounds how many a window (or a stuck script holding the key) may open. `open_session` now refuses the seventeenth with `busy` (429), which the dock shows as "busy", not as an outage (clause 13). Closing a tab makes room again. Checked on 8273: sixteen opens answered 200, the seventeenth 429 with the sentence, and all closed cleanly.

---

## Calls from a dock tab say so · 0.3.0 (app/mcp.py, app/routers/mcp.py)

The dock starts `./formanything mcp` inside each agent tab with `FORMANYTHING_TAB_TOKEN` in its environment (`services/claude_code.py`, the dock lane's). The stdio server now sends that token on every forwarded call as `X-Formanything-Tab`, and `/mcp` checks it with the dock's own `terminal.tab_of`; when it names a live tab the agent's name gains "in a FormAnything dock tab", so the consent question and the agent feed say the call came from inside the window and not from an agent outside. A tab is not let past consent: unlike form.ext, which lets its own tabs skip the question, an approval-gated tool asks the person wherever the agent runs, which keeps one rule. A forged or expired tab token is ignored, not refused, since the agent token already admitted the call. If the dock's module is ever missing, the mark is simply not given. Checked in a script under `/tmp` that issues a tab token in-process and posts three calls to the app: the live token was marked, a forged one and none were not.

---

## A boolean can be false on the command line · 0.3.0 (app/cli.py)

Every boolean parameter was a `--flag` switch, so the command line could ask for true or leave it out but never send false, which `family`'s `mcp` needs. Each is now a pair, `--mcp` and `--no-mcp` (Python's `BooleanOptionalAction`); left out, nothing is sent and the operation's default holds, as before. Checked against the engine on 8271: `family --no-mcp` gives 4 apps and `--mcp` 28, and `source search --case` and `--no-case` answer `case` true and false.

---

## Finding an app in the family · 0.3.0 (app/features/family.py)

An agent looking for "the app that does audio" read all 32 rows. `family` takes `query` (every word must appear in the app's id, registry name, name, kind or summary, case ignored), `kind` (the catalogue kind, exact) and `mcp` (whether the app has an MCP server); `count` is then the rows shown. The command line's `--mcp` can only ask for true, as every boolean switch there; false goes through the route or the tool. Checked on 8271: `audio` gives formWAV, `kind=cad` formCAD, `mcp=false` the four without a server, a query that matches nothing an empty list, and `mcp=maybe` is refused.

---

## The contract narrowed by section, level and checker · 0.3.0 (app/features/contract.py)

An agent that wants the review clauses of the agents section had to read all 104. `contract` takes `section`, `level` (`MUST` or `SHOULD`) and `checked_by` (`tool` or `review`), together or alone; the answer keeps the whole contract's `counts`, adds `filtered` and `shown`, and leaves out sections with no clause left. With none of them it is the 0.3.0 shape the window reads. Checked on 8271 and through the command line: section 6, MUST, review gives 6.4 and 6.16; section 2's SHOULD clauses are five; an unknown level is refused.

---

## Skills of an app whose source is not here · 0.3.0 (app/services/skills.py)

`skills_list` refused an app whose source was not pulled (`no_source`), although `family.json` already names the skills its release ships. It now answers those names with `pulled: false`, the skills folder the family names, no packs, and a note that `source_get` pulls the source to read them; a pulled source answers `pulled: true` as before. `skills_read` still needs the source and says so with that note. Checked on 8271: formVis (not pulled) lists its four released skills, its `formvis-driving` read is `no_source`, formCAD reads as before, an unknown app is `not_found`.

---

## Source search within one folder · 0.3.0 (app/services/source_read.py, app/features/source.py)

A search over a whole app reaches its 60 matches in the skill mirrors and docs before the code an agent wanted (formCAD's `.agents/skills` came first for `readOnlyHint`). `source_search` takes `under`, the same folder rule as `source_files`, and walks only that folder; the answer says which. Checked on 8271 on formCAD: `under=backend` found the engine's own annotations first, an unknown folder is `not_found`, and `../..` is refused.

---

## The read-only tools as an allow list · 0.3.0 (app/mcp.py)

`./formanything mcp --allowed-tools` prints the tools that only read, one per line, in the form an agent's allow list names an MCP tool (`mcp__formanything__formanything_projects_list`), as form.ext's `--allowed-tools` does, so the setup lane's `agents` script or a person can let an agent read without asking while every write still asks the agent's own question and `build_start` still asks the person in the window. It is the same flag the annotations carry, so the two cannot disagree. Checked: 17 lines, the same count as `readOnlyHint` in `tools/list`.

---

## The command line's help lists each group's actions · 0.3.0 (app/cli.py)

A group such as `source` showed "source: see its actions" in `cli --help`, so a person had to ask again to learn its words. The help line of a group is now its actions in table order (`source  get, list, remove, files, read, search`), and the group's own help says `formanything cli source <action>: ...`. Checked with `cli --help` and `cli source --help`.

---

## Health names the operations and the open windows · 0.3.0 (app/routers/health.py)

`GET /api/health` adds `operations` (how many the table holds), `feature_errors` (each feature module that failed to import, beside `router_errors`) and `windows` (how many keyed windows are open, the number consent asks). The doctor and an agent read one route to see that the engine's operations all loaded and whether a gated tool can be approved now. Checked on 8271: 28, none, 0.

---

## Text arguments have one ceiling · 0.3.0 (app/operations.py)

Every text value the table checks is now refused past 8192 characters or with a NUL character, before any service sees it, so a path, a query or a cited sentence cannot carry a megabyte into a regular expression, a file name or a log line through a route, the command line or a tool. Each service keeps its own, tighter limits (a search query 200, a cited address 600). The two operations whose services check their own values (`projects_new`, `projects_open`) are unchanged. Checked on 8271: a search with a NUL and one of 9000 characters were refused with `field: "query"`, an ordinary one answered.

---

## The papers are read against each other · 0.3.0 (app/services/spec.py)

`spec_read` now adds `checks`, the cross-reading a reviewer does by hand: `cited` (every `Sn` in a bracketed mark such as `[S1; our own design]` in `SPEC.md` and in any other Markdown file of `spec/`, FormBlocks keeping some of its facts in `LDRAW.md` and `CONNECTIONS.md`), `missing` (cited but not in `PROVENANCE.md`, which the registry's review would stop on), `unused` (listed but cited nowhere outside `PROVENANCE.md`, a hint only, since a provenance table may be the one place a source is used) and `unsourced` (a `- ` rule of `SPEC.md` with no mark at all, the first 50 with their line numbers, and the count). Code blocks are skipped. The read date of an entry is now found when something follows the year, as in FormBlocks' "Read 26 November 2026 (the extract ...)". Nothing here refuses or changes a file. Checked on the project made under `/tmp` (S1 cited, S2 and S3 unused, the template's open question unsourced) and, read in-process, on FormBlocks' own `spec/`: 61 entries all with dates, 51 cited, none missing, ten used only in its provenance tables, every rule sourced.

---

## The MCP server's state for the window · 0.3.0 (app/routers/mcp.py)

`GET /api/mcp` answers what the window's agents view needs and what the agent manifest's `mcp` block counts: the server's name, its address and the stdio command, the protocol revisions it serves, how many tools there are, how many only read and how many need approval, where the agent token is (the path, never the token), how many MCP sessions are remembered and how many windows are open to approve. formadaptor's family file counts each app's tools, read-only tools and approval-gated tools the same way, from the manifest. Checked on 8271: 27 tools, 17 read only, 1 approval-gated.

---

## The window can replace the agent token · 0.3.0 (app/services/agent_token.py, app/routers/mcp.py)

The agent token is kept across starts, so a token that was shown or copied somewhere stays good until someone replaces it. `POST /api/mcp/token/rotate` writes a new one (a temporary file at 0600, then one rename, so a reader never sees half a token), makes the engine use it at once, forgets the remembered MCP sessions and announces `mcp.token_rotated`; it answers the file, never the token. It is a write, so only the window can do it. The stdio server and the command line read the file on every call to the engine rather than keeping it, so they follow a new token without a restart; only the engine keeps it in memory, and it is the one that changes it. Checked on 8271: refused without the window key; with it the file changed and kept mode 0600, the old token was refused (401) and the new one answered, and the command line's next write went through.

---

## A broken pull's leftovers are cleared · 0.3.0 (app/services/sources.py)

A pull that was cut off by the engine stopping (not by an error, which cleans up after itself) left `.incoming-<id>-<random>` and its archive in `sources/`, read only, for ever. Before a pull of an app starts, every leftover of that app's earlier pulls is removed; a second pull of the same app is refused while one runs, so no live pull's folder is touched. Checked on 8271: a read-only leftover folder and an archive file were gone after formCAD was pulled again.

---

## A build stops with the engine · 0.3.0 (app/services/runtime.py, app/services/build.py)

A build step runs in a process group of its own, so that a cancel reaches its children; the same choice meant that an engine that stopped (its app closed, SIGTERM, the shell gone) left the step running with nobody to read or end it. `runtime.release`, which every way of stopping the engine already calls, now runs the stop hooks registered with `runtime.on_release` first, each guarded so one failure does not keep the lock and port files. The build service registers `stop_all`: every running job is marked cancelled and its group sent SIGTERM, then anything still there after five seconds gets SIGKILL. A feature registers its own hook, so the runtime knows nothing about builds. Checked on 8271: an `install` started through the route, then the engine sent SIGTERM; the kept log ends `build cancelled` and no step process was left.

---

## The last build's log survives a restart · 0.3.0 (app/services/build.py)

A job lives in the engine's memory, so after a restart `build_status` answered nothing although `builds/<id>.log` held the whole last run. With no job in memory it now reads that file (the last 20,000 lines, the same window a job keeps) and answers its lines from `since` with `earlier_log` naming the file and `build` null, so the window and an agent can still show how the last build ended. A log that is a link is not read. Checked on 8271 after a restart: the first three lines of the earlier install, and nothing for a project never built.

---

## Each family row says whether its source is here · 0.3.0 (app/features/family.py)

The Family pane shows an app's source and skills beside it (Phase 4), so `family` and `family_app` now add `source` to each row: null when it was never pulled, else the tag and commit here, the folder, and `current`, whether that tag is the newest release `family.json` names (false means `source_get` would fetch a newer one). It is joined in the feature rather than in the family service because `sources` already reads `family`, and the family service stays a reader of one file. Checked on 8271: formCAD at v0.31.0 marked current, 31 other apps null, and `family_app formvis` null.

---

## A source without git, from the release's archive · 0.3.0 (app/services/sources.py)

As form.ext does, `source_get` no longer needs git: when git is not on the path it downloads the tag's archive from GitHub (`https://codeload.github.com/<repository>/tar.gz/refs/tags/<tag>`, both parts taken from `family.json` and the tag quoted), at most 512 MB, to a file beside the hidden incoming folder, and unpacks it there with the first folder of every path removed. The unpack uses Python's `data` filter, which refuses absolute paths, paths leaving the folder and links that point outside it, and drops special files and modes; a refusal is `source_failed` and nothing is kept. There is no commit to record, so `commit` is null, and the answer says `by: "archive"` (`"git"` otherwise). Everything after (read only, the index, replacing an older tag) is the same code as for a clone, which now lives in `_clone`.

Checked: with git hidden from the path, `source get formvis` reached the address and this session's network proxy refused it (403; it allows the git clone but not GitHub's archives here), so a real download was not seen. The unpacking was checked in a script under `/tmp` that hands `_archive` a local tar.gz of a folder: a tarball holding a link to `/etc/passwd` was refused with nothing left behind, and a clean one unpacked with its top folder removed.

---

## A question ends when the last window closes · 0.3.0 (app/services/consent.py)

A question asked while a window was open kept the agent waiting the full two minutes after the person closed FormAnything, though nobody could answer it any more. When the count of open windows falls to zero, every waiting question is ended at once as `closed`, announced as `consent.answered` with that reason, and the agent's call is refused as `no_window` with a sentence that says the window closed. Checked on 8271: a window client that left after three seconds while an agent's `build_start` waited; the call came back `no_window` after three seconds, not two minutes.

---

## The self-check covers the table and the MCP server · 0.3.0 (formanything_engine.py)

`--selfcheck` now loads the operations table and reports `operations` (the count), `feature_errors` (each feature module that failed to import) and `mcp_tools` (the tools the MCP server lists, which imports `app.mcp`). A feature that fails to import fails the check (exit 1), as a router does, because the freeze step must not ship an engine whose command line and MCP server miss operations without saying so. Checked from source: 20 routers, 28 operations, 27 tools, exit 0.

---

## The table as data · 0.3.0 (app/features/catalogue.py, app/routers/catalogue.py)

`operations` (`GET /api/operations`, `cli operations`) gives the whole table: per operation its name, feature, title, summary, flags, route, command line words, MCP tool name and parameters, with any feature that failed to import. It is what the window's command palette and keys can be made from (Phase 4 asks for one catalogue), and what a person reads to see that a route, a command and a tool are the same operation. It is not an MCP tool itself, since `tools/list` already is that list for an agent. Checked on 8271 and through the command line: 28 operations, no feature errors.

---

## An operation that breaks answers in the error shape · 0.3.0 (app/op_routes.py, app/mcp.py, app/services/errors.py)

A bug inside an operation (anything but an `OpError`) gave the window uvicorn's plain-text "Internal Server Error", and an MCP client a JSON-RPC internal error, so neither could read a code. A route now logs the traceback to the engine's log and answers 500 with `{"error": {"code": "failed", ...}}` naming the operation; an MCP tool answers a tool result with `isError` and the same code, its traceback on standard error. `failed` joins `errors.STATUS` at 500. Checked by replacing the contract operation's function with one that raises, in a script under `/tmp` that calls the app in-process: the route answered 500 with code `failed`, and the MCP tool the same code.

---

## The command line writes through the engine's /mcp · 0.3.0 (app/cli.py)

As form.ext's command line does: when an engine with the same data folder is running, every operation that is not a GET read (the writes, and reads with no GET route such as `check_folder`) is sent to that engine's `/mcp` as a `tools/call`, with the agent token from the data folder and the name `the formanything command line`. The engine is then the only process that writes its state, the window sees each change through the agent feed and its own events, and an approval-gated command such as `build start` waits for the person in the window like any agent's call, since a command line run by an agent in a terminal cannot be told apart from one the person typed. Reads with a GET route still go to the route. With no engine, or with `--local`, the operation runs in this process as before, and an approval-gated one is refused because no window can be open there. The tool's answer is unpacked to what the route would have given (the structured content, or the text read as JSON), and a refusal keeps its code, message and field, so the command line's output and exit codes do not depend on which path ran. Checked from `/tmp` with the engine on 8271: `projects forget` and `open`, `spec cite`, `build start` (refused, no window), `check` by id and by folder (exit 1 on a bare folder); six `POST /mcp` in the engine's log and six lines in `GET /api/mcp/calls`. Then with no engine on another data folder: `projects open` and `spec read` in-process, `build start` refused.

---

## A call that cannot run is refused before the person is asked · 0.3.0 (app/operations.py, app/services/build.py, app/features/build.py)

An agent's `build_start` for an unknown project waited two minutes on a question in the window and only then failed, so the person was asked to allow something that could not happen. An operation may now declare `precheck`, run with the same arguments after they are checked and before consent is asked; `build_start`'s is `build.ready`, which refuses an unknown or missing project, a missing launcher and a build already running, with the same codes `start` gives. `start` still checks all of it again, since the state can change while the person decides. Checked over stdio with the engine on 8271 and a window client open: an unknown project and an unknown step were refused at once and no `consent.asked` was sent.

---

## What agents do, for the window to show · 0.3.0 (app/services/agent_feed.py, app/routers/mcp.py)

form.ext's agent feed, on the live channel instead of a stream of its own: each `tools/call` that reaches `/mcp` is announced as `agents.call` (the agent's name, the tool, its title, the project, whether it only reads and whether it needs approval, and a line to show such as `stdio-check: Last check in formdemo`) and, when it ends, `agents.done` (whether it worked, and the refusal's code when it did not). Arguments and results are not kept or sent: the feed says which tool ran, never what was written. The last 300 are kept for a window that opens late, at `GET /api/mcp/calls`. Calls made in-process by the stdio server or the command line without an engine are not in it, since no window can be watching them. Checked on 8271 with the websocket client: a read tool's call and done, and an approval-gated call followed by its `consent.asked`.

---

## /mcp on the running engine, behind an agent token · 0.3.0 (app/routers/mcp.py, app/services/agent_token.py, app/services/window_key.py)

`POST /mcp` is the same server as the stdio one (`#mcp`), on the running engine, for the stdio server's forwarded calls, the command line's writes and any agent that speaks MCP over HTTP. It is on the window key guard's open list, as in form.ext, because agents never hold the window key; it has its own guard instead: the agent token. The Origin and Host guard still runs first, so a page of another site is refused before the token is read.

The token is separate from the window key on purpose. The window key is made in memory at each start and handed only to the window, and it is what allows the window's routes, including the consent answer; an agent that held it could approve its own calls. The agent token reaches tool calls only, and every approval-gated tool still asks the person. It lives in the data folder as `agent.token` (made with an exclusive create, mode 0600, 43 characters), so the stdio server and the command line read it as the person's own processes, and another user of the same computer, who can reach 127.0.0.1 but not the person's files, cannot. It is kept across starts rather than made per start, because a development engine started by `boot_backend` has no start-up hook of its own, and because any process may make it first (the exclusive create decides who). `FORMANYTHING_AGENT_TOKEN` overrides it for a client. It is sent as `Authorization: Bearer <token>` or `X-Formanything-Agent-Token`, compared in constant time, and a missing or wrong one is 401 `agent_token` with a sentence on where it is.

The rest is form.ext's route: JSON only (415 otherwise), at most 1 MB, a parse error as JSON-RPC's -32700, a notification answered 202 with no body, and the agent's name taken from the `X-Formanything-Agent` header (the stdio server and the command line send it) or from `initialize`'s `clientInfo.name`, remembered under a new `Mcp-Session-Id` for that client's later calls (the last 200 sessions are kept). `GET /mcp` is 405, since the server sends no stream. Checked on 8271: no token, a wrong token, another Origin, the wrong content type, `initialize` with a session id back, `tools/list` (27), a read tool, a notification (202), `GET` (405); over stdio with the engine running, a read tool forwarded (`POST /mcp` in the engine's log), `build_start` refused with no window, then with a websocket client greeting as the window: the call waited, `GET /api/consent/pending` showed it, `allow` through `POST /api/consent/answer` ran it, and a second call answered `deny` came back `declined`.

---

## The MCP server, made from the table · 0.3.0 (app/mcp.py) {#mcp}

`formanything_engine.py mcp` (and so `./formanything mcp`) serves MCP on standard input and output, newline-delimited JSON-RPC 2.0, as form.ext's `mcp.py` does: `initialize` (answering the client's protocol revision when it is one of 2025-11-25, 2025-06-18, 2025-03-26 and 2024-11-05, the four form.ext serves, else the newest), `ping`, `tools/list`, `tools/call`, `resources/list` and `resources/read` (the kit's contract as `formanything://kit/contract`), empty prompt and template lists, and `logging/setLevel`. Batches are answered as batches; notifications get no answer; a line that is not JSON is a parse error. Standard output is kept for the protocol alone: a stray `print` goes to standard error.

Each operation of the table is one tool named `formanything_<operation>`, with the operation's title, its summary as the description (plus a sentence when it needs approval), an input schema from its parameters (types, enums, defaults, ranges, required, no other properties), and annotations: `readOnlyHint` is the table's read-only flag, which the setup lane's `agents` script reads; `destructiveHint` is true for an approval-gated write; `idempotentHint` for reads; `openWorldHint` for the operations that reach the network (`family`, `source_get`). `_meta` carries the operation's name and whether it needs approval, for a client that wants to show it. A call runs through `operations.call` with the client's name as the agent, so approval and argument checks are the table's; a refusal is a tool result with `isError` and the `{"error": {code, message, field}}` body as both text and structured content, and an unknown tool is the protocol's -32602. `--list-tools` prints the list and exits.

With an engine running on the same data folder (found as the command line finds it, looked for again at most every five seconds), every tool call is sent to that engine's `/mcp` instead of running here, so the window sees it, can approve it, and holds the one copy of the state. With none, or with `--local`, the tools run in this process, where no window can be open, so an approval-gated tool is refused. Checked over stdio with no engine (`FORMANYTHING_HOME` of its own): `initialize`, 27 tools with their flags, `formanything_contract` with a clause, an unknown tool, a bad limit, and the resource list.

---

## The person approves in the window · 0.3.0 (app/services/consent.py, app/routers/consent.py, app/routers/live.py) {#consent}

An operation declared with `approval=True` (today `build_start`) runs for an agent only after the person allows it in a FormAnything window; the window's own routes are the person already and never ask. Taken from form.ext's consent service, cut down: form.ext also has a setting for outside agents (ask, allowed, blocked) and an "always" answer that switches it; FormAnything asks every time, and the answers are `allow` and `deny`. A setting can come later without changing the shape.

`ask(op, args, agent)` runs in the thread of the call. With no window open it refuses at once (`no_window`, a sentence that says to open FormAnything), so an agent never waits on a question nobody can see. Otherwise it records the question (an id, the tool's name `formanything_<operation>`, the title and summary, the agent's name as its client gave it, cleaned to 80 printable characters, the project, the arguments with long text cut to 200 characters, and when it expires) and announces it on the live channel as `consent.asked`, then waits up to two minutes. `GET /api/consent/pending` lists what waits and how many windows are open; `POST /api/consent/answer` with `{id, answer}` answers it and is a write, so only the window, holding its key, can allow anything. An answer, or the expiry, is announced as `consent.answered`. Deny is `declined` and silence is `unanswered`, each with a sentence telling the agent not to try again on its own.

A window counts as open when it sends `{"type": "window", "key": <its key>}` on `/api/live` and the key is right; it stops counting when that socket closes, and `consent.windows` announces the count. The window sends that greeting on every connect of its live channel (`frontend/src/shell/live.ts`, `windowHello` in `engine.ts`); seen on 8275, `GET /api/health` counted one window while the built window was open headless. Checked on 8271 with a websocket client in `/tmp` that sends the greeting: the count went to 1 and back to 0, an answer without the key was refused (403), an unknown id is `not_found`, an answer other than allow or deny is `bad_request`.

---

## Build runs the project's own launcher · 0.3.0 (app/services/build.py, app/features/build.py, app/routers/build.py)

`build_start` runs the three commands formcompiler's `contract` build mode calls (contract section 2), in the project's folder, as one job: `./<app> install --lite`, `./<app> install-desktop`, `./<app> desktop build`, or one of them with `steps`. `desktop build` gets no `--config`: the person builds their own bundle, while formcompiler passes its own file in the release pipeline. Every command is a fixed list (the launcher's path and the step's words) started with no shell and no standard input, in its own process group, so nothing a person or agent types reaches a command line and a cancel stops the step's children too. The launcher is the file `<app>` at the root beside `<app>_oc_install` (clause 1.1), preferring the one that matches the project's id, and must be a regular executable file and not a link (clause 2.1); on Windows it is `<app>.bat` through `cmd /d /c`, the one form a batch file runs in. The engine's own `FORMANYTHING_*` variables and its Python environment variables are left out of the step's environment, so the app's install makes its own venv and its engine is not pointed at FormAnything's port or data folder.

The job's output (standard error joined to standard output) is kept as lines: the last 20,000 in memory, all of it in the data folder's `builds/<id>.log`, and sent on the live channel as `build.log` events in batches (every quarter second or 200 lines, each with the index of its first line), with `build.started`, `build.step`, `build.cancelling` and `build.ended`. `build_status` gives the job and its lines from `since`, with `next`, so the command line and an agent follow it by polling and a window that opens late reads the start. One job per project at a time (`build_busy`). `build_cancel` sends the step's process group SIGTERM, then SIGKILL after five seconds (on Windows `taskkill /T /F`), and the later steps are skipped. `build_start` needs the person's approval when an agent calls it (`approval=True`, `#consent`), because it runs the app's own scripts, which install toolchains and packages on this computer; the window's own route is already the person. Checked on 8271 through the routes, on a project made under `/tmp`: no job yet, an unknown step, `install` (78 lines, exit 0 in 14 s, the venv and the window's packages installed), a second start while it ran (`build_busy`), then a full build cancelled two seconds in (the npm step ended by SIGTERM, the two others skipped, no process left).

---

## The project's clean-room papers · 0.3.0 (app/services/spec.py, app/features/spec.py, app/routers/spec.py, app/templates/spec/)

`spec_init` writes `spec/SPEC.md` and `spec/PROVENANCE.md` into the project from the two templates in `app/templates/spec/`, filled with the app's name, id, version and today's date. Each file is made with an exclusive create that does not follow links, so a paper the person already has is never overwritten (it is reported as `kept`), and a `spec` that is a link or a file is refused. The templates take FormBlocks' own spec folder as their pattern, the first app the family specified this way: outcomes with a source id per rule in `SPEC.md`, and in `PROVENANCE.md` the clean-room sentence the registry's `SUBMITTING.md` asks for and one numbered entry per source. They live in the engine, not the kit, because they are FormAnything's way of working and not part of the contract; a frozen engine needs them as data (the setup lane's freeze adds `--collect-data app`).

`spec_cite` appends one entry under the last line, in FormBlocks' shape: `n. **[Sn]** <title>. <address> · <kind>. Read <d Month yyyy>. Established: <text>.`, with `n` one past the highest number already there. Every value is one line (runs of white space become one space) within a length limit; an en or em dash and an emoji or pictograph are refused with the clause they would break (9.8, 9.9, 9.10), since a cited sentence lands in a Markdown file the checker reads. `read` is a real date written `YYYY-MM-DD`, today by default. The append opens the file with `O_APPEND` and without following links, under a lock per project, and refuses a file over 1 MB. `spec_read` gives both texts, whether each exists, and the entries as data (number, source id, date read, what was established). The operation does not judge whether a source is allowed; its summary tells an agent what may be cited, and the owners judge the file at review. Checked on 8271 on a project made under `/tmp`: read before init, cite before init (`no_spec`), init twice (made, then kept), a web source with a title and date, the author's own use, a long dash, 30 February, a missing field, and the read with both entries.

---

## A family app's skill packs from its source · 0.3.0 (app/services/skills.py, app/features/skills.py, app/routers/skills.py)

`skills_list` reads the skill packs from a pulled source, never from the network and never from FormAnything's own packs: the folder is the one `family.json` names for the app (`agents.skills`, kept in the sources index), then `skills`, `.claude/skills` and `.agents/skills`, the first that holds a folder with a `SKILL.md`. Each pack gives its front matter's name and description (folded `>` values joined; at most 1024 characters, the format gate), its file count and its sub-skills from `sub-skills/<name>/SUB-SKILL.md`, the family's pack layout; the release's own skill names from `family.json` are given beside them, so a pack on the tag that the release did not list shows. `skills_read` reads one file of a pack, `SKILL.md` by default, through the same path rules as `source_read`, inside the pack's folder only. Linked folders and linked `SKILL.md` files are not packs. form.ext also reaches FormSkills' released skills through its command line; that is FormSkills' work and not repeated here. Checked on 8271 with formCAD v0.31.0: two packs (driving with 13 sub-skills, harness with 7), a `SKILL.md`, a sub-skill, an unknown pack, a path leaving the pack, and an app whose source is not pulled (`no_source`).

---

## Reading a pulled source · 0.3.0 (app/services/source_read.py, app/features/source.py)

`source_files`, `source_read` and `source_search` are form.ext's three reads of a pulled source, over FormAnything's own path rules: every path goes through `project_files.inside` and `read_text` with the source's folder as the root, so a `..`, an absolute path or a symbolic link anywhere on the way is refused exactly as in a project, and a file is opened with `O_NOFOLLOW`. The walk never enters a linked folder and leaves out `.git`, installs and build output. `files` lists regular files with sizes, narrowed by `under` (a folder) and `glob` (matched against the whole path and the file name), at most `limit` rows (2000 by default) with the total. `read` gives lines `start` to `start + lines - 1` (400 by default, 2000 at most) with the file's line count and whether there is more. `search` finds words (or a Python regular expression with `regex`, case ignored unless `case`), skips files over 1 MB and any with a NUL byte in their first 8 KB, and stops at `limit` matches (60 by default, 500 at most), each with its file, line and the line cut to 300 characters. A query is at most 200 characters. The refusals still say "project" because they are the project rules' own sentences. Checked on 8271 on formCAD v0.31.0: the skills folder, `*.py` (1085 files), five lines of the README, `../../index.json` (refused), a word search, a broken regular expression and a case-exact search with a glob.

---

## A family app's source at its released tag · 0.3.0 (app/services/sources.py, app/features/source.py, app/routers/source.py)

`source_get` brings a public family app's source onto this computer so a person and their agent can read how a real app does a thing, as form.ext's `source` does for host apps. The app must be public in `family.json` and have a release; its repository and tag come from there and nowhere else, so nothing a caller types becomes part of the address. It runs `git clone --depth 1 --single-branch --no-tags --branch <tag> -- https://github.com/<repository>.git <folder>` with a fixed argument list, no shell, no standard input, `GIT_TERMINAL_PROMPT=0` and the caller's own `GIT_*` variables dropped, so a clone never asks for a password and never reads a setting meant for another repository. It clones into a hidden folder first and renames it to `sources/<id>@<tag>` only when it worked, so a half clone never looks like a source. `.git` is then removed (the tag and commit are recorded in `sources/index.json`, the history is not needed to read) and every file and folder loses its write bits: the copy is read only, and the operations that read it never write. A newer release replaces the older folder; the same tag twice fetches nothing. Two pulls of one app at once are refused (`source_busy`). Nothing is ever placed inside a project: the only folder written is the data folder's `sources/`, and `source_remove` deletes only below it, after checking the resolved path is there.

The index remembers each app's names (id, registry name, repository name, launcher), so the reads find a source without the network. Fixed codes: `git_missing`, `source_failed` (with git's last line), `no_source`, `no_release`, `source_busy`. form.ext falls back to an archive download when git is missing; FormAnything does not yet, and says git is needed. Checked on 8271 with formCAD: pulled at v0.31.0 (commit 6d3375d, about 3 s, 80 MB), the same call again (not fetched), the list, removed, removed again (`no_source`), a private app (`not_found`), pulled again.

---

## The family, read from formadaptor's spec · 0.3.0 (app/services/family.py, app/features/family.py, app/routers/family.py)

`family` reads `family.json` from formadaptor's `spec` branch (`https://raw.githubusercontent.com/nodemode-dev/formadaptor/spec/family.json`; `FORMANYTHING_FAMILY_URL` points elsewhere for a check), the file formadaptor builds every hour from formcompiler's registry and GitHub (format `formai-family`, version 1, described by formadaptor's `spec/family.schema.json`). The plan's decision holds: what each app is today is read live, never baked in. A copy is kept in the data folder's `family/family.json` with when it was fetched; a call within ten minutes of the last fetch answers the copy, `refresh` fetches anyway. When the file cannot be reached the answer says so in a plain sentence, with `reachable: false`, and gives the kept copy with its date, or, with no copy, no app at all: the bundled fallback is nothing, so FormAnything never shows a list it made up. A reply over 4 MB or of another format counts as unreachable.

Each public entry becomes a row with the fields a person and an agent need (id, registry name, repository, site, name, kind, summary, licence, state, launcher, `agents` with `mcp` and the skills folder, the newest release with version, tag, date, address and skill names, formadaptor's manifest counts when present, and the GitHub address). A private entry is only counted (`private`), since formadaptor gives nothing but its id. A row is dropped when its repository is not `nodemode-dev/<name>` or its tag has characters a tag does not have, because `source` hands both to git. `family_app` finds one app by its id, registry name, repository name or launcher, case ignored, so `formCAD` and `formcad` both work. Checked with an engine on 8271 against the network: 32 public apps and 5 private, registry 0.25.0; then the kept copy; `formCAD`; an unknown app; an unreachable address with an empty data folder (no app, the sentence) and with a kept copy (the copy, `reachable: false`).

---

## The contract as data · 0.3.0 (app/services/contract.py, app/features/contract.py, app/routers/contract.py)

The window bundled `kit/CONTRACT.md` and parsed it in the browser (`frontend/src/shell/contract.ts`), so the clauses it showed were the ones of the build, not of the kit beside the engine, and agents had no way to read them as data. `contract` (`GET /api/contract`, `cli contract`, the MCP tool) answers the same shape the window's parser makes (sections with `number`, `title` and `clauses`; each clause with `number`, `section`, `level`, `tool`, `review` and `text`, Markdown bold and code marks removed, continuation lines joined) plus the title, the version from the first heading, the `###` group a clause sits under (the agents section has four) and counts. The rules are the window's two patterns, so the two agree clause for clause. The parse is kept until the file's time or size changes. `clause` answers one clause with its section's title, or `not_found`. Checked with curl on 8271: 12 sections and 104 clauses, the same as the `- **n.n**` lines in the file, clause 6.4, and an unknown clause.

---

## The command line is made from the table · 0.3.0 (app/cli.py)

Every operation with command words becomes a command: one word (`check`, `family`) or a group and an action (`projects list`, `source read`), by default the operation's name split at its first underscore, or the words the table gives. Each parameter becomes a positional argument or a `--flag` by its declaration, typed (integers parsed, objects read as JSON, booleans as switches); a `local_path` parameter is made absolute against the caller's folder before it is sent, and `cli_default` fills what a person would otherwise type (`projects new` makes the app in the current folder). The 0.2.0 commands keep their words and options; `check <target>` keeps its rule through the operation's `resolve` hook, and its last report is `last-check <id>`.

How a call runs: an operation that only reads and has a GET route goes to a running engine with the same data folder over HTTP, as before. Anything else runs in this process through `operations.call` with the agent name `the formanything command line`, so an operation that needs approval meets the same consent as an agent (`#consent`); with no window in this process it is refused. 0.2.0 ran the engine's ASGI app in-process with a scope flag; calling the table directly does the same work without building a request, so the flag is no longer used by the command line. A write that ran in-process while an engine runs is still followed by the nudge. Every answer is JSON; the exit code is 1 for a refusal or an answer whose `ok` is false (a failing check), 2 for a usage error and 3 for an engine that stopped answering. Checked from `/tmp` with an engine on 8271: the help, `projects list --limit 1` over HTTP, `check` by id and by folder (exit 1 on a bare folder), a missing folder, `last-check`, a file path leaving the project, `projects new`, `forget`, `open` with a relative path, `--local projects show`, and a missing name (exit 2).

---

## Check comes from the table · 0.3.0 (app/features/check.py, app/routers/check.py, app/op_routes.py)

`check` (`POST /api/projects/{id}/check`, which emits `project.checked` as before) and `check_last` (`GET` on the same path) are declared in the table. A third, `check_folder`, checks any absolute folder without adding it to the list or keeping a report; it has no route, so the window does not see it, but the command line's `check <folder>` and agents use it. The command line's rule that a target that is not a listed id is a folder is now the operation's `resolve` hook, so the command line has no operation of its own. `op_routes` reads a write's body only when the operation has a parameter there, so a check posted with any body or none answers as in 0.2.0. Checked with curl on 8271: the last check before and after a check, a check posted with a body that is not JSON (it ran), and an unknown id.

---

## The tree and file routes come from the table · 0.3.0 (app/features/project_files.py, app/routers/project_files.py)

`projects_tree` and `projects_file` are the Project pane's two reads, unchanged in path and answer. `projects_file` hands its path to `project_files.read_text` unchecked, so a missing path is still that service's `invalid_path` and not the table's generic `bad_request`. Checked with curl on 8271: no path, `../x` and `README.md` of a project made under `/tmp`.

---

## The projects routes come from the table · 0.3.0 (app/features/projects.py, app/routers/projects.py)

`projects_list`, `projects_new`, `projects_open`, `projects_show` and `projects_forget` are the five 0.2.0 routes, declared in the table with the same paths and methods; the router is now `router_for("projects")`. The answers are the same objects (`{"projects"}`, the create result, `{"project"}`, the forget result), and so are the refusals: `new` and `open` pass their values to the service unchecked, and `limit` keeps its wording. The path parameter is now named `id` in the table instead of `pid`; the address is unchanged. Checked with curl on 8271: `limit=abc`, `limit=0` and an empty limit, an unknown id, open with an empty body and with a list, new with a port given as text (kept, as before) and a show of the new project.

---

## One operations table · 0.3.0 (app/operations.py, app/op_routes.py, app/features/) {#operations}

Every engine operation is declared once, as an `Op` in `app/operations.py`'s table: its name (`projects_list`), title, summary, typed parameters (`Param`: string, integer, boolean or object, with required, enum, range, and for the command line whether it is positional, its flag and whether it is a path to make absolute), whether it only reads, whether it needs the person's approval, whether it reaches the network, and its route. The routes, the command line and the MCP server are all made from that table, as form.ext makes its command line and MCP tools from its `OPS` list; form.ext's routes are written by hand beside it, FormAnything's are made from it too, so a parameter cannot mean one thing on a route and another in a tool.

A feature declares its operations in `app/features/<feature>.py` with `register(feature, ...)`; `operations.load()` imports every module it finds there, so a feature registers itself and nothing in the core lists them, the same rule as the routers. A feature that fails to import is logged and reported, and the rest load. `op_routes.router_for(feature)` gives an `APIRouter` with one route per operation of that feature, so a router file is two lines and the scanned router names stay one per feature. A route reads a GET's or DELETE's parameters from the query and a write's from a JSON body read by hand (at most 64 KB, one object, the same `bad_request` refusals as 0.2.0), takes path parameters over the body, checks the values against the table, runs the operation in the thread pool, and answers its result or `{"error": {"code", "message", "field"}}`.

`arguments` checks each value by its type (text from a query or the command line is parsed: an integer must be digits, then in range, and the refusal reads `limit is a whole number from 1 to 1000`, the 0.2.0 wording), drops names the table does not know and treats an empty query value as absent. An operation with `checks=False` hands its values to the service unchanged, for the two whose services already check every field with their own codes (`projects_new`, `projects_open`), so their refusals are those of 0.2.0. `call(name, args, agent)` is the one way an agent runs an operation: when `agent` is given and the operation needs approval it asks the person first (`#consent`).

---

## Chat on claude -p · 0.3.0 (app/services/chat.py, app/routers/chat.py, app/services/terminal.py)

The dock's Chat tab is Claude Code in print mode with stream-JSON in and out, as form.ext runs it (clause 12): `claude -p --input-format stream-json --output-format stream-json --verbose --include-partial-messages --permission-prompt-tool stdio --permission-mode <mode>`, the same appended system prompt and the same 0600 MCP config file as a tab, with a token of its own (held under the id `chat`, so `terminal.tab_of` now answers for any token still issued rather than only for open terminal sessions; every holder revokes its own on close, which is what bounds a token's life). Modes are `ask` (the program's `manual`), `auto-edits` (`acceptEdits`) and `plan`.

The engine turns the program's lines into the module's events: `block` and `delta` for streamed text and thinking (whole blocks when a message was not streamed), `tool` and `tool_result`, `permission` when the program asks to use a tool (the person answers in the window through `POST /api/chat/permission`; plan mode and questions are refused with a reason the program reads), `result` at the end of every turn with a `meta` of time and cost, also after `stop`, `notice` when the program ends, `reset` when a fresh start or another project clears the conversation, and `state` on every change, with the session id from the program's own init line. The conversation (the last 3000 events) is kept, and `WS /api/chat/stream` replays it from the start after the window key hello, then sends `state`.

Routes, each behind the window key: `GET /api/chat/status?project=` (`installed`, `version`, `signedIn`, `install`, `running`, `state`, `session`, `mode`, `modes`, `folder`, `formmcp`), `POST /api/chat/start` (`mode`, `fresh`, `project`), `/send`, `/stop`, `/permission`. Sending with nothing running is `not_running`, sending while a turn runs is `busy`.

Checked on 8273 with this machine's Claude Code, which is not signed in: status answered; send before start was `not_running`; start and send were taken; the stream replayed the user line, then gave the session id, a text block "Not logged in", the failed `result` with the sign-in hint and `ready`; stop removed the config file.

---

## Codex, Cursor and Antigravity tabs · 0.3.0 (app/services/agent_programs.py, app/routers/agents.py)

`POST /api/agents/tab` (`kind` one of `codex`, `cursor`, `antigravity`; `cols`, `rows`, `project`) starts that program in a tab (clause 4 for the further kinds of module 2.2.0). Codex and Cursor run in the project's folder and read their MCP servers from the project's own config, so the tab's `FORMANYTHING_TAB_TOKEN`, `FORMANYTHING_URL` and `FORMANYTHING_MCP_URL` go into the program's environment, where the `formanything mcp` server those configs start inherits them; never onto its command line (clause 11).

Antigravity reads its servers from `.agents/mcp_config.json` in its working folder, so, as form.ext does, its tab runs in `agent-tabs/antigravity` in the data folder and the tab's `formanything_tab` entry (and `formmcp` when installed) is written there, mode 0600, through a temporary file and a rename that keep every other entry; the entry is taken out when the tab closes, only while it still carries that tab's token. A project's own folder never receives a token this way. The cost is that an Antigravity tab does not start in the project's folder; the tab's tooltip shows where it is. Its program environment gets the addresses but no token, since the file has it.

A program that is not found is `not_installed` with the finder's sentence; a servers file the engine cannot read is left alone and the tab refused with `start_failed`. Checked on 8273 with two stand-in programs under `/tmp` given through the override variables: Codex saw the token set and the MCP address in its environment and ran in the home folder; Antigravity saw no token in its environment, ran in its own folder, and its file was `-rw-------` holding `formanything_tab`, emptied of that entry when the tab closed; Cursor, absent here, was refused with its install line.

---

## A Claude Code tab with FormAnything's tools connected · 0.3.0 (app/services/claude_code.py, app/routers/claude.py)

`POST /api/claude/tab` (`cols`, `rows`, `project`, `prompt`, `resume`) starts the person's own `claude` in a terminal tab in the project's folder (clause 4). A live Claude Code tab in the same folder is reused and the prompt typed into it, unless `resume` is given, which always makes a new tab titled "Claude Code (from Chat)". A program that is missing or does not start is refused with `not_installed` and the finder's sentence.

The tab is connected the way form.ext connects its own: an MCP config file passed with `--mcp-config`, holding `formanything_tab` (the launcher's `mcp` command, or the frozen engine's own `mcp`, with `FORMANYTHING_URL`, `FORMANYTHING_MCP_URL` and the tab's `FORMANYTHING_TAB_TOKEN` in that server's environment) and `formmcp` when it is installed (`FORMMCP_BIN`, the PATH or the usual folders). The entry is named `formanything_tab`, as the dock contract names a tab's server `[app]_tab`, so it never shadows a project's own `formanything` entry that has no token. The file is written in `AgentTokens/` in the data folder (folder 0700, file 0600, created exclusively) and deleted when the tab closes, when the token is also revoked (clause 11). The token is never on a command line and never in Claude Code's own environment; only the MCP server it starts from that file sees it. The prompt may be an argument, as the clause allows. The system prompt appended says where the tab is and what the two servers are for.

Checked on 8273: a tab opened in the home folder; the file was `-rw-------` in a `drwx------` folder; the token was in no process's command line or environment (searched in `/proc`); a second open with a prompt returned the same tab; closing it removed the file.

---

## The agent programs' status route · 0.3.0 (app/routers/agents.py)

`GET /api/agents/status` (window key only, like every dock route) answers `{contract, programs}`: the dock contract version this engine implements (clause 16), and the four programs as `agent_programs.status` gives them (clause 10). `?fresh=true` asks every program again. Checked on 8273: refused without the key; with it, Claude Code 2.1.332 found and not signed in on this machine, Codex, Cursor and Antigravity missing with their install lines, in 0.28 s the first time.

---

## Finding the four agent programs · 0.3.0 (app/services/agent_programs.py)

Claude Code (`claude`), Codex (`codex`), Cursor (`cursor-agent`) and Antigravity (`agy`) are found the way form.ext's shared finder finds them, cut to what this engine needs: the development override `FORMANYTHING_<KIND>_BIN`, the engine's PATH, the usual install folders (npm prefixes, `~/.local/bin`, version-manager folders, each program's own home folders, the system folders), then the person's own login shell PATH, asked once and kept, because an engine started from the desktop gets the system's short PATH. A found program is asked `--version` through the person's login shell, in the environment a tab would get, and the answer is kept per file (path, time and size) so the status stays cheap enough for every open of the dock (clause 10); a program that does not start is asked again after a minute.

`status()` answers `{claude, codex, cursor, antigravity}`, each `{installed, version, install, signedIn, label}` and `note` when the program was found but does not start. `installed` is true only when it runs. `install` is the paste-able command line, never a sentence. `signedIn` comes from `claude auth status` for Claude Code and is null for the other three, which have no cheap way to say. The whole answer is kept for a minute; `fresh` asks again. `child_env` and `start_argv` are the one environment and the one way every agent start uses: the program's folder first on PATH, `CLAUDE*` names other than the four Claude Code reads left out, a frozen engine's library path put back, and on macOS and Linux the program started by `exec` through the login shell.

---

## The terminal routes, every one behind the window key · 0.3.0 (app/routers/terminal.py)

`GET /api/terminal` lists the tabs (`terminals`, oldest first, with `contract`, the dock contract version, and `pty`, whether tabs can open here); `POST /api/terminal` opens a shell (`cols`, `rows`, `title`, `project`); `POST /api/terminal/{id}/resize` and `/restart`; `DELETE /api/terminal/{id}` closes, and answers ok for an id already gone. The write guard in `main.py` lets reads through without the key, but a terminal list or a status is the person's too (clause 1), so every route here, reads included, has the `window` dependency, which accepts only the window key (or an in-process call). A tab token sent in its place is refused like any other wrong key.

`WS /api/terminal/{id}/stream` takes the window key as its first message (`window_key.admit`, the same hello as `/api/live`), then sends the scrollback as one text frame, even when it is empty, so the window always hears something on attach (clause 7), then `{"type":"exit"}` as a binary frame if the program has ended, then the live output. Output is always a text frame and control is always binary, so nothing a program prints can pass for a control message. The window sends `{"type":"input","data"}` and `{"type":"resize","cols","rows"}`; anything else is ignored. Several sockets may attach to one tab, each with its own replay; at most 24 sockets are open at once (close code 4429), a refused key closes with 4403 and an unknown tab with 4404.

Checked on 8273 with curl and a websocket client: the list without the key is refused and with it answers; a shell opened in the home folder; `echo hello` typed through the socket came back after the prompt; a wrong key closed the socket with 4403; restart kept the id; a resize of 5 by 9999 was clamped and answered ok; close twice answered ok both times; an unknown id and an unknown project were refused with `no_terminal` and `folder_missing`.

---

## The dock's terminals: sessions, scrollback and tab tokens · 0.3.0 (app/services/terminal.py)

The engine owns every terminal tab (dock contract clauses 3 to 9): a `Session` holds the program on a pseudo-terminal, its working folder, its kind (`shell`, `claude`, `codex`, `cursor`, `antigravity`), the last 256 K characters of output and the set of attached readers. One reader thread per program reads the output, keeps it and hands it to each reader's queue on the event loop; a reader whose queue holds 4000 pieces misses the next ones, so a slow window never stops a program. A restart keeps the id, raises the session's generation so the old reader thread goes quiet, clears the scrollback, sends a terminal reset to attached readers and starts the program again; close kills it, runs the tab's own clean-up and is safe to repeat. Sizes are clamped (10 to 500 columns, 4 to 200 rows) rather than refused.

A tab is opened in a project's folder by the project's id (`projects.folder`), or in the person's home folder when no project is open. The child's environment is the engine's without its own secrets: every `FORMANYTHING_*` name holding KEY, TOKEN, SECRET or PASSWORD and the window key's stdout switch are dropped, and `FORMANYTHING_URL` and `FORMANYTHING_TERMINAL` are set. Agent tabs get a token made for the tab (`issue_token`), kept with the tab's id and dropped when the tab closes; `tab_of(value)` answers which open tab a token belongs to, compared in constant time, and is the one thing the `/mcp` route needs from this file. No route of the dock accepts a tab token: they take the window key only.

Refusals carry fixed codes (`Refusal`, with `REFUSALS` giving the status): `no_terminal`, `folder_missing`, `not_installed`, `not_running`, `busy`, `start_failed`, `no_pty`, `no_question`, `bad_request`, so the window's adapter reads a code, never English (clause 13). They live here, not in `errors.py`, because that file is outside the dock's lane; the body has the same `{error: {code, message, field}}` shape. When neither PTY package can be imported the module still loads and `available()` is false, so the window offers no terminal tabs (clause 14). `DOCK_CONTRACT` is the module version the engine implements (clause 16).

---

## Pseudo-terminals for the dock · 0.3.0 (requirements.txt)

The dock's terminal tabs are programs the engine runs on a pseudo-terminal: `ptyprocess` 0.7.0 (ISC) on macOS and Linux and `pywinpty` 3.0.5 (MIT, ConPTY) on Windows, each behind its platform marker, the pins form.ext carries for the same tabs. Installed here into a venv under `/tmp` with `pip install -r requirements.txt`.

---

## Each value goes to the kit's tool joined to its option · 0.2.0 (app/services/projects.py)

`projects new` passed the name, summary and other values as separate arguments after their options, so a value that began with a dash (`--json`, `--family-ids=...`) was read by the tool's parser as an option. Nothing could run or be written outside the chosen folder (the list is fixed, there is no shell, the id is checked before the path is made), but the person got the parser's message instead of the rule they broke. Each value is now written `--name=<value>`, so the tool always reads it as the value. Checked with curl on 8269: a name `--json` is refused by the tool's name rule, a summary `--family-ids=/etc/passwd` is kept as text, an id `../evil` and a relative folder are refused before the tool runs.

---

## The engine keeps each project's last check · 0.2.0 (app/services/projects.py, app/routers/check.py)

A check's report lived only in the window's memory, so after a reload every clause read "not checked". `projects.check` now writes the report, with the folder and the time, to `checks/<id>.json` in the data folder (a temporary file, then a rename), and `GET /api/projects/{id}/check` gives `{id, checked_at, report}`, with `report` null when there is none or when it was made for another folder under the same id. It is a read, so it needs no window key; the command line's check writes it too, since it calls the same service. Checked with curl on 8269: null before a check, the report after one, `not_found` for an unknown id.

---

## A project's identity is read without following links · 0.2.0 (app/services/projects.py)

`identity` read `src-tauri/tauri.conf.json`, `apps/*.json` and `frontend/package.json` through whatever links the folder held, so a folder whose `src-tauri` pointed elsewhere took its name and version from another app. It now reads each through `_read_inside`, which gives nothing when any part of the path below the project is a symbolic link or the file is over 1 MB, the same rule the file route keeps. A folder whose `tauri.conf.json` is only reachable through a link is therefore `not_a_project`. Checked with curl on 8269: a folder whose `src-tauri` was a link to a real app's was refused, and the real app opened.

---

## A made folder that is not an app is named and left · 0.2.0 (app/services/projects.py)

When the kit's `new` succeeds but the folder it made has no `src-tauri/tauri.conf.json` (the template in this checkout has no such file yet while the kit lane writes it), the engine does not record it, and it does not delete it either, since nothing in the engine deletes a person's files. The refusal now says both: the folder was made, it was not added, it is left as it is, with `field: "folder"`. Checked with curl on 8269 against the template as it stands: `tool_failed` with that sentence, and the folder remained under `/tmp/fa-work`.

---

## The Host and Origin refusal carries the error shape too · 0.2.0 (app/services/origin.py)

As for the key guard (next entry): the guard's HTTP 403 keeps `detail` and adds `error` with the fixed code `origin`. A refused websocket is still closed with 4403 before it is accepted, which has no body. Checked with curl on 8269: an Origin of another site and a Host of another name each answered both fields; the window's own origin on 6269 answered 200.

---

## The key guard's refusal carries the error shape too · 0.2.0 (app/services/window_key.py, app/services/errors.py)

A write without the window key is refused before any router runs, so the projects routes' callers met two shapes: `{"error": {...}}` from the routes and `{"detail"}` from the guard. The guard's 403 now carries both, `detail` as before (the 0.1.0 window reads it) and `error` with the fixed code `window_key`, so a caller can branch on `error.code` for every refusal. `window_key` and `origin` join `errors.STATUS` at 403, so the list of codes stays the one list. Checked with curl on 8269: `DELETE /api/projects/proj` without a key answered both fields.

---

## Recent projects are the list with a limit · 0.2.0 (app/services/projects.py, app/routers/projects.py, app/cli.py)

The plan names `recent` beside `list`. The list is already sorted by `opened_at`, newest first, so recent is `GET /api/projects?limit=N` (1 to 1000) and `cli projects list --limit N`, not a second route or a second record. The limit is parsed by hand so a bad one is the fixed `bad_request` with `field: "limit"`, not FastAPI's own 422 shape. Checked with curl on 8269 (`-1`, `abc`, `0` refused; `1` and none answered) and the command line over HTTP and with `--local`.

---

## A running window hears about the command line's writes · 0.2.0 (app/services/projects.py, app/cli.py)

The command line writes the list in its own process (`#cli`), so the running engine emitted nothing and an open window showed the old list until it asked again. The engine now remembers the stamp (modification time and size) of `projects.json` as of its own last write or read; when `listing()` finds a different stamp, the file was changed by someone else, and it emits `projects.changed` with action `outside` and no id. After a write that succeeded in-process, the command line makes one `GET /api/projects` to a running engine with the same data folder, which is what makes the engine look. The first listing after a start only records the stamp. Nothing new is written or opened for this: the nudge is a read, so it needs no key. Checked with a websocket on `/api/live` while `cli projects forget` and `cli projects open` ran from `/tmp`: two `projects.changed` events with action `outside` arrived.

---

## The command line reads a project too · 0.2.0 (app/cli.py)

`projects show <id>`, `projects tree <id>` and `projects file <id> <path>` call the three read routes, so an agent in a terminal sees what the window's Project pane sees, with the same refusals (a path outside the project, a symbolic link, a file that is not text). They are reads, so they go to a running engine over HTTP when there is one and run in-process otherwise. Checked through `./formanything cli` from `/tmp`: show, tree, a Markdown file, `../x` (over HTTP, the engine's log shows the 400) and a link with `--local`.

---

## A licence default for new apps · 0.2.0 (app/services/licences.py, app/services/settings.py, app/services/projects.py)

The settings entry of 0.1.0 left the licence default for new apps to `projects new`; it lands now. `licences.py` is the one list of licences a new app may take (the checker's clause 8.1 list, in SPDX form), the default `Apache-2.0` and the review sentence for any other choice, so settings and projects read the same list without importing each other. Settings gain `licence`, `Apache-2.0` unless a person changes it, refused (400) when it is not on the list. `create` uses the body's `licence`, then the setting, then the default. Checked with curl on 8269: a licence off the list refused, `MIT` stored and used by `validate_new` in-process, then put back.

---

## The self-check covers the command line and the kit's Python · 0.2.0 (formanything_engine.py)

`--selfcheck` now imports `app.cli` and reports `cli: true`; a command line that fails to import fails the check (exit 1), since the freeze step must not ship a sidecar whose `formanything cli` is broken. It also reports `kit_python`, the interpreter `new` and `check` would start (`kit_tool.python()`), or `missing: ...`. A frozen engine carries no Python of its own, so this is the one place a packaged app says whether its checker can run; it is reported, not a failure, because the window and the engine work without it. Checked with `--selfcheck` from source: seven routers, `cli: true`, the venv's Python, exit 0.

---

## The command line · 0.2.0 (app/cli.py) {#cli}

`app.cli` is form.ext's command line cut down to Phase 3's first operations, so the window and the command line call one engine: `projects list`, `projects new <name> --id ID [--folder DIR] [--identifier] [--kind] [--summary] [--licence] [--window-port] [--engine-port]`, `projects open <path>`, `projects forget <id>` and `check <id-or-path>`. Each one is a call to the engine's own route, and every answer is the route's JSON on standard output, refusals included (`{"error": {"code", "message", "field"}}`). Exit 0 is done, 1 a refusal or a check that fails, 2 a usage error, 3 an engine that stopped answering.

How it reaches the engine, as form.ext's does: it looks for a running engine at the port in the data folder's `engine.port`, then at `FORMANYTHING_PORT` or 8269, and uses one only when `/api/health` says `formanything` and names the same data folder, so a second copy with another `FORMANYTHING_HOME` is never touched. Reads go to that engine over HTTP. When none runs, or with `--local`, the call runs inside this process: `app.main`'s ASGI app is called directly with the scope flag `formanything.inprocess`, which the key guard admits and a network request cannot set (the window key entry below). That flag is the command line's access for writes, as in form.ext. form.ext sends a write to a running engine through its `/mcp` route, which is open to the key guard and carries its own Host, Origin and consent checks; FormAnything has no `/mcp` until Phase 5, so for now a write always runs in-process, against the same data folder and under the same `projects.lock` as the engine (`#projects`). The running engine reads the list from disk on every call, and the command line nudges it after a write (see the entry above on the command line's writes), so its window hears of the change.

Paths are made absolute before they are sent, against `FORMANYTHING_CALLER_DIR` (the folder the person ran the launcher from; the launcher changes to the repository first) or the current folder. `new` makes `<folder>/<id>` and defaults the folder to that same caller folder. `check` with a listed id calls the check route; anything else is taken as a folder and checked directly by the same service code, without adding it to the list. Checked from `backend/` with `formanything_engine.py cli`: list over HTTP with the engine on 8269 (the access log shows the GET), list with another data folder (in-process, the engine was only probed), open with a relative path, open through a symbolic link (refused), check by id and by folder (exit 1 on a failing report), check of a missing folder, forget twice and the bare command (usage, exit 2).

---

## `new` passes the kit's own refusal through · 0.2.0 (app/services/projects.py)

With `--json`, the kit's `formapp.py new` prints a refusal as `{"error": "..."}` on standard output and exits 1, with nothing on standard error, so `create` answered only "stopped with exit code 1". It now answers the tool's own sentence as `tool_failed`. The kit, not the engine, owns the rules for a new app's name and id (its name is one word, such as `FormDemo`; its id is lower-case letters and digits), so the engine does not repeat them: a refusal reads the same from the window, the command line and the tool run by hand. The tool also accepts an empty destination folder, so `create` refuses only a destination that is a link, a file or a folder with something in it.

---

## The check route · 0.2.0 (app/routers/check.py)

`POST /api/projects/{id}/check` runs the kit's checker on the project's folder (`projects.check`) in the thread pool and answers the report exactly as `formapp.py validate --json` printed it (`kit/schema/contract-report.schema.json`), status 200 whether the app passes or not, since a failing report is an answer, not an error. It is a POST because it starts work, so it needs the window key like every write. It emits `project.checked` with the id, `ok` and the counts, so a second window sees the result. Checked with curl on 8269: without a key (403), on a bare folder under `/tmp` (27 MUST failed), on this repository (the same counts as running the tool by hand) and on an unknown id.

---

## Tree and file routes · 0.2.0 (app/routers/project_files.py)

`GET /api/projects/{id}/tree` and `GET /api/projects/{id}/file?path=` are the read-only viewer's two calls, a router of their own beside `projects` so the Project pane's reads are one module. Both find the project's folder through the list (`folder_missing` when it is gone) and answer `project_files.tree` and `read_text` unchanged. They are reads, so no key; the Host and Origin guard still keeps other sites out. Checked with curl on 8269 on a folder under `/tmp`: the tree without `node_modules` and with the link shown as `link`, a Markdown file, the link (`symbolic_link`), `../../etc/passwd` and `/etc/passwd` (`outside_project`), a binary file (`not_text`, 415), no path and an unknown id.

---

## Projects routes · 0.2.0 (app/routers/projects.py)

`GET /api/projects` answers `{"projects": [...]}` (`#projects`). `POST /api/projects/new` takes `{name, id, folder, identifier?, kind?, summary?, licence?, window_port?, engine_port?}` and answers `{"project", "files", "note"}`, `files` as the kit's tool printed it. `POST /api/projects/open` takes `{path}` and answers `{"project"}`. `GET /api/projects/{id}` answers one row, and `DELETE /api/projects/{id}` forgets it and answers `{"forgotten", "files_deleted": 0}`. Every refusal is `{"error": {"code", "message", "field"}}` with the status from `errors.STATUS`.

The body is read by hand (at most 64 KB, one JSON object) instead of by a FastAPI model, so a malformed body is the fixed `bad_request` rather than FastAPI's own 422 shape. The two routes that run the kit or touch the disk run the service in the thread pool, so a slow `new` never holds the server's loop. The writes need the window key through the guard in `main.py`; the router adds nothing for that. Checked with curl on 8269: no key (403), open, a folder that is not an app (422), a body that is not JSON, a symbolic link, a taken id (409), the same port twice, get, forget without a key and an unknown id (404).

---

## A project's files, read only · 0.2.0 (app/services/project_files.py)

`tree(root)` walks the project without following links and answers `{"entries": [{"path", "type", "size"}], "truncated"}` sorted by path. `type` is `dir`, `file` or `link`: a symbolic link is shown as what it is and never entered or sized, so a link to `/` cannot pull the whole disk into the list. `node_modules`, `venv`, `.venv`, `dist`, `target`, `.git` and `__pycache__` are left out by name at any depth. The walk stops at 5000 entries or 16 levels and says `truncated`, so a huge folder answers quickly.

`read_text(root, path)` is form.ext's `clean_rel` and `safe_join` with the fixed codes: a path that is empty or longer than 400 characters is `invalid_path`; an absolute path, a drive letter or a `..` part is `outside_project`; any part that is a symbolic link is `symbolic_link`; and the resolved path must still be inside the resolved root. The file is then opened with `O_NOFOLLOW`, so a link put in place after the check is still not followed, and must be a regular file. Text only: a NUL byte in the first 8 KB or bytes that are not UTF-8 are `not_text`. At most 1 MB is returned; a longer file answers its first 1 MB (cut back to a whole character) with `truncated: true`.

---

## The projects list · 0.2.0 (app/services/projects.py) {#projects}

The engine keeps the projects a person works on in `projects.json` in the data folder (`{"format": "formanything-projects", "format_version": 1, "projects": [...]}`). Unlike form.ext's workspace, FormAnything never keeps a project inside its data folder: every project is a folder the person chose, and the list only remembers it. Each row holds `id`, `name`, `path`, `version`, `licence`, `kind` and `opened_at` (UTC, seconds). Listing sorts by `opened_at`, newest first, which is the plan's "recent", and re-reads each folder's identity so a version bumped in the folder shows at once; `exists` is false when the folder or its `src-tauri/tauri.conf.json` is gone, and such a row stays until it is forgotten.

Identity comes from the folder, never from what a caller says: name and version from `src-tauri/tauri.conf.json` (`productName`, `version`); the id from `catalog.id` in `apps/<app>.json`, then `apps/products-row.json`, then the one `<app>_oc_install` at the root (contract clause 1.1), then `mainBinaryName`; the licence from `bundle.license`, `frontend/package.json`, then the catalog; the kind from the catalog. A folder without a readable `tauri.conf.json` is `not_a_project`.

`open_folder` takes an absolute path (the command line makes a relative one absolute before it sends it), refuses a symbolic link (`symbolic_link`; open the real folder), resolves it and records it; opening the same folder again refreshes it. An id held by another path is `id_taken`. `forget` removes the row and nothing else: it never deletes or moves a file, and says so (`files_deleted: 0`).

`create` checks every field first (fixed codes per field: `invalid_name`, `invalid_id` with the catalog's `^[a-z][a-z0-9-]{1,31}$`, `invalid_folder` for a folder that is not absolute or not there, `invalid_identifier` reverse-domain, `invalid_kind` with the catalog's pattern, `invalid_summary`, `invalid_licence`, `invalid_port` 1024 to 65535 and the two ports different), refuses an id already listed (`id_taken`) and a destination `<folder>/<id>` that exists (`folder_exists`), then runs the kit's `formapp.py new <folder>/<id> --id --name [...] --json` through `kit_tool` and records the folder it reports. The licence defaults to Apache-2.0; the licences offered are the ones the kit's checker recognises (clause 8.1) in SPDX form, and any but Apache-2.0 answers a plain `note` that the owners weigh it at review, as the plan asks.

`check` runs `formapp.py validate <folder> --json` the same way and returns the report unchanged (`kit/schema/contract-report.schema.json`); exit 1 is a report that fails, not an error, and anything else without a report is `tool_failed`.

The engine and an in-process command line may write the list at the same time, so writes take `projects.lock` in the data folder by exclusive create (waiting up to 5 s; a lock older than 30 s is a leftover and is removed) and replace the file by one rename. Every change emits `projects.changed` with the action and id for the live stream.

---

## Running the kit's tool · 0.2.0 (app/services/kit_tool.py)

`new` and `check` are the kit's own `formapp.py`, so the engine never carries a second copy of the template filler or the checker. `run(args)` starts it as `<python> -I <kit>/tools/formapp.py <args>` with a fixed argument list, `shell=False`, no standard input, a 300 s limit and output capped at 8 MB; every value a person typed is one list item, never part of a command string. `-I` and an environment without `PYTHON*` variables keep the tool from loading anything from the project folder or the caller's paths. Python is the engine's own in a source run; a frozen engine has no interpreter of its own, so it takes `FORMANYTHING_PYTHON` or `python3` on the path (the kit is standard library only, so any 3.12 works). It answers the exit code, the JSON object the tool printed (or none) and its standard error; `last_line` takes the tool's last error line for a message. A missing kit, a missing Python and a timeout are the fixed codes `kit_missing`, `python_missing` and `tool_timeout`.

---

## Errors with a fixed code · 0.2.0 (app/services/errors.py)

The operations of Phase 3 answer a refusal as `{"error": {"code", "message", "field"}}`, so the window, the command line and later the MCP server branch on `code` and point at `field` instead of parsing prose. `OpError` carries the three; `STATUS` is the one list of codes and the HTTP status each maps to, and a code outside it becomes `bad_request`, so a typo never invents a code. `answer` turns one into a response. The routers catch it themselves rather than through a handler in `main.py`, because a feature never edits the core; the 0.1.0 routes keep their `{"detail"}` answers, and the key guard's 403 is unchanged.

---

## Ports move to 6269, 6270 and 8269 · 0.2.0 (app/services/origin.py, formanything_engine.py, boot_backend, boot_backend.bat)

The owner chose new ports on 26 November 2026: the window on 6269, its preview on 6270, the engine on 8269. `ORIGINS` names the window and preview at both `localhost` and `127.0.0.1`, and the engine's default port is 8269 in the sidecar entry and both boot scripts; `FORMANYTHING_PORT` still moves it. The older entries below state the new numbers in place, except two that record history: the move to the 5660 block (what was decided then) and the `lsof` check on the 127.0.0.1 bind (the port that was read then).

---

## The documents say what the Origin guard does · 0.1.0 (README.md, SECURITY.md)

The README said the engine "refuses any Host or Origin but the window's own". `origin_ok` refuses a Host that is not `localhost`, `127.0.0.1` or `::1`, and an Origin that is neither one of `ORIGINS` nor the engine's own address, but it lets a request with no Origin header through, since the command line, curl and agents send none (see `#origin`). The README's Local only line and SECURITY.md's engine item now say exactly that, and that such a request still meets the window key for every write. No code changed.

---

## The engine lock is created exclusively · 0.1.0 (app/services/startup.py)

`claim` used to read `engine.lock`, judge it, then write a side file and rename it over the lock, so two engines starting together could both read "free" and both rename: each believed it held the folder. Now the lock is made with `os.open(..., O_CREAT | O_EXCL)`, which only one process can win, and the record is written into it in one `os.write`. When the create fails the lock is read and judged as before (`holder`): busy exits 2, a leftover engine is ended, and a lock whose process is gone (or a reused pid) is stale. A stale lock is moved aside under a name of this process and its text compared with what was judged; if another engine replaced it in between, its lock is put back with the same exclusive create, so one engine's fresh lock is never removed by another. A lock that cannot be parsed and is younger than `SLACK` is a lock still being written and is waited on, not cleared. The loop is bounded (`END_WAIT / STEP` tries) and then exits 2 with a plain message. Checked by starting two engines at once on one fresh data folder five times: each time exactly one ran and the other exited 2 with "already running". A lock naming a dead pid was cleared and the new engine started.

---

## The engine listens on 127.0.0.1 only · 0.1.0 (formanything_engine.py, boot_backend, boot_backend.bat)

`FORMANYTHING_HOST` is gone. It let the engine listen on another address, and there the Host guard (`#origin`) proves nothing, since any caller can send `Host: 127.0.0.1`; in a source run `POST /api/window/key` hands the key to the first caller, so a caller on the network could take it. The sidecar entry and both boot scripts now pass `127.0.0.1` as a fixed value and read no variable for it. Checked by starting `formanything_engine.py` and `FORMANYTHING_RELOAD=0 ./boot_backend` with `FORMANYTHING_HOST=0.0.0.0` in the environment and reading `lsof -nP -iTCP:8660 -sTCP:LISTEN` (`ss` is not installed here): each listened on `127.0.0.1:8660` only. The older entries below are corrected in place.

---

## Ports move to the 5660 block · 0.1.0 (app/services/origin.py, formanything_engine.py, boot_backend, boot_backend.bat)

The engine and its window were first placed at the bottom of formsubstrate's block, which owns 5650 to 5659 (formslot's contract, section Ports, and formsubstrate's `vite.config.ts`), so the two apps could not run side by side. The family keeps its blocks by tens: 5620 formMCP, 5630 formskills, 5640 formslot and form.ext, 5650 formsubstrate, 5660 FormAnything. The engine now defaults to 8660 (`FORMANYTHING_PORT` still moves it), and `ORIGINS` names the window on 5660 and its preview on 5661. The older entries below are corrected in place.

---

## The window's preview port is one of its origins · 0.1.0 (app/services/origin.py)

Port 6270 is the window's own `vite preview` port (the built window served for a check before packaging), not a preview of a made app, which the first entry on origins misread. The window's engine client (`frontend/src/engine.ts`) treats 6269 and 6270 alike, so `http://localhost:6270` and `http://127.0.0.1:6270` join `ORIGINS`, for CORS and for the Origin guard both. Every other port stays refused.

---

## Boot scripts · 0.1.0 (boot_backend, boot_backend.bat)

`backend/boot_backend` (and its `.bat` twin for Windows) starts the engine from source for development: it makes `backend/venv` with Python 3.12 and installs `requirements.txt` when the venv is missing, then runs uvicorn on 127.0.0.1 (fixed) and `FORMANYTHING_PORT` (default 8269). `FORMANYTHING_RELOAD=0` turns `--reload` off; with it on only `backend/app` is watched, so a new `app/routers/<module>.py` is mounted without a restart. The scripts run `app.main:app` directly, not `formanything_engine.py`, so a development engine takes no lock, watches no shell and announces no key: the window claims its key through `POST /api/window/key`. Both are as form.ext's, renamed. The root launcher's `boot` calls them; they never install anything but the venv.

---

## The sidecar entry · 0.1.0 (formanything_engine.py)

`formanything_engine.py` is what the frozen sidecar runs (the setup folder's freeze script freezes it as `formanything-engine`); it also runs from source. Its first lines give the process stand-in streams when the frozen engine on Windows starts with none, so a stray `print` never crashes it.

- `--version` prints `formanything 0.1.0`.
- `--selfcheck` prints one JSON object and exits: `python`, `frozen`, the versions of fastapi, uvicorn, starlette, pydantic and websockets, `formanything` (the app version), `routers`, `router_count`, `router_errors`, `data_folder`, `kit` (whether the kit folder is present, reported but not required, since the kit is bundled by the freeze step) and `frontend` (the built window it would serve, or empty). It exits 0 when every library imports and no router failed, 1 otherwise. It starts no server. `./formanything doctor` and the freeze step's check of the frozen binary call it. It is a build check of the engine itself, not a test of behaviour, as in form.ext; form.ext's behaviour sweeps are not carried over, by the owner's no-tests answer.
- `cli ...` and `mcp ...` hand the rest of the arguments to `app.cli.main` and `app.mcp.main`. Neither module exists at 0.1.0; the call says plainly that it is not part of this build and exits 2. Phase 3 and Phase 5 add them without touching this file.
- Anything else serves. The data folder's log starts first (exit 5 if the folder cannot be used). A frozen engine started with no shell opens its app instead (exit 0) or says it serves nothing on its own (exit 4). Then it takes the engine lock (exit 2 when another engine holds the folder), watches the shell that started it (`FORMANYTHING_SHELL_PID`, or the parent process on macOS and Linux unless `FORMANYTHING_WATCH_PARENT=0`), stops cleanly on SIGTERM, and runs uvicorn on 127.0.0.1 (fixed) and `FORMANYTHING_PORT` (default 8269; the shell passes 0 for a free port). With `FORMANYTHING_WINDOW_KEY_STDOUT=1` it prints the window key line before the server starts and `formanything-engine: http://127.0.0.1:<port>` once it listens; in every mode it writes `engine.port` (`{pid, port}`) in the data folder. Exit 3 means the server never started.

---

## The engine's log, lock and port file · 0.1.0 (app/services/runtime.py)

As in form.ext, named for this app. `start_logging` writes `Logs/formanything-engine.log` in the data folder (rotating at 1 MB, three kept) for the `formanything`, `uvicorn` and `uvicorn.access` loggers, and is safe to call twice (uvicorn's own logging setup drops handlers, so `serve()` calls it again once the server is configured). The desktop shell names this file in its start-up error dialog (src-tauri/src/engine_start.rs), so the folder and the name must change together. `claim` takes the data folder's `engine.lock` through `startup` and logs when it ended a leftover engine; `release` removes `engine.lock` and `engine.port` only if they still name this process, so a second engine's files are never removed by the first.

---

## One engine per data folder, and it ends with its shell · 0.1.0 (app/services/startup.py) {#startup}

Taken from form.ext's `startup.py` with its names changed, because it carries fixes found on all three systems (form.ext 0.8.0 and 0.9.0) that a fresh write would lose. Process facts: `alive` (on Linux a zombie counts as gone; on Windows `OpenProcess` with `SYNCHRONIZE`, access denied meaning alive), `created` (process start time from `/proc`, `ps -o etime=` or `GetProcessTimes`), `end` (SIGTERM, 5 s, then SIGKILL; `taskkill /T /F` on Windows) and `finished` (an ended but not yet collected process on macOS counts as gone).

`claim(data, shell)` takes `engine.lock` in the data folder. The lock records the engine's pid and start time and the shell's pid and start time, so a reused pid is never mistaken for a live engine. A lock held by a live engine whose shell is alive is `busy` (the engine exits with code 2 and the shell says another copy holds the data folder); one whose shell is gone is `leftover` and is ended first. The lock is made with an exclusive create (see the entry above on the exclusive lock).

`watch(pid, leave)` runs a thread that calls `leave` when the shell that started the engine is gone, so a crashed shell never leaves an engine holding port and lock. `alone()` is true for a frozen engine started with no shell (a double click on the sidecar): then `app_beside` looks for the `formanything` program beside it (`..`, `.`, the macOS `MacOS` folder, a Linux `bin`) and `open_app` starts it, with the library path the bundle changed put back. `keep_errors` sends standard error to `formanything-engine-errors.log` in the log folder when the frozen engine on Windows has no console.

---

## Settings · 0.1.0 (app/services/settings.py, app/routers/settings.py)

Settings hold only what is real at 0.1.0: `theme`, `dark` by default or `light`, so the engine owns the choice and every window, the command line and agents see the same one. `settings.json` in the data folder keeps only the keys a person changed; defaults live in `DEFAULTS`. Writes go to a temporary file and are moved into place in one rename, under a lock, and emit `settings.changed` with the merged result for the live stream. An unknown key or a theme outside the list is a `ValueError`, which `main.py` turns into 400, so a typo is refused instead of stored and ignored. Unknown keys already in the file are not read back.

`GET /api/settings` answers the settings with `home` (the data folder, read only); `PUT /api/settings` takes a partial object and ignores `home`. The PUT needs the window key like every write; the router does nothing of its own for that. form.ext's seal, author, licence, registry and editor settings are left out until a feature here uses them; the licence default for new apps arrives with `projects new` in Phase 3.

---

## The live stream · 0.1.0 (app/routers/live.py)

`/api/live` is the websocket the window keeps open to render engine state. On connect it sends `hello` with the app and version, then every bus event as `{name, data, at}` in the order emitted. It answers `ping` (plain or `{"name":"ping"}`) with `pong`. A first message `{"type": "window", "key"}` is answered `window.admitted` or `window.refused`, so the window learns early that its key is wrong; the stream itself carries only events and takes no commands, so it needs no key, as in form.ext. The Host and Origin guard already refuses a socket from any other site before it is accepted. form.ext's consent bookkeeping on admission is left out: FormAnything has no outside-agent consent yet, and it returns with the MCP route in Phase 5 if the plan keeps it.

---

## Window routes · 0.1.0 (app/routers/window.py)

`POST /api/window/key` is the one path on the key guard's open list. In a source run it answers `{"key", "header"}` to the first caller and 409 to every later one; when the desktop shell started the engine (`FORMANYTHING_WINDOW_KEY_STDOUT=1`) it answers 404, because the shell already handed the key to its own window. `GET /api/window` reports `packaged`, `claimed`, `secondClaim`, the header name and the open list, so the window can say plainly why its writes are refused (a second tab, for instance) instead of failing silently. The header name is returned rather than hard-coded in the window so the two sides cannot drift.

---

## Health · 0.1.0 (app/routers/health.py)

`GET /api/health` answers `{"ok": true, "app": "formanything", "version": "0.1.0"}` and, as form.ext's does, what is true of this engine: `api` ("1", the engine API generation the window expects), `pid`, `python`, `frozen` (a sidecar build or a source run), `home` (the data folder), `kit` (the kit folder the checker will use), `uptime` in seconds, `live_clients` (windows on `/api/live`), `routers` and `router_errors` (what `main.py` mounted and what failed), and `frontend` (the built window it serves, or empty). form.ext's `contract` field has no counterpart here; `kit` takes its place. The launcher's `doctor`, the setup scripts and the desktop shell read this route; it needs no key since it only reads.

---

## The application and its found routers · 0.1.0 (app/main.py)

`app.main` builds the FastAPI app and includes `router` from every module it finds in `app/routers/` with `pkgutil` (names starting with `_` are skipped). A feature is a new file there; `main.py` is never edited to add one. The core modules load first in a fixed order (`health`, `window`, `settings`, `live`, whichever exist), then the rest alphabetically, so route precedence never depends on a file name. A module that fails to import is skipped, logged with its traceback and reported as `router_errors` in `GET /api/health` and `--selfcheck`, so one module's fault never stops the engine; a module without `router` is ignored.

Middleware, outermost first: CORS with exactly the window's origins (`origin.ORIGINS`, no loopback pattern, unlike form.ext; see `#origin`), the Host and Origin guard, then the window key guard. A plain `ValueError` from a route becomes 400 `{detail}`. The lifespan attaches the bus to the server's loop and emits `engine.started`.

When a built window exists (`paths.frontend_dist()`), it is served at `/` with a fallback to `index.html` for unknown paths, hashed `assets/` cached for a year and everything else `no-cache`; `/api/*` misses stay JSON 404. The catch-all is registered after every router so it never shadows one. This is how the desktop window is loaded from the engine's own address, one origin for the page and its `/api`.

---

## Host and Origin limited to the window's own origins · 0.1.0 (app/services/origin.py) {#origin}

form.ext checks Host and Origin on its terminal, Claude and `/mcp` routes. FormAnything checks them once for the whole engine, in an ASGI guard added in `main.py`, so every route and every websocket (which CORS does not cover) gets the check without a line of its own. A request is refused (403 JSON, or close code 4403 before a websocket is accepted) when its Host is not `localhost`, `127.0.0.1` or `::1` (any port), which stops a page on another site from reaching the engine through a name that resolves to this computer. When an Origin is sent it must be one of the window's own origins: `http://localhost:6269` and `http://127.0.0.1:6269` (the Vite window), `tauri://localhost`, `http://tauri.localhost` and `https://tauri.localhost` (the desktop shell's pages on macOS, Linux and Windows), or the engine's own address as the Host names it (the desktop window is loaded from the engine at `http://127.0.0.1:<port>`, and the port is chosen at start). Requests without an Origin (the command line, curl, agents) pass this guard and still meet the window key for writes.

This is tighter than form.ext, whose CORS also accepts any loopback port by pattern: another app's development window on this computer (5640, for example) is not this engine's window and is refused here. `ORIGINS` is the one list; `main.py` gives the same list to CORS. The window's preview port 6270 joined it later (see the entry above).

---

## The window key · 0.1.0 (app/services/window_key.py)

Every write to the engine needs the window key, as in form.ext. The engine makes the key at start (`secrets.token_urlsafe(32)`, kept in memory only, compared with `hmac.compare_digest`). `WindowKeyGuard` is pure ASGI and is added once in `main.py`, so a router cannot forget it: any HTTP request whose method is not GET, HEAD or OPTIONS answers 403 `{"detail": "Only the FormAnything window can do this"}` unless it carries the header `X-FormAnything-Window-Key` with the key, its exact path is on `OPEN`, or it is an in-process call (`scope["formanything.inprocess"]`, which a network request cannot set; the command line sets it from 0.2.0, see `#cli`).

`OPEN` is explicit and short: only `/api/window/key` at 0.1.0. `/mcp` joins it in Phase 5 together with the router that serves it and that router's own Host, Origin and content-type checks; listing it before the route exists would open a path nobody guards. Copying a route into this engine never needs a guard of its own for writes; a websocket that takes input calls `admit(ws)`, which waits up to 10 s for a first message `{"type": "window", "key"}`.

How the window gets the key: with `FORMANYTHING_WINDOW_KEY_STDOUT=1` (set by the desktop shell) the engine prints `formanything-window-key: <key>` and later `formanything-engine: http://127.0.0.1:<port>` on standard output, the shell injects the key as `window.__FORMANYTHING_WINDOW_KEY` for the engine's own origin only, and `POST /api/window/key` answers 404. In a source run nothing is printed and `POST /api/window/key` hands the key to the first caller, then answers 409 and `GET /api/window` reports `secondClaim`. A source run is weaker by nature: the first page to ask gets the key; the Host check (`#origin`) keeps other sites' pages out of that race.

---

## The event bus · 0.1.0 (app/services/bus.py)

The engine owns state and the window renders it, so every change the window must see is an event on one bus: `bus.emit(name, data)` puts `{name, data, at}` on the queue of every live client. It is form.ext's bus unchanged in behaviour. `emit` is safe from any thread (it hops onto the server's loop with `call_soon_threadsafe`) and does nothing before the loop is attached, so services can emit during import or from a worker thread. Each client queue holds 1000 events and drops new ones when full, so one stalled window never holds the engine.

---

## The data folder and bundled folders · 0.1.0 (app/services/paths.py)

The data folder is resolved as form.ext resolves its own, named for this app: `FORMANYTHING_HOME` when set (a leading `~` expanded), otherwise `~/Library/Application Support/ai.nodemode.formanything` on macOS, `%APPDATA%\ai.nodemode.formanything` on Windows (then `%LOCALAPPDATA%`, then `~/AppData/Roaming`), and `$XDG_DATA_HOME/ai.nodemode.formanything` or `~/.local/share/ai.nodemode.formanything` on Linux. It is made on first use. `sub(name)` makes a named folder inside it, so later modules (`projects`, `sources`, `submissions`) ask for theirs without a new helper.

Bundled folders come from the frozen bundle (`sys._MEIPASS`) first and the repository second, so the same code serves a source run and the sidecar. `kit_dir()` is the kit the Phase 3 checker runs. `frontend_dist()` looks at `FORMANYTHING_DIST`, then the frozen `frontend_dist`, then `frontend/dist`, and returns a folder only when it holds `index.html`. The desktop shell's Rust side resolves the same data folder for its error message (src-tauri/src/engine_start.rs); the two must change together.

---

## The engine package · 0.1.0 (app/__init__.py, app/routers/__init__.py, app/services/__init__.py)

`app` is the engine package and `app.__version__` is its one version site, read by health, the live hello, `--version` and `--selfcheck`. `app.routers` holds one module per feature, each exposing `router`; `app.services` holds the state and work those routers call. Both package files are empty on purpose, so adding a feature never edits them.

---

## Pinned requirements · 0.1.0 (requirements.txt)

The engine imports only FastAPI and uvicorn at 0.1.0, so `requirements.txt` holds only those two, at the versions form.ext 0.11.0 and FormSubstrate 0.25.4 pin (`fastapi==0.141.1`, `uvicorn[standard]==0.53.0`), written FormCAD's way with the purpose and the licence after each pin. `uvicorn[standard]` brings the websocket support the live stream needs. `httpx`, `ptyprocess`, `pywinpty` and `keyring` come in with the Phase 3 and Phase 4 modules that import them, each with its row in `NOTICE.md` at that time.
