# Security policy

## Supported versions

Security fixes go into the newest version. FormAnything's first release is 0.11.0; the supported version is the newest
release, which FormPortal updates to, and the newest commit on `main`.

| Version | Supported |
| --- | --- |
| The newest release (0.11.0 and later) and the newest commit on `main` | Yes |
| Anything older | No |

## Reporting a vulnerability

**Do not open a public issue for a security problem.** Use GitHub's private reporting instead: on the repository's
**Security** tab, choose **Report a vulnerability**. Include what you found, the steps to reproduce it, the version
(`./formanything version`) and platform, and what an attacker could do with it.

You can expect an acknowledgement within a week. We will keep you informed while it is fixed and credit you in the
release notes, unless you would rather not be named.

A problem with a submitted app, or with the registry's checks and review, belongs to
[formanything-registry](https://github.com/nodemode-dev/formanything-registry): report it there, where a submission
can be held or declined.

## What counts

FormAnything runs on your own machine. At 0.15.2 it is a window (ports 6269 and 6270) with the agent dock, an engine
on 8269 that keeps a list of projects, makes new apps from the kit's template, checks and builds them, reads the
family's public apps, keeps their clean-room papers and prepares and checks a submission, a command line and an MCP
server over the same engine, and the contract kit. The things that matter most are the ways something outside the
machine, or a page that is not FormAnything's window, could get further than it should:

- **The engine** binds to 127.0.0.1 only (port 8269 from source, or `FORMANYTHING_PORT`). Anything that makes it
  reachable from another machine, or lets a web page you visit call it: getting past the Host check, which allows only
  `localhost`, `127.0.0.1` and `::1` as hosts, or the Origin check and CORS, which allow only the window's own origins
  and the engine's own address. A request that sends no Origin header (the command line, curl, an agent) passes the
  Origin check by design, since browsers send an Origin on cross-site requests from a page and on every websocket;
  such a request still needs the window key for every write.
- **The window key**: every write to the engine needs the key the engine makes at each start, except on the short
  list of open paths in `backend/app/services/window_key.py`. A write that succeeds without it, a key that outlives
  its engine, or a second page receiving it in the desktop app is a vulnerability. Started from source, the engine
  gives the key to the first page that asks; that is a known limit of a source run, not a vulnerability.
  **Known limit at 0.7.0:** with no FormAnything window open, another program running under the same account on the
  same computer can ask the engine for the window key and is given it, whether or not it sends an Origin header; with
  the key it can answer the engine's own questions to the person and make every write the window can. This holds for
  an engine served to a browser (`./formanything serve`, or a boot from source). While a window is present a second
  claim is refused, an agent's token is never accepted for the key, and the desktop app is not affected, because
  its shell hands the key to its own window and the route answers 404 there. The design for closing it is recorded in
  `backend/HASHOUT_LOG.md`; it is not built in 0.7.0.
- **The desktop shell and its sidecar**: the shell starting an engine binary other than the one it ships, or passing
  the window key anywhere but the engine's own window. The main window refuses to navigate off the engine's own
  address and never opens a second web view: an `http`, `https` or `mailto` address is handed to the system's opener
  and anything else is dropped. A way to load another page into the window, or to open a `file:` address, is a
  vulnerability. This was checked on Linux only.
- **The content security policy**: the engine sends a `Content-Security-Policy` header with every built page. Scripts
  come from the engine and from the SHA-256 of each inline script on disk, connections go to the engine and the
  desktop shell's own channel, and frames, plugins, a base address and embedding are refused. A page that gets
  around it, or an inline script the policy lets through without its hash, is a vulnerability.
- **The contract kit**: `kit/tools/formapp.py` reads the folder it checks and never runs, imports or builds anything
  from it. Anything that makes it execute code from a checked folder, or write outside it, is a vulnerability.
- **Projects and their files** (0.2.0): the engine reads a project's files only inside the project's folder and never
  follows a symbolic link; it never deletes a project's files, and forgetting a project only removes it from the list.
  It runs the kit's tool with a fixed argument list and no shell, each value joined to its option, and `new` writes
  only into `<folder>/<id>`, which must not exist or be empty. The routes that write (`POST /api/projects/new`,
  `POST /api/projects/open`, `DELETE /api/projects/{id}`, `POST /api/projects/{id}/check`) need the window key; the
  reads (the list, a project, its tree, a file, its last report) need none on a computer. On Android everything under
  `/api/` needs it, reads too (0.15.2). A read outside the project, a link
  followed, a file deleted or changed by an open, forget, tree, file or check, a write by `new` outside the new
  app's folder, or a typed value that reaches a shell, is a vulnerability. With an engine running, the command line sends its writes to the engine's `/mcp` as an agent;
  with none it runs the operation in its own process. Either needs a person who can already run programs as you and
  read your data folder, so it is not a way around the window key, and a gated operation is still refused without
  the person's answer in a window.

- **The MCP server and agents** (0.3.0): `./formanything mcp` speaks to one agent program over stdio and forwards each
  tool call to a running engine with the agent token, a random secret the engine keeps in its data folder
  (`agent.token`, mode 0600); with no engine running it runs the call in its own process. `POST /mcp` on the engine
  refuses any request without that token or the token of a live dock tab (an agent started in a dock tab gets one
  of its own, which ends when the tab closes). Neither token opens a window route. Tools marked read-only must
  change nothing. A tool that runs a program, brings code from the network or writes outside the data folder
  (`projects_new`, `projects_open` of a folder not yet listed, `spec_init`, `spec_cite`, `spec_write`, `spec_undo`,
  `spec_borrow`, a `source_get` that fetches, `build_start`, `build_options` when it changes where Rust builds, `build_cancel` while a build runs, `submit_choose`, `submit_prepare`, `submit_check`) waits for the person's answer in the window and is refused when no window is open or the person
  declines. A read-only tool that changes something, a gated tool that runs without the person's answer, `/mcp`
  answering without a token, a tab's token outliving its tab, or a token reaching a page or another account, is a
  vulnerability.
- **Trust for a dock tab** (0.8.0): the question the person answers can be answered Always allow in this project.
  The engine keeps that answer in `trust.json` in the data folder (mode 0600), for one project's id, the folder's real
  path, device and inode, and one agent program (`claude`, `codex`, `cursor` or `antigravity`), which the engine takes
  from the live dock tab's own session and never from a name a client gives. With it, a call that would have asked runs
  without a window, and is still in the agent calls feed, marked as allowed by trust. What trust never does, and a
  vulnerability if it does:
  - It is never given to an agent outside the dock. A call from the command line, from an outside MCP client or with
    the agent token alone is never trusted and always asks, with no Always answer.
  - It is never given by an agent. Only the window's own answer, with the window key, grants it, and only for a
    question that offered it. No operation, tool, route or token grants or widens it: an agent's token and a tab's
    token are refused (403) on `POST /api/consent/answer` and `POST /api/trust/revoke`, and `trust_revoke` has no tool or
    command. `trust_list` only reads.
  - It never crosses projects. A call about another project or about every project (`projects_open` of a new folder,
    `build_options`) asks every time, as does a tab opened outside the listed projects. A folder that was moved, or
    replaced by a copy, no longer matches and asks again.
  - Three kinds of action ask every time, trust or no trust, decided by one function (`trust.always_asks`): making a new
    app (`projects_new`); every operation of the `submit` feature, which includes any added later; and stopping a build
    (`build_cancel`) that this tab did not start. Their questions show no Always button.
  The person takes trust back in Preferences, under Trusted agents, and the next call asks again, in a tab that is
  already open too. A call that runs without a window under trust that it should not have, an Always answer to a
  question that did not offer it, or trust that outlives a moved or replaced folder, is a vulnerability.
  **Known limits at 0.8.0.** An agent that can write the person's files can write `trust.json` as it can write any file
  of the data folder; FormAnything does not sign it, and an agent with that power can already do what trust allows.
  The 0.7.0 window key limit above still stands and is worse now: while no window is open, another program on the same
  computer that claims the key from an engine served to a browser could answer an engine question, Always allow
  included. The desktop app is not affected. A removable disk's device number can change across a restart, which
  would void a trust and ask again. Run here with a real, unsigned dock tab and a stand-in that makes the tab's calls;
  not run on macOS, Windows or with a signed-in agent.
- **The brief and the stage texts** (0.8.0): a project's brief (what the person wants, settled with an agent's help) is
  JSON in the data folder's `ideas/` folder, never in an app's folder or in `kit/`. The `idea_*` operations write only
  there. Settling or reopening a brief (`idea_settle`, `idea_reopen`) and ticking an item done (`stage_tick`) are the
  person's own: an agent's call is refused by the engine whatever route or tool it uses, and `stage_tick` has no tool
  or command. An agent can mark an item being built or stuck (`stage_item`) and read the stage texts (`stage_prompt`,
  `stage_list`), which only read. The text of a stage is filled from the brief and the files in one pass, so a value
  containing quotes, backticks, dollar signs or `{{field}}` is never read again as a field. An agent writing outside
  the data folder through these operations, an agent settling or ticking, or the person's text reaching a shell, is a
  vulnerability.
