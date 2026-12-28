# Troubleshooting

Each entry below is a message or a state seen while running FormAnything for these pages, and what it means. A refusal is always `{"error": {"code", "message", "field"}}`; act on the `code`.

## `no_window`

"FormAnything asks the person before an agent runs New app, and no FormAnything window is open to ask." The command line and every agent count as agents, so a call that runs a program, brings code from the network or writes outside FormAnything's data folder needs the window open to ask you. `--local` does not help: it runs the call in its own process, where no window can be open. Open the window and call again, or do the step in the window itself, where nothing asks. Related codes are `declined` (you chose Deny; the agent should stop) and `unanswered` (nobody answered in 90 seconds).

## "FormAnything is already open in another window"

The title bar says: "FormAnything is already open in another window. Use that one: this window can look but not change anything." The engine works with one window. The second window shows everything and changes nothing. A few seconds after the first has closed, the second takes over by itself. Reloading the window you are using never loses its hold.

## The engine is not reachable

- If the engine stops while the window is open, the title bar says "The engine stopped answering. What you see stays as it was, and the window picks up again by itself when the engine is back." and the status bar reads "Engine not reachable". Start the engine again on the same address and the window reconnects without a reload and says "The engine answers again." (stopping and starting a scratch engine with the window open showed both).
- A status that says so in the dock's chat line for the first seconds after the dock opens clears when the dock has read the engine; wait a few seconds.
- If it stays, the engine is not running, or the window was opened for another port. `./formanything` starts both; `curl http://127.0.0.1:8269/api/health` answers `{"ok":true,...}` when the engine is up (use your own port if you set `FORMANYTHING_PORT`).
- `[Errno 98] Address already in use` when starting means another process holds the port. Another FormAnything is the likely one: use it, or start this one with `FORMANYTHING_PORT=<free port>`.

## The command line shows a different list of projects

The command line and the window agree only when they use the same data folder. `FORMANYTHING_HOME` moves it; set it the same for both. With no engine on the port the command line runs in its own process on that data folder, which is why a list still comes back.

## New says "Some fields need a change"

The form names each problem under its field before anything is written. Seen: under Name for "Tide Chart", "One word of letters and digits, starting with a letter, 2 to 40 characters: FormDemo, not Form Demo."; under Id for an id already made, "The id tidechart is already used by", the folder's path and "choose another id." Choose another id or folder, and never empty a folder to make room. The command line and the tools say the same as refusals (`tool_failed` with the kit's sentence, `id_taken`, `folder_exists`; `skills/formanything-driving/references/errors.md` lists them).

## An agent is told "Settling a brief is the person's own step"

`declined`, from `idea_settle` or `idea_reopen`: "Settling a brief is the person's own step, in the Ideas or Brief page of the FormAnything window: an agent cannot settle or reopen one. Read the brief back to the person and ask them to press Settle." Ticking an item done is also only the window's: `stage_item` accepts `doing` or `stuck` and answers "state is one of doing, stuck" for anything else. Press **Settle the brief** or tick the box in the window yourself.

## Settle the brief says what is still needed

The line beside **Settle the brief** reads, for an empty list, "Still needed: at least one thing a person must be able to do, a title for every item" and so on. A brief needs a name, an id, a kind, a one-line summary, who it is for and at least one item with a title. A settled brief cannot be written to until you press **Reopen to change**.

## Always allow in this project is not offered, or stops applying

The question shows no Always button, with a sentence saying why, for making a new app, any Submit step, stopping a build that tab did not start, an agent outside the dock, a tab not opened in one of your projects, and a call about another project. A trust listed in Preferences as "Not in force: the folder was moved or replaced, so FormAnything asks again" needs the answer given again. **Take back** there makes the next call ask.

## `not_found`

It names the argument that matched nothing, such as `no project has the id nothere` from `./formanything cli projects forget nothere`, which exits 1. Forgetting a project only takes it off the list and deletes nothing.

## Doctor warns

`./formanything doctor` prints ok or warn per line. A `warn` for `pyinstaller` goes when `./formanything install-desktop` has run. A missing `webkit2gtk-4.1`, `javascriptcoregtk-4.1`, `libsoup-3.0`, `gtk+-3.0` or `dbus-1` on Linux means the desktop build cannot run on that computer; the Build pane marks those steps "Cannot run here" with the reason.

## Build says Node or Python was not found

