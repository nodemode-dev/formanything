# Notices

FormAnything
Copyright 2026 NodeAgentc, Inc.
https://github.com/nodemode-dev/formanything

This product is licensed under the GNU General Public License v3.0 (see `LICENSE`, SPDX `GPL-3.0-only`).

## Third-party works

Every dependency, binary, font or asset gets a row here before it lands, with its license and where it lives.

| Component | Use | License | Where |
| --- | --- | --- | --- |
| The Form App Contract kit, by NodeAgentc, Inc.: the contract, its schemas, the `formapp.py` checker and `kit_hashes.py` | the contract FormAnything checks apps against, and what an author copies out | Apache-2.0 (`kit/LICENSE`); the rest of this repository stays GPL-3.0-only, and no GPL code is copied into `kit/` | `kit/` |
| The standard texts of MIT, BSD-2-Clause, BSD-3-Clause, ISC, MPL-2.0 and GPL-3.0, carried by the kit as data | written by `formapp.py new` into an app made under that licence; they license nothing in this repository | each text is its steward's, copied verbatim as its own terms allow; `kit/HASHOUT_LOG.md` names where each was taken from | `kit/licences/` |
| The skill pack `form-app-author`, by NodeAgentc, Inc.: how a Form app is made, for an author and their agent | knowledge an author copies into their own app | Apache-2.0 (`skills/form-app-author/LICENSE`, the kit's text); mirrored unchanged into `.claude/skills` and `.agents/skills` | `skills/form-app-author/` |
| The Form family's shared agent dock module 2.2.1, by NodeAgentc, Inc., copied byte for byte from FormVis (Apache-2.0) and never edited here; `MANIFEST.json` lists the SHA-256 of each file and `./formanything agents check` compares them | the dock's Terminal, Claude Code, agent program and Chat tabs | Apache-2.0, the family's own code | `frontend/src/dock/` |
| The FormAnything Registry's tools, by NodeAgentc, Inc. (nodemode-dev/formanything-registry `tools/check.py`, `tools/registry.py` and `registry/licences.json`): the dependency survey, the licence markers and the submission rules, adapted as new files; the registry's own checker is run from the person's clone and never copied | the Submit step's status and its checks when there is no registry clone | Apache-2.0, Copyright 2026 NodeAgentc, Inc. | `backend/app/services/submit_deps.py`, `backend/app/services/submit_rules.py` |
| `@tauri-apps/api` 2.12.4 | the window's calls into the desktop shell | Apache-2.0 OR MIT | `frontend/package.json` |
| `@tauri-apps/cli` 2.12.6, `typescript` 7.0.2 and `vite` 8.3.5 | build tools, not shipped: the desktop build's command line, the type check and the window's development server and bundler | Apache-2.0 OR MIT (`@tauri-apps/cli`); Apache-2.0 (`typescript`); MIT (`vite`) | `frontend/package.json` (`devDependencies`) |
| pip 26.3 | build tool, not shipped: installs the engine's requirements into `backend/venv` (`setup/install_backend`) | MIT | `setup/install_backend` |
| The kit template FormStarter's own dependencies: the same window, engine and shell works as the rows here, plus `serde` 1 (MIT OR Apache-2.0) in its shell; each has its row in `kit/template/NOTICE.md`, which every app made from the template carries | none in FormAnything itself; they are the made app's | as in `kit/template/NOTICE.md` | `kit/template/frontend/package.json`, `kit/template/backend/requirements.txt`, `kit/template/src-tauri/Cargo.toml` |
| `@xterm/xterm` 6.0.0 and `@xterm/addon-fit` 0.11.0 | the agent dock's terminal tabs (a shell, Claude Code and the other agent programs) and their fit to the tab | MIT | `frontend/package.json` |
| Inter by Rasmus Andersson, latin woff2 from `@fontsource/inter` 5.3.0 | interface font | SIL Open Font License 1.1 (fonts), MIT (package) | `frontend/package.json` |
| JetBrains Mono by JetBrains, latin woff2 from `@fontsource/jetbrains-mono` 5.3.0 | code font | SIL Open Font License 1.1 (fonts), MIT (package) | `frontend/package.json` |
| FastAPI 0.141.1, with Starlette 1.10.0, pydantic 2.14.4, pydantic-core 2.50.5, annotated-types 0.8.0, annotated-doc 0.0.7, typing-inspection 0.4.5, typing-extensions 4.16.0, anyio 4.16.0 and idna 3.20 | the engine service and its request models | MIT (FastAPI, pydantic, pydantic-core, annotated-types, annotated-doc, typing-inspection, anyio); BSD-3-Clause (Starlette, idna); PSF-2.0 (typing-extensions) | `backend/requirements.txt` |
| Uvicorn 0.53.0 with its `standard` extras: websockets 17.4, watchfiles 1.3.0, httptools 0.9.0, uvloop 0.23.0, h11 0.16.0, click 8.5.1, python-dotenv 1.2.4, PyYAML 6.0.4 | HTTP and WebSocket serving (`/api/live`), the reload watcher in development | BSD-3-Clause (uvicorn, websockets, click, python-dotenv); MIT (watchfiles, httptools, h11, PyYAML); uvloop MIT, its wheel also carries the Apache-2.0 text | `backend/requirements.txt` |
| ptyprocess 0.7.0 (macOS, Linux) and pywinpty 3.0.5 (Windows, over ConPTY) | the pseudo-terminals the engine keeps behind the dock's terminal tabs | ISC (ptyprocess); MIT (pywinpty) | `backend/requirements.txt` |
| CPython 3.12, embedded by PyInstaller in the one-file engine sidecar | runs the engine in the desktop app | PSF-2.0 | `src-tauri/binaries/` (built, not in git) |
| Tauri 2: tauri 2.12.7, tauri-build 2.7.6, tauri-plugin-shell 2.6.0, tauri-plugin-dialog 2.8.4, tauri-plugin-single-instance 2.5.5, with regex 1.13.2 and serde_json 1.0.154 | the desktop shell | Apache-2.0 OR MIT | `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock` |
| windows-sys 0.61.2 (Windows), objc2 0.6.5 and objc2-app-kit 0.3.2 (macOS) | the shell's job object that ends the engine with it; the splash window's corners and the title bar | MIT OR Apache-2.0 (windows-sys); MIT OR Apache-2.0 OR Zlib (objc2, objc2-app-kit) | `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock` |
| PyInstaller 6.22.3 | freezes the engine sidecar (`setup/freeze_backend`); build tool only, not shipped | GPL-2.0-or-later with the bootloader exception, which permits distributing the frozen program under its own licence | `setup/freeze_backend`, `setup/install_desktop` |
| The FormAnything icon and mark, drawn by the owner: the six originals as sent, and every size made from them by resampling, nothing redrawn | the owner's own work, Copyright 2026 NodeAgentc, Inc., under this repository's licence (GPL-3.0-only) | `assets/formanything_icon.png`, `assets/app-icon/`, `src-tauri/icons/`, `frontend/public/favicon.png`, `favicon.ico`, `apple-touch-icon.png`, `mark.png` |
| Form family icon art: the fourteen Form apps' icons, each in a dark and a light form, the owner's own art for the Form apps, copied unchanged from form.ext (`frontend/src/assets/icons`) | Home's family tiles and the cards that name a family app | GPL-3.0-only (this repository) | `frontend/src/assets/icons/` |
| The README's six screenshots of FormAnything's own window (home, home in light, the project overview, the check, the build, preferences), taken from the built window on a sample app; they show the family's icons as drawn by the owner | the README | GPL-3.0-only (this repository) | `assets/formanything-*.webp` |

Tauri links some crates unedited under other licences, all present in `src-tauri/Cargo.lock` (cssparser 0.37.0 and 0.38.0, selectors 0.38.0 and 0.41.0, dtoa-short 0.3.5 and option-ext 0.2.0 under MPL-2.0, in Tauri's HTML handling, no `[patch]` and no vendored copy; r-efi under MIT OR Apache-2.0 OR LGPL-2.1-or-later, used under MIT). The Linux bundles use the system's WebKitGTK, GTK and GLib (LGPL-2.1-or-later) as shared libraries. The Python rows were read from the installed `backend/venv` (Python 3.12) on 26 November 2026.
