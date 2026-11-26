# FormStarter window · HASHOUT log

Why the window is the way it is. Newest entry first.

## Every change is a request; the window waits for the revision · 0.1.0 (src/ui/run.ts)

`runCommand(name, params)` posts `{name, params}` to `/api/commands/run`; `undo` and `redo` post to `/api/undo` and `/api/redo`. None of them changes what the window shows. The engine applies the change, bumps the document's revision and says so on the live channel, and the document store fetches and the view patches. One path for every change means a note added from the window, from the command line or by an agent through MCP arrives the same way, and the window can never show a change the engine refused. A refusal goes to the status bar in the engine's words. `invoke(cmd)` is what the palette, the menu and the left panel call: it runs a command with no parameters at once and opens the parameter form otherwise.

## A command with parameters asks for them in a form made from the catalogue · 0.1.0 (src/ui/param-form.ts)

The palette and the menu can run any command in the catalogue, including ones the window has no special view for, so a command that takes parameters opens one form whose fields are read from its `params`: the name as the label, the summary under it, a number field for numeric types and a text field otherwise, `required` when the catalogue says so. Field rows are kept and reused, more are added only when a command needs more than any before it, and the unused ones are hidden; the form is not rebuilt per command. Empty optional fields are left out of the request so the engine applies its own defaults. The form closes only when the engine accepted the command; a refusal leaves the typed values in place and the engine's sentence in the status bar.

## Five control classes, and the dock borrows them · 0.1.0 (src/styles/controls.css)

`ui-btn`, `ui-btn-primary`, `ui-icon-btn`, `ui-input` and `ui-note` are every control the starter draws, sized by the control tokens and coloured by the theme tokens. They are also the classes the dock adapter hands the shared dock module (`classes` in its adapter), so the dock's buttons and fields look like the window's without the module knowing any of this app's names. `ui-icon` sizes every inline icon from `--icon`. Focus is drawn with the accent line on `:focus-visible` only, so a click does not leave a ring and a key press always does.

## Messages go through one notice channel to the status bar · 0.1.0 (src/ui/notice.ts)

Any module can say one sentence to the person (`notice(text, tone)`) without knowing where it is shown; the status bar listens and shows the latest. An engine refusal is shown in the engine's own words, because the engine knows why it said no. The starter has no toast stack: one line in a bar that is always there cannot push the layout, and a template should not carry a second way to say the same thing.

## One dialog frame, built once and shown by the hidden attribute · 0.1.0 (src/ui/dialogs.ts, src/styles/dialogs.css)

A smaller form of FormCAD's `Dialog`: a scrim, a frame with a head, a body and a foot, a close button, Escape and a click on the scrim to close, and focus given back to where it was. Each dialog builds its nodes once, hidden, in `#overlay-root`, and opening or closing it flips `hidden`; nothing is rebuilt, so opening the palette twice shows the same nodes. FormCAD's dragging, remembered positions and translation hooks are left out because the starter has two dialogs and no languages. Keys pressed inside a dialog stop at its scrim, so the window's shortcuts do not fire while someone types in one. `anyDialogOpen()` lets the shortcut handler stand aside too.

## Window commands are a short second list, for what only the window can do · 0.1.0 (src/ui/commands.ts)

Opening the palette, switching the theme, showing the dock, undo and redo are not work on the document, so they are not in the engine's catalogue; they are registered here by the module that owns them, with a title, a sentence, an icon, a group and an optional key. The palette and the menu list them after the engine's commands, so a person finds both in one place. Keys are written `Mod+K`, `Mod+Shift+Z`, where `Mod` is Command on a Mac and Control elsewhere, and are shown that way. A module that registers an id already taken replaces it, so an app can change a starter command without editing this file.

## The document store mirrors the engine and names what changed · 0.1.0 (src/ui/doc-store.ts)

