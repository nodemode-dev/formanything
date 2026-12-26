# FormAnything on Android

FormAnything for Android (new in v0.13.0) runs the same window and the same engine inside one app, on Android 14 or later with a 64-bit Arm processor: tablets, Samsung DeX, Chromebooks and phones. Get the `android-arm64.apk` file from https://formai.tools/download/ or FormPortal, see [[Getting-Started]]. The section "On Android" of `docs/MANUAL.md` says the same in short.

The Android app is in testing. Versions before v0.15.0 showed only `{"detail": "Not Found"}` instead of the window. v0.15.0 fixes that; it was checked on a computer that imitates Android, not on a phone or tablet. Please report what you find.

If FormAnything cannot start, the screen gives the reason and a **Try again** button.

## The layout

| Device | Layout |
| --- | --- |
| A window at least 1024 dp wide with a mouse or touchpad (DeX, a Chromebook) | the desktop layout |
| A tablet (600 dp or wider) | touch-sized controls |
| A phone | one column, with the panes reached from the commands |

On a narrow screen an app's three columns scroll sideways. When the keyboard opens, the dock, the guide line and the status bar make room for the field you type in. The theme, the panel sizes and the other settings are kept when you close the app.

The menu row is there on every device and slides sideways when it does not fit; the last button of the top bar opens every command. The Back button goes back a page inside the window when it can, and otherwise sends FormAnything to the background.

## What works and what does not

| Works on Android | Needs a computer |
| --- | --- |
| Ideas and the brief, New, the project's files, Spec, Check, the kit's fixes, Docs, Preferences and the Assistant | Build (it runs Node, Python and Rust) |
| Sharing text from another app to FormAnything: it becomes the words of a new idea | Submit's git steps |
| Termux agents: Claude Code, Codex, OpenCode and Grok Build inside Termux | pulling a family app's source |
| Ollama and any other provider for the Assistant | terminal tabs, Chat, and the MCP server for outside agents |

A step that needs a computer says so in its own words. Do it in FormAnything on a computer.

## Where your apps are kept

The apps you make on Android, and everything FormAnything keeps, are in the app's private storage (in a FormAnything folder of the app's own files). Other apps and the Files app cannot see them, and uninstalling FormAnything or clearing its data removes them. New puts each app there without asking for a folder.

To take an app out, open it and choose **File**, **Save a Copy**, then the folder. All its files go into a folder of that name. When it is done FormAnything says what it saved, or how many files are missing; closing Android's sheet saves nothing. Copy that folder to a computer to build and submit the app there. On a tablet the Projects table has Save a Copy too.

## Agents through Termux

1. Install Termux, and inside it the agents you want (Claude Code, Codex, OpenCode or Grok Build).
2. Open the dock and the **Termux agents** tab.
3. Press **Allow running commands in Termux** and accept Android's question.
4. In Termux, add `allow-external-apps=true` to the termux.properties file in the .termux folder of Termux's home.
5. Each agent Termux has then gets **Start**, which opens it in a Termux session.

Cursor and Antigravity have no Android build. Ollama is reached by its address in Preferences, Providers.

Related: [[Manual-Agent-Dock]] · [[Android]] · [[User-Manual]]
