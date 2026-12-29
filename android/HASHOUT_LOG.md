# android HASHOUT_LOG

Living log for FormAnything's Android shell. The Kotlin carries no comments; the reasons live here, anchored by file and symbol.

Current build version: v0.15.2

## Org navi map

```
settings.gradle.kts, build.gradle.kts   one app module; AGP 8.13.2, Kotlin 2.2.21, Chaquopy 17.2.0, Gradle 8.14.3
app/build.gradle.kts                    version from src-tauri/tauri.conf.json or -PformanythingVersion, arm64-v8a, minSdk 34,
                                        signing, chaquopy block extracting app and formanything_res
app/src/main/AndroidManifest.xml        one activity, SEND text, Termux and engine-discovery permissions, EngineProvider
app/src/main/java/ai/nodemode/formanything/
                                        FormanythingApp (owns Engine), Engine (Python once per process), MainActivity
                                        (WebView, form factor, bridge), Files, Termux and EngineProvider (shared, unchanged
                                        but for the package line)
staged/                                 written by setup/build_android, never committed
```

## 1. FormPDF's frame, with FormAnything's names · _v0.13.0, logged 2026-12-15 (the whole folder)

kind: feat · logged: v0.13.0 · 2026-12-15 · sprint contract C5, group A

The shell is FormPDF's: a Kotlin activity, Chaquopy running the engine's own Python on 127.0.0.1, an Android WebView showing the engine's window, the window key given only to the engine's origin by a document-start script, and the form factor in `window.__FORM_PLATFORM__`. Only the names, the engine entry (`formanything_android.start`) and the intents differ. FormAnything has no file type of its own (its projects are folders), so the manifest takes `SEND` of text instead of a document type: shared text becomes the words of a new idea through `window.__formanythingShare`. The platform object also says whether a hardware keyboard is attached; the window no longer uses it for the menu row, which the revised C4 shows on every form factor.

## 2. The resources the engine reads from disk · _v0.13.0 (setup/build_android, backend/formanything_android.py, app/services/paths.py)

The engine reads the kit, the skill packs, the manual and the built window from files. Chaquopy keeps sources inside the APK unless a package is extracted, so the build stages them as the package `formanything_res` and Gradle's `extractPackages` lists it beside `app`. `formanything_android.py` names it in `FORMANYTHING_RESOURCES`, which `paths.resource_dir()` now reads after PyInstaller's folder. The kit is staged from `kit/kit.sha256`, exactly as `setup/freeze_backend` stages it, so the APK carries the same kit as the desktop app.

## 3. What runs, and what says it does not · _v0.13.0 (backend/app/services/kit_tool.py, build_steps.py, terminal.py, sources.py, submit_git.py)

There is no Python executable inside Chaquopy and no Node, Rust or git on Android. The kit's tool is one standard-library script, so on Android `kit_tool.run` runs it inside the engine with `runpy`, its own `argv` and captured output, one call at a time: New, Check and the kit's fixes work. Build's steps are refused before anything is asked ("Android has no Node, Python or Rust"), and terminal tabs, source pulls and Submit's git steps answer `not_on_android` with one sentence that says to do that step on a computer. No program is shipped in `jniLibs`, so contract C5's program rule has nothing to carry here; `extractNativeLibs` and legacy packaging are set as the contract asks, for when one is.

## 4. Termux and engine discovery are the family's shared files · _v0.13.0 (Termux.kt, EngineProvider.kt, AndroidManifest.xml, Engine.kt)

`Termux.kt` and `EngineProvider.kt` are the sprint's shared references, copied unchanged except the package line, so every Form app asks Termux and answers other Form apps the same way. The bridge exposes three calls to the page (`termuxProbe`, `termuxAllow`, `termuxStart`), each answered through `window.__formanythingAndroidDone(token, text)` and refused unless the WebView is on the engine's own origin. The engine is published to the provider (address, window key, `/mcp`) as soon as Python answers; signature protection means only apps signed with the family's release key read it.

