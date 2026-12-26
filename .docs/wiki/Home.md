# FormAnything wiki

FormAnything is the Form family's app studio. You and an agent program make a whole Form app in it, and you can start with nothing but an idea: work it out into a brief, then start from a template that already boots, write the spec clean room, check it against the Form App Contract, build it, and prepare its submission to formanything-registry. It never pushes, signs or opens the pull request; you run the last commands yourself.

**Current version:** v0.15.0 · **Stack:** Python and FastAPI engine, vanilla TypeScript and Vite window, Tauri 2 desktop shell, Kotlin and Chaquopy Android shell · **Platforms:** Linux, macOS and Windows (released, only Linux run), Android (in testing)

FormAnything is live: the family's compiler builds it for macOS, Windows, Linux and Android, and FormPortal installs and updates it. The full walk through the window is `docs/MANUAL.md`, which the window itself shows under Docs; the wiki's user manual follows it.

## Status at a glance

| Area | State |
| --- | --- |
| Ideas, New, Spec, Check, Build and Submit in the window, on Linux | Stable, run on Linux in a browser and in the Linux desktop app |
| The CLI and the MCP server (62 tools) | Stable |
| The Form App Contract kit and the template | Stable; FormAnything keeps every MUST clause of its own contract |
| macOS and Windows desktop apps | Released by formcompiler, **not run** by the developers on either system |
| The agent dock with a signed-in agent | **Not seen**: the programs were started but never signed in |
| Assistant and language model providers | New in v0.13.0, **in testing** |
| Go, Rust and Web starter kits | New in v0.14.0, **in testing**: a Go and a Web app were made, built and checked on Linux; the Rust kit passes the contract check and its window builds, and its engine is not proven yet; no desktop package of any has been run |
| Android app | New in v0.13.0, **in testing**: its window did not open before v0.15.0; the fix was checked on a computer that imitates Android, not on a device. Build, Submit's git steps and terminals need a computer; Save a Copy takes an app out |
| A submission through to a merged registry pull request | **Not done yet** |

## Where to go

User manual:

- [[User-Manual]] · the overview and index of the manual
- [[Manual-From-an-Idea]] · the brief, the guide that hands each stage to an agent, trust and follow
- [[Manual-The-Steps]] · New, Family, Spec, Check, Build and Submit in one page each way: window, command line, agent tool
- [[Manual-Building]] · the build steps, the desktop build and what a computer needs for it
- [[Manual-Submitting]] · what a submission needs, the registry folder, the commands you run
- [[Manual-Window-and-Menus]] · every part of the window and every menu item
- [[Manual-Keyboard-Shortcuts]] · the command palette and the keys
- [[Manual-Preferences]] · every section of Preferences
- [[Manual-Agent-Dock]] · the dock, the Assistant, and the questions agents ask
- [[Manual-Android]] · FormAnything on a tablet or phone

For developers:

- [[Getting-Started]] · install, start the window, make a first app, build from source
- [[Architecture]] · how the engine, the window, the kit and the shells fit
- [[Engine]] · the operations table, consent, the CLI and MCP
- [[Window]] · the shell, the panes, the workspace and the dock
- [[Kit-and-Template]] · the Form App Contract, the checker and FormStarter
- [[Desktop-Shell]] · the Tauri shell
- [[Agents-and-MCP]] · the agent programs, the MCP server and connecting clients
- [[Android]] · how the APK is built and what works there
- [[Development-Workflow]] · conventions and CI
- [[Releasing]] · the release flow and the version sites
- [[Troubleshooting]] · refusals and messages seen while running it, and what each means

For how the branches and releases of this repository work, read `.docs/BRANCHING.md`.

## Editing this wiki

The source of truth is `.docs/wiki/` in this repository. `.github/workflows/wiki.yml` publishes it to the GitHub wiki on every push to `main` that changes it (and can be started by hand); it mirrors the folder, so direct edits in the GitHub wiki UI are overwritten and pages removed or renamed here go there too. The GitHub wiki must have one page created by hand once before the first publish, or the workflow stops and says so.

Formatting rule for every page: no emoji and no em dash (U+2014); use the interpunct, a comma, a colon or parentheses. Name real paths, and say what has not been run.

## Three facts worth knowing early

1. The engine owns all state and work. The window draws what the engine says and sends your clicks back, and the command line and an agent's tools reach the same engine, so a project an agent makes is on the Home pane at once.
2. A change that runs a program, brings code from the network or writes outside FormAnything's data folder waits for you when an agent asks for it. The window shows who asked, in which project, what for and why, and Deny, Allow once or, for a dock tab in one of your projects, Always allow in this project. With no window open the call is refused as `no_window`. Making a new app, every Submit step and stopping a build the tab did not start ask every time, and trust never goes to an agent outside the dock.
3. An app you make is yours. It starts under Apache-2.0 unless you choose another licence in New, and the files it takes from the template, above all the agent dock, stay Apache-2.0.