The starter's one document is a list of notes the engine owns; the window keeps a copy only to know what to repaint. The store fetches `GET /api/doc` at start, whenever the live channel reports a revision other than the one shown, and whenever the channel reopens (a restarted engine may have a different document and sends nothing until the next change). It compares the new notes with the old by id and tells its listeners which ids are new or edited and which left, so the view patches those rows and leaves the rest alone. Fetches never overlap: a revision that arrives during a fetch sets a flag and the store fetches once more when the first one lands, so a burst of edits from an agent costs at most two requests. Nothing in the window writes to the store; every change goes to the engine as a command and comes back as a revision.

## The window keeps no command list of its own: it reads the engine's · 0.1.0 (src/io/catalogue.ts)

Contract 5.1 asks for one catalogue that the palette, the MCP tools, the command line and the skills are all made from. In the starter it lives in the engine, so the window asks `GET /api/commands` and builds its palette, its menu and its left panel from the answer; adding a command to the engine adds it to all three with no change here. Each entry is `{name, title, summary, params}`. The reader is lenient about two things another lane decides: the answer may be the list itself or `{"commands": [...]}`, and `params` may be a list of names, a list of `{name, type, summary}` objects, a name to type or object map, or a JSON Schema object with `properties` and `required`; all of them become one list of `{name, type, summary, required}`. A `read_only` flag is kept when the engine sends one. Listeners are told only when the list really changed, so a refresh that finds the same catalogue repaints nothing.

## The live channel is one WebSocket that says only which revision is current · 0.1.0 (src/io/live.ts)

After FormCAD's events client, cut down to the one event the starter has. The window opens `/api/live` as a WebSocket with the key in its query and listens for `{"type":"doc","revision":n}`; anything else is ignored, so an engine that adds events later breaks nothing here. The event carries no notes on purpose: the window fetches the document when the revision is newer than the one it shows, so a missed message costs nothing and a burst of changes costs one fetch. A dropped socket reconnects after 0.5 seconds, doubling up to 10 seconds with a quarter of jitter, so a restarted engine is found again without a reload and several windows do not knock at once. The link state (`connecting`, `open`, `closed`) feeds the status bar.

## One fetch wrapper carries the window key to every route · 0.1.0 (src/io/api.ts)