Round two of the shared files: the provider no longer declares a permission of its own (two Form apps each declaring the same permission refused to install side by side); it stays exported and answers only a caller whose signature matches this app's, checked in `query`. `EngineProvider.clear()` replaces `withdraw()`: `Engine` calls it when Python fails to start, and a daemon thread asks `formanything_android.alive()` every three seconds and clears the provider once the engine's server thread has ended, so it never answers for a dead engine; the process ending takes the provider with it. `Termux.probe` now answers on the main thread itself and quotes the environment it passes, so the bridge adds no wrapping of its own.

## 5. The provider keys are sealed under the Android Keystore · _v0.14.0 (SecretKey.kt, Engine.kt, backend/formanything_android.py, backend/requirements_android.txt)

`SecretKey.kt` is the family's shared file, unchanged but for the package line: a 32-byte data key, wrapped by a Keystore key and kept outside backups. `Engine` unwraps it before Python starts, hands it to `formanything_android.start` and clears its own copy; the engine seals the provider keys with it in `secrets.sealed` (../backend/HASHOUT_LOG.md). A Keystore key or wrapped file that is missing alone stops the start with a sentence, because going on would replace the key and lose what it opens. `cryptography` 42.0.8 and `cffi` 1.17.1 are the versions Chaquopy's index carries, as in FormDeck. Not built or run here.

## 6. The window opens, saves out, keeps its settings and can be tried again · _v0.15.0 (Engine.kt, MainActivity.kt, Files.kt, strings.xml, AndroidManifest.xml, settings.gradle.kts, backend/formanything_android.py)

**The ticket (#22).** `extractPackages` unpacks a package only when Python imports it. `formanything_android.py` built the path of `formanything_res` without importing it, so the engine found no window and answered `{"detail": "Not Found"}`. It imports the package now and refuses to start without the window's `index.html`.

**Files the APK lacked.** Gradle leaves `.gitignore` and `.gitattributes` out of every copy, so seven kit files were missing and an app made on Android broke clause 3.1. `settings.gradle.kts` takes those names off Gradle's default list, the only place Gradle allows it. Files from an APK also lose their executable bit (clause 2.1), so `_runnable` gives it back to the kit's `#!` files at start.

**Chaquopy and the kit's `.py` files.** They survive: 17.2 writes the `.pyc` beside the `.py`, seen in a real `app.imy`. The `chaquopy {}` block is unchanged.

**Start.** `Engine` keeps only a good start. A failed one shows the lifespan's own error with Try again; an old WebView gets no button, because trying again cannot help.

**Saving.** `saveFolder(token, path)` opens Android's folder sheet and copies a folder, `save(token, path, name, mime)` opens the save sheet for one file; the window calls only the first so far. Both take only what is in `FormAnything/Outbox`. A cancel answers an empty string. Symbolic links are skipped. No storage permission is asked for.

**Settings.** Each new WebView gets `window_script()` before its page loads (../backend/HASHOUT_LOG.md).

**The rest.** The shell sends `form-resume` in onResume and pauses the WebView in onStop. A touch or pen screen no longer counts as a mouse. WebView's own usage statistics are off (`MetricsOptOut`).

Run: the Kotlin and the release manifest compile with SDK 35, and Gradle's Python source task holds the seven files. Nothing was run on a device or emulator. Left open: a failed copy can leave an empty document where the person chose to save.

## 7. The engine answers its own window only · _v0.15.2, logged 2026-12-29 (backend/formanything_android.py `OwnWindowOnly`, MainActivity.kt `open`)

Every app on a device can reach 127.0.0.1. Whatever is under `/api/`, sockets too, needs the window key. The check wraps the whole app in the start file, so a route added later has it, and the desktop engine is untouched. `/mcp` keeps its own agent token.

Reads the window makes without the header, downloads and sockets carry the key as a cookie (HttpOnly, SameSite=Strict) that the shell sets before it loads the page. The check takes the cookie for GET, HEAD and sockets only; a change still needs the header.

Run: the engine started through `formanything_android.start` on Linux, asked with and without the key, and the built window in Chrome with the cookie. No APK was built and no device was tried.
