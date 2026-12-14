<p align="center">
  <img src="assets/app-icon/formanything-256.png" width="128" height="128" alt="FormAnything icon: a ribbon drawn as a letter A and a star, coral to violet, with a small spark">
</p>

<h1 align="center">FormAnything</h1>

<p align="center">
  <b>Have an idea for an app? FormAnything is where you and an agent make it.</b><br>
  Say what you want, settle it as a brief, and be led from there to a working app: spec, check, build and submission.<br>
  The app studio of the Form family. Free and open source.
</p>

<p align="center">
  <img alt="Python FastAPI engine" src="https://img.shields.io/badge/Python-FastAPI%20engine-3776ab?style=flat-square&logo=python&logoColor=white">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-window-3178c6?style=flat-square">
  <img alt="Tauri 2" src="https://img.shields.io/badge/Tauri-2-24C8DB?style=flat-square">
  <img alt="License: GPL-3.0" src="https://img.shields.io/badge/license-GPL--3.0-3a3a3a?style=flat-square">
  <img alt="Status: Live - v0.11.0" src="https://img.shields.io/badge/status-Live%20--%20v0.11.0-2ea043?style=flat-square">
</p>

<p align="center">
  <a href="#what-it-is">What it is</a> · <a href="#who-it-is-for">Who it is for</a> · <a href="#what-it-will-not-do">What it will not do</a> · <a href="#what-works">What works</a> · <a href="#agents">Agents</a> · <a href="#not-checked-yet">Not checked yet</a> · <a href="#under-the-hood">Under the hood</a> · <a href="#run-it-from-source">Run from source</a>
</p>

<br>

## What it is

You do not need to know how to build software. You say what you want to make, in your own words. An agent asks you what matters and writes it down as a brief that you read, change and settle. From then on FormAnything shows you where you are, hands each stage to the agent with a text it writes from your brief, follows the agent from page to page so you see the work, asks you before anything changes your files, and has you try each thing the app must do and tick it. You do not copy a prompt and you do not write code.

FormAnything is to whole apps what form.ext is to extensions. A person and their agent start a new Form app from a template that already boots and already keeps the family's laws, write a functional spec and its sources while they work, check the app against the Form App Contract clause by clause, build it with its own launcher, and open its submission to [formanything-registry](https://github.com/nodemode-dev/formanything-registry) as a pull request. FormAnything carries the knowledge of how a Form app is made in three forms that check each other: the contract says it, the checker checks it, the template does it.

It is not a code generator and not a code editor. It gives a working app shell and the knowledge to extend it; the person and their agent write the app.

## Who it is for

- **A person who has an idea for an app** and is happy to work with an agent program (Claude Code, Codex, Cursor, Antigravity or Grok) beside them, or alone. The window takes you from the idea to a submission, one step after another in the app's own workspace, and the manual, which begins with a walk for someone who has never built software, is inside it.
- **An agent program** that is asked to make an app. It gets the same steps as tools, three skill packs that say how to use them, and a dock in the window where you can watch it work. Anything that changes your disk or runs a program waits for you to allow it.
- **Someone adding a Form app to the family.** The contract, its checker and the template are in `kit/` and work on their own with Python, without the window.

## The family it belongs to

