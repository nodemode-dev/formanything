# Getting started

## Install the released app

The current release is v0.15.0. Download it from https://formai.tools/download/ (the download index) or install it with FormPortal. Each release carries:

| System | Files |
| --- | --- |
| macOS | dmg for Apple silicon (arm64) and for Intel (x64) |
| Windows x64 | setup.exe (NSIS), msi, and a portable zip |
| Linux x64 | AppImage, deb and rpm |
| Android 14 or later, arm64 | `formanything-0.15.0-android-arm64.apk` |

The APK installs on 64-bit Arm devices with Android 14 or later: download it on the device and allow the browser or file manager to install it when Android asks. The Android app is new in v0.13.0 and has not been run on a physical device by the developers; [[Manual-Android]] says what it can and cannot do, and [[Android]] how it is built. The Linux desktop packages are unsigned, and nothing in FormAnything was run on macOS or Windows (see the manual's "What is not proven").

## What you need to run from source

Node 20.19, or 22.12 or newer, and Python 3.12 or newer. A desktop build also needs Rust and, on Linux, the WebKitGTK 4.1 development files; see [[Manual-Building]]. You do not need an agent program to use the window, but Claude Code, Codex, Cursor, Antigravity, Grok Build and OpenCode each work in it once installed and signed in, and the dock's Install buttons install a missing one in a tab where you see the maker's command.

## Install and start

```sh
git clone git@github.com:nodemode-dev/formanything.git
cd formanything
./formanything_oc_install
./formanything
```

`./formanything` starts the engine on 127.0.0.1:8269 and the window on http://localhost:6269. On Windows use `formanything_oc_install.bat` and `formanything.bat`; no .bat file was run when this page was written.

| System | Install | Run in development | Desktop window from source | Build the desktop app |
| --- | --- | --- | --- | --- |
| macOS and Linux | `./formanything_oc_install` | `./formanything` (or `./formanything boot`) | `./formanything desktop dev` | `./build_app` |
| Windows | `formanything_oc_install.bat` | `formanything.bat` | `formanything.bat desktop dev` | `build_app.bat` |

`./formanything install-desktop` adds what the desktop build needs (Rust and Tauri checks, PyInstaller). `./formanything help` lists every command.

`./formanything doctor` checks the toolchain, the installs and the ports before anything else, one line each marked ok or warn. A `warn` for `pyinstaller` is normal until `./formanything install-desktop` has run, and a warning that a port is in use means a FormAnything is already running there.

To try it without touching your real list of projects, give it a scratch data folder and other ports:

```sh
FORMANYTHING_HOME=/tmp/fa-try FORMANYTHING_PORT=9160 ./formanything serve
```

`serve` runs the built window from the engine alone at the engine's address, which is also how the window is looked at without the Vite server. Everything FormAnything keeps, other than your projects' own folders, is in the data folder.

## Make a first app from an idea

With no project open the window opens on **Ideas**. Write what you want to make, and either press **Work it out with an agent** (sign in to Claude Code, Codex, Cursor, Antigravity or Grok Build once in a terminal first) or fill in the brief yourself. Press **Settle the brief**: New opens with its fields filled in, and **Create app** makes the app and keeps the brief with it. Then the guide line under the project toolbar hands each stage to the agent. [[Manual-From-an-Idea]] has the path in short.

## Make a first app without an idea

1. Open **New** (from Home, or New App in the File menu). Type a name of one word, such as `TideChart`. The id, the identifier and the ports fill in as you type: the first block from 6300 and 8300 that nothing else uses.
2. Give a folder that exists, a kind and a one-line summary. Leave the licence on Apache-2.0 or choose another.
3. Press **Create app**. FormAnything writes the app into `<folder>/<id>` and opens it in its workspace, on **Overview**.

The new app has no git repository yet and no icons of its own. Make a repository, commit and push to a public GitHub repository before the Submit step, and put the app's own art in `src-tauri/icons/` before its desktop build.

Run **Check** at once. A new app passes every MUST clause: in a run for this page, 83 clauses were checked, 0 MUST and 0 SHOULD failed, and 27 were left to an owner's review.

The same from a terminal, with the window open to answer the question it asks:

```sh
./formanything cli projects new TideChart --id tidechart --folder ~/apps --kind charts --summary "Draws tide tables as charts you can print."
./formanything cli check tidechart
```

With no window open the first command is refused as `no_window`, because the command line counts as an agent; [[Troubleshooting]] has the rest of the refusals.

## Where to go next

[[Manual-The-Steps]] takes the app through Family, Spec, Check, Build and Submit. [[User-Manual]] is the way into the whole manual, and [[Architecture]] explains how FormAnything itself is put together.