- **Rounds, proposals and the review** (0.9.0): a brief also holds a round, reviews, and items with a round, an
  evidence line and the state `proposed`. An agent may propose (`idea_propose`) and add evidence (`idea_item`); it can
  never take a proposed item into the brief, drop one, order items, start a round or tick what was found built. Those
  five operations are `person_only`: the engine refuses an agent's token and a dock tab's token whatever route is used,
  and they have no tool and no command. A proposal changes no existing item and never counts as work to build. An agent
  that accepts, starts a round or marks done, or a proposed item that is built before the person accepted it, is a
  vulnerability.
- **A missed question and its one-use allowance** (0.9.0): a question nobody answered within two minutes is refused as
  before, and now also kept in the engine's memory (never on disk, at most 20 for a project, gone when the engine
  stops) with the operation, its arguments and who asked. The person's answer in the window, Allow when it asks
  again, lets one later call run without a question when it is the same operation with the same
  arguments, value for value, from the same agent program (or the same outside caller name), about the same project, within 30
  minutes; the call uses the allowance up. It is Allow once given late and nothing more: it is never an Always, never
  widens what is trusted, does not run the step by itself, and a missed question of the three kinds that ask every
  time (a new app, a Submit step, stopping a build the tab did not start) cannot be allowed at all: Allow on it is
  refused and the next such call asks. An agent, the command line and an outside MCP client are refused on
  `missed_allow` and `missed_dismiss`, which have no tool and no command, and with an agent's token the window routes
  answer 403. `missed_list` only reads and shows what was asked. An allowance given to a call it does not match, one
  used twice, one that outlives 30 minutes or the engine, or one given by an agent, is a vulnerability. The window's
  title and status bar show that a question waits; the desktop shell is not asked for more permission for it.
