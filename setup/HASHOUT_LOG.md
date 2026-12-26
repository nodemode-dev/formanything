# HASHOUT_LOG · setup (the launchers, setup/, build_app and the check workflow)

Living record of decisions for the install, boot, build and check scripts, newest entry first. The scripts carry no comments; what they would have said is here. Read before editing.

Current build version: v0.14.1

---

## The Android engine is started before every APK, and nothing that reports use can come in · 0.15.0 (android_start_check, no_telemetry.py, build_android, ../.github/workflows/ci.yml)

The Android app was released with a window that could not open, because nothing had started its engine as Android does. `android_start_check` does it on a computer, with only `requirements_android.txt`: files where Chaquopy puts them (a package on disk only once imported, `.pyc` beside `.py`, no executable bits), no programs, no hard links. It opens the window, checks every kit file is there, walks the reading routes, makes and checks an app from each starter kit, closes and reopens, kills the engine and does it again. `build_android` runs it before Gradle (`FORMANYTHING_ANDROID_CHECK_PYTHON` names a ready Python), and CI's `android-start` job on Python 3.13.

`no_telemetry.py` fails when a requirements file with all it pulls in, or an npm or Cargo lock, the kit's too, names a package that reports use. CI's `backend` job runs it.

Run: the check from source, on a staged folder and on a real `app.imy`; it fails on the old faults. None among 2282 packages. Not run: `build_android` as a whole, the CI jobs, an APK.

---

## One folder for the engine on Windows, run mcp, and the family's package action · 0.14.0 (freeze_backend, clean, clean.bat, desktop_dev, desktop_dev.bat, ../build_app.bat, ../formanything, ../formanything.bat, agents.py, ../.github/workflows/ci.yml)

A one-file engine unpacks itself into `%TEMP%` at every start, and an antivirus can hold it there past the window's limit. On Windows the freeze is now one folder: the program goes to `src-tauri/binaries/formanything-engine-<target>.exe` and its files to `src-tauri/binaries/formanything-engine-files`, which `src-tauri/tauri.windows.conf.json` bundles beside it. The self-check runs on the program in `dist-engine`, where its folder is beside it under the right name. macOS and Linux keep one file. `clean` and `build_app.bat --clean` remove the folder, and the desktop development scripts freeze again when it is missing, since a checkout frozen by an earlier version has the program without it. PyInstaller collects keyring's submodules, because keyring finds its stores by name and a frozen engine without them would quietly use the sealed file.

`./formanything run mcp` is the family's one spelling of the MCP command; `mcp` stays. The manifest says how an installed app starts it (`mcp.launch`): `agents sync` reads the program from `tauri.conf.json`'s `externalBin` and the words from `engine_start.py`, and only when the engine's `main()` begins with `engine_start.prepare()`, so the manifest cannot promise a command the program does not take.

CI installs WebKitGTK through formcompiler's `linux-packages` action, which picks the fastest mirror and keeps the packages between runs. It is the family's own action and is named at `main`. The kit job makes an app from each starter kit, with a summary holding an apostrophe, quotes, a backslash and an accented letter, and checks it.

---

## build_android, android_wheels.py, notices_android.py · 0.13.0 (build_android, android_wheels.py, notices_android.py)

`build_android` is FormPDF's script with FormAnything's names (sprint contract C5): the window, the Android wheels no index publishes, the staged engine and resources, the notices, then Gradle, writing `release-dist/formanything-<version>-android-arm64.apk`. It stages one more thing than FormPDF: `formanything_res`, the kit (from `kit/kit.sha256`, as `freeze_backend` does), the skill packs, the manual and the window, which the engine reads from disk. `android_wheels.py` is FormPDF's unchanged but for its temporary folder's name; it builds pydantic-core, the one package FastAPI needs that publishes no Android wheel. `notices_android.py` is FormAnything's own: FormPDF's reads a notices module and kept licence texts this repository does not have, so this one lists the runtime and shell components by hand and every installed Python package from its own metadata, followed by the licence files the packages ship.

## OpenCode is registered by agents install · 0.13.0 (agents.py, ../formanything)

`agents install` gains OpenCode (`REGISTERS`), writing the formanything and formMCP servers into `~/.config/opencode/opencode.json` under `mcp.servers` as local servers. It is not one of `CLIENTS`, because every client is also an arm with its own script and `.bat` twin, and the consistency check holds them to that; the dock starts OpenCode instead. `hub_command` also asks FormPortal's records, through the engine's `formportal_paths.py` loaded by path.

---

## The Claude Code arm passes its settings and note in private files · 0.11.0 (agents.py)

`./formanything claude --in <folder>` (and `launch claude`) gave Claude Code the server as inline JSON in `--mcp-config` and the note in `--append-system-prompt`, words that `cmd.exe` would read on Windows when Claude Code is a batch file. Both now go in a private folder from `tempfile.mkdtemp` (0700) as `mcp.json` and `note.txt` (0600, made exclusively), passed as `--mcp-config <file>` and `--append-system-prompt-file <file>`; the folder is removed when Claude Code ends, or at once if the start is refused. Run here in a folder with a space in its name: Claude Code started with both files.

---

## Grok: the arm, agents install and status · 0.11.0 (agents.py, grok, grok.bat, ../formanything, ../formanything.bat)

`./formanything grok [--in <folder or project id>]` (and `formanything.bat grok`, dispatched by its own `"%CMD%"=="grok"` test) starts Grok in the folder with the formanything server lent into the folder's `.mcp.json`, which Grok reads in Claude Code's format, and given back when Grok ends, as Cursor's arm lends into `.cursor/mcp.json`. A first message is not passed to Grok: the arm says so and Grok starts without it. `agents install grok` (and a bare `agents install`) writes `[mcp_servers.formanything]` (and formmcp's, when it is installed) into `~/.grok/config.toml` with `command` and `args`, with Codex's rules: the file is backed up before it changes, a block already the same is left as it is, another block of the same name is replaced in place, and the rest of the file is kept; the packs go to `~/.agents/skills`, which Grok reads. `agents status` has a Grok section.

---

## boot_all and serve hand the window its key through the printed address · after 0.10.0 (boot_all, serve, their .bat twins)

The engine gives its window key only to a claim carrying the launcher's one-time code (`FORMANYTHING_WINDOW_CLAIM`, see `backend/HASHOUT_LOG.md`). Each launcher makes the code (`od` on `/dev/urandom`; two GUIDs in PowerShell on Windows), gives it to the engine alone, and prints the window's address ending in `#claim=<code>`. When `boot_all` reuses an engine that is already running it has no code to print, and says so. Not run here: Windows.

---

## Doctor says where Build finds Node and Python · 0.9.0 (setup/doctor)

Doctor's own node and python lines check the terminal's path, which is what the launcher itself needs. Build runs with the engine's search instead (backend/app/services/tool_paths.py), which can differ when FormAnything is opened from the Dock, so Doctor adds one line per tool from that search through the engine's venv, and a warning with where it looked when it finds none. It is skipped when the venv is not installed. doctor.bat does not have the lines yet: it could not be run here.

## The workflow's shell job, read against formcompiler and run here as written · 0.7.0 (../.github/workflows/ci.yml)

The Linux `cargo check` job added in 0.5.0 had never run anywhere. Read on 27 November 2026 against formcompiler's workflows: every action is pinned to the same 40-hex commit formcompiler pins (`actions/checkout` v7.0.1, `actions/setup-node` and `actions/setup-python` v7.1.0, `dtolnay/rust-toolchain` v1 with `toolchain: stable` as formcompiler passes it, `Swatinem/rust-cache` v2.9.3); no `run:` holds a `${{ }}`; `setup-node` reads `.nvmrc` from the root, where it is, since `defaults.run.working-directory` does not apply to an action. Only `libwebkit2gtk-4.1-dev` is installed: it brings GTK, libsoup and JavaScriptCore, which is all a check needs, while formcompiler's other default packages (`libayatana-appindicator3-dev`, `librsvg2-dev`, `libxdo-dev`, `patchelf`) serve linking and bundling. The job's steps were then run on this machine from a `git archive` of the branch: the two stand-ins (a one-line `frontend/dist/index.html`, an empty sidecar named with `rustc`'s host triple) and `cargo check --locked` in `src-tauri`, which passed in 419 s on a check profile never built here, with no warning and `Cargo.lock` unchanged. Nothing needed changing. Not run on GitHub.

---

## agents status no longer says Antigravity reads this folder's file · 0.7.0 (setup/agents.py)

The last lines said `.agents/mcp_config.json` names the server for a program started in this repository, Antigravity included. On 27 November 2026 the real agy 1.5.18 (not signed in) was started in a folder holding a recording server in `.agents/mcp_config.json` and another in `~/.gemini/config/mcp_config.json`: interactive, with `-p` and with `--add-dir` on that folder, it started only the user file's server, and `agy mcp list` lists only that file. Whether a signed-in, trusted session reads the folder's file is still unknown, so the line now names the user file as the one that counts for Antigravity and says what was seen; `docs/AGENT_DOCK.md` has the run.

---

## A first message after -- reaches Cursor and Antigravity in their own form · 0.7.0 (setup/agents.py)

`./formanything cursor|antigravity --in <folder> -- <text>` passed `-- <text>` to the program as it came. Only a message from `FORMANYTHING_MESSAGE` or `FORMANYTHING_MESSAGE_FILE` went through `with_message`, which gives Cursor `agent -- <text>` (a bare `cursor-agent -- status` runs its status command) and Antigravity `--prompt-interactive=<text>` (agy reads a prompt only from a flag; given `-- <text>` the real agy 1.5.18 ended at once with code 2). `launch` now takes the words after the first `--` as the message for these two, joined by spaces, and gives them the same way as the other two sources. Claude Code and Codex read `-- <text>` themselves and are unchanged. Run on 27 November 2026 with the real programs from a pty, the message ``--yolo say "hi" & echo pwned | %PATH% ^c !b $(touch ...) ; touch ... `touch ...` 'q'`` and a space-heavy quoted part: each program's argv ended in its own form with the message as one argument byte for byte, no marker file was made, agy stayed at its sign-in screen, and the project's `.agents/mcp_config.json` was byte for byte the same after the arm stopped. `formanything.bat` runs the same `launcher`, so Windows takes this path too; not run there.