The Form family is a set of desktop apps that run on your own machine, each for one kind of work: images, video, audio, documents, CAD, notes and more. Each is meant to have the same shape (a window, a local engine, an MCP server and an agent dock) and to keep the same contract. [FormPortal](https://github.com/nodemode-dev/formportal) installs and updates them, formcompiler builds them, and [formanything-registry](https://github.com/nodemode-dev/formanything-registry) takes in new ones. FormAnything is where a new one is made. Its Family pane lists the public apps with their licences and says which of them your app may take code from.

## What it will not do

- It does not push, sign or open a pull request for you. Submit prepares the folder, checks it and prints the commands; you run them.
- It does not write the app's code, choose its licence for you or decide whether the registry accepts it. The owners review every submission.
- It does not sign in to an agent program, and never sees a sign-in. Sign in once in a terminal, as each program says.
- It does not send your project anywhere. The engine listens on 127.0.0.1 only. What it fetches is the family's list (one public file) and, for reading, a family app's source at its released tag; the window asks before it fetches either.
- It does not install an agent program on its own. A missing one has an Install button in the dock, which runs the maker's own install line in a visible tab only when you press it.

<a id="what-works"></a>

## What works

FormAnything takes an app the whole way through the studio, and every step is also a set of tools an agent can call. The family's compiler builds and releases it for macOS, Windows and Linux, and FormPortal installs and updates it. [`docs/MANUAL.md`](docs/MANUAL.md) walks through the window as it is shown here.

### The window

The window has the shape of the other Form apps. A title bar holds the menus (File, Edit, View, Project, Build, Help), the open project's name and square buttons for Home, Search, the agent dock, the theme and Preferences; on a Mac the menus are the Mac's own. The sidebar has a brand block, then Home, Ideas, Projects and Family, a Learn group with Docs, and Preferences and Help at the foot. The status bar at the bottom shows the engine, the open project, the pane, the last check's problems, Follow and the agents.

<p align="center">
  <img src="assets/formanything-home.webp" alt="FormAnything's Home: a greeting, the Make a Form app card with Start from an Idea, New App and Open Folder, and Recent projects as cards" width="900">
</p>

Home greets you by the time of day, offers the ways to make an app, and lists Recent projects as cards, your Ideas in progress and the family's apps.

<p align="center">
  <img src="assets/formanything-project.webp" alt="The project workspace on Overview: the toolbar with the project chip and the steps, the guide line, the files of the app on the left and its facts on the right" width="900">
</p>

An open app has its own workspace. A toolbar carries the project chip and the steps (Overview, Brief, Family, Spec, Check and Build, each with a dot for where it stands) and the white Submit button. A slim guide line under it says where the app is and what is next, with one button that hands the stage to the agent. Each step has the same frame: a column at the left, the step's content in the centre, a column at the right, and a bottom panel with Problems, Build Log and Activity.

<p align="center">
  <img src="assets/formanything-check.webp" alt="The Check step: findings at the left, the chosen clause in the centre, the result and the contract's sections at the right" width="900">
</p>

Check lists the findings of the contract check at the left, explains the chosen clause in the centre and shows the result at the right.

<p align="center">
  <img src="assets/formanything-build.webp" alt="The Build step: the launcher's steps at the left and the chosen step in the centre" width="900">
</p>

Build lists the launcher's steps at the left, shows the chosen one in the centre and streams its log into the bottom panel.

<p align="center">
  <img src="assets/formanything-preferences.webp" alt="Preferences on Appearance: the theme FORM-DARK, the accent the Form spectrum, the interface size at 100% and the agent dock's side" width="900">
</p>

Preferences lists its sections at the left and shows the chosen one at the right. Appearance has the family's 26 themes with FORM-DARK first, the Form spectrum as FormAnything's accent (or a colour you pick) and the interface size.

<p align="center">
  <img src="assets/formanything-home-light.webp" alt="FormAnything's Home in the light theme" width="900">
</p>

The window is dark, and the theme button turns it light.

### The steps

1. **Ideas** is where a person with only an idea starts. They write the idea, work it out with an agent in the dock or by hand, and settle a brief: name, kind, summary, who it is for, what it stands in for, rules every stage keeps, and an ordered list of what a person must be able to do. Only the person settles it, and settling fills in New. The brief lives in the data folder and stays with the app.
2. **Home** and **Projects** start from an idea, make a new app, open a folder that holds one, and list the projects as cards or a table; Home also shows the ideas in progress and the engine's state.
3. **New** makes a working app from the template, FormStarter: name, id, folder, identifier, kind, summary, licence and ports, filled in from a settled brief when there is one, with a live preview of what will be made. The app boots and keeps the contract from its first minute.
4. **Overview** is the open app's first step: its facts (version, identifier, its window, preview and engine ports, licence, kind), its icon, its files as a tree with a read-only viewer, and the contract clause by clause with its state from the last check. **Brief** keeps the app's brief, round by round. Overview leads to Build once the app has been checked.
5. **Family** shows the Form family's public apps and says, for the open project, which ones its code may come from (take), which may only be read (read only) and which the owners decide (review). It pulls an app's source at its released tag into FormAnything's data folder, read only, searches every pulled source at once, and offers a hit to the Spec step to record as a borrowed part.
6. **Spec** edits the app's clean-room papers section by section, with a preview: goal, non-goals, who it is for, features, open questions, the clean-room statement, sources and borrowed parts, and the instead-of line, which goes into the registry entry's `alt_of`. A checklist says what the registry will ask for and how much is done. Every save can be undone.
7. **Check** runs the Form App Contract checker and keeps the report; a finding opens its file at its line, and the result leads to Build or names the MUST clauses that block it. In a terminal the checker also says what to change for each finding, and `--explain` says what a clause wants (`python3 -I kit/tools/formapp.py validate path/to/app --explain 7.2`).
8. **Build** reads the steps the app's own launcher offers, in the order formcompiler takes them (Doctor, Install, Desktop toolchain, Window build, Engine freeze, Cargo check, Desktop build, Run), says which ones this computer cannot run and why, and runs them one at a time, Doctor first, with each step's log streamed as it comes and kept. A step can be stopped, with every process it started, and a reloaded window shows a running step again. A passed freeze means the frozen engine answered its own self-check; the desktop build's bundles are listed, unsigned, and where Rust builds is a setting. Run boots the app on its own ports and says where it answers. Node, Python and Cargo are found through the agent dock's search (its own path, the shell's and the usual install folders), a step whose output is already on the disk shows as found on this computer, and the desktop steps say before they start that they need the app's icon.
9. **Submit** lists everything a submission to [formanything-registry](https://github.com/nodemode-dev/formanything-registry) needs, each with what fixes it; writes the submission folder from the app's own files; runs the registry's eight checks on this computer (all eight when you choose a clone of the registry); fills in the pull request's text from the prepared files; and gives the git commands that open the pull request. You run them: FormAnything never pushes, signs or opens a pull request.

Beside the steps:

- **The guide.** A line under the project toolbar, on every step, shows where the app is on the path, Idea, Made, Spec, Items, Check, Run, Desktop, Papers, Submit, and the one next thing, with one button that hands that stage to the agent tab. FormAnything writes the text for each stage (the specification, the next item, continue, a fault told as what I did, saw and expected, a failed check, a failed build step, the papers, what Submit lacks) from the brief and the app's files. The person reads it first if they like, tries each item in the app and ticks it; an agent can say an item is being built or stuck, never done.
- **Always allow in this project.** The approval question gains a third answer, kept by the engine for one project and one agent program, shown in the status bar and in Preferences, and taken back there at once. Making a new app, every Submit step and stopping a build the tab did not start always ask. An agent outside the dock is never trusted, an agent cannot grant it, and it never carries to another project.
- **Follow.** While an agent works the window goes to the page its work concerns, and a sign in the status bar says who is doing what. It holds still while the person types, has the command palette open or just chose a page, and one switch (Alt+Shift+F) turns it off and on.
- **Rounds and the review.** A brief is built in rounds. When every item of a round is ticked, the guide's next thing is a review: the agent starts the app and uses it as a person who has never seen it, goes through a list of what any desktop app is expected to do (undo and redo, copy and paste, changeable keys, remembered settings, recent files, help inside the app and the rest), and proposes the next round. The proposals wait in Idea until the person accepts or drops each one and starts the round. An agent never accepts, starts a round or ticks an item done. For an app made before briefs, the agent writes the brief from the app, with where it saw each item work, and the person ticks what was found built after reading the list.
- **Missed questions.** A question nobody answered within 90 seconds is kept, the agent is told the person did not answer and may ask once more, the status bar shows how many are missed, and the person can allow one when it asks again: the same step, the same arguments, the same program and project, once, within 30 minutes.
- **The icon.** Overview has an Icon card: choose a PNG of your own (square, at least 1024 pixels), which the app's own Tauri icon tool turns into the full set, or use a plain square in the app's accent colour for now, which Submit calls a stand-in. FormAnything never draws or borrows art for it and tells every agent to ask the person.
- **Bringing an app up to the starter.** The kit lists faults of the template fixed since an app was made (`kit/fixes.json`), each with a probe that reads the app's files, and the guide shows how many an app lacks and hands them to the agent one at a time.
- **A licence for your app.** New offers the registry's eight licences and any other SPDX id, with a sentence on what the choice means. The licence's full text becomes the app's `LICENSE`; the three copyleft ones are marked as such; the dock and the other files taken from the template stay Apache-2.0 in `LICENSES/Apache-2.0.txt`; a licence outside the eight is allowed, gets a placeholder `LICENSE` that fails clause 8.1 until you replace it, and is left to the owners' decision at review.
- **Docs** shows [`docs/MANUAL.md`](docs/MANUAL.md) inside the window, section by section, with links that open in place or outside the app. **Preferences** lists its sections at the left (appearance, the default licence for agents, the data folder, where Node and Python are, the registry clone, the keys and the trusted agents) and shows the chosen one at the right. **Ctrl+K** opens the search, a command palette that lists every command with its menu and its key; every menu item is one of those commands; Alt with a number goes to a pane.
- **Submit's credit** takes the author, a contact, a person's GitHub login, the submitted repository and the original repository to credit, and does not fork an app that is already in nodemode-dev. The commands start with the app's own push when its commit is not pushed.
- **The agent dock** at the bottom of the window or on the right (Ctrl+J): Chat, shell tabs, a tab for each of Claude Code, Codex, Cursor, Antigravity and Grok once it is installed (and an Install button for one that is not), and the Agent calls tab listing every agent's call (see [Agents](#agents)).
- **The owner's icon** in the sidebar's brand block, on Home, in the browser tab and as the desktop app's icon.
- **The command line:** `./formanything cli` with the same operations as the panes, printing JSON; `./formanything cli --help` lists them.
- **The launcher** installs, boots, builds the window and freezes the engine (`./formanything help`); `./formanything doctor` checks the toolchain, the tree, the icons and the ports.
- **The Form App Contract kit** in `kit/` (Apache-2.0): the contract, its schemas, the template, `kit/tools/formapp.py` (`validate`, `entry`, `new`) and `kit/kit.sha256`. An app made from the template is installed, booted and checked with no MUST failure.

### The engine's operations

One engine answers the window, the command line and agents alike, from one table of 72 operations, 60 of them also MCP tools (the table itself, `operations`, is read from the command line and the engine's routes, and the eleven that only the person runs have no tool). The projects list lives in the data folder and only remembers folders you chose; forgetting a project never deletes a file.

| Step | Command line (`./formanything cli ...`) | What the operations do |
|---|---|---|
| Projects | `projects list`, `new`, `ports`, `licences`, `open`, `show`, `forget`, `tree`, `file` | make an app from the template under a licence you choose, on a free block of ports, open a folder, a project's row with its identifier and ports, its files read only |
| Idea | `idea start`, `list`, `read`, `write`, `item`, `propose`, `settle`, `reopen`, `prompt`, `project` | the brief: start one from the person's words, write its fields and list, read it, FormAnything's ideation prompt; `propose` adds a review's proposals; settling, reopening, accepting, dropping, ordering, starting a round and ticking what was found built are the person's own and an agent's call is refused. They write only inside the data folder |
| Stages | `stage list`, `prompt`, `item` | where the project is on the path and the one next thing, FormAnything's text for a stage, and marking an item being built or stuck; ticking an item done is the window's own and has no tool or command |
| Trust | `trust list` | which agent programs the person trusts in which project; giving and taking back trust are the window's own and have no tool or command |
| Missed | `missed list` | the questions nobody answered, what was asked and by whom; allowing or dismissing one is the window's own |
| Icon | `icon state` | whether the app's icon is set or the plain stand-in; choosing an image or the plain square is the window's own |
| Kit fixes | `kit-fixes` | the kit's fixes an app lacks, each with what a person sees and how to make it |
| Family | `family`, `family-app`, `family-rights`, `source get`, `list`, `files`, `read`, `search`, `search-all`, `remove`, `skills list`, `read` | the family's public apps, the take, read and review verdicts for a project, pulled source and its skills |
| Spec | `spec init`, `read`, `write`, `undo`, `cite`, `borrow` | the clean-room papers, one section at a time, sources and borrowed parts |
| Check | `check`, `last-check`, `contract` | the contract report, kept per project, and the contract as data |
| Build | `build steps`, `start`, `options`, `tools`, `status`, `cancel` | the launcher's steps, one at a time, each with its log and what was found on the disk; where Node and Python are |
| Submit | `submit status`, `choose`, `prepare`, `check`, `files`, `commands` | what the submission needs, the folder, the registry's checks, the commands you run |

Reads need no key. Every write route is refused with 403 unless it carries the window key. A refusal is `{"error": {"code", "message", "field"}}`. New apps are Apache-2.0 unless you choose another licence; one outside the registry's eight is not refused but marked for the owners, who weigh it at review.

```sh
./formanything cli projects list
./formanything cli projects new FormDemo --id formdemo --folder ~/apps --window-port 6300 --engine-port 8300
./formanything cli check formdemo        # or a folder: ./formanything cli check ../some-app
./formanything cli build steps formdemo
./formanything cli submit status formdemo
```

The command line prints JSON. With an engine running on the same data folder it reads through the engine's routes and sends every other call to the engine's `/mcp`, as an agent would; with none, or with `--local`, it runs the operation in its own process. It counts as an agent, so the fourteen operations that run a program, bring code from the network, write outside the data folder, decide where a build writes or stop a running build (`projects new`, `projects open` of a folder not yet listed, a `source get` that fetches, `spec init`, `write`, `undo`, `cite` and `borrow`, `build start`, `build options` when it changes something, `build cancel` when a build runs, `submit choose`, `prepare` and `check`) wait for the person to allow them in the window, and are refused when no window is open (always so with no engine). Each of those commands says so in its `--help`.

## Agents

An agent reaches FormAnything three ways: its MCP server, its skill packs and the agent dock in its window. All three use the same engine as the window and the command line, so a project made by an agent is on the Home pane at once.

**What an agent can do.** `./formanything mcp` is the MCP server on stdio; the running engine also answers MCP at `POST /mcp`. Its 60 tools, named `formanything_<operation>`, are made from the engine's one operations table and do what the panes do: write a brief and read the stage texts; make or open an app; read the family's apps, the verdicts for a project, and pulled source and skills; write the spec section by section; check against the contract; run the build steps; prepare and check a submission and give its commands.

Tools that only read say so (`readOnlyHint`) and run at once. The eighteen that run a program, bring code from the network, write outside FormAnything's data folder, decide where a build writes, stop a running build, forget a project, remove pulled source or check a folder outside the projects wait for the person to choose Deny, Allow once or, for an agent in one of the dock's tabs, Always allow in this project, in the window. Making a new app, every Submit step and stopping a build the tab did not start ask every time, whatever was allowed; trust is never given to an agent outside the dock or by an agent, and never carries to another project (see `SECURITY.md`). An agent in one of the dock's tabs reaches the tools with that tab's own token, which ends when the tab closes; every agent's call shows in the dock's Agent calls tab. [`skills/formanything-driving/references/tools.md`](skills/formanything-driving/references/tools.md) lists every tool with its arguments.

**How to connect one.**

| Where | How |
|---|---|
| In the window | Open the dock (Agents in the status bar, or Ctrl+J). Each of Claude Code (`claude`), Codex (`codex`), Cursor (`cursor-agent`), Antigravity (`agy`) and Grok (`grok`) gets a button once it is installed; the More agents menu has an Install button for one that is not, which runs the maker's install line in a visible tab when you press it, and opens the program when it is done. Its tab starts in the open project's folder, connected as `formanything_tab`. [`docs/AGENT_DOCK.md`](docs/AGENT_DOCK.md) says how each program is found and connected. |
| In this folder | Claude Code, Codex and Cursor read `.mcp.json` (as Grok does), `.codex/config.toml` and `.cursor/mcp.json`, which start `./formanything mcp`, and `formmcp` beside it when formMCP is installed. `.agents/mcp_config.json` names the same servers for Antigravity, but before sign-in Antigravity 1.5.18 read only its user file, `~/.gemini/config/mcp_config.json`, so `./formanything antigravity` and an Antigravity tab lend an entry with no token there for the run and restore your file on close (`docs/AGENT_DOCK.md`). `./formanything claude` opens Claude Code here with the read-only tools allowed. |
| In an app's folder | `./formanything claude`, `codex`, `cursor`, `antigravity` or `grok` with `--in <folder or project id>` starts that program there with the server for that run only. A first message goes after `--`, or in `FORMANYTHING_MESSAGE` or a file named by `FORMANYTHING_MESSAGE_FILE`, and reaches the program as one piece of text; on Windows `formanything.bat` takes the message from that variable or file (no `.bat` was run when this was written). |
| From any folder | `./formanything agents install` registers the server for your account with Claude Code, Codex, Cursor, Antigravity and Grok (`~/.grok/config.toml`), and formMCP's when it is found, and copies the packs an agent uses into their skills folders. `--dry-run` says what it would change; name one or more programs to set up only those. Files are backed up first, and a second run changes nothing. |
| Check | `./formanything agents status` says, program by program, whether it is installed and signed in, where the server is registered and which arm starts it. |

**The packs.** Three skill packs in `skills/`, mirrored into `.claude/skills` and `.agents/skills`:

| Pack | For |
|---|---|
| `formanything-driving` | using FormAnything through its tools, step by step: make an app, the Family, Spec, Check, Build and Submit steps, and the dock's five programs |
| `form-app-author` | how a Form app is made, clause by clause, for an author and their agent working in the app itself: the dock's contract per program, the registry's rules and the submission folder (Apache-2.0, like the kit) |
| `formanything-harness` | changing FormAnything's own code; it stays in this repository and is not installed for your account |

**The manifest.** `agents/manifest.json` says what FormAnything offers agents, in the family's `form-agent-manifest` format: the tools, which only read and which wait for approval, the transports, the packs and their sub-skills, and the dock's positions and tabs. `./formanything agents sync` writes it, the tool reference and the mirrors from the server's own answer; `./formanything agents check`, which `ci.yml` runs, fails when any of them has drifted.

<a id="not-checked-yet"></a>

## Not checked yet

FormAnything is released, and these are what its own runs have not covered yet:

- every `.bat` file run on Windows, and the Windows rules for starting agent programs (settings and notes in private files, a refused first message typed into the tab) seen on a real Windows computer.
- a signed-in agent turn in Claude Code, Codex, Cursor, Antigravity or Grok. The programs were started and given the skill packs, but not signed in.
- a submission taken through to a merged registry pull request. The checks and the hand-off preview ran against a clone of the registry on one computer; no pull request was opened.

Not planned, by design: FormAnything pushing, signing or opening the registry pull request for you. The Submit step gives the commands and you run them.

## Under the hood

- **One engine:** a FastAPI engine owns all state and work; the window renders what the engine says and dispatches. Routers are found and mounted by `backend/app/main.py`; panes register themselves with the shell.
- **Local only:** the engine binds to 127.0.0.1 only. It refuses a request whose Host is not `localhost`, `127.0.0.1` or `::1`, and a request that sends an Origin other than the window's own (or the engine's own address). A request that sends no Origin, as the command line and curl send none, passes that check; every write, from anywhere, is still refused unless it carries the window key.
- **The kit:** `kit/` is the Form App Contract, version 1, its schemas and its checker, under the Apache License 2.0 so that what an author copies out is theirs to license. formanything-registry vendors the same kit and checks every submission with it.
- **The desktop app:** a Tauri 2 shell with the engine frozen into a sidecar by PyInstaller.

## What FormAnything sends over the network

FormAnything collects nothing about you and has no account, no telemetry and no update check. It makes a request outside your computer in these cases only, each one started by you or by your agent:

- **Fetch the list** in Family reads one public file, `family.json`, from the formadaptor repository on `raw.githubusercontent.com`, and keeps a copy in the data folder. The window asks first.
- **Pull the source** of a family app clones that app's public repository at its newest released tag from `github.com` (or downloads the tag's archive from `codeload.github.com` when git is not installed) into the data folder, read only. The window asks first.
- **A build step** runs the app's own launcher, whose install reaches the package registries that app's own files name, as it would if you ran it yourself.
- **The agent dock** starts the agent programs you installed. What they send is theirs, under their own terms; FormAnything never signs in to one.

Submit sends nothing: it reads the app and git on this computer and writes only its own state and the prepared folder. Nothing else is sent. The engine listens on 127.0.0.1 only. [`SECURITY.md`](SECURITY.md) lists the same requests.

## Run it from source

**Requires:** Node 20.19, or 22.12 or newer, and Python 3.12 or newer. Rust stable and the Tauri system libraries only for the desktop app.

```sh
git clone git@github.com:nodemode-dev/formanything.git
cd formanything
./formanything_oc_install   # engine venv and window packages
./formanything              # window at http://localhost:6269, engine on 127.0.0.1:8269
```

**Then, from the window, with only an idea:**

1. Sign in once to an agent program in an ordinary terminal (`claude`, `codex`, `cursor-agent` or `agy`). FormAnything never signs in for you.
2. On **Ideas**, write what you want to make and press **Work it out with an agent**. Answer its questions in the dock; the brief fills in on the page. Read it, change it, and press **Settle the brief**.
3. On **New**, which is already filled in, choose a folder and press **Create app**.
4. In the app's workspace, press the guide's button to hand the specification to the agent, then each item, one at a time. Answer the approvals, or choose **Always allow in this project**. Try each item and tick it, or say what went wrong.
5. Run the **Check**, press **Build all** in **Build**, and use **Submit** for the papers and the commands you run yourself.

[`docs/MANUAL.md`](docs/MANUAL.md), also inside the window under Docs, walks through it with every button's name.

On Windows use `formanything_oc_install.bat` and `formanything.bat`. `./formanything desktop dev` opens the desktop window over the source engine, and `./build_app` builds the desktop app start to finish, logging to `build_app.log`.

| Service | URL | Notes |
|---|---|---|
| Window | http://localhost:6269 | Vite dev server, localhost only, strict port |
| Preview | http://localhost:6270 | `vite preview` of the built window |
| Engine | http://127.0.0.1:8269 | FastAPI, loopback only; `FORMANYTHING_PORT` moves it |

`FORMANYTHING_HOME` moves the data folder. The contract checker needs only Python: `python3 -I kit/tools/formapp.py validate path/to/app`.

### Desktop icons

The app icon is the owner's art: the six originals in `assets/app-icon/`, the desktop set in `src-tauri/icons/` (`32x32.png`, `128x128.png`, `128x128@2x.png`, `icon.png`, `icon.icns`, `icon.ico`), and in `frontend/public/` the browser tab's `favicon.png` and `favicon.ico`, `apple-touch-icon.png` and `mark.png`, the mark alone, which the top bar, Home and the splash page show. `./formanything doctor` says `ok` for the desktop icons. None of it is redrawn or taken from another app.

An app you make starts with no icons: its Build step marks the desktop build not ready until its own art is in its `src-tauri/icons/`.

**Status:** Live, 0.11.0. Built and released for macOS, Windows and Linux by the family's compiler from [`apps/formanything.json`](apps/formanything.json), never by this repository, and installed and updated by FormPortal. It runs from source on all three and takes an app from an idea and New through Brief, Family, Spec, Check, Build and Submit, from the window, the command line or an agent in the dock.

**Contributing:** changes to the studio and the kit come here as pull requests into `main`; apps you made go to [formanything-registry](https://github.com/nodemode-dev/formanything-registry). See [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) and [`AGENTS.md`](AGENTS.md). Report security issues privately as [`SECURITY.md`](SECURITY.md) describes.

## Repository

| Path | What it is |
|---|---|
| `frontend/` | the window (vanilla TypeScript and Vite): the shell and one folder per pane |
| `backend/` | the FastAPI engine |
| `src-tauri/` | the Tauri 2 desktop shell |
| `kit/` | the Form App Contract kit (Apache-2.0) |
| `setup/` | the install, boot, build, serve, freeze, doctor, clean, `mcp`, `agents` scripts and the `claude`, `codex`, `cursor` and `antigravity` arms behind `./formanything` |
| `docs/` | [`MANUAL.md`](docs/MANUAL.md), the studio pane by pane, [`AGENT_DOCK.md`](docs/AGENT_DOCK.md), the dock and its five programs, [`RELEASE.md`](docs/RELEASE.md), how a release is made, and [`FIRST_SUBMISSION.md`](docs/FIRST_SUBMISSION.md), a runbook for the first submission to the registry |
| `.docs/` | [`wiki/`](.docs/wiki/Home.md), short pages on getting started, the steps, agents, building, submitting and what to do when something fails, and [`BRANCHING.md`](.docs/BRANCHING.md), how branches and releases work here |
| `skills/` | the three skill packs, mirrored into `.claude/skills` and `.agents/skills` |
| `agents/` | `manifest.json`, what FormAnything offers agents, written by `./formanything agents sync` |
| `apps/` | `formanything.json` and `products-row.json`, the proposed formcompiler entry and FormPortal row |

Agents: [`CLAUDE.md`](CLAUDE.md), [`AGENTS.md`](AGENTS.md) · Changes: [`CHANGELOG.md`](CHANGELOG.md) · Notices: [`NOTICE.md`](NOTICE.md)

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
