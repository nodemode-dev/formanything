<p align="center">
  <img src="assets/app-icon/formanything-256.png" width="128" height="128" alt="FormAnything icon: a ribbon folded into a letter A, violet to coral">
</p>

<h1 align="center">FormAnything</h1>

<p align="center">
  <b>The app studio; where you and an agent make a new Form app.</b><br>
  Say what you want, settle it as a brief, and be led from there to a working app:<br>
  spec, check, build and submission. Free and open source.
</p>

<p align="center">
  <img alt="version 0.15.2" src="https://img.shields.io/badge/version-0.15.2-eef0f4?style=flat-square">
  <img alt="Python and FastAPI" src="https://img.shields.io/badge/engine-Python%20%2B%20FastAPI-3776ab?style=flat-square&logo=python&logoColor=white">
  <img alt="TypeScript and Vite" src="https://img.shields.io/badge/TypeScript-Vite-3178c6?style=flat-square">
  <img alt="macOS, Windows, Linux, Android" src="https://img.shields.io/badge/macOS%20%C2%B7%20Windows%20%C2%B7%20Linux%20%C2%B7%20Android-native-2f7bf5?style=flat-square">
  <img alt="License: GPL-3.0-only" src="https://img.shields.io/badge/license-GPL--3.0--only-3a3a3a?style=flat-square">
  <img alt="Status: Live - v0.15.2" src="https://img.shields.io/badge/status-Live%20--%20v0.15.2-2ea043?style=flat-square">
</p>

<p align="center">
  <a href="https://formanything.formai.tools/"><b>Download FormAnything on formai.tools</b></a> ·
  <a href="#run-it-from-source">Run it from source</a>
</p>

<br>

<p align="center">
  <img src="docs/images/formgarden-hero.jpg" alt="FormGarden's brief in FormAnything: the settled brief at the left, the five things a person must be able to do in the centre, from drawing the garden to scale to finding nurseries and garden supply shops nearby, with the first being built, and the idea in the person's own words at the right" width="100%">
  <br>
  <sub>A settled brief for FormGarden, a garden planner: the layout to scale, what to plant when, the supplies list and the nurseries and garden supply shops near you, round by round, from the idea in your own words.</sub>
</p>

<p align="center">
  <a href="#features">Features</a> ·
  <a href="#everything-in-the-box">In the box</a> ·
  <a href="#built-for-agents">Agents</a> ·
  <a href="#under-the-hood">Under the hood</a> ·
  <a href="#download">Download</a> ·
  <a href="#run-it-from-source">Run from source</a>
</p>

<br>

<table>
  <tr>
    <td width="25%" valign="top"><h3>From an idea</h3>You say what you want in your own words. An agent asks what matters and writes a brief you read, change and settle.</td>
    <td width="25%" valign="top"><h3>Led step by step</h3>Brief, Family, Spec, Check, Build and Submit, with one next thing at a time and a button that hands it to the agent.</td>
    <td width="25%" valign="top"><h3>A real Form app</h3>A template that already boots, looks like the family and keeps the Form App Contract from its first minute.</td>
    <td width="25%" valign="top"><h3>You stay in charge</h3>Nothing changes your files or runs a program until you allow it, and FormAnything never pushes, signs or opens a pull request.</td>
  </tr>
</table>

<br>

## Features

