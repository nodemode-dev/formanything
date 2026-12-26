# Android

FormAnything for Android (new in v0.13.0) is the same window and the same engine in one APK, for Android 14 (API 34) or later on 64-bit Arm (arm64-v8a), with an Android System WebView recent enough to run start-of-document scripts. Chaquopy runs the engine's Python inside the app on 127.0.0.1, at the last start's port when it is free, and a WebView shows the window the engine serves. The shell is the family's shared Android frame (first written for FormPDF) with FormAnything's names. It is **in testing**: up to v0.14.1 the window did not open on a real tablet (`{"detail": "Not Found"}`, issue 22). v0.15.0 fixes that, checked on a computer that imitates Android; the developers have not run it on a device. `android/README.md` and `android/HASHOUT_LOG.md` are the shell's own notes; the user-facing page is [[Manual-Android]].

## Layout

| Path | What lives there |
| --- | --- |
| `android/app/src/main/java/ai/nodemode/formanything/MainActivity.kt` | the WebView, the form factor, shared text, the file chooser (ACTION_OPEN_DOCUMENT), the save and folder sheets, the start failure with Try again, the Back button, the Termux bridge |
| `android/app/src/main/java/ai/nodemode/formanything/Engine.kt` | starts Python once per process and the engine again after a failed start, publishes the engine to the provider, clears it when the engine ends |
| `android/app/src/main/java/ai/nodemode/formanything/Files.kt`, `FormanythingApp.kt` | the app's files and the application object that holds the engine |
| `android/app/src/main/java/ai/nodemode/formanything/Termux.kt`, `EngineProvider.kt` | the family's shared files, unchanged but for the package line |
| `android/app/build.gradle.kts` | version from `src-tauri/tauri.conf.json`, arm64-v8a, minSdk 34, signing, the Chaquopy block that extracts `app` and `formanything_res` |
| `android/app/src/main/AndroidManifest.xml` | one activity, SEND of text/plain, the Termux and engine-discovery permissions, the provider |
| `backend/formanything_android.py` | the engine's Android entry, with `FORMANYTHING_PLATFORM=android` |
| `backend/requirements_android.txt` | the engine's packages for Android |
| `backend/app/services/window_store.py`, `outbox.py` | the window's kept settings, and the copy of a project the shell may save |
| `setup/android_start_check` | starts the engine as Android does, before every APK and in CI |
| `setup/build_android`, `setup/android_wheels.py`, `setup/notices_android.py` | the build, pydantic-core for Android and the Chaquopy runtime, and the Android notices |

## How the APK is built

```sh
setup/build_android 0.15.0
```

It needs Java 17 or newer, the Android SDK (`ANDROID_SDK_ROOT`), Node 22, Python 3.13 as python3.13 and Rust with the `aarch64-linux-android` target; it installs NDK 28.2 unless `NDK_HOME` names one. It builds the window, builds pydantic-core with `setup/android_wheels.py`, stages the engine and the resources (the kit from `kit/kit.sha256`, the skill packs, the manual and the window) as the package `formanything_res`, starts that engine with `setup/android_start_check`, and runs Gradle. The result is `release-dist/formanything-<version>-android-arm64.apk`, signed with the family's release key when `FORMAI_ANDROID_KEYSTORE`, `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD` are set, and with the debug key otherwise. No program ships in `jniLibs`: FormAnything needs no FFmpeg.

In a release, formcompiler's android extra runs `setup/build_android "$FORMCOMPILER_VERSION"`. It is experimental, so a failure does not block the desktop release. This repository's CI builds no APK; its `android-start` job runs the start check on Python 3.13 with only the Android packages.

## What works and what does not

| Works on Android (as the code is written; not tried on a device) | Says it needs a computer |
| --- | --- |
| Ideas, the brief, New, the project's files, Spec, Check, the kit's fixes, Docs, Preferences, the Assistant | Build (no Node, Python program or Rust): refused before anything is asked |
| shared text becomes a new idea | Submit's git steps, source pulls: `not_on_android` |
| the Termux agents tab: Claude Code, Codex, OpenCode and Grok Build in Termux | terminal tabs, Chat, the stdio MCP server for outside agents |

The kit's checker runs inside the engine with `runpy`, one call at a time, because Chaquopy has no Python program to start.

## Saving

The apps a person makes are kept in `FormAnything/Projects` in the app's private storage, invisible to other apps. **Save a Copy** (`frontend/src/shell/save-copy.ts`) takes one out: `POST /api/android/outbox/projects/{id}` copies it into `FormAnything/Outbox`, the bridge's `saveFolder` opens Android's folder sheet and copies it to the chosen folder, and only then does the window say what was saved. A cancel says nothing. The bridge also has `save`, the save sheet (ACTION_CREATE_DOCUMENT) for one file, which nothing calls yet. Both refuse anything outside the outbox, which is emptied at each start.

## Settings, start and the live link

- The window's settings live in the WebView by address. The engine keeps its port when it can, and a copy in `window-store.json` that `window_script()` puts back before the page's first script. Keys and tokens are left out.
- A start that fails shows its reason with Try again.
- The window asks the engine for a sign of life when it comes back to the front (`form-resume`) and after 17 s of silence, and replaces a dead link.

## Termux

The Termux agents tab (`frontend/src/assistant/termux.ts`) asks Termux with a background `RUN_COMMAND` which of claude, codex, opencode and grok it has, lists only those, and starts one in a Termux session. It needs the Run commands permission and `allow-external-apps=true` in Termux's properties; the tab shows those steps until they are done. Every bridge call is refused unless the WebView is on the engine's own origin.

## The contract

1. The shell stays a copy of the family's shared Android shell: change `Termux.kt` and `EngineProvider.kt` only in step with the other Form apps.
2. The provider is exported but answers only callers signed with the same key, and declares no permission of its own; it is cleared when the engine ends.
3. A desktop-only step refuses with one sentence (`not_on_android`) before anything runs; nothing pretends to work.
4. Nothing is downloaded and run at run time.
5. Every save goes through Android's own sheet, from the outbox, and the window claims it only when the shell has answered.
6. A file the engine needs on disk is in a package the engine imports; Chaquopy unpacks it only then.

## Related

[[Architecture]] · [[Engine]] · [[Releasing]] · [[Manual-Android]]