After FormCAD's `io/api.ts`. The engine refuses a write without the window key (contract 4.14), so `call` sends `X-FormStarter-Token` on every request, reads and writes alike, and `socketUrl` puts the same key in the `token` query of a WebSocket address, because a browser cannot set headers on a socket. The key is found in this order: `window.__FORMSTARTER_TOKEN` (set by the desktop shell before the page loads, then deleted so no other script reads it), the `formstarter-token` meta tag the dev server writes, and the copy kept in session storage, which survives a reload of the same tab. A failed request becomes an `ApiError` with the HTTP status, the engine's sentence (FastAPI's `detail`, or `message`) and its fixed `code` when it gives one, which the dock adapter maps to the dock's error kinds. Every request gives up after 30 seconds with its own sentence. The routes are the starter's whole surface: health, the command catalogue, the notes document, running a command by name, undo and redo.

## The DOM helpers only write when the value changes · 0.1.0 (src/ui/dom.ts)

A subset of FormCAD's `ui/dom.ts`. Every setter compares before it writes, so a refresh that changes nothing touches no node and the browser has nothing to repaint; this is how the window keeps the zero flash law while the engine pushes revisions at it. `patchList` matches children by `data-key`, updates the ones it finds in place, creates only the new ones, moves nodes only when the order changed and removes the ones that left; it skips leading children without a key, so a list may keep a fixed header or an empty-state line as its first child. `revealApp` adds `app-ready` to the body two frames after it is called and, inside the desktop shell, then tells the shell through `app_ready` that the main window may be shown and the splash closed.

## Icons are a dozen inline strokes in src/ui/icons.ts · 0.1.0 (src/ui/icons.ts)

The module sits where contract 4.10 says an app's icon module should be, and where FormCAD keeps its own, rather than at `src/icons.ts`. Each icon is a 24 unit stroke path drawn with `currentColor`, so it takes the colour of the text around it in either theme. Twelve of the fourteen paths are FormCAD's (menu, search, undo, redo, add, delete, the eraser used for clear, close, sun, moon, terminal, info); `command` and `note` were drawn for the starter. `icon(name)` returns a span with the class `ui-icon` and no inline size: the size comes from `--icon` in the tokens, and a control that wants another size sets it in CSS. An unknown name draws `info` instead of nothing, so a typo shows in the window rather than leaving a hole.

## The fonts are served from public/, not from node_modules · 0.1.0 (public/fonts, src/styles/fonts.css)

FormCAD imports the Fontsource CSS and preloads `/node_modules/@fontsource/...` paths from `index.html`; those paths exist only under the dev server, so the built window preloads nothing. The template copies the five Latin files it uses (Inter 400, 500 and 600, JetBrains Mono 400 and 700) and each family's OFL-1.1 licence from the pinned Fontsource packages into `public/fonts/`, declares them in `fonts.css`, and preloads the same URLs in dev and in the build. `font-display: block` because the window stays hidden until its fonts settle (or 2.5 seconds pass), so a fallback face would never be seen and a swap would only be a reflow. Other scripts fall back to the system face. The two Fontsource packages stay pinned as the source the files are refreshed from.

## One tokens file, dark first, light by attribute · 0.1.0 (src/styles/tokens.css)

Every colour, space, size, radius, type size and layer the window uses is a custom property here, so the rest of the CSS writes no raw colour (contract 4.16) and no numeric `z-index` (4.7). The dark palette is FormCAD's Studio profile and sits on `:root` itself, so the window is dark when no theme was chosen at all; the light theme overrides only the colours, under `:root[data-theme="light"]`, and the mixed tokens (`--accent-line`, `--surface-raised` and so on) follow because they are written as `color-mix()` of the base tokens. Sizes and layers sit in a third block because a theme never changes them. The layer scale is short on purpose: base, raised, chrome, menu, modal, toast and overlay, with `--z-raised` and `--z-overlay` the two the shared dock asks for. An app that needs a new layer adds a step here between two existing ones and nowhere else.

## Vite on 6280 and 6281, the engine on 8280 behind one proxy · 0.1.0 (vite.config.ts)

Written after FormCAD's config. The window serves on 6280 and its preview on 6281, both with `host: false` and `strictPort: true`, so the dev server never listens beyond this computer and never drifts to another port when one is taken (contract 4.4 reads exactly these keys). `/api` and its WebSockets go to the engine on `127.0.0.1:8280`, or the port in `FORMSTARTER_BACKEND_PORT`. The proxy reads the engine's window key from `session.token` in the data folder (`FORMSTARTER_DATA_DIR`, else the system's application data folder under `FormStarter`) on every request and stamps it as `X-FormStarter-Token`; in dev it also puts the key into a `formstarter-token` meta tag so the window's own WebSockets can pass it. The key is read per request because the engine writes a new one each time it starts. The build keeps one entry, `index.html`: the splash is a static page in `public/`.

## A strict compiler from the first commit · 0.1.0 (tsconfig.json)

The options are FormCAD's (ES2022, bundler resolution, `strict`, `isolatedModules`, no emit, `vite/client` types) plus four the shared dock module is already compiled with before each of its versions is cut: `noImplicitReturns`, `noImplicitOverride`, `noUnusedLocals` and `noUnusedParameters`. A new app starts small, so it is cheapest to start strict; the dock folder passes them unchanged, so turning them on costs the template nothing.

## The window's dependencies are FormCAD's, minus everything about CAD · 0.1.0 (package.json, package-lock.json)

The template pins the eight packages the brief names at the versions FormCAD 0.31.0 pins: Vite 8.3.5, TypeScript 7.0.2, the Tauri 2 API 2.12.4 and command line 2.11.4, Inter and JetBrains Mono 5.3.0 from Fontsource, and xterm 6.0.0 with its fit addon 0.11.0, which the shared dock's terminal needs. Nothing else: no test runner (the family writes no tests until the owner asks), no dialog plugin (the starter opens no files), no icon library. The lock file was written by `npm install` with Node 22. Every installed package is MIT, ISC, BSD, 0BSD, Apache-2.0 or OFL-1.1 for the fonts, except `lightningcss`, which Vite pulls in as its CSS minifier: it is MPL-2.0, used unedited at build time and never shipped in the window.