---

## The engine is installed and frozen with the Python formcompiler set up · 0.6.0 (setup/lib.sh)

`fa_python` took the newest `python3.x` on the path, from 3.14 down, before `python3` and `python`. formcompiler installs the registry's Python (3.12) with setup-python, which puts it first on the path as `python`, `python3` and `python3.12` and names its folder in `pythonLocation`; a runner image that also carries a newer Python (macOS images have Homebrew's) would have that one build the venv and so the frozen engine. On macOS that matters beyond the version: a Homebrew Python is built for the runner's own macOS, so the engine's Python library could ask for a newer macOS than the 14 the bundle declares. `fa_python` now tries `FORMANYTHING_PYTHON` first (a person's override), then setup-python's `pythonLocation` (`bin/python3` on macOS and Linux, `python.exe` on Windows), then the old order; each candidate must still be 3.12 or newer, and one that is not there is skipped. Checked on Linux: with neither set the choice is unchanged (python3.13 here), `pythonLocation=/usr` picks `/usr/bin/python3`, and a `pythonLocation` that does not exist falls through. The freeze of 27 November 2026 here used 3.13.18 from the path, as no `pythonLocation` was set; the runners were not run.

---

## install-desktop does not call a Mac or Windows ready without its native build tools · 0.6.0 (setup/install_desktop, setup/install_desktop.bat)

`install-desktop` checked Rust, the Tauri command line and, on Linux, WebKitGTK, then said "desktop toolchain ready" on a Mac without the Xcode command line tools and on Windows without the C++ build tools, where the build then fails at the first link. On macOS it now stops with `xcode-select --install`, the sentence `build_app` uses (every macOS runner formcompiler uses has the tools). On Windows it prints a warning with the link and goes on: the check asks `vswhere`, as the doctor does, and a check that has never run on the build machine must not be able to stop formcompiler's Windows build before cargo has had its say. Checked: `./formanything install-desktop` on Linux still says the toolchain is ready. The macOS and Windows branches and the `.bat` were not run.

---

## The doctor's missing Node, npm and Python lines say where to get them · 0.6.0 (setup/doctor, setup/doctor.bat)

Every other line of the doctor that reports a missing tool says how to get it (rustup, `xcode-select --install`, the apt package), and the first three did not: "Python 3.12 or newer is required" and the like. They now give the download page, and on macOS the Homebrew line `build_app` already prints; on Windows the Python line names the installer's "Add python.exe to PATH" box, because the launcher in Git Bash finds Python by `python` on the path and not by the `py` launcher. Checked: the doctor run with a path holding neither Node nor Python printed the three new lines. `doctor.bat` was not run.

---

## The frozen engine carries the skill packs a dock tab is given · 0.6.0 (setup/freeze_backend, ../backend/formanything_engine.py)

A Claude Code tab and Chat get FormAnything's packs through `--plugin-dir` on the data folder's `agent-skills/`, which `claude_code.skills_plugin()` copies from `skills/` beside the engine's resources; when that folder is missing it returns nothing and the tab starts without the packs. The freeze packed the window, the manual and the kit but not `skills/`: `pyi-archive_viewer -l` on the 0.5.0 build's engine lists `docs/MANUAL.md` and the kit's template packs and no top-level `skills/`. So in the desktop app no dock tab ever had the packs, while the same tab from source did. The freeze now adds `skills/` as `skills`, and the self-check reports `skills` (the driving pack's `SKILL.md` is there) and fails a frozen engine without it. Checked: the freeze's self-check said `"skills": true`, and in the rebuilt `.deb` under Xvfb a Claude Code tab opened from the dock (the real Claude Code 2.1.332, not signed in) was started with `--plugin-dir <data folder>/agent-skills`, which held `form-app-author` and `formanything-driving`.

---

## build_app.bat stops early without the C++ build tools and says where the installers are · 0.6.0 (../build_app.bat)

Read against `build_app` and `setup/desktop_build.bat`, the Windows twin had two faults. It checked for cargo but not for the C++ build tools, so a computer without them installed the engine and the window, froze the engine and only then failed inside cargo with a linker error in the log; it now asks `vswhere` first, as `doctor.bat` does, and stops with the sentence and the link. And it left any `CARGO_TARGET_DIR` in the person's environment in force while telling them the installer was in `src-tauri\target`, and ignored `FORMANYTHING_CARGO_TARGET`, which `build_app` and both `desktop_build` twins honour; it now clears the first, takes the second when set, and names that folder in its last lines and for `--open`. Not run: no `.bat` can run here.

---

## The doctor names the native build tools of macOS and Windows · 0.6.0 (setup/doctor, setup/doctor.bat)

The doctor said what a Linux desktop build links and nothing of the other two systems, where Rust needs the platform's own compiler and linker before the first crate builds. On macOS that is the Xcode command line tools, which `build_app` already asks for in the family's words (`xcode-select --install`); on Windows it is the C++ build tools with the "Desktop development with C++" workload, without which cargo stops at the first link with `link.exe` not found. The doctor (also under Git Bash, which is how formcompiler builds this app on Windows) and `doctor.bat` now check them: `xcode-select -p`, and on Windows `vswhere.exe` from its fixed folder under `ProgramFiles(x86)` asked for an installation with the x64 C++ tools, in the form the tool's own documentation gives for a batch file. `doctor.bat` also checks for bash, which the freeze and the desktop build need on Windows (`freeze_backend.bat` hands over to it). Checked: the doctor on Linux prints what it printed before. The macOS and Windows lines were not run; no `.bat` was run.

---

## The freeze names the terminal's module for each system · 0.6.0 (setup/freeze_backend)

The dock's terminal tabs import `winpty` on Windows and `ptyprocess` elsewhere inside a `try` (`app/services/terminal.py`), and a failed import quietly leaves the engine without terminals, so a freeze that loses the module ships a dock with Chat only and no error. pywinpty is a compiled module that starts helper programs and libraries kept in its own folder, which PyInstaller's import analysis does not follow and for which PyInstaller's contributed hooks (2026.10 here) have no hook. The freeze now names the module on each system and on Windows collects every binary in the `winpty` package, as FormCAD's freeze does for the same dependency. Checked on Linux: `./formanything freeze` passed (175 s on the shared machine) and the frozen engine's self-check reported `"terminal": true`, which the self-check now requires of a frozen engine (`../backend/HASHOUT_LOG.md`). The Windows freeze was not run here; whether the collected binaries are all that ConPTY needs is for the first Windows build (`../src-tauri/HASHOUT_LOG.md`, the list for the owner's runs).

---

## The frozen engine carries the kit as kit.sha256 lists it · 0.6.0 (setup/freeze_backend)

formcompiler's build (`scripts/run_build.py`) writes its Tauri settings into a `tauri.<system>.conf.json` beside every `tauri.conf.json` it finds in the checkout, and on Windows with Artifact Signing `windows_signing.py prepare` writes a `signCommand` naming the runner's signing tools the same way. The kit's template has a `tauri.conf.json`, so both land in `kit/template/src-tauri/`, and the freeze copied the whole `kit/` folder into the engine: the 27 November 2026 run of formcompiler's Linux sequence printed `formcompiler: tauri config merged into .../kit/template/src-tauri/tauri.linux.conf.json` and that file went into the frozen engine, so every app made from the installed FormAnything would carry formcompiler's settings, on Windows a signing command for a machine that no longer exists. The freeze now copies exactly the files `kit/kit.sha256` names, and the list itself, and stops with a sentence when a listed file is missing. Checked: the staged kit from a checkout holding formcompiler's file is the kit's tracked files and nothing else, and `kit_hashes.py --check --kit` on it says 268 files match.

---

## A first message file is checked on the file that is read · 0.5.0 (setup/agents.py)

The arm checked `FORMANYTHING_MESSAGE_FILE` by its path (owner, and no write for group or others) and then opened the path again to read it, so the file read need not be the file checked: another account able to rename in that folder could swap it between the two. The arm now opens the file once, checks the open file (`fstat`: owned by the person, writable by no one else, a regular file) and reads from the same handle. Checked with a recording stand-in for Codex through `./formanything codex --in`: a 0600 file and a link to it gave the message byte for byte; a 0622 file was refused with the sentence; a folder was refused as unreadable.

---

## The tool reference is written in lines of at most 100 characters · 0.5.0 (setup/agents.py)

`agents sync` wrote `references/tools.md` with the server's instructions as one line of 1556 characters and every tool and argument as a table row, up to 918 characters; a reader that refuses long lines as generated would refuse it, and the 400 rule is broken by the file the repository writes itself. The contents and the arguments are now lists, one item per tool and per argument (name, type, required or optional, then what it is), and every paragraph and item is wrapped at 100 characters on spaces. A line is never broken before a word that would start a list, a heading, a quote, a table or a fence, so wrapping cannot change what the markdown means. Checked: `agents sync`, then no line of the file over 101 characters and `agents check` in step.

---

## The freeze's self-check leaves no folder behind · 0.5.0 (setup/freeze_backend)

The frozen engine's self-check runs on a fresh data folder made with `mktemp -d`, which was never removed, so every freeze left one empty folder in the system's temporary folder (six after this turn's builds). The freeze now names it, removes it after the check and before stopping on a failed check. Checked: `./formanything freeze` exit 0, and the count of `tmp.*` folders in `/tmp` was the same before and after.

---

## ci.yml type checks the desktop shell on Linux · 0.5.0 (../.github/workflows/ci.yml)

Until this turn no machine of the project could compile the shell, so `ci.yml` had no Rust job and a broken `lib.rs` would first be seen by formcompiler's release build. The first desktop build showed it can be checked on Ubuntu: the new `shell` job installs `libwebkit2gtk-4.1-dev` (which brings GTK, libsoup, JavaScriptCore and D-Bus's development files; the runner has a compiler and `pkg-config`), Rust stable through `dtolnay/rust-toolchain` and the cache through `Swatinem/rust-cache`, both pinned to the commits formcompiler pins, then runs `cargo check --locked` in `src-tauri`. Tauri's build step needs two things a fresh checkout lacks: `frontend/dist` (the bundled window) and the sidecar `src-tauri/binaries/formanything-engine-<host triple>`, refused otherwise with "resource path `binaries/formanything-engine-x86_64-unknown-linux-gnu` doesn't exist"; the job writes an empty page and an empty file in their place, as FormCAD's `shell` job does. It checks; it does not build or bundle (formcompiler does). Checked here on a clean `git archive` of `src-tauri` with the same two stand-ins: without the sidecar stand-in the build step stops with that message, with both `cargo check --locked` passes. The workflow was not run on GitHub.