- **Where tools are** (0.9.0): Build, Doctor and the made app's launcher find Node, Python and Cargo through one
  search: the engine's own path, the path the person's shell gives, the usual install folders and, first, what the
  person chose in Preferences (`tools.json` in the data folder). FormAnything runs a found or chosen program with a
  fixed argument list and no shell to ask its version, and Build then runs the app's own launcher with that path. So
  what the person chooses decides which programs later builds run: `build_tools` with a value is the person's own,
  from Preferences, and an agent's or the command line's call with a value is refused before any question; a value
  must be a full path that exists and answers as Node 22.12 or newer or Python 3.12 or newer (the chosen file is run
  once, with its version argument, when the person saves it), and reading it is open to agents. A search that runs a
  program the person did not choose or the search path did not give, or a change of it by an agent, is a
  vulnerability. A folder in
  the shell's path or the install folders that anyone else can write to can plant a program there; that is the same
  limit as any shell's path and is not closed.
- **The app's icon** (0.9.0): an app's icon is the person's own PNG or the plain square FormAnything makes. Choosing
  either (`icon_choose`, `icon_plain`) is the person's own and has no tool and no command; the engine reads the
  chosen file (a regular file, at most 64 MB, square, at least 1024 pixels) and runs the app's own Tauri icon tool,
  from its installed window packages, with Node, a fixed argument list and no shell, writing only under the app's
  `src-tauri/icons` (the plain square's own source PNG is kept in the data folder's `icons/`). That tool is the app's installed code, so choosing an icon runs what `npm ci` installed in that
  app's folder. FormAnything draws, borrows and downloads no art. A write outside `src-tauri/icons`, an agent
  setting an icon, or art that FormAnything fetched, is a vulnerability.
