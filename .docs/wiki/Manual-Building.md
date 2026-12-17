# Building

Two builds are named here: the window and engine of FormAnything or of an app you made, run from source, and the desktop app.

## Run from source

```sh
./formanything_oc_install     # engine venv and window packages
./formanything                # window on 6269, engine on 8269
./formanything build          # production build of the window into frontend/dist
./formanything serve          # the built window served by the engine alone
./formanything doctor
```

`./formanything help` lists every command that works. `FORMANYTHING_PORT` moves the engine's port and `FORMANYTHING_HOME` the data folder. A window build writes `frontend/dist`, which `serve` and the desktop app both read.

## The Build step

For an app you made, the Build step (the Build button on the project toolbar) runs the app's own launcher one step at a time, in the order formcompiler takes them, and shows each step's state and log:

1. Doctor, `./<app> doctor`
2. Install, `./<app> install --lite`
3. Desktop toolchain, `./<app> install-desktop`
4. Window build, `./<app> build`
5. Engine freeze, `./<app> freeze`, which on success has also run the frozen engine's own `--selfcheck`
6. Cargo check, `cargo check --locked` in `src-tauri`
7. Desktop build, `./<app> desktop build`
8. Run, `./<app> boot`

In a run for this page, on a freshly made app, Doctor passed in 2 seconds and read Node 22.23.5, Python 3.13.18, Rust 1.97.0 and web view 4.1. Before Install had run, Engine freeze said "Not ready: PyInstaller is not in the engine's environment; the Desktop toolchain step installs it", Cargo check and Desktop build said the app's icons were missing (the first one named and a count of the rest), and Run said the window's packages were not installed. A step that is not ready cannot be started. Install was started, the window reloaded, and the pane showed it still running with its log and Cancel; Cancel stopped it after 18 seconds with every process it started, and none was left.

An app made from the template starts with no icons, and Cargo check and the desktop build say so before they start. Set the icon in Overview, in the Icon card: **Choose an image** takes your own PNG (square, at least 1024 pixels) and the app's own Tauri icon tool makes the set under `src-tauri/icons`; **Use a plain square for now** makes a flat square in the app's accent colour and Submit calls it a stand-in. Run Install first, since the tool is in the app's window packages. FormAnything never draws or borrows art for an icon, and an agent is told to ask you.

## Where tools are found

Build finds Node, Python and Cargo in FormAnything's own path, in the path your shell gives and in the usual install folders such as /opt/homebrew/bin and /usr/local/bin. This matters on a Mac: a program started from the Dock has only /usr/bin:/bin:/usr/sbin:/sbin. When a tool is not found the reason lists every folder looked in. To name one yourself, open Preferences, **Where tools are**, and give the folder or the file for Node or Python; a wrong one is refused with a sentence and a right one counts at once. The same path reaches Doctor, every step and the app's own launcher.

## Steps done outside FormAnything

A step you or an agent ran in a terminal shows as **Found on this computer, made outside FormAnything** when its output is on the disk: the installs, the built window, the frozen engine, the Rust build and the bundles. FormAnything only reads the disk to say so and never runs anything. The guide does not offer such a step as the next thing; press Start to run it here.

## The desktop app

```sh
./formanything install-desktop
./formanything freeze            # the engine frozen with PyInstaller into src-tauri/binaries
./formanything desktop build     # deb, rpm and AppImage on Linux
./build_app                      # all of it, logged to build_app.log
```

A desktop build needs Rust, a C compiler and linker and, on Linux, the WebKitGTK 4.1, libsoup 3, GTK 3 and D-Bus development files; `./formanything doctor` names each. On Linux the build makes a `.deb`, an `.rpm` and an AppImage, unsigned. The Bundles card in the Build pane lists them after a desktop build, and says when another app's build has emptied the shared folder. The Rust build folder can be set in the pane (or in the engine's environment) so several apps share one.

A first Linux desktop build was made on 27 November 2026 and each bundle was started once under a virtual display. For 0.7.0 formcompiler's own Linux build sequence was run on a cold Rust folder and took 2636 seconds (about 44 minutes), making a `.deb` of 32,164,662 bytes, an `.rpm` of 39,540,793 and an AppImage of 110,799,352; run under a virtual display the app showed its splash and Home, answered `frozen: true`, opened tabs for all four agent programs, and closing the window left no process. Plan for a long first build on a computer with no earlier Rust output. Nothing was built or run on macOS or Windows. `build_app.bat` and the other .bat files were read and not run.

## Releases

A release is made by a maintainer, not by FormAnything. See `.docs/BRANCHING.md`, `docs/RELEASE.md` and [[Releasing]]. The Build pane's section of the manual is "Build" in `docs/MANUAL.md`. On Android, Build's steps are refused before anything is asked, because Android has no Node, Python or Rust to run them; see [[Manual-Android]].
