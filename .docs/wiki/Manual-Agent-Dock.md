# The agent dock and the Assistant

The agent dock is the panel where you work with agents. Open it with **Agents** in the status bar, the dock button in the title bar, Window, Agent Dock, or Ctrl+J (Cmd+J on a Mac); the same keys hide it, and the programs in it keep running. It opens at the bottom of the window; **Move the Dock to the Right** (Alt+Shift+D) puts it on the right, from a window 960 px wide. It remembers its side, size, whether it was open and the tab in front. The section "The agent dock" of `docs/MANUAL.md` and `docs/AGENT_DOCK.md` say more.

## What is in it

| Tab | What it does |
| --- | --- |
| Chat | talks to Claude Code inside the panel, in the open project's folder, with modes Ask, Auto-accept edits and Plan. **Stop** ends a turn, **New Chat** starts afresh, **Continue in Claude Code** moves the conversation to a Claude Code tab |
| New Terminal (the plus) | a shell in the open project's folder, or your home folder with no project. A shell gets no access to FormAnything's tools |
| Assistant | FormAnything's own small assistant, see below |
| Claude Code, Codex, OpenCode, Grok Build, Cursor, Antigravity | the program, started in the open project's folder and already connected to FormAnything's tools with a key that ends when the tab closes |
| Ollama | opens the model you chose, for the Assistant |
| Agent calls | appears at the first call an agent makes and lists every call, with who made it and how it ended. It only reads |

A program shows a button in the dock's head once it is on this computer. **More agents** (the three dots) has a row for each, with an **Install** button for one that is missing: it runs the maker's own install command in a new tab, where you see it, and opens the program when it is done. Sign in to a program once in a terminal as it says; FormAnything never signs in for you. **Restart this tab** starts a tab's program again; the cross closes the tab and ends its program.

## The Assistant

1. Open Preferences, Providers. Tick **Turn the assistant on**.
2. Choose a **Provider**, fill the model (**List models** asks the provider), and **Save key** for a hosted provider.
3. Open Window, Assistant. Ask in words, such as "open the Check pane".

It answers with the model you chose and runs FormAnything's own commands, the ones the menus and keys run, and lists each command it ran. Anything that asks you first still asks you.

## When an agent asks you

An agent may read anything at once. When it asks to run a program, bring code from the network or write outside FormAnything's own data folder (make an app, open a new folder, write the spec, pull a source, start or stop a build step, change where Rust builds, prepare or check a submission), a question appears in the middle of the window: who is asking and in which project, one sentence on what will happen, and why it asks.

- **Deny** (or Escape): it does not run, and the agent is told no.
- **Allow once**: that one call runs.
- **Always allow in this project**: this program's steps in this project run without asking from now on, each still listed in Agent calls. Preferences, Trusted agents has **Take back**.
- **More about this**: the step's tool, what it acts on and every argument.

Making a new app, every Submit step and stopping a build the tab did not start ask every time. Always allow is never given to an agent outside the dock, never by an agent, and never across projects. A question nobody answers in 90 seconds is refused and kept as a missed question: "1 missed question" in the status bar opens the list, where **Allow when it asks again** lets that exact step run once within 30 minutes and **Dismiss** forgets it.

## Follow

While an agent works through FormAnything's tools, the window goes to the page its work concerns and the status bar says who is doing what. **Follow** in the status bar, View, or Alt+Shift+F turns it off and on. It holds still while you type, just after you chose a page yourself, and when the agent works in another project.

## Agents outside the window

From a terminal in FormAnything's folder, `./formanything claude`, `codex`, `cursor`, `antigravity` or `grok` (Grok Build) starts that program with FormAnything's tools for that run, and `./formanything agents install` registers FormAnything with each program for your account. The developer page [[Agents-and-MCP]] has the details.

## On Android

The dock has the Assistant and **Termux agents** only; see [[Manual-Android]].

Related: [[Manual-Preferences]] · [[Manual-From-an-Idea]] · [[User-Manual]]