---

## The doctor says what a Linux desktop build needs, from the build itself · 0.5.0 (setup/doctor, setup/doctor.bat, setup/install_desktop, ../build_app)

The doctor checked only `webkit2gtk-4.1`, and `install_desktop` and `build_app` named Tauri's general list of packages (`libxdo-dev`, `libssl-dev`, `libayatana-appindicator3-dev`, `librsvg2-dev`, `patchelf`, `curl`, `wget`, `file`), written before any build of this app had run. The first build (27 November 2026, Ubuntu 24.04) says otherwise. `cargo tree` for the Linux target has these system crates: webkit2gtk-sys, javascriptcore-rs-sys, soup3-sys, gtk-sys, gdk-sys and its X11 and Wayland parts, and libdbus-sys (tao's `dbus` feature, on through Tauri's defaults); no xdo, appindicator, OpenSSL or librsvg crate; and `ldd` of the built shell lists libwebkit2gtk-4.1, libgtk-3, libsoup-3.0 and libdbus-1 and none of those four. So on Linux the doctor now checks a C compiler and linker (`cc`), `pkg-config`, and through it `webkit2gtk-4.1`, `javascriptcoregtk-4.1`, `libsoup-3.0`, `gtk+-3.0` and `dbus-1`, each with its version or the one apt package that brings it; and the two scripts name `build-essential pkg-config libwebkit2gtk-4.1-dev`, which on Ubuntu pulls the GTK, libsoup, JavaScriptCore and (through GTK's accessibility bridge) D-Bus development files. The AppImage needs no package more here: Tauri downloads linuxdeploy and its plugins into `~/.cache/tauri` on the first AppImage build, so that build needs the network once. `doctor.bat` gains the PyInstaller line the bash doctor already had; it has no Linux lines to follow. Checked: `./formanything doctor` on this machine (every line ok); the `.bat` was not run.

---

## agents check fails when a batch file reads a person's words again · 0.5.0 (setup/agents.py)

The fix of this turn (the entry on `%*` below) holds only while every batch file that carries a person's words keeps two habits: delayed expansion off, and `%*` handed to Python once. `agents check`, which `ci.yml` runs, now reads `formanything.bat` and the twins of the four arms, `cli`, `mcp` and `agents`, and names a file without `DisableDelayedExpansion` and any line that holds `%REST%` or gives `%*` to `call`, `set`, `for`, `if`, `shift` or `echo`, the forms that expand or split the words again. A line that runs Python with `%*` passes, whichever Python it names. Checked: this tree reports nothing; the 0.4.0 `formanything.bat`, `claude.bat` and `codex.bat` (from git) in a scratch tree were named for delayed expansion, `set REST=%REST% %1`, `call setup\%SCRIPT%.bat %REST%` and the `if ... launch claude %* & exit` line. The rest of `agents check` currently reports the skill mirrors drifted by another lane's change to `skills/`, which is that lane's sync to run.

---

## agents status and install tell the truth about Claude Code, copy Antigravity's packs, and say how to start each program · 0.5.0 (setup/agents.py)

Run for real against empty scratch homes (`HOME=/home/claude/w/scratch/A3/fakehome...`), the two commands had three faults. `agents status` said the `formanything` server was "set (user scope)" for Claude Code in a home that had nothing: `claude mcp get formanything` ran in the folder the launcher had moved to, this repository, found the project's `.mcp.json` and answered 0 (its own output said "Scope: Project config"). `agents install --dry-run` left Claude Code's state file and a backup of it in the home, because asking Claude Code anything makes it write that file. And `install antigravity` said Antigravity gets the servers only, while `agy` 1.5.18's own help names `~/.gemini/config/skills/<name>/SKILL.md` as its global skills folder (and `~/.gemini/config/mcp_config.json`, which `agy mcp add` wrote here, as its servers file).

Claude Code keeps user-scope servers in the top-level `mcpServers` of `~/.claude.json` (`$CLAUDE_CONFIG_DIR/.claude.json` when set; seen by `claude mcp add --scope user` in a scratch home), so `status` and the "already set" test of `install` read that file and run no program: a dry run now writes nothing, and the answer cannot come from a project's file. A real `install` still uses `claude mcp add` and `remove`, now run in the home folder, never in a project. `install antigravity` copies the packs to `~/.gemini/config/skills`. `status` also says where it looked for a missing program, which command sets a missing entry or copies missing packs, that `--in` and `-- first message` work on every arm, and, last, that on Windows a first message belongs in `FORMANYTHING_MESSAGE` or a file named by `FORMANYTHING_MESSAGE_FILE`; it names `.agents/mcp_config.json` among the repository's own files.

Checked: in an empty home a dry run wrote no file; `install` then wrote all four programs' entries and packs, and a second run printed `already` on all twelve lines; `status` read each back as set and current; and each real program read what install wrote, from that home: `claude mcp list` (connected), `codex mcp list`, `cursor-agent mcp list` (ready) and `agy mcp list` (enabled). Whether Antigravity loads the copied packs needs a signed-in session and was not seen. Logged after the change's own commit, which went in while another lane's edit held this file.

---

## An arm gives its lent entry back when its terminal hangs up or it is told to stop · 0.5.0 (setup/agents.py)

An arm ignored Ctrl+C with `SIG_IGN` while its program ran, so that the program got the key and the arm lived on to give the entry back. A hangup (the terminal window closed) or a terminate still killed the arm at once, and an Antigravity or Cursor arm then left its `formanything` entry in the folder's file. There was also a quiet fault: an ignored signal stays ignored across `exec`, so the program itself started with Ctrl+C ignored (an interactive program that reads raw keys did not notice; `claude -p` through the arm could not be interrupted).

The arm now sets a Python handler that does nothing for SIGINT and SIGHUP (a caught signal is reset to its default in the child, so the program gets its own), and a handler for SIGTERM that passes it on to the program; it waits for the program, gives the entry back, and exits as a shell would, 128 plus the signal, for a program ended by one. `arm claude` without `--in` does the same. A SIGKILL still cannot be caught: that entry is left for the sweep (backend/HASHOUT_LOG.md, the lease).

Checked with an Antigravity stand-in that sleeps: a hangup to the arm's group, a terminate to the arm and an interrupt to the group each ended the program and left no entry (exit 129, 143 and 130); a SIGKILL to the arm left it, and the next arm's first lend swept it, the project's `git status` clean. On Windows SIGHUP does not exist and is skipped; that was not run. Logged after the change's own commit, which went in while another lane's edit held this file.

---

## A person's words reach Python through one expansion of %*, and a first message can skip the command line · 0.5.0 (../formanything.bat, claude, claude.bat, codex.bat, cursor.bat, antigravity.bat, cli.bat, mcp.bat, agents.bat, agents.py)

What 0.4.0 did on Windows: `formanything.bat` ran `set "ARG=%~2"` for every command, then for `cli`, `mcp`, `agents` and the four arms gathered the words with `shift` and `set REST=%REST% %1` and ran `call setup\<script>.bat %REST%`; `claude.bat` read the allowed tools through `for /f` and ran `claude ... %*`; the Python arm started the program with `subprocess.call`, and for a `.cmd` such as Codex from npm, Windows puts the interpreter in front of that too.

How the interpreter reads a line, in the order that matters here: first every `%...%` and `%*` is expanded, once, left to right, and the text it produced is not scanned for `%` again; then `& | < > ( )` and `^` are acted on, but only outside double quotes, each `"` switching between inside and outside; `!` is expanded last, and only when delayed expansion is on, which the registry value `DelayedExpansion` can make the default. `call` runs the first step a second time over the line it was given and doubles every caret, quoted or not.

So in 0.4.0: `call` expanded a `%PATH%` written inside a message, cut `100% done` up to the next percent sign, and turned a quoted `^` into `^^`; `set "ARG=%~2"` ran before the arms were dispatched, on the message itself with its outer quotes removed; `set REST=%REST% %1` was unquoted, and an empty `""` argument ended the list and dropped everything after it; with delayed expansion on, `!name!` in a message was expanded and a lone `!` vanished; and the arm's `subprocess.call` gave Codex's shim a line quoted by `list2cmdline`, whose `\"` the interpreter does not know.

Now:

- `formanything.bat` starts with `setlocal EnableExtensions DisableDelayedExpansion`, reads only `%~1` (the command word), and before anything reads `%~2` sends `cli` and `mcp` to `"%PYEXE%" backend\formanything_engine.py %*` and `agents` and the four arms to `"%PYEXE%" setup\agents.py launcher %*`. No `call`, no `shift`, no `set` holds a person's word. `%*` is the launcher's own line, command word first, which is already the engine script's syntax for `cli` and `mcp`; `launcher` hands `agents ...` to the agents script and an arm to `arm`. `cli` still needs the venv, as `cli.bat` does; `PYEXE` is the venv's Python, or `python` so that `mcp` can say why it does not start.
- `claude.bat`, `codex.bat`, `cursor.bat` and `antigravity.bat` do the same with `"%PYEXE%" setup\agents.py arm <kind> %*`; `claude.bat`'s `where claude`, `for /f` and `%ALLOWED%` are gone, because `arm claude` without `--in` does in Python what they did (Claude Code found as the engine finds it, `.mcp.json`, the read-only tools from the manifest, `CLAUDE_PROJECT_DIR`). `setup/claude` hands over to the same `arm claude`, so the two twins cannot drift. `cli.bat`, `mcp.bat` and `agents.bat` already handed `%*` over once; they gain `DisableDelayedExpansion` and `if not defined`, which reads the caller's folder without expanding it.
- `%*` is expanded once: a `%` in a quoted message stays as typed, a quoted `& | < > ( ) ^` stays literal, `!` is plain. Python receives the words split by the C runtime's rules, which is what `"..."` and `\"` were written for.
- Python starts the program through `agent_programs.windows_argv` (see backend/HASHOUT_LOG.md): an npm or pnpm shim as `node` and its script, any other batch file only with words the interpreter reads literally, otherwise a sentence and exit 1, before anything is lent.