- **The menus** (0.10.0): the menu row of the window and, in the desktop app on a Mac, the native menus are built
  from the window's own command table, so a menu item runs the same command, through the same code and the same
  approval questions, as the palette and its key. A menu item adds no route, no tool and no way around a question
  that always asks, and the desktop shell is not given a permission beyond the menus the window builds. A menu item
  that runs a step without the person's answer where the palette would ask, or a native menu that does something
  the window's command does not, is a vulnerability.
- **Agent registration** (0.3.0, Grok since 0.11.0): `./formanything agents install` writes only the five agent programs' own MCP files
  in your home folder (`~/.codex/config.toml`, `~/.cursor/mcp.json`, `~/.gemini/config/mcp_config.json`, `~/.grok/config.toml`, and Claude
  Code's through its own `claude mcp add`) and copies two packs into `~/.claude/skills` and `~/.agents/skills`; it backs
  a file up before changing it, leaves a server of the same name it did not write alone in Antigravity's file, and
  writes nothing with `--dry-run`. A write anywhere else, or a lost setting in one of those files, is a bug to report
  here.

Bugs that need someone to already control your machine, or to run a modified build of FormAnything, are ordinary
bugs: please open an issue for those.

## What FormAnything sends over the network

FormAnything 0.15.2 collects nothing about you and has no account, no telemetry and no update check. It sends
nothing about you or your projects anywhere. It makes these requests, each only when you or your agent ask for it:

- **The family list** (`formanything_family`, `./formanything cli family`): one GET of the public
  `https://raw.githubusercontent.com/nodemode-dev/formadaptor/spec/family.json` (`FORMANYTHING_FAMILY_URL` moves it),
  kept in the data folder.
- **A family app's source** (`formanything_source_get`, after your approval when it fetches): `git clone --depth 1`
  of that app's public repository on `https://github.com/` at its newest released tag, or, when git is not installed,
  that tag's archive from `https://codeload.github.com/`, into the data folder's `sources/`, read only.
- **A build** (`formanything_build_start`, after your approval): the project's own launcher, whose install reaches the
  package registries its own files name, as it would if you ran it yourself.
- **The Assistant** (0.13.0, off until you turn it on in Preferences, Providers): your question and the list of the window's
  commands go to the one provider you chose, with your key, over https or to an address on your own network; List models
  asks the same provider for its models. Keys are kept in the system's password store (macOS Keychain,
  Windows Credential Manager, the Secret Service or KWallet on Linux), and only where there is none in `secrets.sealed`
  in the data folder, sealed with AES-GCM under a key kept apart from it in your user config folder, or on Android in the
  Android Keystore (0.14.0; the plain file of earlier versions is moved there at the first start and deleted). They are
  never returned to the window, logged or sent anywhere else; `keys.json` holds only each key's last four characters. The
  sealed file guards against a copied data folder, not against another program running as you.
- **The agent dock** runs the agent programs you installed (Claude Code, Codex, OpenCode, Grok Build, Cursor, Antigravity, Ollama) in your project's
  folder; what they send is theirs, under their own terms. Its Install button (0.11.0) runs, only when you press it, the
  maker's own published install line for that program in a visible tab (for Grok, `curl -fsSL https://x.ai/cli/install.sh | bash`),
  which downloads from the maker; FormAnything adds nothing to the line and never runs one on its own.

The Submit step reads the project and git on this computer and writes only its own state and the prepared folder; it
sends nothing, and it never pushes, signs, runs `gh` or opens a pull request.

Any other request from FormAnything 0.15.2, or any of these sending something of yours, is a vulnerability.