You do not need to know how to build software. An agent program beside you (Claude Code, Codex, Cursor, Antigravity or Grok) does the writing, and FormAnything shows you where you are, hands each stage to the agent with a text it writes from your brief, follows the agent from page to page so you see the work, asks you before anything changes your files, and has you try each thing the app must do and tick it. It is to whole apps what form.ext is to extensions: not a code generator and not a code editor, but a working app shell and the knowledge to extend it, in three forms that check each other (the contract says it, the checker checks it, the template does it).

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/formgarden-home.png" alt="FormAnything's Home: a greeting, the Make a Form app card with Start from an Idea, New App and Open Folder, three recent projects as cards and an idea in progress" width="100%">
      <br><sub>Home: three apps made, and an idea still being worked out.</sub>
      <h3>From an idea to an app</h3>
      Start from an idea, make a new app from the template or open one you have; recent projects and ideas in progress wait on Home.
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/formgarden-project.png" alt="FormGarden's workspace on Overview: the steps in the toolbar, the guide line, the app's files at the left with its README open, and its facts and icon at the right" width="100%">
      <br><sub>An open app: the steps, the guide line, its files and facts.</sub>
      <h3>A workspace for each app</h3>
      A toolbar with the steps, each with a dot for where it stands, and the Submit button; a guide line that says what is next; a bottom panel with Problems, Build Log and Activity.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/formgarden-check.png" alt="The Check step on FormGarden: findings at the left, the chosen clause in the centre, the passing result and the contract's sections at the right" width="100%">
      <br><sub>Check: the contract's findings, each clause explained.</sub>
      <h3>Checked against the contract</h3>
      The Form App Contract checker runs clause by clause; a finding opens its file at its line, and the result leads to Build or names what blocks it.
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/formgarden-build.png" alt="The Build step on FormGarden: Doctor, Install and Window build passed at the left, the window build's record in the centre" width="100%">
      <br><sub>Build: the app's own launcher, one step at a time.</sub>
      <h3>Built with its own launcher</h3>
      Doctor, Install, the window build, the engine freeze, cargo check, the desktop build and Run, in the order formcompiler takes them, each with its log.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/formgarden-prefs.png" alt="Preferences open over Home as two floating panels: the section tabs at the left, joined by a wire from Appearance to the panel at the right, which shows the theme FORM-DARK, the accent the Form spectrum, the interface size at 100% and the agent dock's side" width="100%">
      <br><sub>Preferences: two floating panels joined by a wire, as the family's apps have it.</sub>
      <h3>The family's window</h3>
      Menus, sidebar, status bar and agent dock as every Form app has them; Preferences opens over the page with its tabs wired to its sections; FORM-DARK first, the Form spectrum as accent, interface size from 50% to 200%.
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/formgarden-home-light.png" alt="FormAnything's Home in the light theme, with the same three projects and the idea in progress" width="100%">
      <br><sub>Home in the light theme, a click away in the title bar.</sub>
      <h3>Dark and light</h3>
      Every theme sets the window before its first paint, so nothing flashes when it opens.
    </td>
  </tr>
</table>

## Everything in the box

<table>
  <tr>
    <td width="33%" valign="top"><h4>The steps</h4>Ideas · New · Overview and Brief · Family · Spec · Check · Build · Submit · the guide · Follow · rounds and the review · the app's icon · kit fixes</td>
    <td width="33%" valign="top"><h4>For agents</h4>74 operations · 62 MCP tools · the command line · three skill packs · the agent dock with seven programs · Always allow in this project · missed questions</td>
    <td width="33%" valign="top"><h4>The kit (Apache-2.0)</h4>The Form App Contract · its checker <code>formapp.py</code> · schemas · the template FormStarter · <code>family.json</code> · <code>fixes.json</code> · <code>kit.sha256</code></td>
  </tr>
</table>

## The steps