The reason ends with where FormAnything looked, for example "Node 22.12 or newer was not found (FormAnything looked in its own path, your shell's path and the usual install folders: ...): install it from https://nodejs.org, or say where it is in Preferences, Where tools are". A program started from the Dock on a Mac has only the short path /usr/bin:/bin:/usr/sbin:/sbin, and FormAnything adds your shell's path and /usr/local/bin, /opt/homebrew/bin and the version managers' folders. If yours is elsewhere, give its folder or file in Preferences, **Where tools are**; a path that is not there, a file that will not run, Node older than 22.12 or Python older than 3.12 is refused with a sentence.

## A Build step says Found, not Passed

"Found on this computer, made outside FormAnything" means the step's output is on the disk (the installs, the built window, the frozen engine, the Rust build or the bundles) but FormAnything did not run it, so it has no log of it. Nothing is wrong. Press Start to run it here.

## The desktop steps say they need an icon

Cargo check and Desktop build say "Not ready" until the app has an icon set under `src-tauri/icons`. Set it in Overview, in the Icon card, with your own PNG or the plain square. If the card says the window packages are not installed, run Build's Install first. An agent cannot do this for you.

## The status bar says "1 missed question"

A question waited 90 seconds with nobody to answer, so nothing ran and the agent was told so. Open the card: it says what was asked. **Allow when it asks again** lets the same step run once, with the same arguments, if the same program asks again within 30 minutes. It is kept only while the engine runs. If the agent has not asked again, tell it to ask once more.

## An app you made says to restart the engine

"The engine is running older code than is on disk: restart the app to use the new code." The app's engine started before its code was edited and does not pick up edits. Stop the app and start it again. An app made before 0.9.0 does not say this: the guide's **Starter fixes** list includes it.

## An app you made refuses its ports

An engine port that is the app's window port or its preview port used to start a window that answered 502, because the window sent its engine requests to itself. The app's own launcher now says so and exits 1: run `./<app> doctor` and it prints, for example, "FAIL engine port · TIDETWO_PORT is 6310, a port the window takes (6310 for the window, 6311 for its preview), so the window would send its engine requests to itself. Unset TIDETWO_PORT to use 8310, or set it to another free port." A port that another program already holds is named in a sentence too when you boot; that sentence was read in the app's `setup/lib.sh` and not brought about here.

## The desktop app says it could not start

The dialog says what to do. A data folder that cannot be written: make it writable or set `FORMANYTHING_HOME` to another. A data folder another copy holds: switch to the running copy or quit it. A copy cannot reach its own engine: allow local connections. Click OK and the app exits with code 1. A second copy started on the same data folder hands over to the first and exits; on another `FORMANYTHING_HOME` it opens its own window. This was seen in the Linux `.deb` under a virtual display; the code 3 case was not brought about, and macOS and Windows were not run.

## Submit says the project is not ready

Each missing item says what fixes it. A new app has no git repository, so the first items read "The app's folder is not a git repository. Make it one, push it to a public GitHub repository, and come back.", and the screenshot and the credit are missing until you add them. See [[Manual-Submitting]].

## Android: only {"detail": "Not Found"}

Versions before v0.15.0 could not find their own window on Android. Install v0.15.0 or later. When a start fails for another reason, the screen gives it, with **Try again**; copy the text into an issue.

## Android: a step says it needs a computer

Build, Submit's git steps, pulling a family app's source, terminal tabs and Chat need programs Android does not have (Node, Python as a program, Rust, git). They answer `not_on_android` with one sentence; Build's steps are refused before anything is asked. Do those steps in FormAnything on a computer. Ideas, New, Spec, Check, the kit's fixes, Docs, Preferences and the Assistant work on Android.

## Android: the Termux agents tab shows setup steps

The tab lists Claude Code, Codex, OpenCode and Grok Build only when Termux has them. Until Termux is installed, FormAnything is allowed to run commands in it (**Allow running commands in Termux**), and `allow-external-apps=true` is in Termux's properties file (in the .termux folder of Termux's home), the tab shows those steps instead. Cursor and Antigravity have no Android build and never appear.

## The Assistant does not answer

It is off until you tick **Turn the assistant on** in Preferences, Providers, and needs a provider, a model (**List models** fills it) and, for a hosted provider, a saved key. Ollama and LM Studio can be at any address on your network; the hosted presets' addresses are fixed.

## Windows and macOS

Nothing here was run on Windows or macOS, and no .bat file was run. Treat anything written for them as unproven until a run says otherwise.