What `%*` still cannot carry safely, and no batch file can: the interpreter counts quotes its own way, and the line reaches the batch file already quoted by whoever started it. PowerShell and most programs write an inner quote as `\"`, so `"5\" screen & more"` leaves ` screen & more` outside quotes and `more` runs; a caret typed at the interpreter's prompt (`^&`) is spent there and arrives as a bare `&`; a line break cannot be passed at all.
For a first message there is therefore a way around the command line: `FORMANYTHING_MESSAGE`, or a file named by `FORMANYTHING_MESSAGE_FILE` (on macOS and Linux it must belong to the person and not be writable by group or others; one final line break is dropped; UTF-8, a byte order mark allowed). No batch file names either variable, so the interpreter never expands them; they are only inherited, Python reads them in `first_message` and removes both from the program's environment. Given together with `--` on the line, the arm refuses with exit 2.

Python puts the first message where each program reads one, which was looked up on the real programs here: after `--` for Claude Code (2.1.332: `claude -p "--version"` printed the version, `claude -p -- "--version"` sent it as the message) and Codex (0.172.0: `codex -- --version` and `codex -- login` both went to the prompt); `agent -- <text>` for Cursor (2026.11.22-e9042b2: `cursor-agent -p -- status` ran its status command, `cursor-agent -p agent -- status` sent "status" as a prompt); `--prompt-interactive=<text>` for Antigravity (1.5.18: prompts come only from `-p`, `-i` or stdin, `agy -p -- hello` was refused as an unexpected argument, and `agy -p --version` took the next word as a flag, so the message is attached to the flag with `=`).