1. **Ideas** is where a person with only an idea starts. They write the idea, work it out with an agent in the dock or by hand, and settle a brief: name, kind, summary, who it is for, what it stands in for, rules every stage keeps, and an ordered list of what a person must be able to do. Only the person settles it, and settling fills in New. The brief lives in the data folder and stays with the app.
2. **Home** and **Projects** start from an idea, make a new app, open a folder that holds one, and list the projects as cards or a table; Home also shows the ideas in progress and the family's apps.
3. **New** makes a working app from the template, FormStarter: name, id, folder, identifier, kind, summary, hue, licence and ports, filled in from a settled brief when there is one, with a live preview of what will be made. Left empty, the ports, the hue and the kind are the app's own: ports and a hue no family app has, and the id without `form` as its kind. The app boots, looks like a Form app and keeps the contract from its first minute.
4. **Overview** is the open app's first step: its facts (version, identifier, its window, preview and engine ports, licence, kind), its icon, its files as a tree with a read-only viewer, and the contract clause by clause with its state from the last check. **Brief** keeps the app's brief, round by round.
5. **Family** shows the Form family's public apps and says, for the open project, which ones its code may come from (take), which may only be read (read only) and which the owners decide (review). It pulls an app's source at its released tag into FormAnything's data folder, read only, searches every pulled source at once, and offers a hit to the Spec step to record as a borrowed part.
6. **Spec** edits the app's clean-room papers section by section, with a preview: goal, non-goals, who it is for, features, open questions, the clean-room statement, sources and borrowed parts, and the instead-of line, which goes into the registry entry's `alt_of`. A checklist says what the registry will ask for and how much is done. Every save can be undone.
7. **Check** runs the Form App Contract checker and keeps the report. In a terminal the checker also says what to change for each finding, and `--explain` says what a clause wants (`python3 -I kit/tools/formapp.py validate path/to/app --explain 7.2`).
8. **Build** reads the steps the app's own launcher offers, in the order formcompiler takes them (Doctor, Install, Desktop toolchain, Window build, Engine freeze, Cargo check, Desktop build, Run), says which ones this computer cannot run and why, and runs them one at a time, Doctor first, with each step's log streamed and kept. A step can be stopped with every process it started. A passed freeze means the frozen engine answered its own self-check; the desktop build's bundles are listed, unsigned. Run boots the app on its own ports and says where it answers.
9. **Submit** lists everything a submission to [formanything-registry](https://github.com/nodemode-dev/formanything-registry) needs, each with what fixes it; writes the submission folder from the app's own files; runs the registry's eight checks on this computer (with a clone of the registry, and formcompiler and formportal beside it, the registry's own `tools/check.py` and a preview of its hand-off); fills in the pull request's text; and gives the git commands that open the pull request. You run them.

Beside the steps:

- **The guide.** A line under the project toolbar shows where the app is on the path (Idea, Made, Spec, Items, Check, Run, Desktop, Papers, Submit) and the one next thing, with one button that hands that stage to the agent tab. FormAnything writes the text for each stage from the brief and the app's files. The person tries each item in the app and ticks it; an agent can say an item is being built or stuck, never done.
- **Always allow in this project.** The approval question gains a third answer, kept by the engine for one project and one agent program, shown in the status bar and in Preferences, and taken back there at once. Making a new app, every Submit step and stopping a build the tab did not start always ask. An agent outside the dock is never trusted, and trust never carries to another project.
- **Follow.** While an agent works the window goes to the page its work concerns, and the status bar says who is doing what. It holds still while the person types, and Alt+Shift+F turns it off and on.
- **Rounds and the review.** When every item of a round is ticked, the agent uses the app as a person who has never seen it, goes through what any desktop app is expected to do, and proposes the next round; the person accepts or drops each proposal.
- **Missed questions.** A question nobody answered within 90 seconds is kept, the status bar shows how many are missed, and the person can allow one when it asks again: the same step, arguments, program and project, once, within 30 minutes.
- **The icon.** Overview has an Icon card: choose a PNG of your own (square, at least 1024 pixels), which the app's own Tauri icon tool turns into the full set, or use a plain square in the app's hue for now, which Submit calls a stand-in. FormAnything never draws or borrows art.
- **Bringing an app up to the starter.** The kit lists faults of the template fixed since an app was made (`kit/fixes.json`), each with a probe that reads the app's files, and the guide hands them to the agent one at a time.
- **A licence for your app.** New offers the registry's eight licences and any other SPDX id, with a sentence on what the choice means. The files taken from the template, above all the agent dock, stay Apache-2.0 in `LICENSES/Apache-2.0.txt`.
- **Docs, Preferences and search.** Docs shows [`docs/MANUAL.md`](docs/MANUAL.md) inside the window. Preferences holds appearance, the default licence for agents, the data folder, where Node and Python are, the registry clone, the keys and the trusted agents. Ctrl+K opens a command palette with every command, its menu and its key.

## Built for agents

An agent reaches FormAnything three ways: its MCP server, its skill packs and the agent dock in its window. All three use the same engine as the window and the command line, so a project made by an agent is on Home at once.

```sh
./formanything run mcp                      # MCP server on stdio; run mcp --check says whether it answers
./formanything cli projects list            # the command line, JSON out; ./formanything cli --help lists it all
./formanything cli projects new FormDemo --id formdemo --folder ~/apps   # free ports, a hue and a kind of its own
./formanything cli stacks suggest "syncs folders to a server"   # which starter kit suits an idea; new takes --stack go
./formanything cli check formdemo           # or a folder: ./formanything cli check ../some-app
./formanything agents install [--dry-run]   # register with Claude Code, Codex, Cursor, Antigravity and Grok
./formanything agents status                # program by program: installed, signed in, registered
```

**What an agent can do.** One table of 74 operations answers the window, the command line and agents alike; 62 are MCP tools named `formanything_<operation>`, and the eleven that only the person runs (settling a brief, ticking an item, giving trust and the like), with the table itself, have none. Tools that only read say so (`readOnlyHint`) and run at once. The eighteen that run a program, bring code from the network, write outside FormAnything's data folder, decide where a build writes, stop a running build, forget a project, remove pulled source or check a folder outside the projects wait for the person to choose Deny, Allow once or, for an agent in one of the dock's tabs, Always allow in this project. The command line counts as an agent too: each command that waits says so in its `--help`, and is refused when no window is open. [`skills/formanything-driving/references/tools.md`](skills/formanything-driving/references/tools.md) lists every tool with its arguments.

| Where | How |
|---|---|
| In the window | Open the dock (Agents in the status bar, or Ctrl+J). Each of Claude Code (`claude`), Codex (`codex`), OpenCode (`opencode`), Grok Build (`grok`), Cursor (`cursor-agent`), Antigravity (`agy`) and Ollama (`ollama`) gets a button once it is installed, and an Install button when it is not, which runs the maker's install line in a visible tab when you press it. Its tab starts in the open project's folder with a token of its own. [`docs/AGENT_DOCK.md`](docs/AGENT_DOCK.md) says how each program is found and connected. |
| In this folder | `.mcp.json` (Claude Code and Grok), `.codex/config.toml` and `.cursor/mcp.json` start `./formanything mcp`, and `formmcp` beside it when formMCP is installed; `.agents/mcp_config.json` names the same servers for Antigravity. `./formanything claude` opens Claude Code here with the read-only tools allowed. |
| In an app's folder | `./formanything claude`, `codex`, `cursor`, `antigravity` or `grok` with `--in <folder or project id>` starts that program there with the server for that run only; a first message goes after `--`, or in `FORMANYTHING_MESSAGE` or a file named by `FORMANYTHING_MESSAGE_FILE`. |
| From any folder | `./formanything agents install` registers the server for your account with Claude Code, Codex, Cursor, Antigravity, Grok Build (in `~/.grok/config.toml`) and OpenCode (in `~/.config/opencode/opencode.json`) and copies the packs an agent uses into their skills folders; files are backed up first, and a second run changes nothing. |

**The Assistant and your provider.** Preferences, Providers holds a language model provider: OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or your own OpenAI-compatible one, with its key kept in the data folder, readable only by you and sent only to that provider. The dock's Assistant tab, off until you turn it on, runs FormAnything's own commands (the menus' commands) through the model's tool calls.

**The packs.** `formanything-driving` (using FormAnything through its tools, step by step), `form-app-author` (how a Form app is made, clause by clause, Apache-2.0 like the kit) and `formanything-harness` (changing FormAnything's own code), in `skills/` and mirrored into `.claude/skills` and `.agents/skills`. `agents/manifest.json` says what FormAnything offers agents in the family's `form-agent-manifest` format; `./formanything agents sync` writes it, the tool reference and the mirrors, and `./formanything agents check`, which `ci.yml` runs, fails when any of them has drifted. See [`AGENTS.md`](AGENTS.md).

## Under the hood

- **One engine:** a FastAPI engine owns all state and work; the window renders what the engine says and dispatches. Routers are found and mounted by `backend/app/main.py`; panes register themselves with the shell.
- **Local only:** the engine binds to 127.0.0.1. It refuses a request whose Host is not `localhost`, `127.0.0.1` or `::1`, and one that sends an Origin other than the window's own; every write, from anywhere, is refused unless it carries the window key, which lives only in the open window.
- **The kit:** `kit/` is the Form App Contract, version 1, its schemas, its checker and the template, under the Apache License 2.0 so that what an author copies out is theirs to license. `kit/family.json` lists the family's ids, hues and ports, so a new app gets its own. formanything-registry vendors the same kit and checks every submission with it.
- **The window:** vanilla TypeScript and Vite with inline `currentColor` SVG icons and token-driven themes: 26 of them, FORM-DARK first and the Form spectrum as FormAnything's accent, set before the first paint. Interface size scales the whole window from 50% to 200%.
- **The desktop app:** a Tauri 2 shell with the engine frozen into a sidecar by PyInstaller. On Linux and Windows the window draws its own titlebar with the menus in it (on Linux a setting brings the desktop's titlebar back); on macOS the menus are only in the menu bar at the top of the screen. On Linux the AppImage adds itself to the applications menu, and the Windows installer stops a running engine before it replaces files.
- **Tested:** the engine's tests and the template's, the type check and build, `cargo check --locked`, `agents check`, the engine's `--selfcheck` and the kit's checker on FormAnything itself, in `ci.yml`.

## What FormAnything sends over the network

FormAnything collects nothing about you and has no account, no telemetry and no update check. It makes a request outside your computer in these cases only, each one started by you or by your agent:

- **Fetch the list** in Family reads one public file, `family.json`, from the formadaptor repository on `raw.githubusercontent.com`, and keeps a copy in the data folder. The window asks first.
- **Pull the source** of a family app clones that app's public repository at its newest released tag from `github.com` (or downloads the tag's archive from `codeload.github.com` when git is not installed) into the data folder, read only. The window asks first.
- **A build step** runs the app's own launcher, whose install reaches the package registries that app's own files name, as it would if you ran it yourself.
- **The Assistant**, once you turn it on, sends your question and the list of the window's commands to the provider you chose in Preferences, Providers, with your key, and nowhere else. **List models** asks that provider for its models.
- **The agent dock** starts the agent programs you installed. What they send is theirs, under their own terms; FormAnything never signs in to one. An Install button runs the maker's install line, which fetches the program, only when you press it.

Submit sends nothing: it reads the app and git on this computer and writes only its own state and the prepared folder. [`SECURITY.md`](SECURITY.md) lists the same requests.

<!-- formbench:start -->
## FormBench

<p>
  <a href="https://formai.tools/benchmarks/formanything/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://formai.tools/benchmarks/formanything/score-dark.svg">
      <img src="https://formai.tools/benchmarks/formanything/score.svg" alt="FormAnything's current FormBench scores: Parity and Beyond" width="720">
    </picture>
  </a>
</p>

How FormAnything compares with what it replaces and with its open rivals, check by check: [formai.tools/benchmarks/formanything](https://formai.tools/benchmarks/formanything/). The picture always shows the newest scores.
<!-- formbench:end -->

## Download

| Platform | Download | Release |
|---|---|---|
| macOS | [Download FormAnything for macOS](https://formai.tools/get/formanything/macos) | [FormAnything releases on FormCompiler](https://github.com/nodemode-dev/formcompiler/releases?q=formanything-v&expanded=true) |
| Windows | [Download FormAnything for Windows](https://formai.tools/get/formanything/windows) | [FormAnything releases on FormCompiler](https://github.com/nodemode-dev/formcompiler/releases?q=formanything-v&expanded=true) |
| Linux | [Download FormAnything for Linux](https://formai.tools/get/formanything/linux) | [FormAnything releases on FormCompiler](https://github.com/nodemode-dev/formcompiler/releases?q=formanything-v&expanded=true) |

All FormAnything builds are compiled and released from [FormCompiler](https://github.com/nodemode-dev/formcompiler) from [`apps/formanything.json`](apps/formanything.json); this repo holds the source. FormPortal installs and updates it.

## Android

FormAnything for Android is the same window and the same engine, run inside the app by Chaquopy, for Android 14 (API 34) and newer on 64-bit Arm: tablets, Samsung DeX, Chromebooks and phones. It takes the desktop layout on a wide window with a mouse, touch-sized controls on a tablet and one column on a phone. Ideas, New, the project's files, Spec, Check, Docs, Preferences and the Assistant work there; Build, Submit's git steps, source pulls, terminal tabs and Chat say they need a computer. The agent dock offers the Assistant and Termux agents: Claude Code, Codex, OpenCode and Grok Build run inside [Termux](https://termux.dev) when Termux has them. Share text to FormAnything to start an idea with it. File, Save a Copy puts an app you made into a folder you choose. 0.15.0 was checked on a computer that imitates Android, not on a device.

```sh
setup/build_android 0.15.2    # release-dist/formanything-0.15.2-android-arm64.apk
```

It needs Java 17, the Android SDK, Node 22, Python 3.13 as `python3.13` and Rust with the `aarch64-linux-android` target. [`android/README.md`](android/README.md) says how it works and what it needs.

## Run it from source

**Requires:** Node 20.19, or 22.12 or newer, and Python 3.12 or newer. Rust stable and the Tauri system libraries only for the desktop app.

```sh
git clone git@github.com:nodemode-dev/formanything.git
cd formanything
./formanything_oc_install   # engine venv and window packages
./formanything              # window at http://localhost:6269, engine on 127.0.0.1:8269
```

The first boot prints a one-time address with `#claim=`: open it once and that window holds the key; it keeps it on reload. Then, with only an idea:

1. Sign in once to an agent program in an ordinary terminal (`claude`, `codex`, `cursor-agent`, `agy` or `grok`). FormAnything never signs in for you.
2. On **Ideas**, write what you want to make and press **Work it out with an agent**. Answer its questions in the dock; the brief fills in on the page. Read it, change it, and press **Settle the brief**.
3. On **New**, which is already filled in, choose a folder and press **Create app**.
4. In the app's workspace, press the guide's button to hand the specification to the agent, then each item, one at a time. Answer the approvals, or choose **Always allow in this project**. Try each item and tick it, or say what went wrong.
5. Run the **Check**, press **Build all** in **Build**, and use **Submit** for the papers and the commands you run yourself.

[`docs/MANUAL.md`](docs/MANUAL.md), also inside the window under Docs, walks through it with every button's name. On Windows use `formanything_oc_install.bat` and `formanything.bat`. `./formanything doctor` checks the toolchain, the tree, the icons and the ports; `./formanything desktop dev` opens the desktop window over the source engine, and `./build_app` builds the desktop app start to finish.

| Service | URL | Notes |
|---|---|---|
| Window | http://localhost:6269 | Vite dev server, localhost only, strict port |
| Preview | http://localhost:6270 | `vite preview` of the built window |
| Engine | http://127.0.0.1:8269 | FastAPI, loopback only; `FORMANYTHING_PORT` moves it |

`FORMANYTHING_HOME` moves the data folder. The contract checker needs only Python: `python3 -I kit/tools/formapp.py validate path/to/app`. The app icon is the owner's art: the six originals in `assets/app-icon/`, the desktop set in `src-tauri/icons/`, and the favicon, touch icon and mark in `frontend/public/`; none of it is redrawn. An app you make starts with no icons, and its desktop build waits for its own art.

> [!IMPORTANT]
> **Status:** Live, 0.15.2. Built and released for macOS, Windows and Linux (and, from 0.13.0, Android, first as an experimental build) by the family's compiler and installed and updated by FormPortal. It takes an app from an idea through New, Brief, Family, Spec, Check, Build and Submit, from the window, the command line or an agent in the dock. Not checked yet: every `.bat` file and the Windows rules for starting agent programs on a real Windows computer; a signed-in agent turn in each of the five programs; and a submission taken through to a merged registry pull request (Submit's checks and the hand-off preview were run against a clone of the registry on one computer). See [`CHANGELOG.md`](CHANGELOG.md).

**Contributing:** changes to the studio and the kit come here as pull requests into `main`; apps you made go to [formanything-registry](https://github.com/nodemode-dev/formanything-registry). See [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) and [`AGENTS.md`](AGENTS.md). Report security issues privately as [`SECURITY.md`](SECURITY.md) describes.

## Repository

| Path | What it is |
|---|---|
| `frontend/` | the window (vanilla TypeScript and Vite): the shell and one folder per pane |
| `backend/` | the FastAPI engine |
| `src-tauri/` | the Tauri 2 desktop shell |
| `kit/` | the Form App Contract kit (Apache-2.0) |
| `setup/` | the install, boot, build, serve, freeze, doctor, clean, `mcp` and `agents` scripts and the arms for the five agent programs behind `./formanything` |
| `docs/` | [`MANUAL.md`](docs/MANUAL.md), the studio pane by pane; [`AGENT_DOCK.md`](docs/AGENT_DOCK.md), the dock and its five programs; [`RELEASE.md`](docs/RELEASE.md), how a release is made; [`FIRST_SUBMISSION.md`](docs/FIRST_SUBMISSION.md), a runbook for a first submission; and the README images in `docs/images/` |
| `.docs/` | [`wiki/`](.docs/wiki/Home.md), short pages on getting started, the steps, agents, building, submitting and what to do when something fails, and [`BRANCHING.md`](.docs/BRANCHING.md) |
| `skills/` | the three skill packs, mirrored into `.claude/skills` and `.agents/skills` |
| `agents/` | `manifest.json`, what FormAnything offers agents, written by `./formanything agents sync` |
| `apps/` | `formanything.json` and `products-row.json`, the formcompiler entry and FormPortal row |

Docs: [`CHANGELOG.md`](CHANGELOG.md) · Agents: [`CLAUDE.md`](CLAUDE.md), [`AGENTS.md`](AGENTS.md) · Notices: [`NOTICE.md`](NOTICE.md)

<br>

---

## Maintainers

| Maintainer | Role |
|---|---|
| [@nodemode-ai](https://github.com/nodemode-ai) | Owner |
| [@gbarnai](https://github.com/gbarnai) | Co-owner |

Code owners are set in [`.github/CODEOWNERS`](.github/CODEOWNERS).

## License

Three licences meet in this repository, each with its own folder:

| What | Licence | Where |
|---|---|---|
| FormAnything itself: the window, the engine, the desktop shell, the launcher, and the skill packs `formanything-driving` and `formanything-harness` | GNU General Public License v3.0 (SPDX `GPL-3.0-only`), [`LICENSE`](LICENSE) | everything outside the two rows below |
| The Form App Contract kit: the contract, schemas, checker and the app template, and the skill pack `form-app-author` | Apache License 2.0, [`kit/LICENSE`](kit/LICENSE) and [`skills/form-app-author/LICENSE`](skills/form-app-author/LICENSE) | `kit/`, `skills/form-app-author/` |
| An app you make | the licence you choose in New (Apache-2.0 unless you change it); the files it takes from the template, above all the agent dock, stay Apache-2.0 | your own folder, outside this repository |

Nothing from the GPL part is ever copied into `kit/`, so what an author copies out of it is theirs to license as they choose. Copyright 2026 NodeAgentc, Inc. Third-party notices: [`NOTICE.md`](NOTICE.md).
