# FormAnything for Android

FormAnything on Android tablets, Samsung DeX, Chromebooks and other large-screen Android devices, and on phones. It is the same window and the same engine as the desktop app, so the studio's panes work as they do on a computer, and what needs programs Android does not have says so.

## How it works

| Part | What it is |
| --- | --- |
| Engine | `backend/` unchanged, run inside the app by Chaquopy (Python 3.13). `backend/formanything_android.py` starts it on `127.0.0.1`, at the last start's port when it is free, in a thread of the app's own process, with `FORMANYTHING_PLATFORM=android`. |
| Window | `frontend/dist`, served by the engine and shown in an Android WebView. |
| Resources | The kit (from `kit/kit.sha256`), the skill packs, the manual and the window, staged as the package `formanything_res`, which Chaquopy extracts when the engine imports it; `FORMANYTHING_RESOURCES` points the engine at it. |
| Window key | The engine hands its key to the app, which gives it only to pages from the engine's own address (a document-start script limited to that origin), as the desktop shell does. |
| Shell | `app/src/main/java/ai/nodemode/formanything/`: `MainActivity` (the WebView, the form factor, shared text, the save and folder sheets, Try again, the Termux bridge), `Engine` (starts Python once per process, and the engine again after a failed start), `Files` (what may be saved, and the copying), `Termux` (the family's shared bridge) and `EngineProvider` (the family's engine discovery, contract C9). |
| Packages | `backend/requirements_android.txt`. pydantic-core is built by `setup/android_wheels.py`; the rest are pure Python. |

The engine's data lives in the app's private storage (`files/FormAnything`), with the same files as the desktop data folder.

## What Android adds

- The window knows its form factor: before its first script runs, the app sets `window.__FORM_PLATFORM__ = {os: "android", form, keyboard}`, where form is `desktop` (at least 1024 dp wide with a mouse or touchpad), `tablet` (at least 600 dp) or `phone`, and fires `form-platform` when that changes. The menu row shows on every form factor, with or without a keyboard, and scrolls sideways when it does not fit; the top bar's last button also opens every command. Tablets get touch-sized controls; phones get one column, with the panes reached from the commands.
- Share any text to FormAnything and it becomes the words of a new idea.
- The agent dock has two tabs: Assistant (the provider chosen in Preferences, Providers) and Termux agents.
- File, Save a Copy puts the open project into a folder the person chooses with Android's own sheet. The bridge calls are `saveFolder(token, path)` and `save(token, path, name, mime)`; both take only files in `files/FormAnything/Outbox`.
- The window's settings survive a restart: `formanything_android.window_script()` puts them back before the page loads.
- A start that fails shows its reason and Try again. The app fires `form-resume` when it comes back to the front, and the window checks its link to the engine.
- New, the Idea pane, the brief, the spec, Check and the kit's fixes work as on a computer: the kit's tool runs inside the engine instead of as a separate Python.

## Agents through Termux

Claude Code, Codex, OpenCode and Grok Build run on the device inside [Termux](https://termux.dev). The Termux agents tab asks Termux, with a background `RUN_COMMAND`, which of `claude`, `codex`, `opencode` and `grok` it has, and lists only those, each with a Start button that opens a Termux session. Until Termux is installed, the Run commands permission is granted and `allow-external-apps=true` is set in `~/.termux/termux.properties`, the tab shows those steps instead. Ollama is reached by its address as a provider, on another computer or in Termux. Cursor and Antigravity have no Android build and never appear.

## What stays on the desktop

Build (it runs Node, Python and Rust), Submit's git steps, pulling a family app's source, terminal tabs, Chat and the MCP server for outside agents. Each says "not available on Android" in its own words.

## Build

```bash
setup/build_android 0.14.1
```

It needs Java 17 or newer, the Android SDK (`ANDROID_SDK_ROOT`), Node 22, Python 3.13 as `python3.13` and Rust with the `aarch64-linux-android` target; it installs NDK 28.2 unless `NDK_HOME` names one. The result is `release-dist/formanything-<version>-android-arm64.apk`, signed with the family's release key when `FORMAI_ANDROID_KEYSTORE` (a path), `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD` are set, and with Android's debug key otherwise.

Before Gradle it runs `setup/android_start_check`, which starts the staged engine as Android does, with only the Android packages, twice, the second time after a kill. It is a check on a computer: 0.15.0 was not run on a device or an emulator by its developers.

## Requirements

Android 14 (API 34) or newer, 64-bit Arm (`arm64-v8a`), and an Android System WebView recent enough to run start-of-document scripts.