Checked on Linux, where the Unix twins and the Python side run for real: with stand-ins that record their argv and environment, `./formanything claude --in formodd -- "<message>"`, `FORMANYTHING_MESSAGE=... ./formanything codex --in formodd`, `FORMANYTHING_MESSAGE_FILE=<0600 file> ./formanything cursor|antigravity --in formodd` and `FORMANYTHING_MESSAGE=... ./formanything claude`, with a message holding a leading `--yolo`, quotes, `&`, `|`, `%PATH%`, `^`, `!`, `$(id)` and a newline, in a project under a folder named `weird & 100% !x`: each program started in the project with the message as one argument in its place, byte for byte, and neither variable in its environment; a 0666 message file was refused (exit 1); a message in the variable and after `--` was refused (exit 2).
`setup/agents.py launcher codex|claude ...` and `launcher agents allowed|status` (what `formanything.bat` runs) did the same. With the real programs, the same message through the arms reached Claude Code after `--`, Codex after `--`, Cursor as `agent -- <message>` and Antigravity as `--prompt-interactive=<message>` (read from `/proc/<pid>/cmdline`), each at its own sign-in or first-run screen. `./formanything agents check` is in step (it looks for each arm's `"%CMD%"=="<arm>"` in `formanything.bat`). Not run: any `.bat` file, since there is no Windows and no Wine here; the reading of the batch files above is reasoned from the interpreter's documented order, not observed. Logged after the change's own commit, which went in while another lane's edit held this file.

---

## The frozen engine carries the manual, and its self-check says so · 0.5.0 (setup/freeze_backend, ../backend/formanything_engine.py)

The first desktop app run (the `.deb` unpacked into a scratch folder, under Xvfb, 27 November 2026) showed the Docs pane's error "The manual could not be read: docs/MANUAL.md is not in this build". `app/services/manual.py` looks for `docs/MANUAL.md` in the frozen engine's resource folder first, and the freeze packed only the built window and the kit. The freeze now adds `docs/MANUAL.md` as `docs/`, and `--selfcheck` reports `manual` and fails without it, so a freeze that loses the manual stops at its own self-check instead of reaching a person. `freeze_backend.bat` hands over to this script, so it needs no change. Checked: `./formanything freeze`, then the frozen engine's and the source engine's `--selfcheck` both exit 0 with `"manual": true`.

---

## The desktop build honours FORMANYTHING_CARGO_TARGET as build_app does · 0.5.0 (setup/desktop_build, setup/desktop_build.bat)

`fa_rust_env` unsets `CARGO_TARGET_DIR` (a stale value in a person's shell must not send the build elsewhere), and `build_app` gives the folder back through `FORMANYTHING_CARGO_TARGET`. `desktop_build` did not, so `./formanything desktop build` always built into `src-tauri/target` and a machine that keeps one Rust folder for several apps compiled Tauri's 490 crates again. It now sets `CARGO_TARGET_DIR` from `FORMANYTHING_CARGO_TARGET` after `fa_rust_env`, and its closing line names that folder; formcompiler sets neither, so its builds are unchanged. The twin does the same with `if defined`; it was not run (no Windows here). Checked: with `FORMANYTHING_CARGO_TARGET=/home/claude/w/scratch/cargo-target`, `./formanything desktop build --config <file>` compiled only this crate (1 min 36 s) and wrote the bundles there.

---

## A Rust folder shared with another build is never cleaned for want of this app's mark · 0.5.0 (setup/lib.sh)

`fa_rust_fresh` cleaned the Rust folder whenever it held a `release` folder and no `.formanything-rustc` mark naming the current compiler. A folder that another app's build had filled (a shared `CARGO_TARGET_DIR`, as on the build machine of 27 November 2026, where FormBlocks builds into the same folder) has no FormAnything mark, so the first FormAnything build would have run `cargo clean` on the other app's work. It now cleans only when the mark exists and names another compiler; a folder without the mark gets one and is used as it is, since cargo itself rebuilds what an older compiler made. Checked: the first desktop build into the shared folder kept it and wrote the mark.

---

## Antigravity finds the formanything server in the repository · 0.4.0 (.agents/mcp_config.json)

Claude Code, Codex and Cursor each had the server named in a file they read when they open this folder; Antigravity had none, which the kit's new clause 6.17 asks for. `.agents/mcp_config.json` starts the launcher through `sh -c` from the repository's top, as `.codex/config.toml` does, since Antigravity gives no folder variable. `agents check` still flags only a lent `_tab` entry left behind, so this entry never reads as one. Checked: `./formanything agents check` in step, `formapp.py validate .` 0 MUST and 0 SHOULD.

---

## ./formanything claude --in works on an app being made · 0.4.0 (setup/claude, setup/claude.bat)

With `--in <folder or project id>` first, the Claude Code arm hands over to `agents launch claude`; without it, it opens Claude Code in this repository as before. Python is found before the check for `claude`, since the launch finds Claude Code itself (override, PATH, install folders, the login shell) and says where it looked. The twin keeps the caller's folder in `FORMANYTHING_CALLER_DIR` before moving to the repository, as the other arms do. Checked here: `./formanything claude --in formdemo` with a stand-in listed the projects through the server it was given, and `./formanything claude --version` still reached the real Claude Code 2.1.332 through the old path. The twin was not run.

---

## agents launch also starts Claude Code in another folder · 0.4.0 (setup/agents.py)

`./formanything claude` opens Claude Code in this repository only, where `.mcp.json` names the server. To work on an app being made, `agents launch claude --in <folder or project id>` starts it there with the `formanything` server given inline to `--mcp-config` (the launcher's path and `["mcp"]`, with `FORMANYTHING_HOME` and `FORMANYTHING_PORT` when set: no secret, the server reads the agent token itself), the read-only tools from the manifest allowed, the packs through `--plugin-dir` on the data folder's `agent-skills`, and a short note that says where it was started and which pack to read first. The note comes last because `--mcp-config` and `--allowedTools` take several values and would swallow a prompt given after them. Checked with a stand-in for `claude` in a scratch project: started there, found the inline entry, listed the projects through it, the plugin folder and the note in its arguments. The real Claude Code was not started this way (not signed in here).

---

## agents check covers what each of the four programs reads here, and the manifest's dock is the dock as it is · 0.4.0 (setup/agents.py, agents/manifest.json)

`agents check` read `.mcp.json`, `.cursor/mcp.json` and the Codex server's command only. It now also fails when the Codex entry stops naming `FORMANYTHING_HOME` in `env_vars`; when `AGENTS.md`, `CLAUDE.md` or `.cursor/rules/formanything.mdc` is missing or stops naming what an agent needs from it (the driving pack, the config files, `alwaysApply`); when a dock tab's `_tab` entry was left in this repository's `.agents/mcp_config.json`; when an arm (`setup/claude`, `codex`, `cursor`, `antigravity`) is missing, not executable or without its `.bat` twin, or either launcher does not dispatch it; and when the adapter's `PROGRAMS` stops offering one of the four. The manifest's `dock` now says `bottom` and `right` (the adapter no longer forbids the right) and lists the read-only `agent` tab, found by the adapter's handling of that kind. The manifest was rewritten from the server's answer with this file's own `manifest()`; the tool reference in `skills/` also drifted with other lanes' new tools and was left to the lane that owns `skills/`. Checked: the check on this tree reported no problem beyond that drift; on a scratch copy with the Codex names, the rule and two arms removed and a tab's entry left behind it named each of the five.

---

## Codex passes the data folder and the port to the formanything server · 0.4.0 (.codex/config.toml)

Codex starts an MCP server with a short list of variables (the path, the home folder, the locale and a few more) plus the ones its entry names in `env_vars`. Without `FORMANYTHING_HOME` the server looked for the agent token and the running engine in the default data folder, so a person who runs FormAnything on another data folder or port got a server that could not reach their engine. The entry now names `FORMANYTHING_HOME` and `FORMANYTHING_PORT`; a name that is not set is skipped. Checked with Codex 0.172.0 from npm: the file copied into a scratch Codex home was read by `codex mcp get formanything --json` with both names in `env_vars`.

---

## agents status says, program by program, whether it is here and how to start it · 0.4.0 (setup/agents.py)

`agents status` told where FormAnything was registered but not whether the program itself was on the computer. It now asks the engine's own `agent_programs` (the same finding and the same `--version` the dock's status uses, so the two never disagree) and prints, for each of the four, the program's path and version and whether it is signed in (Claude Code and Codex answer; Cursor and Antigravity print that it is not known here), or that it does not start and why, or the install line; then the arm that starts it from the command line and that the dock's button opens it in the open project. Checked here: real Claude Code 2.1.332 and Codex 0.172.0 shown with their versions and "not signed in", a stand-in `agy` through its override, and Cursor "not installed" with its install line.

---

## Cursor opened here gets a rule that points it at the laws and the packs · 0.4.0 (.cursor/rules/formanything.mdc)

Claude Code reads `CLAUDE.md` and the mirrored packs in `.claude/skills`, Codex reads `AGENTS.md` and `.agents/skills`; Cursor's own instructions file is a rule under `.cursor/rules`, and the repository had none, so a Cursor session here started without the laws. `formanything.mdc` is always applied and is short on purpose: read `AGENTS.md` and `CLAUDE.md`, the server and where its tools are listed, the three packs and when each is read, what is generated, which tools wait for the person, and the Cursor arm for working in another folder. It repeats no law, so it cannot drift from them.

---

## setup/antigravity is the Antigravity arm · 0.4.0 (setup/antigravity, setup/antigravity.bat)

`./formanything antigravity [--in <folder or project id>] [args]` is `agents launch antigravity`: `agy` in the folder with `formanything` lent into its `.agents/mcp_config.json` (mode 0600) until it ends, every other entry kept, the file removed again when the arm made it. Checked here with a stand-in in a scratch project: entry found, projects listed through it, no file left; a folder that is neither a folder nor a listed project is refused with exit 1. Antigravity itself and the twin were not run.

---

## setup/cursor is the Cursor arm · 0.4.0 (setup/cursor, setup/cursor.bat)

`./formanything cursor [--in <folder or project id>] [args]` is `agents launch cursor`: `cursor-agent` in the folder with `formanything` lent into its `.cursor/mcp.json` until it ends. Checked here with a stand-in: it found the entry (mode 0600) and listed the projects through it, and the project's file was its committed bytes afterwards; with no Cursor on the PATH the arm said where it looked and the install line, exit 1. Cursor itself and the twin were not run.

---

## setup/codex is the Codex arm · 0.4.0 (setup/codex, setup/codex.bat)

`./formanything codex [--in <folder or project id>] [args]` is `agents launch codex`. The twin keeps the folder it was called from in `FORMANYTHING_CALLER_DIR` before it moves to the repository, as the root launcher does, so the default folder is the caller's on Windows too. Checked here: `setup/codex --in formdemo` with a stand-in through `FORMANYTHING_CODEX_BIN`, and the real Codex 0.172.0 from npm, run as `setup/codex --in formdemo mcp list --json`, listed the `formanything` server the arm gave it with its `env_vars` and time limits. The twin was not run (no Windows here).

---

## agents launch starts Codex, Cursor or Antigravity in a folder with FormAnything registered for the run · 0.4.0 (setup/agents.py)

`./formanything claude` opened Claude Code in this repository; the other three programs had no such arm. `agents launch codex|cursor|antigravity [--in <folder or project id>] [args]` finds the program the way the engine does (its `FORMANYTHING_<PROGRAM>_BIN` override, the PATH, the usual install folders, the login shell's PATH), starts it in the folder (default: where the launcher was called from, `FORMANYTHING_CALLER_DIR`; a project id is looked up in FormAnything's list) and registers the launcher's `mcp` as `formanything` for that run only. Codex gets it as `-c` overrides, with `env_vars` naming `FORMANYTHING_HOME` and `FORMANYTHING_PORT` when they are set, because Codex passes a server only the variables it names and the server finds the agent token and the engine by them. Cursor and Antigravity read their servers from the folder, so the entry is lent into `.cursor/mcp.json` or `.agents/mcp_config.json` with the engine's own `lend` and given back with `give_back` when the program ends, whatever was in the file before kept byte for byte. The launcher ignores Ctrl+C while the program runs, so the program gets it and the entry is still given back. Checked here with stand-ins for all three in a scratch project: each started in the project, found the entry and listed the projects through it, and `git status` was clean afterwards, also when the folder's `.cursor/mcp.json` already held a `formanything` entry.

---

## The frozen engine carries the spec templates · 0.3.0 (setup/freeze_backend)

`--collect-submodules app` takes the engine's Python modules only, and `spec_init` reads `app/templates/spec/SPEC.md` and `PROVENANCE.md` beside its module, so a frozen engine would have had no papers to write. The freeze now adds `--collect-data app`, which takes every file of the package that is not code (today those two). To find what the engine reads at run time, an engine from source was started under an audit hook that wrote down each file it opened inside the repository (outside the venv), then made a project, started its spec, ran a check, and read the contract, the family, a family app's skills, the spec, the tree, a file, the MCP state and the contract resource: it opened the two templates, `kit/CONTRACT.md` and `frontend/dist/index.html`, and the kit and the window are already bundled whole. Then `./formanything freeze` ran here (PyInstaller 6.22.3, self-check passed); the archive lists both templates, and the frozen engine, started on its own with a scratch data folder, made a project and wrote `spec/SPEC.md` and `spec/PROVENANCE.md` into it.

---

## The tool reference's table of contents is named Contents · 0.3.0 (setup/agents.py)

The skill validator of god-tier-skill-creator asks a reference file over 100 lines to carry a table of contents and recognises it by its heading; `## Index` was not recognised, so the driving pack carried a warning (D4) on its 400-line `references/tools.md`. The generator now writes `## Contents`; `agents sync` rewrote the reference and its two mirrors, and the validator passes the pack with no warning.

---

## agents sync and check never reach a running engine · 0.3.0 (setup/agents.py)

`sync` and `check` ask the MCP server for `initialize` and `tools/list` only, which are the same in every process, yet they started it as an agent would, so it looked for a running engine and could forward to one. The review of the joined lanes reported 401 from that path while the app ran from another data folder. The server is now started with `--local`: the answers come from this checkout's table alone, whatever runs on the ports, and no token is read. The 401 itself was not reproduced here (the server forwards only to an engine of its own data folder, and `tools/list` is never forwarded); with an engine on 8275 and the data folder `/tmp/fa-data-join`, `agents sync` and `agents check` were run from the default data folder, with `FORMANYTHING_PORT=8275`, and with both set: in step, exit 0 each time.

---

## agents check compares the registry entry's agents block · 0.3.0 (setup/agents.py)

`apps/formanything.json` says `agents: {"skills": "skills", "mcp": true}`, and formcompiler and the family's spec trust it. Clause 11.5 asks that it name the skills folder and say `mcp` true exactly when the manifest has a server; the contract's checker reads that from the manifest, which may be stale between syncs. `sync` and `check` now compare the entry with what they just read: the packs' folder, and whether the server listed any tool. The entry itself stays hand-written, as the owners copy it. Checked by calling `entry_problems` with no tools (reported) and with one (clean), and `agents check` against the real server.

---

## The manifest reads the dock FormAnything ships · 0.3.0 (setup/agents.py)

The dock lane's adapter gives its tabs as `builtin: pty ? ALL_TABS : ['chat']` and turns right docking off with `canDockRight: () => false`, which the first reader missed: it looked for a list written inline and for the placement mode only, so the manifest said `tabs: []` and `positions: ["bottom", "right"]`. The reader now resolves an upper-case constant named in the `builtin` expression to its array and joins every name the expression can give, in order, and keeps only `bottom` when the adapter says the dock cannot go right. Against the adapter as it stands it reads `positions: ["bottom"]` and `tabs: ["chat", "shell", "claude", "codex", "cursor", "antigravity"]`. The reference's count line also says "1 of which waits" with one approval-gated tool. Checked by calling `dock()` and `reference()` against the real server over stdio.

---

## The launcher's serve arm · 0.3.0 (setup/serve, setup/serve.bat, ../formanything, ../formanything.bat)

`serve` is the one command of clause 2.3 the launcher still lacked. As form.ext's does, it runs the engine alone without reload (`FORMANYTHING_RELOAD=0` through `backend/boot_backend`), and the engine serves `frontend/dist` from its own address, which its Origin check already accepts; the window is built first when `frontend/dist/index.html` is missing. It prints the address it opens on, which follows `FORMANYTHING_PORT`. Checked with `bash -n`, and `./formanything serve` on port 8272 with a data folder under `/tmp`: the window was built, `/` answered the built page and `/api/health` answered 200; the process was stopped by its id. The batch file was not run (no Windows here).

---

## ci.yml checks FormAnything against its own contract · 0.3.0 (../.github/workflows/ci.yml)

The kit job now ends with `python3 -I kit/tools/formapp.py validate .`, the checker on this repository. It exits 1 on any MUST failure and 0 when only SHOULD clauses do not hold, so once the eight clauses FormAnything failed at 0.2.0 are closed, a change that breaks one fails the job, and the SHOULD findings (the template's own names inside `kit/`, for one) are printed without stopping it. Checked by parsing the workflow and running the command here; the workflow itself was not run on GitHub.

---

## ci.yml runs agents check · 0.3.0 (../.github/workflows/ci.yml)

A job of its own installs the engine's pinned packages into the runner's Python 3.12 and runs `./formanything agents check`, which starts the real MCP server, so a pull request that changes a tool without running `agents sync`, edits a mirror instead of `skills/`, breaks a pack's format gate or touches the dock module fails (clause 5.4). No venv is made: `setup/agents` falls back to the runner's Python, which has the packages. Actions are pinned to the same commits as the other jobs. Checked by reading the file back and running `./formanything agents check` here; the workflow itself was not run on GitHub.

---

## install says the formMCP sentence once · 0.3.0 (setup/agents.py)

`agents install` said that formMCP was not installed under each of the four programs, four identical lines in a run with nothing else wrong. It now says it once, after the last program. Checked with `agents install --dry-run` and a real `agents install` into a scratch home under `/tmp` (Claude Code at user scope, Codex's file appended after a section it already had and backed up first, Cursor's and Antigravity's files written, the driving pack copied); a second run printed `already` for every line; `agents status` read it all back; an unknown program name exits 2. A dry run writes no file of ours, but `claude mcp get` itself may create Claude Code's own state file in a home that had none.

---

## The doctor checks the agent kit · 0.3.0 (setup/doctor, setup/doctor.bat)

With the venv present the doctor runs `setup/agents.py check` quietly and prints `ok agents` when the server answers and the manifest, the tool reference and the mirrors match it, or a warning that names `./formanything agents check`, which says what drifted. It is a warning, not a failure: the window and the engine run without an agent. It also says whether the `claude` command is on the path, which `./formanything claude` and the dock's Claude Code tab need. `doctor.bat` does both the same way. Checked with `bash -n setup/doctor` and `./formanything doctor` (exit 0). `doctor.bat` was not run (no Windows here).

---

## ./formanything claude · 0.3.0 (setup/claude, setup/claude.bat, setup/agents.py, ../formanything, ../formanything.bat)

form.ext's `claude` command, with one change of source. It starts Claude Code in the repository with `--mcp-config .mcp.json` and `CLAUDE_PROJECT_DIR` set, so the `formanything` server (and `formmcp`) are there without an install, and passes `--allowedTools` with the tools that only read, so an agent reads without a question while every tool that can change something still asks. form.ext asks its engine for that list; here `agents.py allowed` reads it from `agents/manifest.json` (`mcp.read_only`, as `mcp__formanything__<tool>`), the file the sync wrote from the server's own annotations, and adds formMCP's read tools only when formMCP is found. With no manifest it stops and says to run the sync. Every further argument goes to `claude`. Checked with `bash -n`, `agents allowed` and `./formanything claude --version`. The batch file was not run (no Windows here).

---

## The launcher's agents arm · 0.3.0 (../formanything, ../formanything.bat)

`./formanything agents ...` hands every argument to `setup/agents`, and `formanything.bat` sends `agents` to the same argument-gathering label as `cli` and `mcp`, so `agents install --dry-run codex` arrives whole. The help lists `sync [--check]`, `check`, `install [--dry-run]` with the four program names, and `status`, the commands clause 2.2 and 6.5 ask for. Checked with `bash -n`, `./formanything help` and `./formanything agents check`. The batch file was not run (no Windows here).

---

## The agents script · 0.3.0 (setup/agents.py, setup/agents, setup/agents.bat)

Adapted from form.ext's `setup/agents.py`, with one change of source: form.ext imports its engine's catalogue to write the manifest, while this script asks the server itself. `sync` starts `backend/formanything_engine.py mcp` with the Python running the script (the engine venv's, through `setup/agents`), speaks the protocol over stdio (`initialize`, `notifications/initialized`, `tools/list` with every page of `nextCursor`), and writes what that answer says, so the manifest and the reference can only name tools an agent really gets. A tool is read-only when its `annotations.readOnlyHint` is true. It is approval-gated only when the tool says so in its `_meta` (`formanything/approval`, `approval_gated` or `approval` true); the protocol has no standard field, and form.ext's habit of calling every writing tool gated would claim a wait the engine may not make (clause 6.4). `http` joins `transports` only when a router under `backend/app/routers/` declares `POST /mcp`.

`dock` is read from the window's source, not written here: `present` when `frontend/src/dock/MANIFEST.json` exists, `positions` from the module's `DockSide` type (cut to `bottom` when the adapter's placement mode is not `own`, the one mode that moves the dock), `tabs` from the adapter's `builtin` list. `skills` lists the packs in `skills/` in sorted order with their sub-skills. The tool reference goes to `skills/formanything-driving/references/tools.md`: an index, then one section per tool with its read flag and an argument table from its input schema; angle brackets in the server's text become square ones so the pack passes its own gate.

`sync` also mirrors every pack into `.claude/skills` and `.agents/skills` (and removes a mirror whose pack is gone), and reports, without fixing: the format gates of god-tier-skill-creator (front matter name equal to the folder and at most 64 characters, description at most 1024, no tag, emoji, em or en dash, no archive, at most 200 files and under 30 MB), the dock module against its hash list, and the three project files against the launcher. `sync --check` and `check` change nothing and exit 1 on drift or on any of those; when the server does not start both exit 1 and leave the files alone. `install` and `status` are form.ext's, with these names: the `formanything` server at the launcher's absolute path, `formmcp` when found (`FORMMCP_BIN`, the path, the usual install folders, a checkout beside this one), Claude Code at user scope through its own `mcp add`, Codex's `config.toml` (under `CODEX_HOME` when set), Cursor's `~/.cursor/mcp.json`, Antigravity's `~/.gemini/config/mcp_config.json` (a server of the same name that this script did not write is left alone). Every pack except the harness is copied to `~/.claude/skills` and `~/.agents/skills`; the harness is for changing FormAnything's own code and stays in the repository. Files are backed up before a change and a second run changes nothing. The help text is the module's docstring, printed by `help`. Checked with `bash -n setup/agents`, `agents check` before the engine's server existed (exit 1 with the server's own message), and the stdio client run against the template's server under `/tmp` (nine tools, three read-only, reference written).

---

## Cursor's project file · 0.3.0 (../.cursor/mcp.json)

Cursor reads `.cursor/mcp.json` in the opened folder and expands `${workspaceFolder}`, so the `formanything` server is the launcher at that folder with `mcp`, and `formmcp` comes from the path. With this file clause 6.2 holds whole: both project files register the server and `.claude/settings.json` already turns attribution off. Checked with `json.load` and `formapp.py validate .`.

---

## Codex's project file · 0.3.0 (../.codex/config.toml)

Codex reads `.codex/config.toml` in a trusted project. Its `command` gets no project variable, so the `formanything` server runs `sh -c` and finds the launcher at the git top level, or the current folder outside git, as form.ext's does; `formmcp` comes from the path. Timeouts are form.ext's: 90 seconds to start (a first run may import the engine's packages cold) and 600 per tool (a check of a large app). The file carries no comments, by the laws. Checked with Python's `tomllib` (it parses, two servers) and `formapp.py validate .` (6.2 holds for Codex).

---

## .mcp.json starts the launcher's server · 0.3.0 (../.mcp.json)

An agent program started in this folder reads `.mcp.json` and gets two stdio servers: `formanything`, which runs `${CLAUDE_PROJECT_DIR:-.}/formanything mcp` (the project variable so it works from any subfolder, `.` when the variable is unset), and `formmcp`, the family hub, as `formmcp mcp` from the path, the same pair form.ext registers. The hub entry simply fails to start where formMCP is not installed, which the client shows as one server down and does not stop the other. Clause 6.1 asks for the server named `formanything`; it holds now. Checked with `formapp.py validate .` (6.1 no longer reported).

---

## The launcher's mcp arm · 0.3.0 (setup/mcp, setup/mcp.bat, ../formanything, ../formanything.bat)

`./formanything mcp` runs `setup/mcp`, which runs `backend/formanything_engine.py mcp` with every argument, the entry the frozen sidecar answers too, so `.mcp.json`, Codex, Cursor and an installed client all start one server. stdout belongs to the protocol: the script prints nothing of its own there, and its refusals go to stderr through `fa_die`. It prefers the engine venv's Python and falls back to any Python 3.12 or newer, so an agent can at least hear why the server does not start before the install has run. The batch twin does the same, and `formanything.bat` now sends `cli` and `mcp` to one label that gathers every argument after the command word (the reason is the `cli` entry below) and runs `setup\<command>.bat`. Checked with `bash -n`, `./formanything help`, and `./formanything mcp` before the engine's server existed (it said so on stderr and exited 2). The batch files were not run (no Windows here).

---

## The freeze bundles the kit without installs · 0.2.0 (setup/freeze_backend)

The sidecar carries `kit/` because `projects new` and `check` run its tool. The freeze added the folder as it stood, and in a working checkout the template inside it holds its own `node_modules` and `venv` once someone installs it, 206 MB here against 1.5 MB of kit, all of which would have gone into every desktop build. The freeze now copies the kit into `backend/build/kit` first, without `node_modules`, `venv`, `.venv`, `dist`, `target`, `__pycache__`, `.git`, `.vite`, compiled Python, logs and `.DS_Store` (the template's own `never_copied` folders), keeping links as links, and bundles that copy as `kit`. `backend/build` is already ignored and removed by `clean`. Checked with `bash -n setup/freeze_backend` and the copy step run on its own (1.5 MB, no install folders). The whole freeze was not run here: PyInstaller is not installed and a desktop target is not built in this sandbox.

---

## The doctor checks the command line and the kit's tool · 0.2.0 (setup/doctor, setup/doctor.bat)

`kit/tools/formapp.py` joins the files a checkout must have (FAIL when missing): the engine's `new` and `check` run it. With the venv present, the doctor runs `formanything_engine.py cli --version` from `backend/` and prints `ok command line`, or a warning that says to install, so a broken command line shows before a person relies on it. It runs `formapp.py new --help` under `-I` with the Python it found and warns when the kit has no `new` yet, since `projects new` cannot run without it; the kit is written by another lane and this keeps the two honest with each other. `doctor.bat` gains only the file check, as its other checks are presence checks too. Checked with `bash -n setup/doctor` and `./formanything doctor` (exit 0, all three new lines ok). `doctor.bat` was not run (no Windows here).

---

## The launcher's cli arm · 0.2.0 (../formanything, ../formanything.bat)

The launcher lists only commands that work (DEV_PLAN revision v0.2.0), so `cli` joins it now that the command line exists: `./formanything cli ...` runs `setup/cli` with every argument. Before it changes to the repository the launcher exports `FORMANYTHING_CALLER_DIR` (kept when already set), so relative paths given to the command line mean the folder the person was in. `formanything.bat` sets the same variable before its `cd /d` and sends `cli` to a label that gathers every argument after the word `cli` with `shift`, because a batch file's `%*` does not move with `shift` and the `%2`...`%9` the other arms use would cut a long `projects new` at eight words; an empty argument ends the list. Checked with `bash -n`, `./formanything help`, and `cli projects list` and `cli projects forget` run from `/tmp`. The batch file was not run (no Windows here).

---

## The command line script · 0.2.0 (setup/cli, setup/cli.bat)

`setup/cli` runs the engine's command line, `backend/formanything_engine.py cli ...`, with the engine venv's Python, the same entry the frozen sidecar answers, so a source run and a packaged app take one path into `app.cli` (`backend/HASHOUT_LOG.md`, `#cli`). It needs the venv because a call with no running engine runs the engine's routes in-process, which imports FastAPI; without the venv it says to run the install. It keeps `FORMANYTHING_CALLER_DIR`, the folder the person typed the command in, which the launcher sets before it changes to the repository, so `projects open ../app` and `check .` mean what the person meant; run on its own it takes its own working folder. `cli.bat` is its twin: it sets the caller folder before `cd /d` and passes every argument through with `%*`. Checked with `bash -n setup/cli` and `projects open fa-proj` run from `/tmp`. `cli.bat` was not run (no Windows here).

---

## Ports move to 6269, 6270 and 8269 · 0.2.0 (setup/lib.sh, setup/boot_all.bat, setup/install_all.bat, ../formanything)

The owner chose new ports on 26 November 2026: window 6269, preview 6270, engine 8269. `lib.sh` writes them once, the Windows twins and the launcher's help say the same, and `FORMANYTHING_PORT` still moves the engine. The older entries below state the new numbers in place, except the entry on the move to the 5660 block, which records what was decided then. Checked with `bash -n` on `lib.sh` and the launcher and `./formanything help`.

---

## The doctor names missing desktop icons · 0.1.0 (setup/doctor, setup/doctor.bat)

A desktop build stops when an icon that `tauri.conf.json` lists is missing (src-tauri's `#icons`), so the doctor now warns first. `doctor` reads `bundle.icon` from `tauri.conf.json` with the Python it already found (under `-I`) and prints one `warn   desktop icons` line naming every missing file, or `ok   desktop icons`. It is a warning, not a failure: the window and engine run from source without icons. `doctor.bat` checks the same five names as a fixed list, since a batch file has no JSON reader; the two lists must change together with `tauri.conf.json`. Checked with `bash -n setup/doctor` and `./formanything doctor`, which printed the warning with all five files and exited 0. `doctor.bat` was not run (no Windows here).

---

## Scripts change no tracked file, and carry no linter comment · 0.1.0 (setup/install_all, setup/lib.sh)

`install_all` ran `chmod +x` on the launchers, `backend/boot_backend` and the extensionless `setup/` scripts. Those bits are already recorded in git (mode 100755), and a script must not change tracked files: on a checkout with `core.fileMode` off, or on a copy, it would show every script as modified. The two lines are gone; instead `install_all` runs `install_backend` and `install_frontend` through `bash`, as the launcher runs every script, so a copy that lost its bits still installs. `lib.sh` carried a `# shellcheck disable=SC1090` comment above the venv `source`; scripts carry no comments, so it is gone. `install_all.bat` had neither. Checked with `bash -n setup/install_all setup/lib.sh`, `./formanything install` (exit 0, no tracked file changed) and `./formanything doctor` (exit 0). The older entries below are corrected in place.

---

## One name for the engine's port · 0.1.0 (setup/lib.sh, setup/boot_all, setup/desktop_dev, setup/doctor)

`lib.sh` kept the engine's port in a shell variable of its own, `FORMANYTHING_ENGINE_PORT`, and never exported it, while Vite read that name from its environment and the engine read `FORMANYTHING_PORT`. Setting `FORMANYTHING_PORT` moved the engine and left the window's proxy on the default, so `/api` broke. form.ext's engine, shell and documents use `FORMEXT_PORT`, so the one name here is `FORMANYTHING_PORT`: `lib.sh` gives it its default and exports it, `boot_all`, `desktop_dev` and `doctor` probe it, and the engine and Vite started from `boot_all` both read it. The Windows twins pass the person's environment through unchanged.

---

## Ports move to the 5660 block · 0.1.0 (setup/lib.sh, setup/boot_all.bat, setup/install_all.bat, ../formanything)

The window, its preview and the engine were first placed at the bottom of formsubstrate's block, which owns 5650 to 5659 (formslot's contract, section Ports, and formsubstrate's `vite.config.ts`), so the two apps could not run side by side. The family keeps its blocks by tens: 5620 formMCP, 5630 formskills, 5640 formslot and form.ext, 5650 formsubstrate, 5660 FormAnything. `lib.sh` now writes window 5660, preview 5661 and engine 8660, and the Windows twins and the launcher's help say the same. The older entries below are corrected in place.

---

## The window boot runs Vite itself, not through npm · 0.1.0 (setup/boot_frontend)

`boot_frontend` ran `npm run dev`. Run under `boot_all` and stopped with TERM, the engine stopped but Vite stayed behind holding the window's port: npm started Vite through `sh -c` and the signal reached npm and the shell, not Vite. It now runs `node node_modules/.bin/vite` with `exec`, as form.ext's launcher does, so the process `boot_all` stops is Vite itself. Seen here: `./formanything` in the background, both ports answering, TERM to `boot_all`, both ports free. The `.bat` twin keeps `npm run dev`, since it runs in its own console window that a person closes.

## The launcher · 0.1.0 (../formanything, ../formanything.bat)

`./formanything` is a dispatcher over `setup/`, FormCAD's form: one line per command, each handing over with `exec` and every argument, so a script can be run on its own and the launcher holds no logic of its own beyond `version` and `help`. Each script is run through `bash`, so a lost executable bit does not stop the launcher. It lists only the commands that work at 0.1.0: `boot` (also no command and `dev`), `install [--lite]`, `install-desktop`, `backend`, `frontend`, `build`, `freeze`, `desktop dev|build`, `doctor`, `clean [--all]`, `version`, `help`. `mcp`, `cli`, `agents`, `serve` and `test` are left out on purpose: a listed command must work, and those arrive with the engine's operations, the MCP server and the agent kit in later versions. `desktop build` passes everything after it to `setup/desktop_build`, which passes it to `tauri build`, because formcompiler runs `./formanything desktop build --config <file>`. `version` reads `frontend/src/version.ts` as FormCAD's does and adds the short commit when run in a git checkout. An unknown command prints the usage and exits 2.

The Windows twin dispatches to the `.bat` twins the same way; `desktop build` passes its remaining arguments (`--config <file>`) through, as FormCAD's does.

## Desktop window in development · 0.1.0 (setup/desktop_dev, setup/desktop_dev.bat)

A debug shell does not start the sidecar: as form.ext's does, it opens `devUrl` (http://localhost:6269) and the window talks to the engine from source on 8269 (see `src-tauri/HASHOUT_LOG.md`). So `desktop dev` starts `boot_all` in the background when either port is silent, waits up to a minute for both, and runs `tauri dev --no-dev-server-wait` (no `beforeDevCommand` is configured, so Tauri must not wait for a server it did not start). The engine and window it started stop with it; ones that were already running are left alone. Tauri's build step refuses to run when an `externalBin` file is missing, even in development, so the sidecar for this target is frozen first when it is not there, as FormCAD's `desktop_dev` does. On Windows the twin opens the two consoles of `boot_all.bat` and leaves them open.

## The desktop build for a person · 0.1.0 (../build_app, ../build_app.bat)

`./build_app` is the family's start-to-finish desktop build at a person's own computer, FormCAD's 0.31.0 version in its steps: check the tools (and install Rust with rustup into `~/.cargo` when there is none, without touching the shell profile), install the engine and the window if needed, install PyInstaller, build the window, freeze the engine, run `tauri build`, then on macOS pack a disk image with `hdiutil`, copy the app to `/Applications` (or `~/Applications`) unless `--no-install`, and on Linux print the `.deb` and its `apt` line (`--install` runs it). `--config FILE` goes to `tauri build` as given, as in FormCAD. The product name and version are read from `src-tauri/tauri.conf.json`, so the script names the bundle the shell lane chose and has no second copy of either. On macOS without `APPLE_SIGNING_IDENTITY` the app is ad hoc signed. Linux builds the `.deb` only by default (`FORMANYTHING_BUNDLES` picks others), as form.ext does, because the AppImage step is slow and needs more system tools. Every line goes to `build_app.log`.

The Windows twin parses the same options (`--install` and `--no-install` are accepted and do nothing there), runs the setup `.bat` scripts in order, logs to `build_app.log` and needs Git for Windows' bash for the freeze.

## One-command install · 0.1.0 (../formanything_oc_install, ../formanything_oc_install.bat)

The family names its install `<app>_oc_install`, and the README's first command is this one. It is FormCAD's: a thin hand-over to `setup/install_all` with the arguments, so `./formanything_oc_install`, `./formanything install` and formcompiler's `./formanything install --lite` are the same install. It runs the script through `bash` because this file is the one a person runs right after a download, when executable bits may already be lost; the launcher and `install_all` run every script through `bash`, so a lost bit stops nothing.

## The check workflow · 0.1.0 (../.github/workflows/ci.yml)

Four jobs, each a consistency or build check, none a test of behaviour: `frontend` (`npm ci`, `npm run typecheck`, `npm run build` in `frontend/`, Node from `.nvmrc`), `backend` (install `backend/requirements.txt`, `compileall` over `backend/app` and the engine entry, then `python backend/formanything_engine.py --selfcheck`), `scripts` (`bash -n` and the executable bit on every tracked file whose first line is a shell shebang, FormCAD's loop) and `kit` (`kit/tools/kit_hashes.py --check` and `kit/tools/formapp.py --version`, both under `python3 -I` so nothing in the checkout's folders is imported by accident). It runs on pushes to `main` and to `compile_v*` branches, because formcompiler's build gate needs every listed check green on the commit a `compile_v` branch points at, and on every pull request. Permissions are `contents: read` and checkout keeps no credentials. Every action is pinned to the full commit SHA formcompiler's own workflows use (checkout v7.0.1, setup-node v7.1.0, setup-python v7.1.0), with the version as a trailing comment. No `run:` script holds a `${{ }}` expression. None of it has run on GitHub yet: there is no pull request.

## Desktop build, and --config for formcompiler · 0.1.0 (setup/desktop_build, setup/desktop_build.bat)

`./formanything desktop build` is the step formcompiler's `contract` build mode runs, as `./formanything desktop build --config <file>`, after `install --lite` and `install-desktop`. It builds the window, freezes the engine into the sidecar and runs `tauri build` with every argument passed through unchanged, so formcompiler's `--config` file (signing, updater and bundle settings it owns) reaches Tauri exactly as given; `--config` without a value is refused here rather than by Tauri with a less clear message. It does not copy, install or open the app: that is `build_app`, for a person at their own computer. FormCAD's `desktop_build` is the model; its icon step is left out because the shell lane commits `src-tauri/icons/`. `fa_rust_fresh` cleans the Rust folder once when the compiler changed since the last build. The Windows twin passes `%*` through, so `--config <file>` reaches Tauri there too.

## Engine freeze · 0.1.0 (setup/freeze_backend, setup/freeze_backend.bat)

form.ext's freeze, the closest relative's: PyInstaller 6.22.3, one file, named `formanything-engine`, copied to `src-tauri/binaries/formanything-engine-<target triple>[.exe]`, the name Tauri's `externalBin` looks for, then run once with `--selfcheck` against an empty temporary `FORMANYTHING_HOME` so a broken freeze stops the build here and not on a person's machine. The target triple comes from `rustc -vV` or `FORMANYTHING_TARGET` (formcompiler's cross builds set it). The window build goes in as `frontend_dist` and `kit/` as `kit` when it exists, the two names `backend/app/services/paths.py` looks for under `sys._MEIPASS`. `app`, `uvicorn` and `websockets` are collected whole because routers are found at run time by `pkgutil`, which PyInstaller cannot follow. On Windows the engine is frozen without a console window (`FORMANYTHING_ENGINE_WINDOWED=0` keeps it for debugging).

FormCAD freezes a folder into `src-tauri/engine` instead, which suits its large native packages; FormAnything's engine is two pure packages, so the one-file sidecar is simpler and is what the shell lane set up (`src-tauri/binaries/`). The Windows twin runs this script through Git for Windows' bash, as form.ext's `build_app.bat` does, so the freeze has one definition.

## Clean · 0.1.0 (setup/clean, setup/clean.bat)

Removes what a build makes and nothing a person wrote: `frontend/dist`, `backend/build`, `backend/dist-engine`, `src-tauri/target`, `src-tauri/gen`, `src-tauri/engine`, the frozen engine files in `src-tauri/binaries/` (the folder's `.gitkeep` stays), `build_app.log` and the Python caches under `backend/` and `kit/`. `--all` also removes `frontend/node_modules` and `backend/venv`, so the next `./formanything` installs again. Every path is one the root `.gitignore` already ignores. Both the sidecar folder (form.ext's one-file layout) and `src-tauri/engine` (FormCAD's folder layout) are cleaned, so the script stays right whichever the shell uses.

## Doctor · 0.1.0 (setup/doctor, setup/doctor.bat)

FormCAD's doctor, in its three grades: `FAIL` for what stops a source run (Node, npm, Python 3.12, and the files the other parts of the tree must provide: `backend/boot_backend`, `backend/requirements.txt`, `backend/formanything_engine.py`, `frontend/package.json`, `frontend/src/version.ts`, `src-tauri/tauri.conf.json`), `warn` for what one command fixes (the venv, the engine packages, the window packages) or what only the desktop build needs (Rust, WebKitGTK on Linux, PyInstaller), and `ok`. It exits 1 on any `FAIL` and 0 otherwise, so the Phase 1 exit criterion (`./formanything doctor` exits 0) holds on a fresh clone before the install, and a missing piece of the tree is caught. The three ports 6269, 6270 and 8269 are probed; a busy one is a warning, because the usual reason is a FormAnything already running. The Windows twin checks the same files and tools without the version and port probes.

Missing here on purpose: the `claude` probe form.ext makes. FormAnything 0.1.0 has no dock and no `claude` command; it returns with them.

Note on the desktop toolchain entry's commit: its body says this sandbox has no Rust toolchain. That was wrong; rustc 1.97.0 is present here. What is missing is WebKitGTK 4.1, so `install-desktop` stops at that check and no Tauri build can run here.

## Desktop toolchain · 0.1.0 (setup/install_desktop, setup/install_desktop.bat)

formcompiler runs `./formanything install-desktop` after `install --lite` and before `desktop build`. It puts PyInstaller 6.22.3 (the version FormCAD and form.ext freeze with) into `backend/venv`, or `backend/requirements_desktop.txt` if the engine lane ever adds one, then checks for Rust and, on Linux, the WebKitGTK headers Tauri needs, printing the apt line when they are missing. It does not install Rust itself; `build_app` does that for a person, and formcompiler installs its own. The Tauri command line comes from the window's packages (`@tauri-apps/cli` 2.11.4 in `frontend/package.json`).

## Window build · 0.1.0 (setup/build_frontend, setup/build_frontend.bat)

`./formanything build` runs the window's `npm run build`, which type checks (`tsc --noEmit`) and then builds into `frontend/dist`. The freeze and the desktop build call this script, so the one build path is the same from the launcher, from `build_app` and from formcompiler.

## Boot both sides · 0.1.0 (setup/boot_all, setup/boot_all.bat)

`./formanything` with no command, `boot` or `dev` lands here. It installs first when the venv or `node_modules` is missing (the first run after a clone is then one command), starts the engine and the window as children, and stops both on Ctrl+C or when the script exits. A side whose port already answers is reused, not started twice, as form.ext's boot does: a second `./formanything` while the desktop window's engine runs would otherwise fail on the bound port. On Windows each side opens in its own console window, as FormCAD's twin does, because `cmd` has no job control to stop both together.

## Window boot · 0.1.0 (setup/boot_frontend, setup/boot_frontend.bat)

Runs `npm run dev` in `frontend/`, which is Vite on http://localhost:6269 with `server.host` false and the port pinned (strict) in the window lane's `vite.config.ts`. When `node_modules` is missing it installs first instead of failing, as form.ext's `ensure_frontend` does; FormCAD stops with a message, which costs a person a second command for nothing.

## Engine boot · 0.1.0 (setup/boot_backend, setup/boot_backend.bat)

The engine's own start script is `backend/boot_backend` (and `.bat`), written by the engine lane as form.ext does it, because it knows the module path, the reload folders and the port variable. `setup/boot_backend` only checks that the script and the venv are there, then hands over with every argument. It runs the script through `bash` so a copy that lost its executable bit still starts. The engine binds 127.0.0.1:8660.

## Install, and what --lite means here · 0.1.0 (setup/install_all, setup/install_all.bat)

`install_all` runs the engine install, then the window install, each through `bash`. It changes no tracked file (see the entry on executable bits above). formcompiler's contract build mode calls `./formanything install --lite`, so `--lite` must be accepted. In FormCAD it skips the development workers; FormAnything 0.1.0 has no optional part, so `--lite` and the full install do the same thing. Any other option is refused rather than ignored, so a typo does not look like a success.

## Window install · 0.1.0 (setup/install_frontend, setup/install_frontend.bat)

Checks Node against the same floor as `fa_node_ok` and runs `npm ci` when `frontend/package-lock.json` exists (it does from the window lane's first commit), else `npm install`. `--no-audit --no-fund` as form.ext's installer, so the output is only the install.

## Engine install · 0.1.0 (setup/install_backend, setup/install_backend.bat)

Makes `backend/venv` with the first Python of 3.12 or newer it finds (on Windows `py -3.12`, else `python`), pins pip to 26.3 as FormCAD does, and installs `backend/requirements.txt`, which the backend lane pins to exact versions. There is no hash-checked lock yet: FormCAD added `requirements.lock` at 0.20.1 once its tree was settled, and the same step fits here when the engine's dependencies stop moving. The venv is reused when it exists, so a second run only brings the packages up to the file.

## Shared helpers · 0.1.0 (setup/lib.sh)

Every bash script under `setup/` sources `lib.sh`, which sets `FORMANYTHING_ROOT` to the repository root and gives the `fa_` helpers: `fa_say` and `fa_die` print with the `[formanything]` prefix, `fa_os` names macos, linux or windows (Git Bash and MSYS count as windows), `fa_python` finds a Python of 3.12 or newer, `fa_venv` and `fa_venv_python` reach `backend/venv` on both layouts (`bin/` and `Scripts/`), `fa_node_ok` accepts Node 20.19 or 22.12 and newer (what the pinned Vite 8.3.5 needs and what `frontend/package.json` says), `fa_listening` probes a loopback port with bash's `/dev/tcp`, `fa_version` reads `frontend/src/version.ts` as FormCAD's launcher does, and the Rust pair `fa_rust_env` and `fa_rust_fresh` is FormCAD's: it clears the compiler wrappers a shell may carry, honours a `rust-toolchain.toml` if one is ever added, and cleans the Rust folder when the compiler changed. The shape follows FormCAD 0.31.0's `setup/lib.sh` (the family's newer form, with the launcher as a dispatcher over `setup/`); names and messages follow form.ext's. Ports are written once here: window 6269, preview 6270, engine 8269 (`FORMANYTHING_PORT` moves the engine, and `lib.sh` exports it so the window's proxy follows).

The `.bat` twins cannot source a bash file, so each carries its own few lines. They are written with LF line ends; the family stores `.bat` files as CRLF through `.gitattributes` (`*.bat text eol=crlf`), which this repository does not have yet.
