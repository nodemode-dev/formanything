# HASHOUT_LOG · frontend · FormAnything

Living log for the window: the shell, the shared styles, the engine client, the build files and the panes. Source files stay comment-free; what they would have said lives here. Newest entry first.

Current build version: v0.15.2

## Org-navi-map

```
frontend/
├── index.html            every shell region in its final element, the theme and the dock's row set before first paint
├── vite.config.ts        port 6269 (preview 6270), host false, /api proxied to 127.0.0.1:8269 (sockets too)
├── tsconfig.json         strict
├── public/fonts/         Inter and JetBrains Mono woff2
├── public/splash.html    the desktop shell's splash page, formanythingSplashDone
└── src/
    ├── main.ts           the style sheets in cascade order, then boot()
    ├── version.ts        VERSION
    ├── strings.ts        S: every sentence and label the window shows, by pane, the dock's included
    ├── engine.ts         the one engine client: address, window key, requests, keyed reads, socket hello, health watch
    ├── icons.ts          inline currentColor SVG icons
    ├── dock/             the family's dock module 2.2.1, copied unchanged, checked against its MANIFEST.json
    ├── dock-adapter.ts   the module's adapter: terminals, agent programs, Chat and consent over the engine
    ├── styles/           tokens, base, scrollbars, layout, topbar, sidebar, statusbar, components, controls, lists,
    │                     palette, dock-tokens (every --dock-* name from tokens.css); docs, markdown and prefs are
    │                     imported by their panes
    ├── palette/          the command palette over the overlay root in index.html (layer --z-palette)
    ├── shell/            boot, pane discovery and host, top bar, sidebar, status bar, theme, DOM helpers,
    │                     keyed lists, pane arguments, projects, checks, contract clauses (bundled, then the engine's),
    │                     folder choice, formats, live channel, the dock's status item, settings (the engine's),
    │                     commands (the one catalogue) and command-sets, keys (the one key listener), platform (a Mac
    │                     or not, decided once), outside links, browser-menu (no browser menu on right-click),
    │                     focus (where the person works, window or dock), announce (the two hidden live regions),
    │                     late (a busy state shown after 300 ms and held 250 ms)
    └── panes/<name>/     one folder per pane, found by the shell (home, new, project, check, build: its style sheet is styles/build.css, its gate line is shared with project and check;
                          docs and prefs at the sidebar's foot)
```

---

## Vite 8.3.8 · 0.15.1 (package.json, package-lock.json)

GHSA-p4f5-76q4-ffq7 (critical, Vite 8.3.0 to 8.3.6) lets a development server that is open to the network run foreign code. This one never is (`server.host` is false), and Vite does not ship in the app, so nobody was at risk. Pinned exactly; the lock file is npm's own and moves nothing but Vite. The kit's template has the same change (`kit/HASHOUT_LOG.md`).

## One click answers one question · 0.15.1 (src/shell/approval.ts)

With two questions waiting, the next one was painted into the same dialog with its buttons in the same place, so the second click of a double click allowed a request nobody had read. Allow once and Always allow are disabled for 600 ms each time another question is shown, longer than the systems' usual double click. Deny and Escape work at once, because no is always safe. A new question also starts at the top of its text.

---

## Spec text that is not saved stays with its project · 0.15.1 (src/panes/spec/index.ts, src/strings.ts)

Opening another project filled every field from the new one and dropped what was typed. The typed text, with the saved text and the base it was typed over, is kept in memory by project before the project changes, and put back when that project is read again. It keeps its old base on purpose: with the base just read, a save would write over what an agent changed in the meantime, unseen. A field whose text equals what was read counts as saved. A save that ends after the project changed touches its own project's text, not the field on screen. Closing the page asks while any project has such text. Undo refuses while the section it would change has unsaved text, and its refusals stay on screen: the read after them used to clear them. Start the spec no longer replaces an instead-of line that is not saved.

---

## What is typed in a brief is saved where it was typed · 0.15.1 (src/panes/idea/saves.ts, index.ts, items.ts, rounds.ts, ideas.ts, project.ts, model.ts)

A field saves 450 ms after the last key. Anything pressed inside that time ran first: Remove and Move changed the places of the list and the waiting edit, sent by place, hit another item; opening another idea or project changed the current one and the waiting text went there; and the agent button failed on an item's key.

- `saves.ts` holds each waiting save with the function that sends it, and sends one after the other, so a save already on its way is waited for too. The idea and the text are taken when the key is pressed: a late save can only reach the idea it was typed in.
- Remove, Up, Down, and accepting, dropping or moving a proposed item wait for the open saves. When an item's text was refused, the list is not moved: its box takes the focus and its line says why. A second press while one is running is ignored, since the places on screen are old by then. Settle stops when a field could not be saved.
- Every change of idea goes through `leave`: send what waits, put away what was refused or not answered under its idea (`drafts`, in memory), clear the marks, then select. `takeUp` puts such text back when its idea is shown again and tries once more. Without this the refused text stayed in the box over the next idea. `fresh` counts the changes under way, so the box with the focus is filled too; while an idea is being made from the first words it is 0, and typing is never touched. A key pressed while `fresh` is above 0 is not saved: no idea is current then, so its save went to the idea that was about to open, with the text of the one before. With two changes under way only the first puts text away and only the last takes it up.
- When the brief of a newly opened project cannot be read, the pane lets go of the project before it.

Items still have no ids: an edit made while an agent adds or removes an item above it goes by place.

---

## Run's card opens the app with its key · 0.15.1 (src/panes/build/index.ts, src/panes/build/steps.ts, src/strings.ts)

The address the engine gives for Run may end in `#claim=` and a code. The Address row and Open use it whole, since a copied address without the code opens an app that answers nothing; the row cuts it with an ellipsis and has it in its tooltip, so nothing moves. The step's own line and the sentence under it show `plainAddress`. The code works for one window, so the card's lead says to press Open once and reload that window.

---

## Android: Save a Copy, a live link that is checked, and room for fingers and the keyboard · 0.15.0 (src/shell/save-copy.ts, live.ts, typing.ts, android.ts, menubar.ts, menus.ts, command-sets.ts, checks.ts, missed.ts, src/engine.ts, src/panes/, src/styles/android.css, src/styles/tokens.css, src/strings.ts)

**Save a Copy** (`project.saveCopy`, File menu and Search, Android only) has the engine copy the project, opens Android's folder sheet and speaks only when it answers: the saved name, or both counts when the copy is not whole. A cancel says nothing. `ask` takes a wait, and 0 means none, since a sheet can stay open long. Open Folder is hidden there because it needs a typed path, and New shows a fixed folder.

**The live link** (every platform). A socket can be dead while it looks open. `live.ts` sends `ping` when the window comes back and after 17 s of silence while visible; no `pong` in 3 s replaces the socket. News from a replaced socket is ignored, and the panes that missed news read again when a link opens. App icons changed while the link was dead stay old until the next icon change or a reload.

**Keyboard.** Android's keyboard only lowers the window. `typing.ts` tells that from a real resize, marks the part being typed in (`data-keyboard`) and keeps the field in view while the dock, guide, bottom panel and status bar give up their room. A menu stays open.

**Fingers.** Controls are at least 36 px on tablet and phone (`--touch-reach` for edges). On narrow screens the steps and guide take a second row and the columns scroll sideways; they ran off the edge before. Notices sit above the status bar instead of hiding under the menus.

Run on a computer only, against the Android engine: touch rules over 13 pages in four sizes (Chrome 159, two of them in Chrome 113), 168 keyboard checks on 28 fields, a relay that goes silent (missed news after about 3.3 s on return, 22 s when left alone; before, never), and Save a Copy with a stand-in shell. No device, no emulator, no real keyboard.

---

## Right-click no longer opens the browser's menu · 0.14.1 (src/shell/browser-menu.ts, src/main.ts, public/splash.html)

The window is a web page in a Tauri web view, so a right-click opened the browser's own menu (Back, Refresh, Save as, Print). `shell/browser-menu.ts` is the family's file, the same bytes in every app: one listener on `document`, in the bubble phase, so a menu of the window's own would run first. It keeps the menu only where text is typed. `closest("input")` alone would keep it on sliders, checkboxes and colour swatches too, so those types are named and left out. The terminal is kept because xterm moves its text box under the pointer, so the menu there is Cut, Copy and Paste. Android is skipped: a long press selects text there and no browser menu exists. The splash has no module of ours, so it carries the one line itself.

## Starter kits on New, and the family's gear, menus, settings, side panel and tour · 0.14.0 (index.html, src/panes/new/, src/panes/prefs/, src/shell/side-panel.ts, menubar.ts, menus.ts, command-sets.ts, shell.ts, types.ts, projects.ts, src/dock-tour.ts, src/dock-adapter.ts, src/providers.ts, src/icons.ts, src/strings.ts, src/styles/)

New has a Starter kit row (`stacks.ts`): Python, Go, Rust, Web. The four names are in the page from the first paint and the engine's list fills in the sentences, so nothing moves. Half a second after the summary or the kind changes, the engine suggests a kit and says why; the suggestion is taken only until the person picks one, and then it is offered on a button. The file list on the right names the kit's own engine folder.

Providers says where a key is kept from the engine's `store`, because keys no longer sit in a plain file.

The menus had the 75% cap but nothing said there was more below: they now fade and show the pill. Preferences: the bend's radius is at most half the drop; the scroll spy rests 700 ms after a click instead of waiting for `scrollend`, which some web views never send, leaving the highlight dead; Home and End work on the list; the window moves by its head (`move.ts`) and remembers where; under 900 px the list is icons. The gear is FormDeck's.

The sidebar is `--side-w` wide (232, from 180 to 420), read in the head script before the first paint; `--sidebar-w` is that or 0 when hidden, so the dock's limits need no change. The tour's flag is set when the tour starts (`dock-tour.ts`), Skip is its button, and Preferences, Agent dock and the Window menu show it again. `src/dock/` is unchanged.

---

## The window on Android: form factors, the app bar, the Termux tab · 0.13.0 (index.html, src/shell/android.ts, src/assistant/termux.ts, src/styles/android.css, src/dock-adapter.ts, src/panes/idea/index.ts, src/shell/shell.ts, src/main.ts, src/styles/tokens.css, src/icons.ts)

The Android shell sets `window.__FORM_PLATFORM__` before any script, so the boot script in `index.html` writes `data-platform` and `data-form` on the root before the first paint, and `android.ts` keeps them in step on `form-platform`. The layouts are the contract's order: `desktop` is the desktop layout; `tablet` is the same layout with touch-sized controls (`--touch-*` tokens raise the control heights and the bar); `phone` is one column, with the sidebar and the bar's centre left out and every pane reached from the commands. On Android the top bar is the app bar. The revised contract C4 shows the full menu row on every form factor, with or without a keyboard, so it is never hidden there: on a narrow window it scrolls sideways inside the bar instead of wrapping or pushing the tools out. The bar's last button, shown only on Android, opens the command palette as the overflow menu, the same command list the menus read. (The first version hid the row unless a desktop-wide window had a hardware keyboard; review against the revised contract removed that.)

The dock on Android offers no terminal, Chat or computer program (none of them runs there) and two app tabs instead: Assistant and Termux agents. The Termux tab asks the app's bridge which agents Termux has and lists only those, each with a Start button; until Termux, its permission and `allow-external-apps` are in place it shows the steps and an Allow button. Every bridge call is answered through one callback with a token and times out after 20 seconds, so a missing answer never leaves the tab waiting.

Text shared to the app arrives as `__formanythingShare(text)` and opens Ideas with `{ words }`, which the Idea pane now takes when its words are empty.

---

## The titlebar row: caption buttons, resize edges, a Window menu · 0.13.0 (index.html, src/shell/titlebar.ts, src/shell/topbar.ts, src/shell/menus.ts, src/shell/command-sets.ts, src/panes/prefs/look.ts, src/styles/topbar.css, src/styles/tokens.css, src/icons.ts)

The top bar already was the family's row: the mark, the menus from the command table, the centred project name and the tools. Contract C4 makes it the window's titlebar on Linux and Windows, so it gains the three caption buttons at the far right (`.fa-caption`) and eight resize edges (`.fa-edges`), both in `index.html` from the first paint and shown only under `:root.has-own-titlebar`, which the boot script sets from the shell's `__FORMANYTHING_TITLEBAR` before anything is drawn. Empty bar space was already a drag region, and Tauri's drag region toggles maximise on a double click. The glyph of the middle button follows `isMaximized` on every resize, and the edges do nothing while the window is maximised. The title stays centred: the side reserve of the bar grows by the three buttons.

The boot script gives `has-own-titlebar` only where the shell is Tauri, the platform is not a Mac and the shell's `__FORMANYTHING_TITLEBAR` is not `mac`, so a Mac never gets the caption buttons for a frame before `mountTitlebar` runs (a review found that flash and the jump of the centred title it caused).

`has-desktop-titlebar` is the Linux setting "Use the desktop's titlebar" (Preferences, Look, shown only where the shell says the setting exists): the desktop's own titlebar comes back above and this row, with the menus, is the row under it, with no caption buttons. It switches without a restart.

The menus gain Window (Minimise, Maximise or Restore, the agent dock, the Assistant, the dock's side), so the bar reads File, Edit, View, Project, Build, Window, Help. Minimise and Maximise are commands like any other, so the palette, the keys, the macOS menu and the assistant reach them too; in a browser they say "Only in the desktop app".

macOS: a failure to build the global menu bar used to take `has-native-menus` off, which showed the in-window menus on a Mac. The menus are never drawn in a window on macOS now; the build is tried once more after a second, and if that fails too the bar says that every command is in Search.

---

## The Assistant tab drives the window's own commands · 0.13.0 (src/assistant/index.ts, src/styles/assistant.css, src/dock-adapter.ts, src/shell/shell.ts, src/shell/types.ts, src/shell/command-sets.ts, src/shell/menus.ts, src/panes/prefs/index.ts, src/styles/tokens.css)

Contract C2 gives an app with no language model feature a small assistant that calls the app's command list through the model's tool calls. FormAnything's command list is the one table in `src/shell/commands.ts` that the menus, keys, palette and macOS menu already read, so the assistant reads it too: the question goes to the engine with every command that is not hidden (its id, title, detail and why it is blocked now), the model answers with the commands it wants, and the window runs each one through `run(id)`, the same call a menu item makes, and tells the model what happened ("Ran ...", or the command's own reason it cannot run now). The palette, the menu key and the assistant's own command are left out of what it may run. It can do nothing a person could not do from a menu, and a command that asks the person still asks.

It lives in the agent dock as an app tab (`tabs().own`, dock clause 2.1.0), so the shared dock folder is unchanged. The tab is always there (C3's `providers` entry is offered everywhere); while the assistant is off it says so and its button opens Preferences at Providers, which now honours `{ section }` when it is opened. View, Assistant and the palette's "Ask the assistant" (`agents.assistant`) open the dock at that tab. The log keeps the last 60 lines and the status line has its height reserved, so a turn never moves the input.

---

## Preferences, Providers · 0.13.0 (src/providers.ts, src/panes/prefs/providers.ts, src/panes/prefs/index.ts, src/icons.ts)

The family's provider setting (contract C2) is a section of Preferences after Where tools are: the assistant's switch, the provider (every preset, the person's own entries, and "Your own provider" to add one), its name for an own entry, its address (read only for a hosted preset), the model (typed, or picked from the provider's own list by List models) and the key. The key box never shows a key: its placeholder says whether one is saved and its last four characters. Choosing a provider saves it as the active one at once; Save keeps an edited address or model. Every row is in the page from the first paint and only its value or `hidden` changes, so nothing moves when another provider is chosen.

`src/providers.ts` is the one client of `/api/providers` (contract C2's TypeScript helper name), read with the window key and refreshed on the engine's `providers` and `assistant` events, so Preferences and the dock's Assistant tab always show the same choice.

---

## A project's three panels fit the smallest window, and Submit names its two buttons · 0.12.1 (src/workspace/workspace.css, src/panes/submit/submit.css)

A project's steps are three panels: 240 pixels at the left, 300 at the right and a middle of at least 320, which is 862 with the rules between. The window goes down to 960, where the side panel leaves the page 748. So at the smallest window every step with three panels ran past the right edge: on Submit the file chips and the file's text were cut off, and the last tab, After, lay under the buttons. The removed rules:

`.ws-cols[data-cols="lcr"] { grid-template-columns: var(--ws-left) 1px minmax(var(--ws-centre-min), 1fr) 1px var(--ws-right); }`
`.ws-cols[data-cols="lc"] { grid-template-columns: var(--ws-left) 1px minmax(var(--ws-centre-min), 1fr); }`
`.ws-cols[data-cols="cr"] { grid-template-columns: minmax(var(--ws-centre-min), 1fr) 1px var(--ws-right); }`

The side columns are now `minmax(var(--ws-left-least), var(--ws-left))` and `minmax(var(--ws-right-least), var(--ws-right))`, 168 and 200 at the least. The grid gives the side columns their chosen widths first and takes from them only when the middle would fall under 320, so nothing changes at 1100 and wider, and a width set by dragging a splitter is still the most a column takes. At 960 the panels are 195, 320 and 227.

A panel head's buttons give way before its title or tabs (`.ws-ph-acts` shrinks a thousand times as readily, and a button's label ends in an ellipsis), where Check's title was cut to "F" by the button beside it.

Submit: Prepare and Check, the two buttons the step is for, were icons alone under 560 pixels of middle panel, and the window's starting size gives it 522. They keep their names down to 500. Under 380 the four tabs draw closer so After is in view, and when the list at the left is 230 pixels or less its Read again button is its icon and each row's state word is kept for screen readers only (`clip-path`, not `display: none`), since the row's glyph and colour already say it and the words were cutting every title short ("Form Ap", "Commit").

Measured in the built window for all seven steps at 1280, 1100 and 960 wide: no panel past the page, no head button over another or past its head; before, Submit failed at 1100 and 960 and every three-panel step at 960. No layout shift on any step with the processor slowed four times and a slow network.

## Follow is whole in the status bar at every width · 0.12.1 (src/styles/statusbar.css)

The status bar kept room for two notices that are seldom there: the missed-questions line (153 pixels) and the Always allow line (250), each invisible while empty but still in the row. Follow came after them and took what was left: 52 pixels at 1280, the window's starting width, where it needs 101, so it read "Follo"; at 960, the smallest window, it had 16 pixels and was not to be seen. The removed lines:

`.fa-status [data-status="missed"] { order: 5; }`
`.fa-status [data-status="trust"] { order: 6; }`
`.fa-status [data-status="follow"] { order: 7; }`

Follow now comes first of the three and is never narrower than `17ch`, the notices follow it, take no room while empty (`display: none` on `.is-empty`) and give way when the row is tight (`flex: 0 1 auto; min-width: 0`, their labels already end in an ellipsis). Because Follow is the one item that stretches, a notice that appears takes its room from Follow's free end: the toggle, Agents and the version do not move. The selectors are `.fa-status > .item[...]` so they outweigh the fixed widths in `missed.css` and `approval.css` whatever order the sheets load in.

Measured in the built window at 1440, 1280, 1100 and 960 wide, with no notice and with both: the toggle whole and at the same place each time (x 566 at 1280, 451 at 960), nothing past the window's edge, and no layout shift when a notice appears with the processor slowed four times and a slow network.

## Preferences is a popout of two floating panels joined by a wire · 0.12.0 (src/panes/prefs/index.ts, src/styles/prefs.css, src/shell/panes.ts, src/shell/types.ts, src/shell/topbar.ts, src/shell/sidebar.ts, src/styles/layout.css, src/styles/topbar.css, src/styles/sidebar.css, src/strings.ts)

The family's apps open Preferences over the page, as FormDeck 0.50.0 has it in `ui/dialogs-file.ts` and `styles/app-dialogs.css`: a rail of section tabs floating at the left, the pages panel at the right, and a wire from the chosen tab to a port on the pages panel's left edge, just under its head. FormAnything's was a page of the main area with a sidebar of tabs and one section shown at a time.

A pane may now say `place: 'popout'`. `buildPaneHost` puts such a pane in its own overlay root, a direct child of `body` (`.fa-popout-root`, layer `--z-dialog`, with a veil), instead of the main area, and `showPane` opens that root instead of switching the active pane: the page under it stays the active pane, the hash and the last pane are not touched, and `initialPane` never starts on a popout. Opening another pane closes it first. While it is open `#app` is `inert`, so Tab and clicks stay in it; Escape (caught on the root, before the one key listener), a click on the veil or Done closes it, and the focus goes back to what had it. `onPopout` tells the title bar's Preferences button (`aria-expanded`, styled as the pressed buttons) and the sidebar row. Every way in still goes through `go.prefs` and `openPane('prefs')`, so the menus, the palette, Ctrl+, and the approval's link to Trusted agents are unchanged.

In the pane every section is a card in one scrolled column (`.prefs-pages`, the container `prefs-pages` for the narrow layout that used `main`). A tab scrolls to its card; while the column scrolls a spy marks the card nearest the top, and the last one at the very bottom. A smooth scroll mutes the spy until `scrollend`, so the tabs do not step through the cards on the way; a jump mutes it for 700 ms. The wire is one SVG path (with a shade path under it) drawn from rectangles: across from the tab, down or up a trunk in the gap with two 10 px bends, and into the port; it and the port's offset are written only when they change. It is drawn inside the frame's ResizeObserver callback, which runs after layout and before paint, and in the `onPopout` listener, so the first painted frame already has it; a tab change, the tab list's scroll and a window resize queue it for the next frame. The fold button under the tabs narrows the rail to its icons (each tab has its label as its title) and is kept as `formanything.prefs.rail`. Widths and heights divide by `--fa-zoom` like `#app`'s, so a browser tab at 150% still fits. The chosen tab is tinted, not filled, as the Form spectrum accent asks. The wire's shadow colour is the token `--prefs-wire-shade`, so the sheet writes no raw colour (clause 4.16).

Seen in Chromium at 1600 by 1000 with the CPU slowed four times and a slow network, after a hard reload: the overlay root exists hidden from its creation, and in the same task that opens it the wire's path, the chosen tab and the marked card are all set, for Appearance, Trusted agents and Data folder; after each smooth scroll the chosen tab is still the one pressed. Escape closes it. No page error.

## New asks for the app's hue · 0.11.0 (src/panes/new/index.ts, src/panes/new/rules.ts, src/shell/projects.ts, src/strings.ts)

The kit's `new` now gives every app a hue of its own (its accent, and its colour in FormPortal), so New has a Hue field beside the licence: empty, the kit picks one far from every family app's; written, it must be `#rrggbb`, and the kit refuses one a family app has, which shows under the field as the engine's sentence. The kind's hint says that an empty kind is the id without form.

## The top bar's wordmark carries the mark · 0.11.0 (index.html, src/styles/topbar.css)

Every family app's top bar starts with its mark beside its name (FormLingo, FormCel, FormPDF); FormAnything's had the name alone. The wordmark button now holds an 18 px `img` of `mark.png` with its size written in the markup and `decoding="sync"` (the head already preloads it), so the name does not move when the picture arrives.

## The new FormAnything icon · 0.11.0 (public/mark.png, favicon.png, favicon.ico, apple-touch-icon.png; ../assets/app-icon/, ../assets/formanything_icon.png, ../src-tauri/icons/)

The owner sent new art on 14 December 2026: a ribbon drawn as a letter A and a star, coral to violet, with a small spark, in the same six files as before (dark and light full icons, and the mark with and without its shadow on a clear ground). The six replace the originals in `assets/app-icon/` as sent, and every size is made from them as in 0.4.0, by Pillow's Lanczos resampling and nothing redrawn: the desktop set and the favicons, touch icon and `formanything-256.png` from the dark full icon, and `mark.png` from the dark mark without shadow, cropped to its bounds, centred on a square and made 256 px. The README's alt text describes the new art.

Later the same day the owner chose a different final art: a single ribbon folded into a letter A, violet to coral, with no star and no spark, again as six files (named `form-a_*`, kept here under the `formanything_*` names the repo already uses). It replaces the first set in every place above, made the same way; nothing else changed.

## In a browser tab the window fills the page at every interface size · 0.11.0 (src/shell/boot-scale.ts, src/styles/layout.css)

In a browser tab the family's module sizes the window with CSS `zoom` on the root, and Chromium multiplies `vw` and `vh` inside a zoomed element by the zoom: at 150% `#app`'s `100vw` by `100vh` ran half again past the page, hiding the title bar's buttons, and at 75% it left a quarter of the page empty. `boot-scale.ts` now also writes the scale as `--fa-zoom` on the root (never in the desktop app, whose page zoom scales the viewport itself), and `#app`'s size and the right-hand dock's limit divide by it. Seen at 75%, 100% and 150% in Chromium at 1280 by 800: the window fills the page and the title bar keeps every button.

## 26 themes with FORM-DARK, and the Form spectrum as FormAnything's colour · 0.11.0 (src/styles/themes.css, src/styles/tokens.css, src/shell/theme.ts, src/shell/settings.ts, index.html, src/main.ts, src/panes/prefs/look.ts, src/styles/prefs.css, src/workspace/workspace.css, src/styles/approval.css, src/styles/ui.css, src/strings.ts)

FormAnything had two looks, Dark (the Studio Dark tokens) and Light. It now has the family's 26 themes, six of them light: FORM-DARK first and the default, a true black AMOLED Black, Paper, Mist, Sage, Blossom and the rest of the family set from FormTools' table. FormAnything's own rule never names another vendor's product in its interface, so the family's "GitHub Dark" is Harbor Dark here, as in FormMCP. Each theme is a CSS rule, `:root[data-profile="<id>"]`, in `styles/themes.css`, imported after the tokens: it sets the primitives every token is made from (the three grounds, `--bg-node`, the two lines and the three inks), and shared rules derive what the two old modes hard-coded (`--main`, `--bar`, `--text-hint`; all black under `data-oled`, and `--surface-raised` too in AMOLED Black). A light theme also sets `data-theme="light"`, so the light overrides of `tokens.css` (shadows, the primary button, accent ink) still apply. The head script sets `data-profile`, `data-theme`, `data-oled`, the accent and the first ground colour from a 26-entry table before anything paints, so no theme is ever seen twice. A saved "dark" is Studio Dark, the look it always was, and "light" stays Light; nobody's saved choice changes, and someone who never chose starts on FORM-DARK. The title bar's theme button switches between FORM-DARK and Light. Preferences, Appearance has the list of 26.

The accent. FormAnything's colour is the Form spectrum, FormPortal's own gradient (`--form-spectrum`), the owner's choice of 14 December. Under `data-accent="spectrum"` the accent colour is its violet (`#8366fe`, `#6a4ce6` on light themes) for every tint, line and ink made from it, and `--accent-mark` is the gradient itself on the small marks that are filled: the working dot in the activity list, the trust dot in the status bar and the accent state dot. Accent: Form spectrum is the default, and "Your own colour" takes any `#rrggbb`, which the head script and `applyAccent` write as `--accent-color` with `--accent-contrast` from `accentInk`, black or white by contrast (FormAnything's `--accent-ink` was already the accent-tinted text colour). FormAnything never fills a button with the accent, so no button text depends on it. Seen in Chromium on FORM-DARK, Studio Dark, Paper, AMOLED Black and Midnight Blue with the spectrum: no console error.

## Interface size in Preferences, the View menu and the keys · 0.11.0 (src/shell/ui-scale.ts, src/shell/boot-scale.ts, src/main.ts, src/panes/prefs/look.ts, src/shell/command-sets.ts, src/shell/menus.ts, src/icons.ts, src/styles/prefs.css, src/strings.ts)

`shell/ui-scale.ts` is the family's module, unchanged (storage key `formai.uiScale`, event `formai:ui-scale`, presets 75 to 150%, custom 50 to 200%). `shell/boot-scale.ts` calls `bootScale()` and is the entry's first import, so in a browser tab the root's CSS zoom is set before any style or shell code runs and the first paint is already at size; in the desktop app the shell applies page zoom instead. Preferences, Appearance has Interface size: the six presets as a segmented control and a custom percent field, both writing through `setScale`, repainted from the module's event and, in the desktop app, from `ui_scale_get` when the card mounts. The View menu and the palette have Zoom In, Zoom Out and Actual Size with Ctrl or Cmd and `=`, `-` and `0`, which no command used; FormAnything has no canvas that owns those keys. Their icons are three hand-drawn `currentColor` paths.

## The applications menu notice and its switch · 0.11.0 (src/shell/desktop-entry.ts, src/shell/shell.ts, src/panes/prefs/look.ts, src/styles/topbar.css, src/styles/prefs.css, src/strings.ts)

In the desktop app the window asks `desktop_entry_status` once at boot. When the AppImage has just added its entry (`added`), one card shows at the bottom right, on the `--z-toast` layer and outside every layout, so nothing moves: "FormAnything was added to your applications menu", Remove (`desktop_entry_set(false)`) and Dismiss; it is a `role="status"` region, reachable by assistive technology, and goes when either is pressed. Preferences, Appearance has "Add to the applications menu (AppImage)" as the last row of the card, hidden until the shell says it runs as an AppImage, so revealing it moves nothing above it; it reads and sets the same state, and the card's saved note reports the change. In a browser tab neither is asked for.

## Install buttons and Install commands · 0.11.0 (src/dock-adapter.ts, src/shell/shell.ts, src/shell/types.ts, src/shell/command-sets.ts, src/strings.ts)

The adapter's `install(kind, {cols, rows})` posts `/api/agents/install` and records the tab it gets, so the dock shows its Install buttons (2.3) on every More agents row and in Claude Code's note. The window's dock API gains `install(kind)`, which opens the dock and calls the module's own `install`, and the palette has Install Claude Code, Codex, Cursor, Antigravity and Grok in the Agents group, each with the line of what it does.

## The shared dock 2.3.1 · 0.11.0 (src/dock/, ../backend/app/services/terminal.py)

`src/dock/` is the family's dock module 2.3.1 as FormVis carries it, every file byte for byte with its `MANIFEST.json`, in place of 2.2.1; the engine reports contract 2.3.1 (`DOCK_CONTRACT`). What 2.3.0 brought: Grok as the fifth program in its own row and icon, Install buttons on every More agents row and in Claude Code's not-installed note when the adapter has `install`, and Claude Code as the tab the dock opens when nothing is open and it is installed. 2.3.1 gives both Install buttons `classes.button` as well as `classes.primaryButton`, which matters here: FormAnything's primary class is the modifier `primary` on `btn`. The adapter passes `t: (_key, english) => english`, so the module's new and changed words need no table. `./formanything agents check` holds the folder to the manifest.

## Every argument in view · after 0.10.0 (src/shell/approval.ts, src/shell/missed.ts, src/styles/missed.css)

The question's details, with every argument, opened only behind "more", and a missed question's card showed four arguments on one cut line while its Allow lets that exact call through. The details now start open (the person may still close them), and the card lists every argument, wrapped.

## The window claims its key with the launcher's code · after 0.10.0 (src/engine.ts)

`claim()` sends the code from `#claim=` in the address (the fragment never reaches a server or a log) as `X-FormAnything-Claim`, and takes the fragment out of the address at once; with no code it does not ask. A tab opened without the launcher's address has no key and can only read.

---

## Waiting questions and agent calls are read with the window key · after 0.10.0 (src/shell/approval.ts, src/follow/follow.ts)

The engine now answers `GET /api/consent/pending` and `GET /api/mcp/calls` to the window alone, so both are read with `engine.read`, which sends the window key, in place of `engine.get`. The key is claimed once per engine run; a second window in the same run is told to use the first or restart FormAnything.

---

## Home, New, Ideas, Projects and the Brief step · 0.10.0 (src/panes/home/, new/, idea/, projects/, brief/, src/assets/icons/)

- Home follows form.ext's panes/home. Recent shows at most three cards and Ideas in progress at most three, one row each, so a list that grows never moves the family tiles below; See all opens Projects or Ideas. While the engine answers, skeletons built from the card's own markup hold the row's height, and an empty or failed row keeps one invisible skeleton under its note for the same reason. A card's banner takes the hue of a family app chosen by a hash of the project's kind (`data-product`), so a kind keeps its colour without new tokens. The app's own icon comes from GET /api/projects/{id}/icon only when it is set and is not the plain stand-in square, which FormAnything drew; otherwise a plain glyph. The hero uses FormPortal's neutral hue, not FormAnything's green, which is its identity colour only.
- 0.9.0's open by path sits behind Open Folder: in the desktop app the folder dialog comes first and the path row only when it cannot open; in a browser the row opens at once. 0.9.0's engine card is one line at the foot of Home; the status bar carries the same facts.
- Projects keeps cards or table in local storage (`formanything.projects.view`). 0.9.0 had no route that shows a folder in the file manager and this version adds no engine route, so the table offers Copy Path.
- New's preview is patched from every place a field changes (typing, the folder dialog, the engine's ports, a licence, an idea picked or cleared), never rebuilt. Its idea list offers only settled ideas without an app, the ones the engine takes as `idea`.
- The Idea pane's code mounts twice: the studio pane `idea` and the step pane `brief`. Element ids carry a prefix (`idea-`, `brief-`) so labels and the home button's `#idea-words` find the right one, and only the studio instance stores its idea under `formanything.idea`. The brief step reads the open project's brief and covers its columns with Write a Brief when there is none, so typing there can never start an idea that is not tied to the app. The ideas list waits for both the ideas and the projects before it paints, so a brief arriving late never pushes the project rows down.

---

## The family tokens and shared controls · 0.10.0 (src/styles/tokens.css, ui.css, controls.css, components.css, approval.css, missed.css, dock-tokens.css, markdown.css, scrollbars.css, base.css)

tokens.css declares the family's Studio Dark and sand sets under the family names (form.ext's tokens.css, checked against the design language's token catalogue); the 0.9.0 names are aliases onto them so every pane changed colour at once, and a restyled pane should move to the family names. Two places differ from the catalogue on purpose. The hint colour: the family's `--text-muted` #717072 is 3.24 to 4.14 against FormAnything's surfaces, below 4.5, so it is kept only for shortcuts, units and key caps, and `--ink-faint` reads `--text-hint`, 0.9.0's checked #8e8d90 (#666357 in light). The accent as text: orange on sand is 2.35, so `--accent` and `--focus` read `--accent-text`, which is `--accent-ink` in dark (8.0 on the ground) and in light the accent mixed 55 percent into the text colour (4.53 at worst on the main area); `--accent-color` itself stays #f97316 for dots, lines and fills of state. The green #8fe147 is only `--app-identity`. FormAnything's z bands are kept and the family z names point into them, so no stacking order moved. `--statusbar-h` is the family's 28 and `--ctl-lg` the family's 36 (it was 34; the dock head follows it). Shared classes in ui.css are named where 0.9.0 already used the family word: the segmented bar is `.segbar` because Preferences owns `.seg`, the state dot `.state-dot` because the status bar uses `.dot` inside its items, and the key cap row `.keycaps` because the palette owns `.keys`.

---

## The project workspace, the sidebar and the slim guide · 0.10.0 (src/workspace/, src/shell/panes.ts, sidebar.ts, types.ts, shell.ts, projects.ts, src/guide/, src/follow/follow.ts, src/panes/project/, src/styles/sidebar.css, index.html)

- A pane has a place. Step panes (the table in `src/workspace/steps.ts`, or `place: 'step'`) are hosted in `.fa-ws-stage`; studio panes stay in `.fa-main`. `showPane` sets `data-frame` on `.fa-main`, and the whole workspace (toolbar, guide line, stage, bottom panel) is one grid that shows only for a step. Switching steps swaps two absolutely placed panes and never moves the toolbar, the guide or a column edge, so a step switch has no layout shift. Every 0.9.0 pane id still opens by id; `project` keeps its id and is titled Overview.
- The workspace frame is written in `index.html`, so it exists before first paint; the toolbar, the guide and the bottom panel fill it during boot, before the window is revealed.
- Column widths are the person's, one left and one right width for every step (`formanything.ws.left`, `.right`), set as variables on `.fa-ws`, so a step switch never moves an edge. A step's chosen tab is kept per step and side.
- The project chip has a fixed width: the steps after it never move when a project opens, closes or changes name. Its icon comes from the 0.9.0 icon read and shows only when the app has one; otherwise a plain glyph.
- A step's dot reads the guide's stages (Overview: made; Brief: idea and the round's items; Spec; Check; Build: run and desktop; Submit: papers and submit). A pane may override with `workspace.mark`. The dot is always present, transparent when there is nothing to say, so a state never changes a width.
- The guide line keeps every 0.8.0 and 0.9.0 control in one row of fixed height. The rail shows only the current cell, in a reserved width. What the guide said takes the sentence's place for six seconds instead of a width of its own, so nothing beside it moves. Read, Items and the fault form drop as a sheet over the stage. Its go button is not primary: Submit is the one primary in the workspace.
- The bottom panel keeps its open state, height and tab (`formanything.ws.bottom`). Opening it shrinks the stage from the bottom only; what moves is under the pointer's own input. Problems is the last check of the open project; Activity is Follow's list of calls, which Follow now hands to watchers each time it paints.
- `markAgent` of 0.9.0 marks the sidebar row (Projects for any step but Family) and the toolbar step.
- With no project open the stage shows one cover with Open a Project and New App over every step but Family, which needs no project.

## The title bar, the menus, the search pop and the status bar · 0.10.0 (src/shell/menus.ts, menubar.ts, native-menu.ts, topbar.ts, status.ts, commands.ts, command-sets.ts, keys.ts, src/palette/palette.ts, src/styles/topbar.css, statusbar.css, palette.css, index.html)

- One table, `MENUS` in `menus.ts`, feeds the in-window menus, the native Mac menus and the search pop's menu paths, so a menu item is always a command and runs through `run(id)`, the same path as a key and the palette. Edit's six items are the system's (`document.execCommand` in the window, predefined items in the native menu) and are not commands, because their keys belong to text editing and `register` refuses them.
- A command may carry `menu()` (its Title Case label), and `hidden()`; `run` refuses a hidden command. Labels the table names win; otherwise `menu()`; otherwise the title in Title Case. `IN_PROJECT` greys the steps in the menu with no project open without blocking the `go.*` commands, which the palette and Alt keys of 0.9.0 still run as before.
- New commands only call what the window already calls: `recent.1` to `recent.8` (`projects.open`, as Home's Recent card), `project.close` (`projects.close`, as the toolbar chip), `step.brief` (the Idea pane at the project's idea, hidden once a `brief` pane exists), `project.brief` (the guide's Write a Brief), `project.review` (the guide's hand of the review stage, which reads the text in Project first when the agent is not signed in), `build.<step>`, `build.all`, `build.run`, `build.stop` (the Build pane's own POSTs; a refusal shows in the title bar's centre for eight seconds), `help.keys`, `help.contract`, `help.about`, `window.bottom` and `window.menu` (F10). The Build commands read `/build/steps` (an existing read) on project change and on build events so Stop, Run and the steps grey out as the pane's buttons do.
- The in-window menus are built once per menu, on first open, and patched in place on every open: labels, keys, disabled. Two pops (menu and submenu) live at the end of body at `--z-menu`, positioned from the button's rect, so opening and closing moves nothing in the layout. A mouse opening never takes the focus, so Edit's Cut, Copy and Paste still act on the field the person was in; a keyboard opening (Enter, Space, Down on a menu name, F10) moves the focus into the menu, arrows move, Left and Right walk the menus and the submenu, letters jump, Escape closes back to the menu name, and running an item gives the focus back first.
- The native menus (`@tauri-apps/api/menu`, form.ext's `shell/native-menu.ts`) are built after boot, in a microtask, so the Follow commands registered later in boot are in them. An item carries an accelerator only for Cmd with or without Shift: an Option chord as a native key equivalent would take Option typing from text fields and terminals, which `keys.ts` deliberately leaves alone, so those keys stay with the page's own handler and show in the in-window menus and the palette only. Labels and enabled states are repainted in the next frame after the project, the pane, the dock, the theme, the guide or the build steps change; Open Recent is rebuilt only when its rows change. `core:default` already grants `core:menu:default` (set-as-app-menu included), so the capability file is unchanged.
- The status bar's slots keep their DOM order of 0.9.0 (trust and missed are placed after the hidden address span, Follow before the version) and take their place by CSS `order` with fixed widths from tokens, so no module that inserts a slot had to change. The problems slot hides by `visibility` when no project is open so its width stays.

---

## Integration review: chips that keep their width, the strip's second button · 0.9.0 (src/guide/, src/panes/idea/idea.css, src/styles/approval.css, src/panes/project/icon.ts, src/styles/tokens.css)

The whole walk was measured on the built window at 4x CPU and 400 ms latency from an empty data folder. Three shifts without recent input came from text arriving after the press window: an item's state chip in the guide (being built to done), a round's chip in Idea (comes next to being built now) and who is asking in the approval question (one line to two when the next waiting question came up). Each now has its width or height from a token, the widest of its words, rather than a fixed rule of one place.

The strip's second button is the one place the starter's fixes are offered. With no brief it always said Write a brief, so an app made before 0.9.0 and opened without a brief never showed its fixes: with fixes missing the button offers them, and the sentence still says to write a brief in Idea. When a round is ticked and not reviewed, the engine's next carries `also: open_check` while the check has not passed, so a person who keeps accepting rounds is still offered Check.

The Icon card read the icon state only when the project or the icon changed, so after Install it still said the window packages were missing; it reads again when a build of the shown project ends.

## Missed questions, the title, and the Icon card · 0.9.0 (src/shell/missed.ts, src/styles/missed.css, src/shell/approval.ts, src/panes/project/icon.ts, src/panes/project/icon.css)

- The sign sits after the trust line at a fixed width and is only hidden (`visibility`) when there is nothing, so its arrival two minutes after a question moves nothing in the status bar.
- The card is a modal dialog in the top layer, so it needs no `z-index`; the approval question, opened later, lies above it. Rows are oldest first so a new one is added below, and while the card is open no row leaves: one that was used, dismissed or answered says Done until the card closes. Both are because a removal or an insertion lands after a network answer, later than the half second a browser counts as the person's own input.
- The title is the only attention request. The desktop capability grants `core:window:default`, which does not include `request_user_attention`, and the brief allows the shell's request only where the shell already permits it, so no permission and no plugin were added. The prefix is kept by a `MutationObserver` on `<title>`, because the pane change and the follow feature set `document.title` on their own.
- The Icon card is built by its own module and placed after the identity card in the same task as the pane's render, so it is there before the first paint; every line whose text arrives later has a fixed height. Choose an image takes the typed path first and opens the system's panel only in the desktop app with an empty field, filtered to PNG, through the dialog permission the shell already has.

## Rounds in the Idea pane, and the guide through a review · 0.9.0 (src/panes/idea/, src/guide/)

The list is grouped by round: one `section.idea-round` per round, keyed by round number and patched in place, with round 1 in the markup before the first paint. Rows are still keyed by their place in the brief, since items have no ids, and the place is what the engine's `idea_*` indices count. Proposed items are not in any round's group: they sit in `.idea-proposed` at the foot of the brief, the last thing in the pane, so a review that lands while the person reads grows the page below everything else. The review's notes there are in a box of fixed height that scrolls, so a second review's longer notes move nothing. The rounds bar (`rounds.ts`) is in the markup from the start with a two-line sentence and three buttons that are hidden by visibility, never removed; the found and reviews panels open only on a press.

Accept, Drop and a move draw the brief the engine is expected to answer at the press (`predict` and `recount` in `rounds.ts`, the same rules as the engine's `rounds`), with a revision half a step above the shown one so a read already on its way cannot draw the old list back; the engine's answer replaces it, and a refusal puts the old brief back and reads again. Under 400 ms of latency a change drawn on the answer landed after the 500 ms the layout-shift measure counts as the person's own, so waiting for the answer was a shift the person did not make. Starting a round and ticking what was found change only words and chips, so they wait for the answer. Moves use `idea_order`, which works on a settled brief, in both a draft and a settled brief; up and down go to the neighbour in the same group. Evidence shares the item's reserved error line, shown when there is no error.

The strip takes the current round from `stage_list`'s `brief.round`, then from the review stage's title, then from the highest round among the item stages. Review, accept and round point at the Items cell, which says Round N d/t from round 2; the rail keeps nine cells. Accept and Start open Idea with the project's idea and `show`, which scrolls to the proposed items or the Start button and focuses it. The starter's fixes are offered in the secondary button's slot when the step has no secondary of its own: a button of their own in the tools group wrapped the strip onto a second line between 1240 and 1360 pixels, where 0.8.0's strip kept one.

---

## Found on this computer, and Where tools are · 0.9.0 (src/panes/build/found.ts, steps.ts, index.ts, desktop.ts, src/panes/prefs/tools.ts, src/styles/prefs-tools.css, src/styles/build.css)

A step that has no record of FormAnything's own but whose output the engine found on the disk is shown as its own state, `found`, ranked after not offered and before cannot run here, so a done step still reads as done when a tool is missing today; the note adds the refusal after the found sentence. The row's sentence goes into the two lines the row already reserves, so rows keep their height; the full sentence is in the title and the note. The Bundles card lists the found bundles only when the desktop build has none of its own, with the path cell saying they were found. Strings live in found.ts and the card's in tools.ts, not in strings.ts, to keep off the seam. The Preferences card reserves three lines for each tool's sentence and a fixed-height list of the folders searched, so a refusal or a longer path does not move the card; it reads through build_tools when first seen.

## A key in the approval question does not choose the window · 0.8.0 (src/shell/focus.ts)

The focus keeper reads every key as the person choosing the dock or the window. The question is a modal dialog outside the dock, so Tab or Enter in it chose the window; when it closed, the browser gave the focus back to the dock's terminal and the keeper moved it on to the pane. Keys inside `.ft-consent` (the question's class) are now ignored by the keeper, as keys in the palette are; a press with the pointer already counted the question as the dock's side.

---

## A hand-off reaches the project's own tab · 0.8.0 (src/dock-adapter.ts)

`program()` reused the first live tab of the chosen program wherever it ran, so in one window session the Idea's Claude Code tab (in `ideas/<idea>/`, no project, so no trust and no Always allow) took the specification meant for the new app. A tab is reused only when the engine's row for it (`tip`, its folder) is the current project's folder; otherwise Claude Code goes through `/api/claude/tab`, which finds or opens the tab by folder, and the others open a new tab. The dock has no public way to select a tab by id, so the reused tab is brought forward by handing the dock's own `claude()` or `program()` a one-shot opener that answers that tab's row: the dock selects a tab it already has, and the text is pasted into the same tab the person then sees.

---

## The window follows an agent, and never takes the window from the person · 0.8.0 (src/follow/, src/shell/shell.ts, src/shell/panes.ts, src/shell/sidebar.ts, src/shell/settings.ts, src/shell/checks.ts, src/shell/projects.ts, src/icons.ts, src/dock-adapter.ts, src/shell/types.ts, src/shell/index.ts)

The engine names each call's pane (`backend/app/services/follow.py`), so the window has no table of operations and no lane registers anything. `follow/follow.ts` keeps the calls it heard on the live channel; the newest running call, or the newest one ended less than 8 s ago, is what the sign says. A move is due 350 ms after the latest call and at least 2.5 s after the last move, so a burst lands on one page and a page stays long enough to be seen; calls a second or more apart still show each page in turn, which is the point.

It holds back, and says why in the sign's tip with an arrow that goes there on one press: following off; a call in a project other than the open one (it never switches project by itself; the press opens that project first); a dialog, the tour or the palette open (the approval question is not counted: it is about the very call being followed, and the page behind it is the context the person wants); a field inside a page focused at all, because showing another page would hide the field and drop its focus; a field or the dock's terminal typed in within 4 s; a page chosen by the person within 5 s (any pane change follow did not make counts, the first page at boot included).

A move goes through `openPane`, which leaves the focus alone unless it sat in the page being hidden, so the dock's terminal and the dock's fields keep it (checked by a run that typed nothing but watched `document.activeElement`). The sign is built into the status bar before the first paint: Follow is a fixed-width toggle (pressed is the accent colour, the words never change), the line beside it takes the rest of the bar and is hidden, not removed, when nobody works; the go arrow sits before the words so a longer line never moves it. Below 1280 pixels the address and the version leave the status bar, so the line is not cut to a few letters beside the trust line. The page's own note is a shell element over `.fa-main`, anchored at its left corner (a right-anchored box moved when its words changed) and keeping its words while it fades; the sidebar's dot is a pseudo-element, so no page is rebuilt to show either.

Following is a setting of the engine (`follow`), so it survives a reload and every window agrees. The key is Alt+Shift+F, Option+Shift+F on a Mac, through the one key rule in `commands.ts`; the palette has the toggle and Go where the agent is working.

Panes that did not show an agent's change: Check (and Project, Build and Submit, which read the same checks) did not hear an agent's check, and the projects list did not hear an agent's new or opened project. Both are fixed in the shell: checks read the result back on `project.checked` and mark an agent's check as running while it runs, skipping the window's own runs; projects refresh on `projects.changed`. Family, Spec, Build and Submit already re-read on their own events.

`dock-adapter.ts` gives other panes two things without touching `dock/`: `openNext(opener)`, a one-shot opener the next tab uses instead of the adapter's own posts (the Idea pane opens its tab in the idea's folder this way), and `ctx.dock.program(kind, text)`, which shows a live tab of that program and pastes the text into it (bracketed paste, then Enter a quarter second later so the program sees one paste and one submit), or opens one with the text as its first message.

## The guide strip, and each step pane's own hand-off · 0.8.0 (src/guide/, src/panes/spec/index.ts, src/panes/project/index.ts, src/panes/family/index.ts, src/panes/check/index.ts, src/panes/build/index.ts, src/panes/submit/index.ts, src/styles/submit.css, src/styles/tokens.css)

The engine works out the path (`stage_list`) and writes every stage's text (`stage_prompt`); the window never composes a prompt of its own, so the Check pane's old hand-written fix prompt is gone and every hand-off reads the engine's text. One store in `guide/store.ts` reads the path for the open project and every strip in every pane paints from it; it reads again a quarter second after an idea, spec, check, build, submit or projects event. The strip is in its final layout from the first paint: the rail is nine equal cells, the next sentence has two lines reserved, the primary and secondary buttons and the items button have fixed widths from tokens, the secondary is hidden by visibility, and the right-hand tools sit in one group that wraps whole on a narrow pane.

Panels (items, read, fault) open only on a press and never close by themselves, because a panel shutting when the dock answers moved the page more than half a second after the press. Nothing is handed without a press: Read shows the exact text and Send hands that text; the fault form's three fields go to the engine as they are. Hand-offs go through the adapter's `program()`, which opens a tab of the chosen program first when none is open. Done is only the person's tick, through `stage_tick`, a route an agent's token cannot reach. Spec's Start the spec is primary only while the papers are missing, and a folder path under a title breaks anywhere and opens in full on a press, since a title tooltip is not shown by every web view.

## The Idea pane, and New and Home from a brief · 0.8.0 (src/panes/idea/, src/panes/new/index.ts, src/panes/new/kinds.ts, src/panes/new/strings.ts, src/panes/home/, src/shell/panes.ts, src/shell/command-sets.ts, src/icons.ts)

Idea is first in the Studio group (order -10) and is where a window with no remembered pane and no current project opens. It takes Alt+0 from the catalogue's own keys, because the digits follow the sidebar and Idea would otherwise have moved every pane's key by one.

The brief is drawn whole at mount, before any answer: the kind of idea, the seven fields with their hints and reserved error lines, the settle row and the list. The instead-of field and the sentence for an original app share one grid cell and swap by visibility, so choosing either kind, or an agent writing the field, moves nothing. The ordered list is the last thing in the pane, so rows an agent adds grow the page below everything else; Your ideas sits above the brief in a fixed two-row list, ordered by when each idea was made, so a new idea is added at the end and no row moves.

A field saves itself 450 ms after the last key. Until its save is answered it is dirty, and neither the engine's answer nor an agent's change (read again on `idea.changed`) writes into a dirty field or the one with the focus; every other field is patched in place. Items are keyed by their place, since a brief's items have no ids; a move or removal by the person waits for the engine's answer before focus follows the row. An answer older than the shown revision is dropped.

Work it out with an agent calls the dock's `openNext` with the engine's idea tab route and then `ctx.dock.program`, so the tab opens in the idea's own folder of the data folder with the engine's ideation prompt, whichever of the four programs is chosen. New, opened from Settle with the brief in its arguments, fills its fields from it and sends the idea with Create. The kind fields of New and Idea offer the kept family list's kinds and the known projects' kinds as a datalist, a suggestion and never a rule. New's and Home's own new sentences are in their panes' string modules; only the two hints that named a real app changed in `strings.ts`.

---

## The approval question is the window's own, and trust is shown and taken back · 0.8.0 (src/shell/approval.ts, src/styles/approval.css, src/panes/prefs/trust.ts, src/dock-adapter.ts, src/panes/prefs/index.ts, src/styles/tokens.css)

The owner found the question hard to read: its body was the operation's whole developer description, the one sentence a person needs came last, it did not name the project, and it said "an agent calling itself claude-code". The family dock's consent box shows its notes always, cannot keep anything behind a More link, has no words under its buttons, and its files are never edited here, so the adapter no longer gives the dock a consent provider and mounts `shell/approval.ts` instead. The dialog keeps the dock's public class `ft-consent`, so the shell's keys and focus treat it as they treated the dock's.

Order, top to bottom: how many are waiting (its line kept, hidden at one); who is asking and in which project by name; the engine's plain sentence and why it asks; Deny, Allow once and Always allow in this project, each with a few words of what it does (in place of the third, when it is not offered, the reason); More about this, which opens the step's title, tool, target, full description and arguments below.

The box is anchored at a fixed top instead of centred and holds room for the sentence and the notes, so opening it, and opening More, grow it only downward and nothing above moves; on a short window it stops above the bottom and scrolls inside. It is built once and patched in place: each new question rewrites text nodes and the arguments list's existing rows. Deny takes the focus for every new question, Escape denies (taken in the capture phase while the box is open, since the dock otherwise kept Escape from it), and the keys stay in the box. Words live in the module, not in `strings.ts`, to keep the seam files quiet.

The status bar gains a quiet trust line after the engine's address, present before the first paint with its width held and hidden when nothing is trusted in the open project; it names the trusted programs and opens Preferences. The Trusted agents card, last in Preferences, lists every trust with its project, program, when it was given, and whether it is still in force, each with Take back, which works at once; both read `GET /api/trust` and follow the `trust` events. Seven tokens size the box, its notes, More, the line and a row.

Checked on 9110 against the built window with a real Claude Code tab opened from the dock (not signed in), 4x CPU and a slow network, a Mac user agent, at 1440 by 900 and 1024 by 700, dark and light: layout shift without input 0 on a hard reload, on the question opening and across every question, Take back and More; screenshots read.

---

## Check's findings are new rows when a new result arrives · 0.7.0 (src/panes/check/findings.ts)

Failures come first in the findings list. When a check that had passed (27 rows to review) was run again and failed, the new MUST row was inserted above the review rows, which moved down inside the list 30 s after the click: 0.0037 of layout shift without input at 1024 by 700, light theme, dock at the right, under 4x CPU and a slow network. A list whose order is decided by severity cannot keep its rows still when a row of a higher severity arrives, so a result with a different set of rows now gets rows with new keys (a round number before each row's key): the old rows leave and the new ones are made in place, which moves no node that was on screen. A result with the same rows (the same check run again, or the same report painted again) keeps its keys and is patched in place as before, open explanations included. Checked in the built window under the same conditions, passing then failing then passing: 0 without input.

## Preferences' licence list survives an answer that is not JSON · 0.7.0 (src/panes/prefs/licence.ts)

The engine client gives `null` for a body that is not JSON, and the licence card read `c.licences` straight from it inside the promise's success handler, so such an answer threw outside any `catch` and the page reported an unhandled error (lane A4 saw "Cannot read properties of null (reading 'licences')" once at load). The card now reads `c?.licences` and fills an empty list instead. New's own read of the same route was already inside a `try`.

## The platform module's two patterns are named for the Mac, not a company · 0.7.0 (src/shell/platform.ts)

The two patterns that decide "is this a Mac?" were named after the company that makes it, and the family names no other vendor in identifiers. They are `MAC_PLATFORM` and `MAC_AGENT` now; what they match is unchanged.

## Spec saves on the system's own modifier only · 0.7.0 (src/panes/spec/index.ts)

Spec's section fields saved on Ctrl+S or Meta+S on every system, against the Mac keys design, which says the other system's modifier runs nothing. A field now saves on Cmd+S on a Mac and Ctrl+S elsewhere, asked of `shell/platform.ts` like every other key, by the key's code and with no Alt or Shift held, so Ctrl+S on a Mac (and Super+S elsewhere) is left to the field.

## Family's search count and pulled list do not move when answers arrive · 0.7.0 (src/styles/family.css, src/panes/family/index.ts)

Under 4x CPU and a slow network the search chip grew from "Searching" to "66 matches in 3 files, more not shown" after the click's input window, its left edge moving 48 px (0.00012 without input): its minimum width is now 36ch. At 1024 by 700, Pull again moved that source to the end of the pulled list, sorted by fetch time, and the rows below it up (0.0024 without input): the window now keeps the order in which it first showed each source and adds new ones at the end. Checked in the built window at 1440 by 900 and 1024 by 700: 0 without input. Written here after the two fixes landed, since this log was held by another lane's open entry when they were committed.

## The contract's sections keep being asked for, a cut answer is said, and a second window says what to do · 0.7.0 (src/shell/contract.ts, src/shell/shell.ts, src/panes/check/findings.ts, src/panes/check/check.css, src/styles/tokens.css, src/engine.ts, src/strings.ts)

Three findings of lane A2's walk, fixed here. The contract's sections were asked for once each time the engine came up, with the client's 3 s timeout, and a failure was forgotten until the engine went down and up again, so on a slow network Check's Sections card stayed empty for good. `loadContract` now waits up to 20 s for the answer and, when it fails, asks again after 2, 4, 8, 16 and then every 30 s until it has the sections. Check's Sections list keeps the height of twelve rows (`--check-sections-h`, the contract's twelve sections) from the first paint and, while it is empty, says it is reading them and that the window keeps asking, a line shown only after 300 ms like a list's loading line, so a fast answer never flashes it.

`request()` read the body inside a `try` that turned any failure into `null`, so an answer whose headers came in time but whose body outlasted the timeout (or was cut) returned `null` to a caller that expected data, which then painted nothing and said nothing. Reading the body is now its own step: a timeout or an abort there throws an `EngineError` with the code `timeout` and a sentence that says the answer did not arrive whole and to try again, and any other failure `unreachable` with its own sentence; every caller already handles an `EngineError`. A body that is not JSON still gives `null`, as before.

A second window (the engine already held by another) got "Only the FormAnything window can do this" from every change, which did not say which window or what to do. The top bar's sentence now says this window can only look, that another FormAnything window holds the engine, and to use that one or close it to work here; the engine's refusal says the same (backend log). Closing the first window frees the engine: the second window's next heartbeat claims it and the note clears. Buttons in a second window stay enabled: which buttons change something is each pane's knowledge, and the refusal now says what to do in place.

Checked on the built window: with the first two contract requests failing, Check said its waiting line in a 336 px list, the third request filled twelve sections into the same 336 px, layout shift none; a second page at 1024 by 700 showed the new top line whole, and a theme change there was refused with the engine's new sentence; 15 s after the first page closed the second page's note was empty. The cut body was checked by reading and the type check only: a server that stalls mid-body was not built.

---

## A list's loading line can change to a longer sentence without moving · 0.7.0 (src/styles/lists.css)

A list's state line (loading, empty, error) sits centred over the list in an absolute box, and its text span was only as tall as its text. Home's recent list in a narrow main area (1024 px with the dock at the right) went from "Reading the projects." on one line to the empty sentence on two, so the span's top moved up by half a line: a layout shift of 0.00016 without input on every hard reload there, measured under 4x CPU and a slow network. The span now fills the state box and centres its text inside itself, so a longer or shorter sentence never moves the box. Checked: two hard reloads of Home at 1024 by 700 with the dock at the right under that throttling gave 0 with and without input, and the empty sentence still reads centred in the list.

---

## Project says when its tree is cut, and a file that does not arrive whole is said · 0.7.0 (src/panes/project/index.ts, src/panes/project/project.css)

The engine's tree stops at 5000 entries and answers `truncated`, which the pane never read, so a large app's tree simply ended. Under the tree, inside its scroll box, a line now says the folder holds more than that many files and folders and the deepest are left out (it is hidden for a whole tree and when another project is chosen); with the engine now cutting level by level, what is left out is the deepest. And when a file's answer came back without its text (seen with a 2 MB file under the slow network: the engine client's timeout ended the body after the headers had come, and the client answered nothing), the viewer showed an empty "ready" page with no word; it now shows "The file did not arrive whole. Choose it again to read it." Checked on a scratch app with 6000 notes under `data/` and a 2 MB file, on 9120 under 4x CPU and a slow network: the line under the tree, the sentence for the large file under throttling and its first 1 MB with the size note without, layout shift 0 without input.

## Build's log keeps at most 4000 rows with no growing padding, holds still while you read, and Build says when the folder is gone · 0.7.0 (src/panes/build/log.ts, src/panes/build/index.ts, src/panes/build/gate.ts, src/styles/build.css)

The known gap from 0.6.0: to keep layout shift at 0 when old rows were trimmed, the log padded its top by the height of every dropped row. Reproduced with a made app whose Window build prints 60000 lines (about 2000 a second): the padding reached 799244 px, and a person who scrolled up to read was left looking at empty padding while the rows they read were trimmed away. Chrome counts a row that moves inside its scroller as a shift even when the scroll offset follows it, so trimming rows from the top always shifts (0.48 per trim measured) unless something holds their place. Now the log has two ways. Following the end: once 4000 rows exist no row is added or removed again; the newest lines are written into the existing rows' text from the bottom (the last 300 at once, the rest within 400 ms of a pause, or at once when the person scrolls away or starts a selection), so nothing moves and the DOM stays at 4000 rows. Reading higher up: new lines go below until there are 4000 rows, then they are held (the newest 4000 kept, the count of the rest), the foot says "N new lines below: Jump to the end.", and nothing in view changes; Jump to the end (or the button's key) puts the held lines in and goes to the end. When events were dropped by the live channel, the log asks the engine for the lines after the last one it has instead of reading the whole log again, and a reconnect does the same for the same run, so the reader is not thrown to the end; a different run still reads afresh. The foot's capped note fills the space after "Took" from its left, so a count that grows a digit no longer moves it. A project whose folder has gone now says so on Build's top line (the project pane's sentence) instead of "not checked yet". Measured on 9120 at 1280 by 800 under 4x CPU and a slow network, through the whole 60000-line step, following then reading: rows never above 4000, no padding, the line in view unchanged for the 20 s of reading measured, Jump to the end at line 059999, layout shift 0 without input and 0 with input.

## Choosing a link in Project's tree says it is not followed · 0.7.0 (src/panes/project/tree.ts)

A link row (marked "link, not followed") was selected on a click but asked for nothing, so the viewer went on showing the file or the refusal chosen before it, under the link's highlighted row. The tree now asks the engine for a link as for a file; the engine never opens it (it refuses any path that is or goes through a link, before opening, and opens with `O_NOFOLLOW`) and answers with its sentence, which the viewer shows in place of content. Checked on a scratch app with links to /etc/passwd, to /etc and to a file inside the app, under 4x CPU and a slow network: each showed "<path> is a symbolic link, and FormAnything never follows one: open the file the link points to from where it is."; layout shift 0 without input.

## Check puts failures first with their explanation open, wraps long findings, and says when the folder is gone · 0.7.0 (src/panes/check/findings.ts, src/panes/check/check.css, src/panes/check/index.ts)

Walked on a scratch app with clauses broken on purpose (launcher not executable, a numeric z-index, two version sites, two em dashes, CHANGELOG missing, raw colours, five dependencies missing from NOTICE.md): the findings were sorted by section, so the seven failures sat among 27 review rows, six rows to a screen; each failure's explanation and its "to change" line were behind a closed chevron; a message longer than its column was cut; and with the folder moved away the pane still said "Run the check to read this project". Now the rows go MUST, then SHOULD, then the review clauses, each group by section (the checker's own order); the first finding of each failed clause opens with its explanation (the clause, what the checker read, what to change), and further findings of the same clause stay closed under their chevron, so five 8.4 rows do not repeat one sentence five times; the message wraps (the row has a minimum height instead of a fixed one, inside the findings list's fixed height); under 900 px of main area the explanation's columns narrow, and under 640 px it is one column and a finding's place goes under its message. A project whose folder is gone shows the project's "folder is not there any more" sentence in the result note. Checked on 9120 at 1280 by 800, 900 by 800 and 760 by 800 under 4x CPU and a slow network: every failed clause showed its explanation and its "to change" line, long text wrapped, the page never scrolled sideways, layout shift 0 without input; a finding opened its file at its line in Project.

## The Mac keys: one place decides the modifier, and every key is written for the system · 0.7.0 (src/shell/platform.ts, src/shell/commands.ts, src/shell/keys.ts, src/shell/command-sets.ts, src/dock-adapter.ts, src/panes/prefs/keys.ts, src/strings.ts)

The design in words is lane A3's `MAC_KEYS_DESIGN.md` of this turn (the template and FormBlocks write theirs from it). Three places used to decide "is this a Mac" (the catalogue, the dock's adapter, and the dock module, which now only asks the adapter), each from `navigator.platform || userAgent`. `shell/platform.ts` decides once and keeps the answer for the page: the client hints platform first (`userAgentData.platform`, "macOS"), then `navigator.platform` beginning with Mac, iPhone, iPad or iPod (iPadOS with a keyboard says MacIntel and has a Command key), then the user agent. Nothing repaints on it, because it never changes while the page lives. The pre-paint script in `index.html` still reads `navigator.platform` for the desktop shell's overlay title bar, which is about the window's frame, not its keys, and cannot import a module.

The catalogue keeps `mod`, never Ctrl or Meta: Command on a Mac, Ctrl elsewhere, and a chord with the other one held does not match (on a Mac Control with a letter is text editing, Control+K kills a line). The dock's chord is `DOCK_CHORD` in the catalogue, so the adapter's `isDockChord`, its label, the status bar's tooltip and Preferences' dock hint all come from the same `keyText`; it now matches the physical key (`KeyJ`) like every other command, where it used to read the typed letter. A key is written in words, never the Mac's symbols (a pictograph to the family's rules, and not in every face): Ctrl, Alt, Shift then the key elsewhere, unchanged; on a Mac the Mac's own order, Option, Shift, Cmd, then the key. `register` gives no key to a command that asks for a key of the system or of text editing (Cmd or Ctrl with Q, W, H, M, C, V, X, A, Z, Tab, Space, the backquote, Backspace or an arrow; with Shift and 3, 4 or 5; Alt with an arrow or Backspace) and says so in the console; no command asks for one today. Preferences' Keys card says in one line which system its keys are written for. Spec's note on its save key says Cmd+S on a Mac. The manual is a file for people, not drawn from the catalogue, and says that on a Mac Ctrl is Cmd and Alt is Option.

Checked in headless Chrome on the built window at 1280 by 720 and 1024 by 720, told it was a Mac (`navigator.platform` MacIntel, `userAgentData.platform` macOS, a Mac user agent): Control+K left the palette shut and Meta+K opened it, Control+comma did nothing and Meta+comma opened Preferences, Alt+1 opened Home, Meta+J opened the dock; the palette and the Keys card wrote Option+1 to Option+9, Cmd+comma, Option+Shift+N and the rest, and the dock item's tooltip ended in Cmd+J. In New's Name box Option+1 and Option+Shift+T did nothing and Cmd+K opened the palette, Escape giving the focus back to the box; from a shell tab of the dock Cmd+K opened the palette and Escape gave the focus back to the terminal, Option+1 stayed with the program, Cmd+comma opened Preferences and Cmd+J closed the dock with the focus on the pane. With no override, Meta+K did nothing, Ctrl chords worked and every key read as in 0.6.0. macOS itself, a Mac keyboard and the desktop shell's menu on a Mac were not run. This commit's `src/strings.ts` also carries lines other lanes had left uncommitted in it while this one waited (Project's missing-folder, tree and late-file sentences, Build's held-lines sentence), because each lane's edits held the file for the other.

## The palette's keys sit at the right edge of their rows · 0.7.0 (src/styles/palette.css)

The palette's key column is `--keys-w` wide, room for the longest key in words, and each key sat at the column's left, so short keys (Alt+1, Cmd+J) floated in the middle of a row with empty space after them, at a different place from row to row. The key now sits at the right edge of the column, the way a menu shows its keys. Seen in screenshots of the built window at 1024 and 1280 px, dark and light, as written for Linux and for a Mac.

---

## A pane's lead line has two lines, and the head's actions go under the title in a narrow main area · 0.7.0 (src/styles/components.css, src/styles/tokens.css)

Every pane head's lead (the sentence under the title) was one line cut by an ellipsis. Beside a dock at the right, or in a 1024 px window, most were cut a third of the way in ("The engine keeps the theme and the li..."), and New and Preferences carried the whole sentence only in a hover title, which the keyboard never reaches. Spec, Check and Family hold buttons in the head's third column, which left their lead a column of one word per line, cut after "No project...". The lead now has two lines, held at that height (`--lead-h`) whether its text needs one or two, so a lead that changes when a project opens (Project, Check, Build, Submit, Spec) never moves the cards under it; beyond two lines it ends in an ellipsis. In a main area 640 px wide or less the head's third child goes to a row of its own under the title, aligned to the end, as Submit's buttons already did. Checked on the built window at 1024 by 700 with the dock at the right and at 1440 by 900 with it at the bottom: every lead of New, Project, Family, Spec, Check, Build, Submit and Preferences reads whole (its scroll height equals its box), and hard reloads under 4x CPU and a slow network of Home, New, Docs and Preferences at 1280 by 720, both themes, the dock at both sides, gave layout shift 0 without input.

---

## Preferences' keys list wraps a long title instead of cutting it · 0.7.0 (src/styles/prefs.css)

Each row of the Keys card was one line of the control height, the title cut with an ellipsis and no way to read the rest. With the dock at the right of a 1024 px window the card is about 410 px wide and six titles were cut ("Open a folder that holds a Form app", "Read about this pane in the manual"), at 1280 px one. A row is now at least the control height and grows: the title wraps and the "also in a terminal" or "kept by the agent dock" mark wraps under it when it does not fit beside it. The rows are painted once when the card mounts and only a title's words change later, by the person's own theme or dock change. Checked on the built window: no title cut at 1024 by 700, 1280 by 720 and 1440 by 900 in both themes with the dock at the bottom and the right (read from the page and from screenshots), and no layout shift without input on hard reloads of Preferences under 4x CPU and a slow network.

---

## Submit's three buttons go under the title in a narrow main area · 0.6.0 (src/styles/submit.css)

With the dock at the right of a 1000-pixel window the main area is about 400 pixels wide, and Submit's head kept Read again, Prepare and Check on the title's row without wrapping, so Check ran past the main area under the dock's edge. Below 640 pixels of main area (the container query the other panes use) the head is two columns and the buttons take a row of their own, at the right. The width is known before the first paint, so nothing moves on load. Checked on 9170 at 1000 by 700 with the dock at the right and at 1280 by 800 with it closed, under 4x CPU and a slow network: all three buttons inside the main area, layout shift 0.

## Build's "Not on this computer" list reserves its height as a whole, and Jobs shows its placeholder · 0.6.0 (src/styles/build.css, src/styles/tokens.css)

Each of the three lines of the list reserved two lines, so a one-line item left a line's gap before the next. The list now reserves the three items' two lines each as one height, and an item has only its own height once its text arrives (an empty one keeps a line), so the space left over falls after the last item. The Jobs field was 12ch wide, which cut its placeholder "Cargo decides" to "Cargo dec"; `--build-rust-jobs-w` is now 17ch. Checked on 9170 at 1280 by 800 and 1000 by 700 under 4x CPU and a slow network on a hard reload of Build: layout shift 0, the three items evenly spaced and the placeholder whole.

## New refuses an engine port on the preview's port before asking the engine · 0.6.0 (src/panes/new/rules.ts, src/strings.ts)

The window refused only an engine port equal to the window port, so an engine port one above it (the preview's) went to the kit, which refused it with status 502 and its own sentence under the button. The window now refuses both on the Engine port field: "Not the window port or the next, which the preview takes." Checked on 9170 at 1280 by 800 and 1000 by 700 with 9174 and 9175: the field showed the sentence and nothing was sent.

## Family's list note keeps three lines for what the engine says · 0.6.0 (src/styles/family.css)

The family list card's note starts as one line ("Reading") and becomes the engine's sentence, which in a narrow main area (1000 by 700 with the dock at the right) takes three lines; the card grew a line and the cards below moved, 0.0024 on load without input. The note now has a minimum height of three lines, the most the sentences take at the narrowest main area. Checked on 9170 at 1000 by 700 with the dock at the right and closed, under 4x CPU and a slow network: 0.

## Build's gate line keeps its first line where it is when the check's answer is shorter · 0.6.0 (src/styles/build.css)

Build's gate reserves two lines, and its text was centred in them, so at 1000 by 700 the two-line "not checked yet" text gave way to a one-line verdict half a line lower: a layout shift of 0.0002 on every load without input. The gate's text, glyph and button now start at the top: the text has padding that centres its first line on the button, and the box keeps that padding and two lines. Checked on 9170 at 1000 by 700 under 4x CPU and a slow network on a hard reload of Build: 0.

## Chat no longer says the engine is not reachable while its first answer is on the way · 0.6.0 (src/dock-adapter.ts)

At the dock's first open, Chat said "The FormAnything engine is not reachable" and then, a moment later (0.1 s here, about 2 s in the desktop app), its real status. The cause was an order, not the engine: the module opens the chat stream and asks for the status together, the stream's first message (the current state) arrived before the status answer, and the module paints on every state event, with no status yet, which it shows as offline. The module is the family's and is not edited, so the adapter now hands stream events to the module only after the status read in flight has answered, in their order (a queue that waits on the latest status promise). A status that really fails still shows offline at once, so the engine-lost wording is unchanged and nothing waits on a timer. Checked on 9170 in a fresh profile, with and without 4x CPU and a slow network, the status line polled every 100 ms from Ctrl+J: before, the offline sentence for one poll; after, empty, then Claude Code's status.

## A failed clause opens to say why and what to change · 0.6.0 (src/panes/check/findings.ts, src/panes/check/check.css, src/shell/checks.ts, src/shell/index.ts, src/strings.ts)

The kit's report now carries `explain`: for each clause that failed or did not hold, its text from CONTRACT.md, what the checker read and one sentence on what to change; the engine already passed it on and the window dropped it. Each MUST or SHOULD finding row now ends in a small button (a chevron, `aria-expanded`, `aria-controls`) that opens a three-row list under the row: The clause, What the checker read, To change, written with `textContent` only. The list exists in every row from its creation and is hidden until opened, so opening adds space inside the findings box, which scrolls, and nothing outside it moves. Rows without an explanation (review rows, an older kit) keep the button's column but not the button (`visibility: hidden`), so the columns stay aligned. The row's border moved from its button to the row, since the row is now a grid of the button that opens the file and the one that explains. Checked on 9170 with an app made in New with its LICENSE removed, at 1280 by 800 and 1000 by 700 under 4x CPU and a slow network: Enter on the chevron opened clause 3.1's three lines; layout shift 0 without input.

## Submit says before Check that uncommitted files will fail Repository · 0.6.0 (src/panes/submit/index.ts, src/strings.ts)

The Clean tree item already listed changed files, but nothing near Check said that the registry's checker now refuses such a folder, so the person learned it from a failed check 2. The first line under the checks now reads "Before Check:" with the Clean tree item's own sentence and why Repository will fail, whenever that item is missing and the last check did not already fail Repository (its own notes then say it). It is one more line in the list that already holds the check's sentences, patched in place. Checked on 9170 with a scratch FormBlocks clone: with README.md changed the line named it above an earlier passing result, under 4x CPU and a slow network, layout shift 0.

## The build log trims its top without moving the lines left on screen · 0.6.0 (src/panes/build/log.ts, src/styles/build.css)

The log keeps at most 4000 lines on screen and drops 500 from the top when it passes 4500. Dropping them moved every line below up by their height, and Chrome counts that as a layout shift even while the box follows the end: 0.49 for each trim, three times in a 6000-line step, long after any click. Neither scroll anchoring nor taking the height back from scrollTop in the same task removed it (both measured on a page of the same structure). The trimmed height now stays as padding at the top of the lines (`--log-trimmed`, added to `--sp-2`), so a line that stays never changes its place; a new step's log starts from 0 again. The padding grows by one line's height per line dropped, so a step would need well over a million lines before it reaches the layout's size limit. Checked on engine 9170 with a doctor that printed 6000 lines over 10 seconds without throttling and again under 4x CPU and a slow network: no layout shift from the log with or without input (before, 0.49 three times), the log still at its end, 4000 to 4500 lines on screen.

## A running check shows only after 300 ms and then for at least 250 ms · 0.6.0 (src/shell/late.ts, src/panes/check/index.ts, src/panes/project/index.ts)

A check of a small app answers in about 200 ms here, so Check's chip, its run label, note and gate, and Project's summary line went to Checking and back within a few frames: a flash. And a check that answered at 387 ms showed Checking for 28 ms, which reads as a glitch too. `shell/late.ts` is a small `Late` that each pane asks whether to show its busy state: it answers no for the first 300 ms of a run (a timer repaints the pane when that passes), and once it has answered yes it keeps answering yes for at least 250 ms, even after the run has ended (a timer repaints when the hold is over). The panes paint from a view of the run: while a run is not yet slow they keep painting the last report (or the idle state), and during a hold they paint the running state over the new report. Run the check stays `aria-disabled` for the whole real run, and the announcer says the result as soon as it comes. Checked headless on the built window with a `MutationObserver` on the chip and the summary: unthrottled, a run showed no Checking at all; under 4x CPU and the slow network Checking showed from 491 to 740 ms in Check and from 435 to 913 ms in Project; layout shift 0.

---

## Spec's section chip says Saving only for a slow save · 0.6.0 (src/panes/spec/index.ts)

A section's state chip went Not saved, Saving, Saved on every save, the middle word usually for a frame or two. A slot now has `slow`, set by a 300 ms timer that the save's answer clears; the chip says Saving only while a save is both running and slow, and keeps Not saved until then. Checked headless on the built window, Ctrl+S in Goal: unthrottled the chip went Not saved (108 ms) to Saved (188 ms) with no Saving; under 4x CPU and the slow network Not saved (239 ms), Saving (642 ms), Saved (794 ms); the focus stayed in the field and layout shift was 0 both times.

---

## Preferences says Saving only for a slow save · 0.6.0 (src/panes/prefs/saved.ts, src/panes/prefs/look.ts, src/panes/prefs/licence.ts)

A change of theme or default licence wrote "Saving" in the card's status line at once and "Saved" when the engine answered, usually a few milliseconds later: a word flashed for a frame and a screen reader heard both. `soon(el, text)` writes the line after 300 ms on the same timer `flash` uses, so the answer's `flash` cancels it: a fast save shows and says only "Saved.", a slow one shows "Saving" from 300 ms. Checked headless on the built window: Light then Dark chosen by click, the status line's `MutationObserver` saw only "Saved.", the theme left dark; layout shift 0.

---

## Open and Create wait 300 ms before saying they are busy, and keep the focus · 0.6.0 (src/panes/home/start.ts, src/panes/new/index.ts)

Home's Open and New's Create both swapped their label ("Opening", "Writing the app") the moment they were pressed and set themselves `disabled`: a fast answer (a refusal, or opening a listed folder) flashed the word for a frame, and a keyboard press threw the focus to the page's body until the answer moved it. Both are now `aria-disabled` while busy (the busy flag already refused a second press, so the attribute only says so), keep the focus, and write their busy label only if the answer has not come after 300 ms. Checked headless on the built window: Home's Open of a missing folder and of a listed one never showed "Opening" (a `MutationObserver` on the label saw only "Open"), the refusal landed under the field with the focus there; New's Create refused within 300 ms under 4x CPU and the slow network with no label change and the focus in Folder; a real Create of a scratch app under the same throttling showed "Writing the app" from 328 ms to 1221 ms and then opened Project; layout shift 0.

---

## Docs marks its current section by weight as well as by colour · 0.6.0 (src/styles/docs.css)

The contents marked the section shown only by a border and a lighter ground, a difference of colour alone that is faint in the light theme. Its entry is now also set in the medium weight. This is also the last unused preload: Docs was the one pane whose first paint used no Inter 500 (see the preload entry below), and now it does, so every preloaded face is used by every pane's first paint. The entry's box is fixed in height and width and clips its text, so the heavier text moves nothing. Checked headless on the built window under 4x CPU and the slow network: Inter 500 loaded on a hard reload of Docs, three entries chosen, layout shift 0.

---

## Spec's checklist gives up its tag column beside a narrow main area · 0.6.0 (src/styles/spec.css, src/panes/spec/index.ts)

At 1280 wide with the dock at the right the checklist's rows held the glyph, label, detail, the Registry tag (9ch) and Open in 464 px of card, which cut the label and detail to two or three words each. Where the main area is 640 px or narrower the Registry tag is left out (which items the registry asks for is said in the card's lead and by the detail) and the label and detail share the row three to two. Each label carries its full text as a title. Checked headless at 1280 by 800 with the dock open at the right (screenshot read: every label whole but one, ellipsised with its title), and Ctrl+J with the side at the right still 0 without input.

---

## Check's findings keep their text beside a narrow main area · 0.6.0 (src/panes/check/check.css, src/panes/check/findings.ts)

Seen in the walk at 1280 by 800 with the dock open at the right (a main area of 560 px): each finding row gave its place column a fixed 32ch before the text column got any room, so the rule and message were cut to one letter ("o..", "A.."), and the sections list did the same to its titles. Both last columns are now `minmax(0, min(32ch, 30%))` (40% for the sections' state), the same 32ch where there is room and a share where there is not, so the text keeps most of the row. A finding's rule carries its whole text as its title, as its message already did. Checked headless on the built window: the findings and sections readable beside the right dock at 1280 wide (screenshot read), and Ctrl+J at 1280 with the side at the right still shifts nothing without input.

---

## With no project open, the gate line says so · 0.6.0 (src/panes/project/index.ts, src/panes/check/index.ts)

Seen in the empty-state pass with a fresh data folder (an engine on its own port with no projects): Project and Check, with no project open, ended their first card with "This app has not been checked against the contract yet. Check it first: the build is for an app that keeps the contract.", about an app that is not there. Both panes now give the shared gate (Build's `gate.ts`, untouched) a gate of their own when there is no project: the pane's own no-project sentence, in the waiting tone, with Open Build disabled as before. The line is the same box, so nothing moves. Checked headless on the built window under 4x CPU and the slow network with an empty data folder: hard loads of Project and Check showed "Open a project from Home, or make one with New." and "No project open. Open one from Home to check it."; layout shift 0. The other empty states (Home's "No projects yet", Spec's checklist reading "Not read yet", Check's "Not run", Preferences' registry card) already said what was true.

---

## A skip link to the pane · 0.6.0 (index.html, src/shell/topbar.ts, src/styles/topbar.css)

From the top of the page Tab passed the brand, the theme switch and the ten sidebar buttons before it reached anything in the pane, on every pane and after every load. The page's first element is now a link, "Skip to the pane" (`S.shell.skip`), outside `#app` and fixed at the top left on `--z-toast`, clipped to a pixel until it has the focus, when it shows as a small bordered label over the brand; Enter puts the focus on the pane in front (its section, `tabindex="-1"`), so the next Tab is the pane's first control. It never takes room, so showing it moves nothing, and its `href` is the router's own `#/` with the default prevented, so it never changes the pane. Checked headless on the built window under 4x CPU and the slow network on Check: the first Tab showed the link (screenshot read), Enter put the focus on the pane, the next Tab on Run the check; layout shift 0.

---

## Preferences: radios take Up and Down, Measure again keeps the focus and waits before saying Measuring · 0.6.0 (src/panes/prefs/section.ts, src/panes/prefs/look.ts, src/panes/prefs/data.ts)

Found in the keyboard and reading pass of Preferences: headings in order (Preferences, the five cards as `h2`, the key groups as `h3`), the theme and the dock's side as `radiogroup`s with one tab stop each, the licence select labelled and described, each card's saved line `role="status"`, the keys list a definition list. Faults: the radio groups answered only Left and Right, where a radio group is expected to take Up and Down too; the two hints under them were not tied to them; Measure again disabled itself while measuring, so pressing it from the keyboard threw the focus to the page's body; it wrote "Measuring" the moment it was pressed, which a fast answer replaced within a frame or two (a flash); and the largest parts' names and the folder field, cut to their width, had no full text. Now Up and Down move like Right and Left; each group is described by its hint; Measure again is `aria-disabled` while it runs and keeps the focus, and "Measuring" is written only if the answer has not come after 300 ms; each part's name and the folder carry their text as a title. Checked headless on the built window under 4x CPU and the slow network: Tab to the theme, Down chose Light, Up chose Dark again (the engine's setting followed and was left dark), Enter on Measure again kept the focus and the total changed with no Measuring in between; layout shift 0.

---

## Docs: the contents are one tab stop, and the reading column is the next · 0.6.0 (src/panes/docs/index.ts, src/styles/docs.css)

Found in the keyboard and reading pass of Docs: the contents column is a `nav` labelled by the pane's `h1`, each entry a button with `aria-current` on the section shown, the state line `role="status"`, the sections `section`s named by their titles with the manual's headings inside, the arrow keys, Home and End moving through the contents. Faults: every one of the contents' entries, the subsections included (about 40), was its own tab stop, so the text was 40 presses of Tab away; and the reading column was `tabindex="-1"` with `outline: none`, so the keyboard could never reach it to scroll, and nothing showed where the focus was if a click put it there. Now the contents keep one tab stop, the entry of the section shown (a roving `tabindex` set where `aria-current` is), the arrows still move through all of them, and the reading column is a tab stop with an inset 2 px focus ring, so Page Down and the arrows scroll it. Checked headless on the built window under 4x CPU and the slow network: Tab from the pane went to Read the manual again, the current entry, the reading column, then the status bar; twelve arrow presses reached The agent dock; Tab then Page Down scrolled the text 644 px; the keys section read back as written; layout shift 0.

---

## Check and Project: Run the check keeps the focus while it runs · 0.6.0 (src/panes/check/index.ts, src/panes/project/index.ts)

Found in the keyboard and reading pass of Check: headings in order (Check, then Result, Findings and Sections as `h2`), each finding with a file a real button named by its clause, rule, message and place, the sections list with each title in its title; no live region, which the shell's announcer now covers. The fault, in Check and in Project's contract card alike: Run the check set itself `disabled` for the whole run, so pressing it with the keyboard threw the focus to the page's body for the seconds a check takes, and a second Tab started again from the top. While a check runs the button is now `aria-disabled="true"` (drawn as disabled by the same rule as `disabled`) and keeps the focus; a second press does nothing, because the checks module already ignores a run for a project that is running. It is `disabled` only when there is no project or its folder is gone. Check's lead line carries its sentence as a title. Checked headless on the built window under 4x CPU and the slow network: Enter on Run the check in Check and in Project, the focus on the button during and after the run, the result said by the polite region; layout shift 0.

---

## Spec: the focus survives a save, an undo and an add, and every Open says what it opens · 0.6.0 (src/panes/spec/index.ts)

Found in the keyboard and reading pass of Spec: headings in order (Spec, the checklist and the nine sections as `h2`, the two add forms as `h3`), Ctrl+S in a section and Enter in the instead-of line save, every error line `role="status"`. Faults: (1) the section's field was `disabled` while it saved, so Ctrl+S threw the focus to the page's body in the middle of writing, and Save, Undo, Start the spec and the two Add buttons each disabled themselves while busy with the same result; (2) the checklist's eight buttons were all named "Open"; (3) a preview was a focusable `div` with `aria-label="Preview"` and no role, nine times over, so a screen reader said nothing useful or the same word nine times; (4) a field's hint and its error line were not tied to it; (5) the lead, the hints and the error lines are cut to one line with no full text. Now the field is `readOnly` while it saves (it keeps the focus, and still takes no typing), and after a save, an undo, Start the spec or an add the focus goes back to the field, the undo button, the Goal field or the form's first field when the click left it on the body; each Open is named by itself and its row (`aria-labelledby`, "Open The goal"); a preview is a `group` named "Preview: Goal"; a field is described by its hint, its counter (the instead-of line) and its error; the lead and hints carry their text as a title, and the error lines get theirs whenever they change. Checked headless on the built window under 4x CPU and the slow network on a scratch app: Start the spec, typing in Goal, Ctrl+S (the focus stayed in the field through Saving to Saved), Undo by Enter (the focus stayed on Undo), Save by click (the focus went to the field), a source added by Enter (the focus came back to the first field, "Added as S1." said); layout shift 0 throughout.

---

## Project: the viewer's focus ring is whole, and the path line has its full text · 0.6.0 (src/panes/project/index.ts, src/panes/project/project.css)

Found in the keyboard and reading pass of Project: headings in order (the app's name as `h1`, Files and The Form App Contract as `h2`, the contract's sections as `h3`), the file tree a `tree` of `treeitem`s with one tab stop and the arrow, Home, End and Enter keys, the viewer a named, focusable `region` with its foot as a status line, every button named. Two faults. The viewer's focus ring was the global 2 px outline outside the box, cut on the right by the card's split and broken at its top left by the line numbers' sticky column, which paints above an outline; the box now draws no outline, and the viewer, set `position: relative`, draws a 2 px `--focus` border in an `::after` on `--z-raised` over its own children while its body has `:focus-visible`, so the ring is whole and inside the box. The tree rows' ring is inset the same way as the other lists' rows. And the path under the title is cut to one line with nothing to read it whole: it carries the path as its title. Checked headless on the built window: Tab into the tree, Home, End, the arrows, Enter, Tab to the viewer, the ring whole in a screenshot, layout shift 0 under 4x CPU and the slow network.

---

## New's clipped lines carry their whole sentence · 0.6.0 (src/panes/new/index.ts)

Found in the keyboard and reading pass of New: the fields are in reading order (Name, Id, Folder, Identifier, Kind, Summary, the licence choice and its id, the ports, Create), each labelled and described by its hint and its error line, Enter in any field submits, a refusal puts the focus in the field it names and the status line (`role="status"`) says to fix the fields; the focus ring is the fields' new one. What was missing was the full text of three lines that are cut to one: the lead under the title, a field's error line (an engine refusal quotes the path it refused, which can be long) and the status line beside Create. Each now carries its text as its title; the error lines and the status get it whenever their text changes (a `MutationObserver` on the status, which several paths write). Checked headless on the built window under 4x CPU and the slow network: a Create into a 230-character folder that does not exist put the engine's sentence under Folder with the whole of it in the title and the focus in the field; layout shift 0.

---

## Home's recent rows keep a long name readable · 0.6.0 (src/panes/home/recent.ts, src/panes/home/home.css)

Found in the keyboard and reading pass of Home: headings in order (the page's `h1`, then Start, Recent projects and Engine as `h2`), every control a real button or field with a name, the path field labelled with its hint and error as its description, the error lines `role="status"`; but a recent row's name had no full text anywhere (only its path had a title), its Open and Forget buttons said "Open FormProbe" with nothing about which folder, and beside a right-hand dock at 1000 wide the row's fixed 18ch column of version, kind and time left the name two letters wide ("Fo..."). Now the name and the line of facts carry their whole text as their title, Open and Forget are described by the row's path (`aria-describedby`, so a screen reader says which folder) and Open's title gives the path and the facts, and where the main area is 640 px or narrower the facts column is left out and the name takes its room. Checked headless on the built window at 1000 by 700 with the dock open at the right, with a project named FormLongNameProbeWithAVeryLongName1234 in a folder 170 characters deep: both rows end in an ellipsis inside the card, nothing passes the pane's edge; the dock toggled at 1280 wide still shifts nothing without input.

---

## A command run from the palette leaves the focus somewhere · 0.6.0 (src/palette/palette.ts)

Escape gave the focus back to where the palette was opened, but Enter closed the palette without giving it back, so the focus fell to the page's body when the command did not place it itself (Open Docs, the theme, the dock's side): the next Tab started from the top of the page and a screen reader lost its place. After the command runs, if it left the focus on the body or in the closed palette, the focus goes back to where the palette was opened when that is still shown, or else to the pane now in front. A command that places the focus itself (Open a folder into Home's path field, Claude Code into the dock) keeps its choice. Checked headless on the built window: from Home's path field, Open Docs left the focus on the Docs pane, the theme left it on the pane it was on; Enter with nothing matching did nothing and Escape went back to the field; layout shift 0.

---

## A loading line shows only for an answer slower than 300 ms, and Refresh keeps the tree · 0.6.0 (src/styles/lists.css, src/styles/docs.css, src/styles/tokens.css, src/panes/project/index.ts)

A list in its `loading` state showed its line ("Reading the projects", "Reading the folder") the moment the state was set, and an answer a moment later replaced it, so a fast engine flashed a sentence for a frame or two; Docs' waiting line did the same. The line is now held hidden for `--dur-late` (300 ms) by an animation that starts with `visibility: hidden` and fills backwards, so it costs no script and no timer: a state that changes sooner never shows it, a slow one shows it in its reserved box, and nothing moves either way because the box was already there. Every pane's `.list` gets it, the other lanes' included. Project's Refresh no longer puts the tree into `loading` at all while it already shows rows: the rows stay and the list is marked `aria-busy` until the new ones are patched in; choosing another project still clears the tree first. Checked headless on the built window: Refresh with and without 4x CPU and the slow network kept the 33 rows and never showed the line; a throttled hard reload of Home kept the line hidden for its first 300 ms and showed it for the rest of the wait; layout shift 0.

---

## The top bar says when the engine is not answering, and says when it is back · 0.6.0 (src/shell/topbar.ts)

When the engine stopped, the only sign was the status bar's small "Engine not reachable"; the panes kept what they showed (they only patch on answers) and picked up again by themselves once the health watch found the engine (every 3 s while down), which is right, but nothing said so where a person reads, and nothing was said to a screen reader. The top bar's note, a `role="status"` line in the middle of the bar that already held the second-window sentence, now holds the engine's state too: "not answering yet" when the first answer has not come, "stopped answering, what you see stays, the window picks up again by itself" once it had answered, and nothing when it answers (the second-window sentence when that is the case). The line is in the bar from the first paint and its text is clipped to one line, so it moves nothing. When the engine comes back the polite region says "The engine answers again." Checked headless on the built window under 4x CPU and the slow network: the engine stopped with Project open (the sentence shown, the pane kept, Run the check refused and said as an alert), started again (the note cleared, the sentence said, the pane live again), and a load with every `/api` request refused (the not-yet sentence, Home's list saying so) then let through (Home filled in, the note cleared); layout shift 0 with and without input across all of it.

---

## Said aloud: a finished check and a failure, without taking the focus · 0.6.0 (index.html, src/shell/announce.ts, src/shell/shell.ts)

A check could take seconds and nothing told a screen reader it had finished: Check's chip and rows changed in place, and Project's summary line is not a live region. Two visually hidden regions sit after `#app` in the page from the start (`#fa-say`, polite, and `#fa-alert`, `role="alert"`, so their first message is not lost to a region created at the same moment), and `announce(text, urgent)` writes into one, emptying it first and writing on the next frame so the same sentence twice is still said. The shell watches the checks module once, not per pane, so a check run from Project, Check, the palette or Alt+Shift+C is said once wherever the person is: "The check of FormProbe finished: the contract passes" (or how many MUST clauses fail, or how many SHOULD clauses are not held), or as an alert that it could not run and why. Only a run that was running is said, never a kept report read at load. Nothing takes the focus. Checked headless on the built window under 4x CPU and the slow network: Alt+Shift+C from Project put the sentence in the polite region when the report came, the focus followed the pane opened by the command as before, layout shift 0.

---

## A text field shows a ring when it has the focus · 0.6.0 (src/styles/controls.css, src/styles/spec.css)

Fields, selects and Spec's text areas drew their focus only as a 1 px border turning to `--focus`, which is easy to miss beside the other borders and is not the ring every button gets from `:focus-visible`. They keep `outline: none` (a 2 px outline outside a field's own border would sit 1 px off the button rings and clip inside the narrow field rows) and add `box-shadow: 0 0 0 1px var(--focus)` to the border, a 2 px ring that takes no room, so focusing moves nothing. Seen on New in the built window (Tab from Name to Id), layout shift 0.

---

## Text and focus colours pass their contrast in both themes · 0.6.0 (src/styles/tokens.css)

Worked out from the tokens with the WCAG relative luminance, every text colour against every surface it sits on (`--ground`, `--main`, `--bar`, `--pane`, `--raise`, `--control`), 4.5 to 1 for text and 3 to 1 for the focus ring (`--focus`, the accent). Dark: only `--ink-faint` failed (#717072, 3.24 on a control to 4.14 on the main area), and it is the colour of every hint, label and empty value; it is now #8e8d90 (4.84 on a control, 4.7 on a row's hover, still a step below `--ink-soft`). Light: `--ink-faint` (#8b887a, 2.69 to 3.35), the accent (#4d9310, 2.89 on the main area as link text and ring, and white on it 3.82 for a primary button's label), `--success` (3.79), `--warning` (3.72) and `--error` (4.13) failed on the main area and controls. They are now #666357 (4.56 at worst), #38700a (4.55 at worst, white on it 6.02, on its hover mix 4.92), #116b32 (5.01), #8a5306 (4.78) and #b3202f (5.02). The dark accent `#8fe147` is the owner's and passes everywhere (9.91 at worst); the light one was already a darker green derived from it, now darker still. `--info` passed in both. Seen in the built window in both themes on Home, New, Check and Preferences.

---

## Only the faces the first paint uses are preloaded · 0.6.0 (index.html)

The page preloaded five faces and Chrome called some unused on a repeat load. Every preload matches the style sheet's request exactly (same path under `/fonts/`, `crossorigin`, one fetch per face, none fetched twice), so the fault was which faces were preloaded. Read in the built window, pane by pane, from `document.fonts` after a load: Inter 400, 600 and JetBrains Mono 400 (the status bar's address) are used by the first paint of every pane, Inter 500 by every pane but Docs, and JetBrains Mono 500 by none but Spec (its file chips in bold headings) and later by the palette and a terminal's bold text. That preload is gone (in the commit "stop preloading the mono face no first paint uses"; this entry follows it); its `@font-face` stays, so the face still loads when text asks for it. Inter 500 stays preloaded, because without it the buttons of six panes would wait for the style sheet to discover it, and on Docs alone it is unused. Checked: hard reloads of Home, Spec, Docs and Project under 4x CPU, 400 ms and 50 kB/s with a project open, layout shift 0 with and without input.

---

## Family says "Fetched now" after a fetch, not "Kept copy" · 0.6.0 (src/panes/family/index.ts)

In the rehearsal Fetch the list read 32 apps from the network on a fresh data folder, and the card at once said Kept copy, "This is the copy kept on this computer". The fetch makes the engine announce `family.changed`; the pane's live handler reloads the cached list, which took a new request token and threw away the fetch's own answer when it arrived, then painted the cached one. A cached reload now waits while a fetch is in flight, and a cached answer with the same `fetched_at` as a network answer of the last two minutes keeps the word Fetched now; later it is a kept copy, which is true. Checked in headless Chrome at 1280 by 800 on the built window with a fresh data folder: after Fetch the list the chip said Fetched now and the note "Fetched just now.", no layout shift.

---

## Submit shows what approval writes, and its tabs keep to their own card · 0.6.0 (src/panes/submit/, src/styles/submit.css)

A sixth card, What approval writes, comes last in Submit and is in its final layout from the first paint: a chip, a lead of three lines held at that height, three tabs (formcompiler entry, FormPortal row, formadaptor row) and a preview box of the files card's fixed height. It is painted from the check's `handoff` (the registry clone's own hand-off preview, kept by the engine), so the window never builds an entry itself; before a check, with FormAnything's own checks, or with a clone whose hand-off cannot preview, it says so in the lead and shows no file. The lead takes the card's full width (`.card p` would hold it to the prose width and cut formcompiler's verdict off). Two faults found while adding it: the files card's tab painter selected every `.sub-tab` in the pane, so choosing Pull request text cleared the new card's selected tab; it now paints only tabs with `data-file`. And the files card's folder label sat at its text's width beside a growing heading, so switching to Pull request text, whose path is longer, moved it (a shift of 0.00036, with recent input): it now has a fixed share of the head, right-aligned. Checked in headless Chrome at 1280 by 800 on the built window: the walk from Use to the formportal tab with no layout shift recorded, with or without recent input. (The strings for this card landed in another lane's commit of `src/strings.ts`, "say which keys reach the window from the agent dock", which took the whole file while this hunk was in it.)

---

## The dock no longer takes the window's keys at load, and two keys reach the window from a terminal · 0.6.0 (src/shell/focus.ts, src/shell/keys.ts, src/shell/shell.ts, src/dock-adapter.ts, src/panes/prefs/keys.ts)

The dock module focuses the tab in front whenever it boots a restored dock and again when the terminal emulator's chunk arrives (seconds later on a slow network), so a window loaded with the dock open had its keys typed into the shell: Ctrl+K sent `^K`, Alt+3 sent `ESC 3`, and nothing in the window answered until a click outside. The module is not ours (contract 2.1.0, "Focus at load"), so the window decides where the focus belongs. `shell/focus.ts` keeps one fact, where the person is working, `dock` or `window`, from their own gestures only: a pointer down in the dock, its consent box, its guide or the status bar's Agents item says dock, anywhere else says window; a key says where its target is; the dock's own chord says dock when it opens it and window when it closes it; Tab moves the fact with the focus; keys inside the palette change nothing, so Escape gives the focus back to where the palette was opened. The commands that open the dock (the palette's, Project's and Check's Claude Code, the dock item) say dock through `ctx.dock`. A focus that lands in `.ft-dock` while the fact is window is given back at once to the last focused element outside the dock, or to the active pane. The fact is kept in `formanything.focus`, so a reload puts the focus back in the dock only if the person last worked there. When the dock closes with the focus inside it (or lost to the body), the focus goes back the same way, so a key typed after Ctrl+J never lands in a hidden terminal.

Keys while the focus is in the dock go through the adapter's `passKey` (the module's own way to let a key leave its roots): in a terminal (`.ft-term`) only the chords xterm.js 6.0.0 sends nothing for, which are Ctrl with a comma (its keyboard map has no entry for that code) and on a Mac Cmd with K, J or a comma (it sends only Cmd+A, as select-all); everything else, Ctrl+K (readline's kill-line), Ctrl+C, Ctrl+D, Ctrl+R, the arrows, Alt with a letter (word motions, `ESC b`, `ESC f`, `ESC d`), Alt with a digit (`ESC 3`, readline's numeric argument) and Alt+Shift with a letter (`ESC T`, which readline reads as the lowercase motion) stays the program's. Outside a terminal (Chat's line, the dock's buttons and tabs) every window key passes. Never in the consent box or the guide. On a Mac, Option with a key types a character in a text box (Option+5 is `[` on a German keyboard), so in any text field, a pane's or the dock's, an Option chord is left to the field. Preferences marks the keys that work from a terminal "also in a terminal", from the same rule (`inTerminal`).

Checked headless on the built window at 1280 by 800, with and without 4x CPU and the slow network: a hard reload with the dock open put the focus on the pane, Ctrl+K opened the palette, Escape gave it back, Alt+3 opened Project; a click in the terminal and `echo` answered; a reload then kept the focus in the terminal; Ctrl+J closed the dock with the focus on the pane and Alt+2 worked; Ctrl+J opened it with the focus in the terminal. In `cat -v` the terminal received `^[b ^[f ^[d ^[3 ^[T ^[N ^K ^R`, Ctrl+D ended `cat` and Ctrl+C ended `sleep`, with the pane and the palette untouched; Ctrl+comma from the terminal opened Preferences with the focus left in the terminal; from Chat's line Ctrl+K opened the palette and Escape put the focus back in the line, and Alt+1 opened Home. Layout shift on those hard reloads, dock open at the bottom and the right, 1280 by 800 and 1000 by 700: 0 with and without input. Mac keys were not run.

---

## A dock on the right no longer moves the panes' column · 0.6.0 (src/styles/layout.css, src/styles/components.css, src/styles/docs.css)

The family apps that hold a dock at the right (FormVis, FormCAD) give its width to a grid column and the main area shrinks; their main area is a canvas, so that is all they need. FormAnything's panes are a centred column (`.pane-page`, 880 px or 1180 px; Docs' page 76ch), so opening the dock at the right re-centred the column in the narrower area and every line moved sideways, and back on closing: 0.23 of shift on Home and 0.17 on Docs at 1280 by 800, with recent input. The dock module is not ours, and its contract leaves placement to the app.

The column now knows where the dock would stand. `--fa-dock-right` is the right-hand dock's width whenever the side is right, open or closed (the same clamp as the grid column, which now reads it), and the column's left edge is `max(0, min(centred in the area without the dock, the area beside the open dock less the column))`, the same number in both states. Each pane is a size container (`pane`, and Docs' reading column `read`), so `100cqi` is the width inside its scroll gutter, and the area without the dock is that plus the open column. Where the window is wide enough for the column beside the open dock (1920 wide: Home and Docs), toggling moves nothing at all. Where it is not, the left edge still stays put and only the right edge comes in, in the one frame the module's attributes change: one layout-shift entry per toggle, the text rewrapped once, nothing sliding sideways. With the dock at the bottom the column is centred as before.

Checked headless on the built window, 4x CPU, 400 ms and 50 kB/s, Ctrl+J open and closed with the side at the right on every pane of lane A3: 1920 by 1000 Home and Docs 0 with and without input, Project 0.0003 with input (the 1180 px column loses 46 px); 1280 by 800 and 1000 by 700 0 without input, one entry each with input (largest Spec closing at 1280, 0.18, the rewrap of its cards). Docs' contents column still narrows below a 760 px main area, which moves its reading column in the same frame.

---

## The Build pane through a whole build · 0.6.0 (src/panes/build/, src/styles/build.css)

Every step was started from the pane on a made app, the desktop build included (18 min 23 s, three bundles), with the page reloaded 200 s in: it came back on the running row with the log at its end and the running time counting, and patched the Bundles card in place when the step ended. Two faults came out of it. The line under the log kept "Running for 4 s" after a step ended between two clock ticks, because only a log change or the tick repainted it; every repaint of the rows now does. A bundle in the shared Rust folder is removed by the next app's bundling, so the engine says whether each listed file is still there and the row is greyed with a sentence in its folder's place; the row keeps its height. Layout shift 0 on every load and through every run, at 1280 by 800, with 4x CPU and a slow network; the Bundles card read at 1280 and 1000 wide.

Build all on a second made app with no icons ran doctor to the freeze, each row turning Passed in place while the log followed the running step, and stopped at cargo check with "Cargo check could not start: src-tauri/icons/32x32.png and 4 more of the app's icons are missing" as its log and sentence; the desktop build was not started. The doctor's line under the steps read "web view 4.1", the first number in `webkit2gtk-4.1 2.52.6`; it now takes the first word that is a version, so it reads 2.52.6.

---

## The Build pane: eight steps, bundles, the Rust folder, what cannot be done here, and nothing cut short · 0.6.0 (src/panes/build/, src/styles/build.css)

The pane follows the engine's new order (doctor, install, desktop toolchain, window build, engine freeze, cargo check, desktop build, Run), all eight rows in the first paint. Three regions are new and also in the first paint, each at its final size: Bundles (a fixed list of three two-line rows, file, kind and size above the folder, patched by path, scrolling past three), the Rust build folder and jobs form under it, and "Not on this computer", three list items of reserved height that the engine's `limits` fill.

What was cut short, and how each is fixed:
- The log's title ("Log · Desktop toolchain") was cut at 1280 wide because the head held the title, the line count, Copy log and Jump. The line count moved to a line under the box with the step's duration (running for, or took), so the head is the title and two buttons that do not shrink. The steps and the log now stack below a main area of 1200 px, which is 1280 and 1440 windows; side by side, a 580 px steps column left the log 360 px, too narrow for its own lines. When the person starts a step, the log card is scrolled into view (nearest), which moves no layout.
- A step's line was one line with an ellipsis, so every Not ready and Cannot run here reason was cut. It is now two lines of fixed height in a 68 px row; the step's whole sentence is still under the log when it is chosen. The two lines are reserved even when the text needs one, because centring a one-line text and then a two-line one moved the title up (measured as one shift of 0.0003 on load before the fix).
- The notes under the log and under the steps were clamped at two lines and cut a failure's sentence; they are three lines high and scroll inside themselves.
- The contract line at the top was one line with an ellipsis at 1000 wide; in this pane it takes two lines of reserved height.

The bundle rows show the folder, not the whole path, with the path in the row's title. Saving the Rust folder sends both fields; a refusal marks its field and says why in the line under the form, which is reserved. Measured in the built window served by the engine on 9120 with Playwright and Chrome, CPU 4x slower and the network at 400 ms and 50 kB/s: a hard reload, choosing four steps, saving jobs twice and a refused relative folder recorded no layout shift at 1280 by 800 and 1000 by 700 (counted with and without recent input). Screenshots of the whole pane at both sizes were read.

---

## The Docs contents column keeps its rows when the dock opens · 0.5.0 (src/styles/docs.css)

The contents column is a flex column that scrolls. Opening the dock at the bottom made it shorter than its rows, and flex items shrink by default, so the state lines under the title gave up their reserved height and the whole list moved up 32 px, and back down on closing: a layout shift of 0.0019 and 0.0026 each time. The column's children no longer shrink; the column scrolls instead. Checked in the built window at 1280 by 800 and 1000 by 700: Ctrl+J open and closed on Docs, the list stays at the same place and layout shift is 0, with or without recent input; the same toggle on every other pane with the dock at the bottom is 0 too.

---

## New reads the licences once the engine is up · 0.5.0 (src/panes/new/index.ts)

New asked the engine for the licences when it was mounted and again only when another pane opened it with arguments. On a slow start (4x processor, 400 ms network) the engine was not up at mount, the ask failed, and the menu kept only Apache-2.0 and Another SPDX id for the whole session, so it could not open on a listed default either. New now asks whenever the engine comes up until the list has arrived. Checked in the built window on 9170 under 4x CPU and the slow network: Preferences set to BSD-3-Clause, a reload, then New showed BSD-3-Clause; layout shift 0.

---

## New opens on the default licence kept in Preferences · 0.5.0 (src/panes/new/index.ts, ../docs/MANUAL.md)

Preferences said New starts with its default licence, but New always opened on Apache-2.0: it read the licences list, whose `default` is the family's (Apache-2.0), and never the settings. New now watches the settings and starts on their licence: a listed one is chosen in the menu, any other id goes into the box with Another SPDX id chosen, and the note under it follows. Once the person touches the menu or the box, a later settings change leaves the choice alone. Checked in the built window: Preferences set to MIT, then New showed MIT before and after a reload; EUPL-1.2 showed Another SPDX id with EUPL-1.2 in the box and the outside-the-list note; back to Apache-2.0 showed Apache-2.0. The manual said what was seen; it now says what happens.

---

## Submit's credit: a refusal lands on its field, and only typed fields are sent · 0.5.0 (src/panes/submit/index.ts)

One flag, "the person typed in the credit", guarded every credit field: typing in one field before the status arrived kept all of them empty, and Save credit then sent the empty ones, which the engine reads as "forget". The guard is now a set of the fields typed since the last save; the others are filled from each status, and Save credit sends only the typed ones (the engine keeps any value left out), so nothing the person did not touch is changed or marked as given. A refusal names its field (`errorField`): that input gets `aria-invalid` (the red edge the controls already have) and its source line shows the engine's sentence, with the whole sentence as its title, until the person types there again; the typed value stays. Nothing is added, so nothing moves. Checked headless on 9120 with FormBlocks at 1440 wide, 4x CPU and the slow network: login `nodemode-dev` refused on the login field with author and contact still filled, then `nodemode-ai` saved; layout shift 0.

---

## Submit gives the submitted and the original repository, and shows the fork · 0.5.0 (src/panes/submit/)

The credit card had author, contact and login only, so a person could not say which repository is submitted or credited, and the fork was never shown. A second row of the same three-column grid, written by `render` before the first paint, holds Submitted repository, Original repository to credit and a read-only Fork in nodemode-dev, each with its source line; the fork is the engine's (`nodemode-dev/<repo>`, or for an app already in nodemode-dev the repository itself, with that sentence), never typed. Save credit sends a repository or an original repository only when the engine marks it `given` or the person changed it, and an empty field forgets it, so saving the other credit never pins the git remote's address. A value the person saved reads "Given here and saved" instead of "From given in the Submit step". The focus line carries its whole sentence as its title, since the box shows three lines. Checked headless on the engine-served window on 9120 with FormBlocks (read only) and a scratch registry clone with formcompiler, formadaptor and formportal beside it, at 1440 and 1100 wide, 4x CPU, 400 ms and 50 kB/s: load, the pushed, clean, repository, credit, licence and entry rows, an original repository in nodemode-dev that is not FormBlocks' (the credit row turned missing with the registry's sentence) and back, Prepare (five files) and Check (all eight pass); layout shift 0 throughout.

---

## The Preferences pane · 0.5.0 (src/panes/prefs/, src/styles/prefs.css)

Preferences sits under Docs at the sidebar's foot (order 95; Ctrl+comma). Like formvis, every control acts the moment it changes and there is no Save button; a line in each card's head says Saving, Saved or the engine's refusal, in a box of fixed width. Five cards, each a section module (`section.ts`: its markup and its mount) written by the pane in the first paint, with every line that can arrive later reserved:

- Appearance: the theme as two radio buttons (the two the tokens define; the engine's `settings.THEMES` is the same pair), written to the engine at once, and the dock's side, moved through the module's own `setSide` and kept where the module keeps it (`formanything.dock` in this window), because the dock's placement is the window's, and the pre-paint script and the module both read it there before the engine answers. Right is disabled with its reason below 960 px.
- New apps: the default licence as a select filled from `/api/prefs/choices` (the engine's one list), with Other and a field for any SPDX-shaped id; the engine refuses a malformed one and the refusal shows under the field; the engine's `licence_note` is clamped to three reserved lines with the whole note in its title.
- Data folder: the path from the settings, Copy path, and the size from `/api/prefs/data`, asked only when the card first comes into view (`seen.ts`, an IntersectionObserver), because walking the folder is not free and every pane mounts at boot. Six rows are reserved for the largest parts.
- Registry clone: Submit chooses a clone per project and there is no global setting, so the card shows the open project's choice, read from `/api/projects/<id>/submit` when the card is seen, again when the project changes or a `submit.*` event arrives, with a button to Submit, where it is changed.
- Keys: every keyed command of the catalogue in its group, the chord in a fixed column; titles that depend on state (the theme, the dock's side) are patched when that state changes. This is the list the documents describe.

Checked headless on 9150, throttled, 1280 by 800: each card's paths, layout shift 0 on load and on every change.

---

## Commands, keys and the palette from one catalogue · 0.5.0 (src/shell/commands.ts, src/shell/command-sets.ts, src/shell/keys.ts, src/palette/, src/styles/palette.css, index.html)

`shell/commands.ts` is the window's one list of commands; `command-sets.ts` registers them in four groups at boot (open each pane in sidebar order; project: new app, open a folder, run the check; window: the palette, the dock, the dock's side, the theme, help for this pane, ask the engine again; agents: Claude Code in the open project), and `ctx.commands` hands the list to panes, so Preferences lists the same keys the dispatcher answers. A command may carry `keys` (`mod` is Ctrl, or Cmd on a Mac; matched on `event.code`, so Option on a Mac still works), a `blocked()` that says why it cannot run now, `owner: 'dock'` for a key the dock module answers itself (Ctrl+J is listed, never taken), and `palette: false` for the palette's own command. Panes take Alt with a digit (Ctrl with a digit switches browser tabs) and actions Alt+Shift with a letter, which no browser or platform shortcut uses on these three systems; Preferences takes Ctrl+comma, the family's key for it.

`keys.ts` is one `keydown` listener on the document. It does nothing while a `dialog` is open (Family's question, the agent's consent question) or the dock's tour shows, nor for a key whose target is inside the dock, the consent box or the tour: the module keeps its keys inside the dock already, and this makes sure the window never takes one even if a key escapes. While the palette is open only Ctrl+K reaches it, and closes it.

The palette is markup in index.html, a direct child of `body` after `#app` and `hidden`, so it is outside the shell's grid and opening it adds no node; its layer is `--z-palette`. Its list is nine rows tall whatever it holds. Rows are slots written in place: filtering writes the n-th match into the n-th row and hides the rows after the last, so no row element moves while the person types (the first try right-aligned the keys and put the detail after the title, which moved both as the text changed: 0.0028 of shift after input; now the title and detail are stacked, the keys are one `kbd` with the whole chord in a fixed column, and the count sits at the left of the foot). Up, Down, Page Up and Page Down choose, Enter runs, Escape or a click outside closes and gives the focus back; a blocked command shows its reason and does not run. Checked headless on 9150 at 1280 by 800, throttled: Ctrl+K, typing, the arrows, Enter opening Build, Escape, Alt+1, Alt+9, Alt+Shift+T, no match, and Ctrl+K closing; layout shift 0 without input and 0 after input on each.

---

## The theme is the engine's setting, kept locally for the first paint · 0.5.0 (src/shell/settings.ts, src/shell/theme.ts, src/engine.ts, src/shell/shell.ts, src/shell/types.ts)

The engine has held `theme` since 0.1.0, but the window kept its own copy in `formanything.theme` and never told the engine, so the two could differ and an agent or the command line could not read the person's choice. `shell/settings.ts` is now the window's one view of `GET /api/settings`: read when the engine first answers and again on every `settings.*` live event and live reconnect, written with `PUT /api/settings` (the engine client gained `put`), and handed to panes as `ctx.settings`. The top bar's switch and Preferences both go through it. `localStorage` still holds the theme, because the pre-paint script in index.html must decide it before the engine can answer; it is written whenever the engine's value arrives. So a theme changed elsewhere while this window was closed shows dark (or light) on the first paint and turns once the settings arrive; that turn changes colours only, never sizes. Checked headless on 9150, throttled: the switch wrote `light` to the engine's settings file; a reload with `dark` stored locally painted dark and turned light when the settings arrived; layout shift 0 on load, toggle and that reload.

---

## The Docs pane · 0.5.0 (src/panes/docs/, src/styles/docs.css, src/styles/sidebar.css, index.html)

Docs shows `docs/MANUAL.md` inside the window, read through the engine (`GET /api/manual`, backend log): the window never bundles the manual, so the text is the file's as it is now. The pane sits in the sidebar's foot group (order 90), apart from the work, as formvis and form.ext keep help. Its two columns are in the first paint: the contents column (head, a state line of two reserved lines, the Contents label, the list) and the reading column with one waiting sentence. `sections.ts` splits the manual at its `##` headings outside code fences; the text before the first is the first section, titled by the `#` heading; a section named Contents is left out, because the column is the contents. Each section is rendered once into its own `section` element and all but one are `hidden`, so choosing a section only flips two attributes and scrolls the reading column to the top: it opens in place and nothing is rebuilt. Sections and the contents list are keyed lists (`patchList`) by the section's heading id; a section is rendered again only when its own text changed. `###` headings are listed under their section all the time, never expanded on choice, so the list never changes height when a section is chosen. The last section is remembered in `formanything.docs.section`.

`markdown.ts` is the pane's own renderer for what the manual uses: ATX headings with GitHub-style ids (a repeat gets `-1`, `-2`; the ids are shared across sections so every anchor is unique), paragraphs, bulleted and ordered lists nested by indentation (tight lists without paragraphs), fenced code, tables with alignment, and inline code, strong, emphasis, backslash escapes, links and bare addresses. It builds nodes with `createElement` and text nodes and never parses HTML, so nothing in the manual can become markup; raw HTML in the file shows as text. Links go through the pane's resolver; `javascript:`, `data:`, `vbscript:` and `file:` never become links, and a target the resolver does not know is drawn as text with the target in its title.

---

## New offers the licence: the registry's eight or a typed SPDX id, with its sentence in reserved space · 0.5.0 (src/panes/new/, src/strings.ts, src/styles/tokens.css)

The licence field was a read-only Apache-2.0, because the kit wrote nothing else. It is now a choice beside the value that goes to the engine: a select drawn before the first paint with Apache-2.0 and Another SPDX id, into which the engine's `GET /api/new/licences` inserts the other seven in place (inserting options moves nothing), and the read-only input that shows the id sent. Another SPDX id makes the input editable and empty; a typed id is judged by the same route with `licence`, a quarter second after the last key, and an answer older than the newest keystroke or arriving after a listed choice is dropped. The pane keeps no list and no sentence of its own: the review sentence (not Apache-2.0) and the copyleft sentence (cannot share code with the family's Apache-2.0 apps) are the engine's. They replace the hint in one box whose height, four lines at 12 px (`--new-note-h`), is reserved from the first paint; the longest sentence, an unlisted copyleft id, fills it at 1100 and 1440 wide and scrolls inside it if the main area is narrower. `rules.ts` asks for an id shaped like the engine's `SPDX_RE` before Create, and a refusal by field still lands under the field. Checked headless on the engine-served window on 9120 at 1440 and 1100 wide, 4x CPU, 400 ms and 50 kB/s: load, MIT, GPL-3.0-only, Another with EUPL-1.2 typed, a malformed id, and Create of an Apache-2.0 app that opened Project with Licence Apache-2.0: layout shift 0, none with or without recent input.

---

## The main area fits beside a right-side dock · 0.4.0 (src/styles/layout.css, build.css, family.css, spec.css, submit.css, dock-tokens.css)

With the dock at the right the grid did shrink the main column, but the panes kept their wide grids, so Build's log card ran under the dock and, at 1100 px, the main area was 324 px wide. The dock's column is now at most what leaves the main area `--main-min-w` (560 px), and never under `--dock-side-min-w` (320 px). `.fa-main` is a size container named `main`, and each pane narrows its own grids with `@container main (max-width: ...)`: Build stacks its steps above the log below 1040 px, and Family, Spec and Submit, below 900 px, drop the Family table's kind, offers and source columns, shrink the Spec checklist's label column and Submit's value column, and stack the two-column forms. The query's width cannot be a token (custom properties do not work in a container condition), so the two numbers are written there; each query sits at the end of its file, because a rule inside a query has no more specificity than the base rule. Chat's bar wraps its buttons when a narrow dock cannot hold them, and its status line gives way first. Checked headless at 1440 and 1100 wide with the dock at the right, 4x CPU and a slow network: Build, Submit, Family and Spec have nothing past the main area's edge (Build's log scrolls inside its own box), and moving the dock right, to the bottom and back recorded layout shift 0.

---

## The dock's More agents menu stays inside the dock, and a tab behind keeps its size · 0.4.0 (src/styles/dock-tokens.css)

Seen in the review walk at 1440 by 900 with the dock at the bottom: the menu with three programs' notes and install lines ran past the dock's lower edge into the status bar, so its last rows could not be reached. FormBlocks met the same in 0.4.0 and fixed it outside the module, which is never edited; the same four rules go here: the menu is at most the dock's height below its head and scrolls inside, its rows and command lines wrap within it, and a terminal tab that is not in front is hidden by visibility at full size instead of `display: none`, so xterm keeps laying it out and the tab shows its newest output when it comes forward. Checked headless on the engine-served window: the menu's box inside the dock at the bottom (scrolling) and at the right, every tab behind at the stage's height, layout shift 0.

---

## Submit: a check sentence opens its file, the tabs take the arrow keys · 0.4.0 (src/panes/submit/)

A check's error names a file in two forms: the registry's checker writes `owner/repo@sha:path` for the app at the commit and `submissions/<id>/...` for the submission folder; FormAnything's own checks write the path in the tree, except Shape, whose files are the submission's. Only a path inside the app opens Project (`projectFile` refuses Shape, the submission folder, the kit, absolute paths and `..`), and each sentence is a button so the keyboard reaches it; the others stay plain and are skipped by Tab. The four file tabs are one tab stop with a roving tabindex and Left and Right move between them, wrapping. The stale flags are read with optional chaining, because an engine older than the pane has none and a thrown paint left the check card on Checking. Checked headless on 8294: a removed NOTICE row in a scratch app, Dependencies failing, its sentence opening `src-tauri/Cargo.toml` at line 11, layout shift 0.

---

## The Spec pane · 0.4.0 (src/panes/spec/, src/styles/spec.css)

Spec is a step (group `steps`, order 35): the app's specification as the project carries it, section by section, with the registry's checklist above. Everything the pane shows comes from `GET /api/projects/<id>/spec`: the nine sections with their text and base, the checklist with each item's state, and the undo count; the pane never decides a state itself. All nine section cards and all eight checklist rows are written by `render` before the first paint, the rows with fixed heights and one line of detail (the whole sentence in the title), each card with a text area and its rendered preview side by side at a fixed height from the tokens (taller for Features and Sources), the instead-of card with one line, a counter and its preview line, and a reserved error line. Nothing is rich text: the text area holds the Markdown the file holds, and `markdown.ts` renders a small, escaped subset for the preview (headings of level three and below, lists, paragraphs, code, bold, and source tags such as `[S1]` and `[B2]` drawn in the accent), redrawn at most once a frame while typing. Save (or Ctrl+S in the section, Enter in the instead-of line) sends the section's text with the base it was read as; a section changed elsewhere since is answered on `base` and the card says so instead of overwriting. A reload never replaces a section with unsaved edits. Undo is the engine's journal (`spec_undo`), so an agent's edit and the person's are undone the same way, one step a click. Add a source and Add a borrowed part call `spec_cite` and `spec_borrow`; the borrowed part's app is chosen from the pulled sources, and the engine's verdict comes back in the form's line. Looked at on 6292 against an engine on 8292 with the template project: the load, typing and saving the goal, the instead-of line saved by Enter, a long dash refused in the statement and reverted, a source added, a borrowed part recorded, an undo and a checklist Open; layout shift 0 on each with the CPU slowed four times and a slow network.

---

## The Family pane · 0.4.0 (src/panes/family/, src/styles/family.css)

Family is a step (group `steps`, order 30): the family's apps as a source of working parts, and for the open project which of them it may take code from. It opens on the kept copy (`GET /api/family?cached=true`), so opening the pane never reaches the network; Fetch the list and Pull the source each ask first in a native modal `dialog` built with the page (the top layer takes no room, so asking moves nothing), and only then call the engine. The verdicts are the engine's (`GET /api/projects/<id>/family`), never worked out here, and the folders a pulled source licenses differently are shown with the app. Every region is in place before the first paint: the five list rows, the three verdict counts, the apps list with its column heads, the detail card's eight rows and three-line note, the pulled sources list, the search form and its results box. The apps and the pulled sources are keyed lists patched in place; the pulled list is ordered by when each was pulled, so a new pull is appended and nothing above it moves. Each offer (MCP, skills, dock, extension host) has a fixed slot drawn three ways: on, off (struck through) and not said by the app's manifest (dashed), because "not known" is not "no". Search results replace the inside of a fixed-height box whose state line covers the loading, empty and error states. Arrow keys move the choice in the apps list. The stylesheet is imported by the pane itself, so `main.ts` is untouched. Looked at on 6292 against an engine on 8292 with the template project open: the load, a choice by click and by arrow key, the filter typed, a pull of FormSculpt from the local clone after the question, a search for `approval` in `*.py` with two lines of context, and a fetch; layout shift 0 on each with the CPU slowed four times and a slow network.

---

## The Submit pane · 0.4.0 (src/panes/submit/, src/styles/submit.css)

Submit is the last of the steps (group `steps`, order 60). Every region is written by `render` before the first paint and only patched after: the twenty status rows (their titles are the window's own strings, keyed by the engine's fixed item keys, so the rows exist before the engine answers), the eight check rows, the four file tabs and the preview box, and ten command slots. Each row has a fixed height and one line per text with an ellipsis; the full sentence of the chosen row is in the focus line under the list (three lines reserved), and the full sentences of the chosen check in a scrolling box of fixed height, so a long answer never moves anything. Empty command slots keep their place with `visibility: hidden`. The pane reads `GET /api/projects/<id>/submit`, `/files` and `/commands` together, and reads again after Prepare, Check, a choice of clone or credit, a `submit.*` or `project.checked` event for the open project, or Read again; a newer read wins over an older one by a generation counter. The fix button opens Project at the file and line, or the Check or Spec pane. Copy uses the clipboard and falls back to a hidden fixed-position text area, which takes no room. The stylesheet is imported by the pane itself, so `main.ts` is untouched.

---

## The Build pane after looking at it · 0.4.0 (src/panes/build/, src/styles/build.css)

What the headless runs changed. A step's log reloads on the engine's `build.step` running event, not on the click: the click read the old run's kept file before the new job existed and then took the new lines for an overlap. A refused start (`port_busy`, `cannot_run_here`) keeps its sentence under the log instead of being painted over by the refresh after it. Jump to the end is an icon button named by its label and title, so the log's title fits; Copy log has one width whatever it says. The log is `aria-live="off"`: `role="log"` alone is a polite live region and would read an install aloud line by line. Build all runs the engine's `steps=all`, and the steps behind the running one read Waiting. ArrowUp and ArrowDown move between the steps, each showing its log. The doctor's line names only versions. Checked headless on 8293, all under 4x CPU and the network at 400 ms and 50 kB/s, layout shift 0 on load and on every action: a FormProof app made through New on 16393 and 18393, then Doctor, Install cancelled after six seconds (its session held three processes, then none), Install again streaming to passed, the window's build, Run answering at http://localhost:16393/ (window and health 200; the app's own page screenshotted), a reload keeping the running state and the log, Stop (seven processes in Run's session, then none; both ports refused), a failing freeze with its sentence, Copy log, a port clash refused, and an agent's `build start` from the command line answered with Allow once in the window.

---

## Project and Check lead into Build · 0.4.0 (src/panes/project/, src/panes/check/index.ts, src/panes/build/gate.ts)

Both panes now end their first card with the same gate line as the Build pane: "The contract passes: build it.", or how many MUST clauses block and their numbers, or that the app has not been checked, with Open Build beside it. Project's identity card shows the bundle identifier and the window, preview and engine ports beside the version, the facts a build and Run depend on. Project's "folder is not there any more" note, which held two empty lines in reserve below the rows for a case that is rare, now speaks through the gate line in its place, so the card has no blank band and still moves nothing when a folder goes missing. Check's summary card is titled Result (the pane and the card both read Check), and Check asks the engine for its kept report when it is the first pane shown, which only Project did before, so a reload into Check no longer read Not run beside a kept report. Seen headless on 8293 under 4x CPU and slow network: no layout shift on load of either pane.

---

## The Build pane · 0.4.0 (src/panes/build/, src/styles/build.css)

The Build step of the studio: the open project's launcher steps as seven fixed rows (doctor, install, the window's build, the desktop toolchain, the engine's freeze, the desktop build, Run), a log box of the same height beside them, the contract's gate above and Run's facts below. The rows are in the first paint with their titles from `S.build.titles`; `build_steps` fills each row's command, state chip, glyph and one line (the launcher's own words, when it last ran and how long it took, the failure's sentence, or why it cannot run here), and live `build.step` events patch the one row they name. One step runs at a time, so every Start is disabled while a step runs, and the running row's button becomes Cancel (Stop for Run). A step that starts takes the log box; any row can be chosen to read its last log, which the engine keeps per step, so a reload shows the same text. `LogView` only appends: live `build.log` batches are added as line nodes when their `from` meets the last line shown (an overlap is trimmed, a gap reloads from the engine), events that arrive while a log loads are queued and replayed, the box keeps the newest 4000 lines (dropping 500 from the top at a time), follows the end only when it was already at the end, and "Jump to the end" is enabled only when it is not. The box has `overflow-anchor: none` and a fixed height, so a line arriving never moves anything outside it. ANSI codes are removed in the engine, so the window never sees them. Copy log reads every line the engine keeps (up to 20000) and falls back to a hidden text area where the clipboard is refused. The gate (`gate.ts`, shared with Check) says "the contract passes: build it" or which MUST clauses block, from the window's last check. Run's card gives the address once the app's window and engine answer, the ports its files set, its identifier and version, Open and Stop. Seen headless on the engine serving the built window (8293, a FormStarter app on 16293 and 18293), with the processor slowed four times and the network at 400 ms and 50 kB/s: no layout shift on load.

---

## A dock on the right starts wide enough for Chat's bar · 0.4.0 (src/dock-adapter.ts, index.html)

At the old default of 440 px the module's Chat bar (mode, Stop, Continue in Claude Code, New Chat) needed 503 px and was clipped on the right. The default width is now 560 px, in the adapter and in the pre-paint script, so the first dock on the right is drawn at its final width; a width the person already chose is kept, and the module still limits it to 60 percent of the window. Checked headless on 8291 under throttling: at 560 px the bar's content fits (scroll width equal to its width), at 440 it was 503 in 439; a fresh window moved to the right stored 560 and reloaded there with no layout shift.

---

## The programs' status is read as soon as the dock is open · 0.4.0 (src/dock-adapter.ts, src/shell/shell.ts)

The module reads the programs' status after it has attached the tabs it restores, and attaching waits for the terminal emulator's chunk (333 kB). With the network at 50 kB/s that took about ten seconds, so the launch buttons were missing for that long and a More agents menu opened meanwhile filled its rows late: 0.0005 of layout shift on the links row with no input. `prime()` asks the engine for the status the moment the dock is mounted open or opened, which also warms the engine's cache, and then calls `refresh()`, so the module reads the answer while the emulator is still loading. Checked headless on 8291 under throttling with real Claude Code and Codex and stand-ins for the other two: all four launch buttons shown 9 s after a hard reload (none before), the menu's rows read "installed" when it opened, and no layout shift on load, on the menu or on opening each program's tab.

---

## The Agent calls tab appears when an agent first calls · 0.4.0 (src/dock-adapter.ts)

The engine keeps a read-only terminal of kind `agent` with every call agents make to FormAnything (backend log). The adapter passed every kind it did not know as `shell`, so that tab would have been drawn as a shell; `agent` now goes through as itself, and the module draws it without a restart and without taking the focus from the tab in front. A live `agents.*` event asks the module to `sync` while no such tab is listed, which adopts the tab the engine has just made. Checked headless on 8291 under throttling: a call through `/mcp` with the dock open added "Agent calls" beside the shell tab, its two lines readable, no layout shift.

---

## The dock goes at the bottom or on the right · 0.4.0 (src/styles/layout.css, src/dock-adapter.ts)

The family offers the dock at the bottom and on the right; FormAnything had hidden the side button (`canDockRight` false). The shell's grid now has a third column, `--fa-dock-col`, that is zero unless the dock is open on the right, where it takes `--ft-dock-wsize`; on the right the grid areas put the dock beside the main area from the top bar to the status bar, and at the bottom the dock row spans the main area and that empty column. Every size comes from the attributes the module and the pre-paint script set, so the side is decided before the first paint and the module's first `apply` changes nothing. Right is offered from 960 px of window width (`DOCK_RIGHT_MIN`, the same number in index.html); below it a stored right side shows at the bottom and is kept for a wider window. The module remembers the side in `formanything.dock`.

Checked headless on 8291 at 1280 by 800, 4x CPU, the network at 400 ms and 50 kB/s: load, open at the bottom, move right, a hard reload (opened on the right, read from storage), the More agents menu, back to the bottom and closed; no layout shift without input at any step (the move itself shifts the main area by 0.37 inside the input window, as any placement change must). Screenshots read: the dock fills the right column, the menu drops below its button. The module's Chat bar is wider than 440 px and is clipped on the right at the default width; that bar is the module's.

---

## The window keeps its hold, and a second page takes over when the first has gone · 0.4.0 (src/shell/hold.ts, src/shell/shell.ts, src/dock-adapter.ts)

The engine now ends a window's hold on its key when the page has gone (backend log, same day). `hold.ts` sends `POST /api/window/beat` every 4 s and when the page becomes visible again; for the page that holds the key that keeps the hold, and for a page that was told another window holds it, the engine client's own retry turns the same beat into a new claim, so the second page takes over within a few seconds of the first closing, its top bar note clears and its dock reads the programs again. While a page really is the second one, the dock no longer says the engine is not reachable: a refusal reads as the top bar's sentence, and the programs' status answers empty rather than null.

---

## The sidebar groups panes by a field of the pane · 0.4.0 (index.html, src/shell/sidebar.ts, src/shell/types.ts, src/styles/sidebar.css)

The sidebar listed every pane in one column under "Studio". The studio now has two labelled groups in the order a person works: Studio (Home, New, Project) and Steps (Family, Spec, Check, Build, Submit). Both group containers and their headings are in index.html, so first paint already has the final height; sidebar.ts only appends buttons into the group named by the pane's `group` field ('studio' or 'steps'), inside each group by `order` as discovery already sorts. A pane with no `group` falls into Steps when its `order` is 30 or more and Studio below that, so Check (order 40) lands in Steps without being edited. A pane should still set `group` itself. The sidebar scrolls vertically if the window is too short for the groups.

Values for the panes: Family order 30, Spec 35, Check 40 (existing), Build 50, Submit 60, all group 'steps'. Checked headless on 6295 with a throwaway Family pane (deleted, never committed): groups as listed in both themes, theme switch and the Agents control working, layout shift 0 under 4x CPU and slow network on Home, New and Check.

---

## The drawn letter mark is gone · 0.4.0 (src/icons.ts, src/shell/index.ts)

Nothing draws the letter mark any more: the top bar, Home and the splash page use the owner's `mark.png`. `mark()` and its SVG are removed from icons.ts and from the shell's re-exports, and the `.fa-brand-mark svg` and `.home-mark svg` rules went with the three picture commits. `tsc --noEmit` is clean. The shell index is not in any lane's list; the one-word edit is only the export.

---

## The splash page shows the owner's mark · 0.4.0 (public/splash.html)

The drawn letter in an inline SVG is replaced by `mark.png` at 96 px, `width` and `height` set, `decoding="sync"`, with a 12 px negative margin above and below because the art has air around it, so the text and bar sit where they did. The path is relative, as FormBlocks has it, so it resolves wherever the shell serves the page from. The page stays dark only. Looked at in headless Chrome at 640 by 400: mark, line and bar centred.

---

## Home shows the large mark as a picture · 0.4.0 (src/panes/home/index.ts, src/panes/home/home.css)

The head of Home used the drawn letter mark at 48 px. It is now `mark.png` in an `img` with `width` and `height` 56 (`--mark-l`), so the grid column is its final size before the picture decodes. The head's row grows by 8 px, which is inside the pane's own layout and moves nothing else after first paint. Checked headless on 6295 with 4x CPU and slow network on a hard reload: shift 0.

---

## The top bar shows the owner's mark · 0.4.0 (index.html, src/shell/topbar.ts, src/styles/topbar.css)

The brand button held an empty span that topbar.ts filled with a drawn letter mark. It is now an `img` in index.html with `width` and `height` 24 (the same number as `--mark-s`), `decoding="sync"` and a preload in the head, so the box is reserved and the picture is there at first paint. The head also carries the favicon, the .ico and the touch icon from `public/`. The image is the owner's `mark.png`, used as sent. topbar.ts no longer touches the brand.

Checked headless on 6295 at 1x and 2x, dark theme, and with 4x CPU and the network at 400 ms and 50 kB/s on a hard reload of Home, New and Check: layout shift 0 on each.

---

## Create keeps its icon still · 0.3.0 (src/panes/new/new.css)

The release run measured one shift on the New pane (0.00002, flagged as after input): Create's label becomes "Writing the app" inside the button's fixed minimum width, and since the content was centred, the plus icon moved. As with Run the check, the content now starts at the button's left. Checked headless on 8275 under 4x CPU and the network at 400 ms and 50 kB/s: making ShiftDemo through the pane recorded no layout shift.

---

## A second window says it is the second · 0.3.0 (index.html, src/engine.ts, src/shell/topbar.ts, src/styles/topbar.css, src/strings.ts)

The engine hands its window key to the first page that asks and answers 409 to every later one, so a second tab on the same engine could read but every write and the dock failed with refusals it never explained. `claim` now notes a 409 (`watchHeld`), and the top bar's middle, which was an empty drag region, holds a note in the markup from the first paint: empty for the window that holds the key, "FormAnything is already open in another window" for any other. It sits in a box that is already there, centred in the bar's free column, so its text appearing moves nothing. A packaged window is handed its key and never asks.

Checked headless on 8275 under 4x CPU and the network at 400 ms and 50 kB/s: the first page's note empty; a second page in another browser context showed the sentence after its 409, with no layout shift on load and none on a hard reload (screenshot read).

---

## Check keeps its findings in a reserved box · 0.3.0 (src/panes/check/index.ts, src/panes/check/findings.ts, src/panes/check/check.css, src/strings.ts, src/styles/tokens.css)

Each contract section used to hold its own findings, so a report that arrived late filled the first sections and pushed every later one down (a shift of 0.077 measured by the dock's lane), and once the clause list came from the engine the same happened on a reload. The pane is now the summary, then one Findings card whose list has a fixed height (`--findings-h`, six findings) and scrolls inside, then the sections as an index of one fixed-height row each (number, title, what was found there). Rows are sorted by section, so a clause number says where a finding belongs; the card's chip says "Not run" or how many were found and how many are left to review. The list fills inside its reserved box and the index, the last thing on the page, grows downward only.

Checked headless on 8275 under 4x CPU and the network at 400 ms and 50 kB/s, with a project whose LICENSE was removed: Run the check reported Fails with 1 found and 26 to review in 27 rows, no layout shift after the click; a hard reload of the pane with that report kept, no layout shift (before the reserved box, the same reload measured 0.051 from the findings card).

---

## The clause list comes from the engine alone · 0.3.0 (src/shell/contract.ts, src/panes/check/index.ts, vite.config.ts)

The window no longer bundles `kit/CONTRACT.md`: `CONTRACT` starts empty and is filled from `GET /api/contract` when the engine first answers, and both panes that show clauses (Project and, new here, Check) rewrite their lists once from it through `watchContract`, then paint the last report over them. One parse of the contract (the engine's) means a window and an engine from different commits can no longer show different clauses, and the Vite server no longer needs to read outside `frontend/`. Both lists are the last thing in their pane, so their arrival grows the page downward and moves nothing above it. The entry "The Project pane reads the contract from the engine" below describes the bundled copy this replaces.

Checked headless on 8275, built window, 4x CPU and the network at 400 ms and 50 kB/s, a hard reload of `#/project` and of `#/check`: 104 clause rows and 12 sections each, no layout shift.

---

## Checks run for the dock · 0.3.0 (the whole folder)

Ran here, at the end of the dock's work: the dock folder against its `MANIFEST.json` (version 2.2.1, fifteen files, every hash equal, nothing extra), `npm run typecheck` (no errors) and `npm run build` (the terminal screen in its own chunk, loaded when the first tab opens). The window was looked at headless in Chrome through Playwright, served built by an engine of this tree on 8273 with its own data folder (the lead's ports for this lane; the Vite server was not used, because the engine's origin guard admits only the window ports it lists, and 6273 is not one of them): closed and open, the first-run guide, Chat with the local Claude Code's state, a shell tab in which `echo hello` was typed and `hello` read back from the screen's rows, the agents menu (Codex and Antigravity as stand-ins under `/tmp`, Cursor with its install line), the status item, Claude Code opened from the Project pane and from a failing check in the made app's folder, the consent dialog from a routed request, the light theme, a program's exit and Restart. Layout shift with 4x CPU and the network at 400 ms and 50 kB/s on a hard reload: 0 with the dock stored closed, 0 stored open, 0 on opening it with the chord, 0 on opening it from the status item.

Not done here: no Tauri build (the desktop shell's own window was not seen); Windows was not run, so pywinpty is untested; Cursor is not installed and Codex and Antigravity were stand-in scripts; Claude Code here is not signed in, so no real Chat answer or tool call was seen; a real consent request was not raised, because the engine's `/mcp` route had not landed.

---

## An ended tab says how it ended in the dock's head · 0.3.0 (src/dock-adapter.ts, src/strings.ts)

The engine's exit frame and terminal list now carry the program's exit code and signal. The adapter gives each channel `onStatus` (module 2.2.0) and, on an exit frame, sets the tab's status to "Ended", "Ended with code 3" or "Stopped by signal 9" (`S.dock.ended`), which the module shows in the head between the tabs and the buttons for the tab in front; a tab listed as not alive gets the same status on a reload. The first output after an exit (a restart's reset) clears it. Checked headless on 8273: `exit 3` in a shell showed "Ended with code 3", a reload kept it, Restart cleared it.

---

## Run the check keeps its icon still · 0.3.0 (src/panes/check/check.css)

The Run button holds a 22 character minimum width so "Checking" does not narrow it, but its content was centred, so the shorter word moved the play icon 15 px right (a layout shift of 0.00002 after the click). The content now starts at the left of the button; measured again headless on 8273, the label change recorded no shift. Still recorded on that run, and left for the lead: when a failing report arrives more than half a second after the click, the findings that fill the first sections push the later ones down, a shift of 0.077 that counts. That is how the 0.2.0 pane lays out its findings, not something the dock changed.

---

## Check hands its findings to Claude Code · 0.3.0 (src/panes/check/index.ts, src/strings.ts)

When a check fails, the next step is usually an agent fixing the app. The summary card's head now has Ask Claude Code, in the markup from the first render and disabled until the shown project's last run is a finished report that fails; it calls `ctx.dock.claude(prompt)` with a message made from the report: how many problems, the first twenty as `LEVEL clause (file:line): message`, and one sentence asking Claude to read each clause with the formanything contract tool, fix the app in its folder and check again. The engine passes that message as Claude Code's first prompt (an argument, which clause 4 allows; never a token), or types it into the live Claude Code tab in that folder.

Checked headless on 8273 with the `dockdemo` project and its LICENSE removed: the button was disabled before the run, enabled once the check said Fails (one MUST), and opened a Claude Code tab in the project's folder whose command line carried the findings. Enabling it moved nothing. The same run recorded two shifts after the click that started it, both from 0.2.0 parts of the pane and both flagged as following input (so outside the shift score): the Run button's label narrowing to "Checking" inside its fixed width, and the findings filling their sections below the summary. The first is fixed in the next entry; the second is content the person asked for, arriving below what they are looking at.

---

## New follows the kit's name and id rules · 0.3.0 (src/panes/new/rules.ts, src/strings.ts)

Making a project for the dock's checks, the engine refused "Dock Demo" and `dock-demo`: the kit's `new` now takes a display name of one word of letters and digits (`^[A-Za-z][A-Za-z0-9]{1,39}$`) and an id of lower case letters and digits with no hyphen (`^[a-z][a-z0-9]{1,31}$`), since the template writes the id into Python, Rust and tool names. The New pane still derived `form-demo` and let a spaced name through, so a person met the refusal only after Create, in the status line. The window now checks the name against the kit's pattern, derives the id by dropping every character that is not a letter or digit (`Form Demo` becomes `formdemo`), and checks the id without hyphens; both sentences say why. Checked headless on 8273: typing "Form Demo" filled the id `formdemo`, Create put the name rule under Name, and with "FormDemo" and a folder the app was written and the Project pane opened on it.

---

## Claude Code from the Project pane · 0.3.0 (src/panes/project/index.ts, src/strings.ts)

The plan's exit step is "open Claude Code in the dock in that app's folder". The Project pane's files card now has Claude Code here (terminal glyph, ghost button, before Refresh), disabled until a project whose folder exists is shown, which calls `ctx.dock.claude()`: the dock opens if it was closed, and the engine starts Claude Code in the current project's folder with the formanything and formMCP servers, or brings forward the live Claude Code tab already in that folder. The button is in the markup from the first render, disabled, so enabling it changes nothing in the layout.

Checked headless on 8273 with a project made through the engine (`dockdemo` under `/tmp/fa-work-dock`): the button opened the dock with a Claude Code tab in front whose tooltip is the project's folder, the engine's list showed the tab with that folder, the program's own first screen was on the dock's terminal, and no layout shift was recorded. With older shell tabs still open in the engine, the module brought the last of them forward instead, because it adopts every listed tab when it opens; the Claude Code tab was still made in the right folder.

---

## The dock in the status bar and on the pane context · 0.3.0 (index.html, src/shell/dockbar.ts, src/shell/shell.ts, src/shell/types.ts, src/styles/statusbar.css, src/icons.ts, src/strings.ts, src/dock-adapter.ts)

A dock you can only open with a chord is hidden from anyone who does not know the chord. The status bar's last item is now Agents, with a terminal glyph (a new hand-drawn `terminal` icon): a button whose label carries the number of tabs open ("Agents · 2"), pressed (accent colour, `aria-pressed`) while the dock is open, and whose tooltip says what the dock holds and gives the chord. It is in `index.html` from the start, so it paints with the bar; `mountDockItem` fills the glyph and returns the painter, which the shell hands to the dock's `onChange` and `onTab` hooks. The label sits in a box 11 characters wide, enough for "Agents · 16", the most tabs the engine keeps: measured headless, the first version moved the glyph 5 px left when the count appeared (a shift of 0.0000009, after input); with the fixed box opening, adding tabs and closing measured none.

Panes reach the dock through `ctx.dock` (`open`, `toggle`, `isOpen`, `claude(prompt)`), not the module, so a pane never imports from `src/dock/`. The shell builds the dock before the panes mount, so the context is whole when they run, and mounts its root after them.

---

## Outside agents are asked in the window · 0.3.0 (src/dock-adapter.ts, src/strings.ts)

The engine asks the person before an outside agent runs an operation that needs approval: it keeps the request, announces `consent.asked` on the live channel and waits; `GET /api/consent/pending` lists `{windows, pending: [{id, tool, operation, title, summary, agent, project, arguments, at, expires}]}` and `POST /api/consent/answer` takes `{id, answer}` with `allow` or `deny`; `consent.answered` says a request is gone (answered here or in another window, or timed out). The adapter gives the module `consent` (clause 15, the in-window kind): on every live hello (the first connect, a reconnect, an engine restart, a reload) and on each `consent.asked` it reads the waiting list, adds each request it has not shown and withdraws each it showed that is no longer listed; `consent.answered` withdraws by id at once. A request becomes the module's question with the program's name, "run <title> in the project <id>", the operation's own summary and one sentence on what Allow once means as its notes, the engine's expiry, and Escape as a refusal. The engine knows only allow and deny, so the dialog offers Deny and Allow once and no Always; `storedChoice` is not given, so the dock's menu has no Outside agents entry. Allow once is sent as `allow`.

Checked headless on 8273 with the engine's real consent routes (pending answered `{"windows":0,"pending":[]}` before the window opened): with the pending list answered by a routed stand-in request, the dialog opened over the window on load with the agent's name, the operation, its project and the two notes; Allow once sent `{"id":"req-1","answer":"allow"}` to the engine (which answered 404, since it never had that request) and closed the dialog. Not exercised: a real request from an outside agent, since the engine's `/mcp` route that raises one has not landed yet.

---

## The Project pane reads the contract from the engine · 0.3.0 (src/shell/contract.ts, src/shell/shell.ts, src/shell/index.ts, src/panes/project/index.ts)

The engine now serves the contract as data at `GET /api/contract` (`{title, version, sections: [{number, title, clauses: [{number, section, level, tool, review, text}]}]}`), the same parse of `kit/CONTRACT.md` the window does. The window still parses its bundled copy at build time, so every clause row is drawn in its final box at mount; when the engine first answers, `loadContract` asks the route, checks the shape, and only when the engine's list differs from the bundled one (an engine and a window from different commits) replaces `CONTRACT`'s contents in place and tells `watchContract` listeners. The Project pane then writes its clause list once from the new list and paints the last check over it. A route that is missing or answers something else leaves the bundled list, and it is asked again the next time the engine comes back. The Check pane's sections still come from the bundled list.

Checked headless on 8273: one request to `/api/contract`, 104 rows, nothing redrawn since both lists were the same; with the route answered by a changed contract (section 1 renamed and cut to one clause) the pane showed 100 rows under the new title; with the route answering 404 it kept the bundled 104.

---

## The shell mounts the dock at the bottom · 0.3.0 (src/shell/shell.ts)

`boot` builds the dock with `windowDock(ctx)` after the panes have mounted and puts its root into `.fa-dock-host`, all before the window is revealed, so the head, the tabs, the stage and the ask line exist in their final boxes at the first paint whether the dock is open or closed. The module restores its own open state and focuses itself once when the shell's reveal class lands on `body`, as module 2.1.0 says. Ctrl+J (Cmd+J) opens and closes it.

Looked at headless on the engine's own address (8273, the built window): closed, the window is as before and the dock takes no space; Ctrl+J opened it under the main area with Chat in front, the first-run guide's first step over it, Claude Code's version and sign-in state in the Chat bar and the lead naming the folder. With 4x CPU and the network at 400 ms and 50 kB/s, a hard reload measured a layout shift of 0 with the dock stored closed and stored open, and 0 again when Ctrl+J opened it.

---

## A list's state sentence keeps its box when its words change · 0.3.0 (src/styles/lists.css)

Measured with 4x CPU and a slow network on a hard reload: Home's recent list moved its state sentence when "Loading" became "No projects yet", a layout shift of 0.00038 whose source was `.list-state-text`. The sentence was a centred inline box, so a longer text started further left. It now fills the state's row (`flex: 1 1 auto`) and the text is centred inside a box that never moves. The same reload then measured 0.

---

## The dock's adapter · 0.3.0 (src/dock-adapter.ts, src/strings.ts)

`windowDock(ctx)` builds the module's `DockAdapter<'antigravity'>` over the engine client and returns the `Dock`. It is the one file that knows both the module's types and the engine's routes, as the contract asks; nothing else in the window imports from `src/dock/`.

Placement is the module's own (`mode: 'own'`), stored under `formanything.dock` with the sizes `DOCK_SIZES` exports, which `index.html` repeats for the first paint; the right-hand side is turned off (`canDockRight: () => false`), so the side button never shows. Tabs are Chat, the shell, Claude Code, Codex, Cursor and Antigravity; when the engine says it has no pseudo-terminals (`pty: false` in the terminal list) only Chat is offered and the module is told to refresh (clause 14). A program's head button appears only when the engine also reports it found (clause 10, module 2.2.0). The chord is Ctrl+J, or Cmd+J on a Mac, with the label in `S.dock`.

Terminals: `GET /api/terminal` (keyed read) for the list, whose `contract` must be a 2.x version or every call fails as `oldEngine` (clause 16); `POST /api/terminal` for a shell, `POST /api/claude/tab` for Claude Code with `prompt` and `resume`, `POST /api/agents/tab` with `kind` for the other three, each with the open project's id so the engine opens the tab in that folder; restart and close by id. A tab's channel is a socket to `/api/terminal/{id}/stream` that sends the window key hello first, writes text frames to the screen, reads a binary `exit` frame as the program's end (printing one dim line, from `S.dock.exited`) and sends input and every resize as JSON (clauses 7 to 9). Status is `GET /api/agents/status`, mapped to the module's shape with the engine's `label` and `note`; any failure there is `null`, "not reachable". Chat is the module's own view over `/api/chat/*` and the `/api/chat/stream` socket, with the lead sentence saying which folder Claude works in and whether formMCP is there.

Refusals become the module's kinds by the engine's fixed codes, never by reading English (clause 13): `not_installed` is `notInstalled`, `busy` or 429 is `busy`, `window_key`, `origin` or 403 is `refused`, a 404 or 405 with no code (a route this engine does not have) or `old_engine` is `oldEngine`, no answer is `unreachable`. Every sentence the adapter hands the module is in `S.dock`.

---

## The live channel · 0.3.0 (src/shell/live.ts, src/shell/shell.ts, src/shell/types.ts)

The engine announces what changed on `WS /api/live` as `{name, data, at}`; until now the window did not listen. `live` opens the socket when the shell boots, sends the window key hello (so the engine can tell this window from any other local page), and hands each event to the listeners registered with `ctx.live.on(prefix, cb)`, where a prefix matches the name itself and every name under it (`consent` hears `consent.waiting` and `consent.answered`). A lost socket is opened again after 1 s, doubling to 15 s while the engine stays away, and back to 1 s once it answers. Each time the engine says hello the listeners of `live.open` are told, so a module that keeps a copy of engine state (the consent requests) reads it again after a reload or an engine restart instead of trusting events it may have missed.

---

## Keyed reads and the socket hello in the engine client · 0.3.0 (src/engine.ts)

The engine's dock routes take the window key on every request, reads included (the terminal list, the programs' status, Chat's status, the waiting consent requests are the person's). `engine.read(path)` is a GET that carries the key; `request` gained a `keyed` flag for it, and a refused keyed read reclaims the key once, as a write does. The dock's three sockets (a terminal's stream, Chat's stream, the live channel) prove themselves with a first message instead of a header, so `windowHello()` gives that message (`{"type":"window","key"}`) once the key is loaded, and `socketUrl(path)` gives the `ws:` address of an engine path, through the page's own host in the browser (the Vite proxy forwards sockets) and to the engine's address in the desktop shell.

---

## The dock's row is reserved before the first paint · 0.3.0 (index.html, src/styles/layout.css)

The window's grid has a fourth row between the main area and the status bar, `dock`, under the main area only, so the sidebar keeps its full height. The row's height is `--fa-dock-row`: `--dock-h-closed` (0) unless the root says `data-ft-dock="open"`, and then `--ft-dock-size`. The inline script in `index.html`, which already sets the theme before anything paints, now also reads `localStorage['formanything.dock']` (the dock module's own record: `open`, `h`, `w`) and writes the four `data-ft-dock*` attributes and the two size properties on the root, clamped with the same numbers the adapter gives the module (height 140 to 70% of the window, default 300; width 320 to 60%, default 440), so when the module mounts and writes them again nothing changes. A dock that was open at the last close is therefore in its final box at the first paint, and one that was closed takes no space. `.fa-dock-host` is in the page from the start; the module's root goes into it when the shell boots, before the window is revealed. The dock stays at the bottom: this window offers no right-hand side, since the grid has no column for it.

---

## The dock's tokens come from the window's tokens · 0.3.0 (src/styles/dock-tokens.css, src/styles/tokens.css)

The module styles itself only from the `--dock-*` names its `DOCK_PUBLIC.tokens` lists. `dock-tokens.css` gives each of them a value from `tokens.css` and from nowhere else, so the dock follows the theme switch and the accent with no rule of its own: the bar colour for its ground and its terminals, the accent for the cursor, the tab marks and the ask line's mark, the veil for the consent dialog's backdrop. Sizes the window had no token for were added to `tokens.css` rather than written as numbers here: `--ctl-sm` (24px, the dock's buttons and tabs), `--ctl-lg` (34px, its head), `--ctl-xl` (40px, the ask line), `--radius-xs`, the five dock icon sizes, the terminal's line height and minimum contrast, and `--dock-h-closed` (the dock's row when closed, 0). The module layers itself on `--z-raised` and `--z-overlay`; the window's scale had no `--z-overlay`, so it is now 650, above dialogs (the guide's spotlight must cover a pane's dialog) and below the palette and toasts.

The adapter's classes are the window's own where they exist (`btn`, `btn primary`, `input`) and three small ones here: `fa-dock-ibtn` for the head's icon buttons, `fa-dock-select` for the Chat mode list (the window has no select yet) and `fa-dock-note` for the module's quiet notes.

---

## The family's dock module, unchanged · 0.3.0 (src/dock/)

`src/dock/` is the shared dock module 2.2.1, its sixteen files copied byte for byte from FormVis, the app that writes it. Nothing in the folder is edited here, ever: the window reaches it only through `src/dock-adapter.ts`, and every one of its fifteen other files matches the SHA-256 in its `MANIFEST.json` (checked with a small hash script outside the repository when it was copied). A newer module version is taken by copying the folder again whole. `CONTRACT.md` in the folder is what the engine has to provide; the engine's side of each clause is noted in `backend/HASHOUT_LOG.md`. The folder type-checks under this window's strict settings with nothing added.

---

## The terminal screen's two packages · 0.3.0 (package.json, package-lock.json)

The dock's terminal tabs draw with `@xterm/xterm` 6.0.0 and size with `@xterm/addon-fit` 0.11.0, both MIT, the versions form.ext and FormVis pin for the same module. Only `src/dock/terminal.ts` imports them, and the dock loads that file when the first terminal tab opens, so the window's first paint carries neither.

---

## Inset focus rings use the hair token · 0.2.0 (src/panes/project/project.css, src/panes/check/check.css)

The tree rows and the Check findings drew their focus ring inside the row with `outline-offset: -2px`, a raw length; they now use `calc(-1 * var(--sp-hair))`, the same 2px from the tokens file.

---

## The Project pane reads the engine's last check · 0.2.0 (src/shell/checks.ts, src/panes/project/index.ts)

When the Project pane shows a project the window has not checked in this session, `checks.load` asks `GET /api/projects/{id}/check` and, when the engine kept a report, publishes it as a finished run with the engine's time, so the clause states and the summary survive a reload and the Check pane sees the same run. A run already known to the window is never replaced by the kept one.

---

## The tree shows a link as a link · 0.2.0 (src/panes/project/tree.ts, src/strings.ts)

The engine's tree route sends `link` for a symbolic link (file or folder) because it never follows one, but the tree knew only `file` and `dir`, so a link drew as a file of no size and choosing it asked the engine for a file it then refused. A link now draws with the arrow glyph and the words "link, not followed" where a size would be; choosing it selects the row and asks the engine for nothing.

---

## New app from Home lands in the Name field · 0.2.0 (src/panes/home/start.ts)

Home's New app opens the New pane with `{from: 'home'}`, so the New pane's open handler runs and puts the cursor in Name, ready to type; without arguments focus would only reach the pane's section. Choosing New in the sidebar still leaves focus on the sidebar.

---

## Focus follows a pane opened from another pane · 0.2.0 (src/shell/shell.ts, src/shell/panes.ts, src/styles/layout.css)

Home's New app and Open, New's Create and Check's findings all switch panes from inside a pane, which hides the element that had focus; the next Tab then started from the top of the document. Each pane's section is now focusable by script only (`tabindex="-1"`, no ring, since it is a region, not a control), and `openPane` moves focus to the new pane's section when focus was inside the pane it just hid. The sidebar keeps its focus, because it is not inside a pane. The pane's own open handlers run after this, so one that places focus itself (New's Name field, the Project viewer) has the last word.

---

## Forgetting a project keeps focus in the list · 0.2.0 (src/panes/home/recent.ts)

Forget removes its own row, and with it the focused button, so a keyboard user was dropped to the top of the page. After the engine forgets the project, focus goes to the Forget button of the row that took its place (the next one, or the one before when it was last), so several can be forgotten in a row, or to New app when the list is now empty. Rows are found by key in the list the patch left, never by index.

---

## A finding opened from Check puts focus in the viewer · 0.2.0 (src/panes/project/index.ts, src/panes/project/viewer.ts)

A person who reaches a finding with the keyboard and presses Enter lands in another pane; focus stayed on the Check pane's button, which is now hidden, so the next Tab started from nowhere useful. When the Project pane opens a file because it was asked to (`ctx.openPane('project', {path, line})`), it moves focus to the viewer's body once the file is in (or its refusal is shown), without scrolling, since the body has already been scrolled to the line. The body is a focusable region, so the arrow keys then scroll the text. A file opened from the tree leaves focus on the tree.

---

## No unused or doubled words · 0.2.0 (src/strings.ts, src/shell/projects.ts, src/panes/project/index.ts)

A pass over `S` for keys no module reads found two: Home's "Open now", left from a row design that marked the shown project with words (it is marked by the icon's colour), and the Project pane's contract lead, which is now the line under the contract card's head. "The engine is not reachable" was in `S.common` and `S.engine`; the projects module now reads the engine's, and the common one is gone.

---

## Checks run · 0.2.0 (the whole folder)

Ran here: `npm run typecheck` (no errors) and `npm run build` (54 modules; the contract's text is in the bundle). The engine lane's own engine was already listening on 8269, so the stand-in (a small Python server under `/tmp`, not in the repository, answering health, the window key, the project list, new with one refusal on `id`, open, forget, tree, file and a fixed contract report with a MUST and a SHOULD finding and two review clauses) ran on 8279, and `npm run dev` was started with `FORMANYTHING_PORT=8279`, which is the variable that moves the proxy. Through the Vite server on 6269: the index, `src/main.ts`, each pane's module, `strings.ts` and the contract file as Vite serves it answered 200; another file under `kit/` answered 403, so only the one file is allowed; `/api/projects`, a tree, a file, the check, a refused new (the `{error: {field: "id"}}` body) and a forget all came back through the proxy as the stand-in sent them. Read-only `GET`s against the engine lane's running engine (`/api/projects`, a tree, a file, an unknown id) answered in the shapes built to, apart from `kind: null`, which is now accepted. Both servers were stopped.

Not done: no browser can be opened here, so none of the panes was looked at, nothing was clicked or typed, the keyboard paths were not walked, and the zero-flash and no-layout-shift checks under 4x CPU and network throttling were not done. The desktop shell's folder dialog was not run (no Tauri build runs here, and the shell does not register the dialog plugin yet).

---

## Project keeps Run the check disabled while a run is going · 0.2.0 (src/panes/project/index.ts)

The identity painter enabled Run the check whenever the project's folder existed, so a projects refresh that landed during a run turned the button back on while the summary still said "Checking". It now also asks the checks module whether a run for that project is going. A second click would not have started a second run (the module returns the running one), but a button that looks ready and does nothing is wrong.

---

## The shell's labels move to the strings module · 0.2.0 (src/shell/status.ts, src/shell/theme.ts, src/shell/panes.ts, src/strings.ts)

The status bar's engine labels and tooltip, the product and version item, the theme switch's two labels and the pane host's two empty states now come from `S.shell`, so no file outside `strings.ts` writes a sentence a person reads. The pane titles in each pane's `PaneDef` and the index's static labels (the brand, "Studio", "Engine starting" before script runs) stay where they are: the first are the pane's registration, read by the sidebar, and the second paint before any module loads. This replaces the 0.2.0 strings entry's note that these files would wait.

---

## The engine client's sentences move to the strings module · 0.2.0 (src/engine.ts, src/strings.ts)

The sentences the engine client makes (no answer, a late answer, an answer it cannot read, another program on the port, a bare status) reach every pane through `EngineError.message` and the health detail, so they are interface text and now live in `S.engine`. `engine.ts` imports `strings.ts`, which imports nothing, so there is no cycle.

---

## A project's kind and licence may be null · 0.2.0 (src/shell/projects.ts, src/panes/project/index.ts)

The engine lane's running engine, read with `GET /api/projects` on 8269 while this was built, answers `"kind": null` for a folder whose kind it could not find (FormAnything's own repository has no `apps/` entry yet). `Project.kind` and `Project.licence` are now `string | null`, and the Project pane writes None for either when it is null; Home already left an empty part out of a row's line. The same engine answered a refusal with `"field": null`, which `errorOf` already reads as no field.

---

## Check: the pane · 0.2.0 (src/panes/check/index.ts, src/panes/check/check.css)

Order 40. The head names the open project ("<name> against the Form App Contract", or that none is open) and holds Run the check, disabled with no project, with a missing folder, or while a run is going; its label becomes "Checking" inside a fixed minimum width. The summary card is a status chip (Not run, Checking, Passes, Fails, Did not run) and eight fixed rows (contract version, app, version, clauses checked, MUST failed, SHOULD not held, left to review, when), then a note that says what the state means and, when a MUST failed, that a finding opens its file. Then the sections.

The pane follows the same two modules as the Project pane: the current project from `ctx.projects` and runs from `ctx.checks`, so a run started in either pane shows in both. Switching project repaints from that project's last run. A click on a finding with a file calls `ctx.openPane('project', {path, line})`; the Project pane reveals the file in the tree and opens it in the viewer at that line. `ctx.openPane('check', {run: true})` runs the check, for the command palette and the keys later. One click handler on the sections container serves every row.

---

## Check: findings grouped by section · 0.2.0 (src/panes/check/findings.ts, src/strings.ts)

The twelve sections of the contract are written at mount, each a heading, a one-line state and an empty list. A report becomes rows: every finding (`problems`) and every clause left to review (`review`), each put under the section its clause number names. Rows are keyed (a finding by clause, file, line and message; a review item by clause) and patched into their section's list, so a second run that finds the same things changes nothing, and a fixed finding's row is the only one removed. A row is the level (MUST in the error colour, SHOULD in the warning colour, Review in the accent), the clause number, the rule over the message, and the place: `file:line`, "the folder" for a finding with no file, nothing for a review item. A row with a file is a `button`, so it is in the tab order and opens with Enter; its label says which file at which line it opens. A row without one is not focusable, because it does nothing. Each section's state line always holds one line: "Not checked yet", "Nothing found", or the count of findings and of clauses left to review, in a colour that says the worst of them. The words are `S.check`.

---

## Project: the pane · 0.2.0 (src/panes/project/index.ts, src/panes/project/project.css)

Order 20. Four regions, all in their final box at mount: the head (the project's name and folder, or "No project open" and where to get one, and a version chip that is hidden, not absent, until there is a version); the identity card (Name, Id, Folder, Version, Licence, Kind, Opened, each a fixed `.kv` row reading None until known, and a two-line note, always reserved, that shows when the folder is gone); the files card (Refresh, then the tree and the viewer side by side in a `--browser-h` box, each scrolling inside itself); and the contract card (Run the check, Open Check, a one-line summary and the clauses).

The pane shows `ctx.projects`' current project. When that changes, the tree and the viewer are cleared and the tree is fetched (10 s wait), the clause states are painted from the checks module's last run for that project, and any answer still on its way for the previous project is dropped by a token. When only the project's data changes (the list refreshed), only the identity texts are written. Run the check calls `ctx.checks.run`; its state comes back through the checks module, so the summary says "Checking", then the counts (MUST failed, SHOULD not held, left to review) or the refusal, and the clause chips change in place. A missing folder disables Refresh and Run the check.

`ctx.openPane('project', {path, line})` reveals the path in the tree and opens the file at the line; if the tree is still loading, the request waits for it and runs once it is in. The whole pane's words are `S.project`.

---

## Project: the contract clause by clause · 0.2.0 (src/panes/project/clauses.ts)

Every clause of the contract is a row written once at mount from `CONTRACT`, grouped under its section's heading: number, MUST or SHOULD, its words on one line (the whole clause in the tooltip), who checks it (tool, review, or both) and a state chip of fixed width. A report changes only each row's `data-state`, the chip's text and its tone. The state of a clause from the last report: Fails when a MUST finding names it, Does not hold when only a SHOULD finding does, At review when the report lists it under `review` or the tool does not check it, and Holds for every other clause the tool checks. Before any report every row reads Not checked. A clause checked by both the tool and an owner reads At review when the tool found nothing, because the tool's pass is only half of it.

---

## Project: the read-only viewer · 0.2.0 (src/panes/project/viewer.ts, src/strings.ts)

`GET /api/projects/{id}/file?path=` answers `{path, text, truncated}`. The viewer is a head (the path and "Line n"), a body and a foot, each written once at mount in a three-row grid whose outer rows are fixed, so a file of one line and a file of ten thousand hold the same box. The body is a line-number gutter and the text in two `pre` elements sharing `--code-line-h`; a file is one text node in `code` and one in the gutter, written through `setText`, not a node per line, so a large file costs one write. The gutter is sticky to the left, so line numbers stay put while a long line is scrolled sideways. Nothing is highlighted: no editor and no grammar package, as the plan says.

Opening at a line places one mark element at `(line - 1) * --code-line-h` (a custom property, no layout read) and scrolls the line to a third of the way down. The empty state ("Choose a file"), reading, a refusal and a file that is not text (it holds a NUL) are the `.list` overlay over the same body. `truncated` writes "Only the start of this large file is shown" in the foot, which is always there. Answers that arrive after another file was asked for are dropped by the caller's token. The Project pane's words, these included, are in `S.project`.

---

## Project: the file tree · 0.2.0 (src/panes/project/tree.ts)

`GET /api/projects/{id}/tree` answers a flat list, `{entries: [{path, type, size}]}`. `FileTree` makes a node per path (adding any parent folder the list leaves out, so a list of files alone still nests), sorts each folder's children folders first and then by name, and shows only the rows whose folders are all open. Those visible rows go through `patchList`, keyed by path, into the one `role="tree"` element: opening a folder inserts its children's rows after it, closing one removes them, and every other row stays the same element, untouched unless its own data changed. The list is never rebuilt, and a refresh with the same files writes nothing.

A row is `role="treeitem"` with `aria-level`, `aria-expanded` on folders and `aria-selected`; its depth is one custom property that the sheet turns into the indent, its chevron and icon are drawn only when they change, and a file shows its size. Keys follow the tree pattern with a roving tab stop (one row is in the tab order, the focused one or else the first): Up and Down, Home and End move; Right opens a folder or steps into it; Left closes it or steps out to its parent; Enter and Space open a folder or a file. A click does the same without moving focus by script. `reveal(path)` opens every folder above a path, selects it, and scrolls its row into view, for Check's "open the file at the line". Open folders are kept across a refresh while they still exist.

---

## New: the form behind projects new · 0.2.0 (src/panes/new/index.ts, src/panes/new/new.css)

Order 10. One card holds every field `POST /api/projects/new` takes, in a two-column grid written once at mount: Name and Id, Folder across the row (with Choose in the desktop shell, from `chooseFolder`), Identifier and Kind, Summary across, Licence across, Window port and Engine port, then Create app and a one-line status. Each field is a label, the input, a hint and the reserved error line, so a refusal never moves the field below it. The licence is a read-only input that reads Apache-2.0, with the sentence that other licences come later and are weighed at review; the body always sends `licence: "Apache-2.0"`. Empty optional fields (identifier, kind, summary, ports) are left out of the body so the engine's defaults apply; a port typed is sent as a number.

Typing the name fills Id and Identifier until the person edits them (see the rules entry below). The first Create checks the fields in the window; from then on every keystroke rechecks, so a message goes when it is fixed. A refusal from the engine goes under the field its `field` names and focuses it; one with no field, or an engine that cannot be reached, is written in the status line. The Create button keeps a minimum width so "Writing the app" does not widen it, and is disabled while the engine works. On success the form clears (the folder is kept, the next app likely goes beside this one) and the Project pane opens with `{from: 'new', id}`. Opening the pane with any arguments focuses Name.

The shared pane head (`.pane-head`: an accent icon, the title and one line under it) and `.pane-page.wide` are in `components.css`, for New, Project and Check alike.

---

## New: what is derived and what is checked before the engine · 0.2.0 (src/panes/new/rules.ts, src/strings.ts)

The id is made from the name as a person types it: lower case, accents dropped, every run of other characters one hyphen, leading digits and hyphens dropped, at most 32 characters, which is the contract's pattern for a new app's registry name and catalogue id (clauses 1.2 and 11.6, `^[a-z][a-z0-9-]{1,31}$`). The identifier is made from the id as `ai.nodemode.<id>`, the form clause 4.6 asks of an app built in nodemode-dev. Each stops following once the person edits it, and follows again if they clear it.

The window checks only what it can say for certain before asking: name, id and folder present; the id, the identifier (`^[a-z0-9]+(\.[a-z0-9-]+)+$`, clause 4.5) and the kind (`^[a-z][a-z-]{1,23}$`, clause 11.6) in their patterns; ports whole numbers from 1024 to 65535, and not the same. Everything else (a folder that exists and is empty, an id already taken, a port already in another app's block) is the engine's to say, and its `field` puts that sentence under the field it names. The patterns are the contract's own, written here as the contract states them; when the contract changes them, the engine's refusal still lands in the right place.

---

## Home: start, recent projects, engine · 0.2.0 (src/panes/home/index.ts, src/panes/home/start.ts, src/panes/home/recent.ts, src/panes/home/home.css)

Home now has three cards under its head. The 0.1.0 "In this build" card is gone: what it promised has arrived, and the panes say it themselves. Its words, and the Engine card's, moved to `S.home`.

Start: New app (opens the New pane) and Open folder, and under them a Folder path field with its Open button, always laid out. In the desktop shell Open folder asks the dialog for a folder and opens it at once; in the browser, or when the dialog is not there, it focuses the path field, and with a path typed it opens that. Opening goes through `ctx.projects.open`, then shows the Project pane. A refusal (no such folder, not a Form app) is written in the field's reserved error line, and typing clears it. The Open button keeps a minimum width so "Opening" does not widen it.

Recent projects: a fixed list of `--list-min-rows` rows that scrolls inside, so Engine below it never moves, holding one row per project the engine lists, keyed by id and patched in place on each change: the folder icon (in the accent for the project now shown), name over path, then version, kind and when it was opened, or "Folder missing" in the warning colour when `exists` is false, which also disables Open; then Open and Forget. Forget calls `DELETE /api/projects/{id}`, and its label says no file is deleted. Loading, empty ("No projects yet") and an engine that cannot be reached all show their sentence over the same reserved rows. The count chip is hidden, not removed, until the list is in, and has a minimum width. One click handler on the list serves every row.

---

## Times and refusals in words · 0.2.0 (src/shell/format.ts, src/shell/index.ts, src/strings.ts)

`ago` turns a project's `opened_at` into "just now", "12 min ago", "3 h ago", "4 d ago" or, past thirty days, the local date, as form.ext's Home does. The engine's field may arrive as an ISO time or as seconds (or milliseconds) since 1970, and both are read; a missing time reads "not opened yet". `errorText` and `errorField` give a pane the sentence and the engine's `field` of any refusal without the pane importing the engine client. The words are in `S.time`; the Home section of `S` lands in the same change because Home is their first reader.

---

## Choosing a folder: the desktop's dialog, or a typed path · 0.2.0 (src/shell/folder.ts, src/shell/index.ts)

Home's Open folder and New's folder field need a folder on the person's machine. In the browser a page cannot learn a real path, so the path is typed. Inside the desktop shell `chooseFolder(title)` asks the shell's dialog plugin for one directory through `invoke('plugin:dialog|open', {options: {directory: true, multiple: false, title}})`, the command the dialog plugin's own script sends, and answers `chosen` with the path, `cancelled`, or `unavailable`. Calling the command by name needs no new package in the window: form.ext carries no dialog package, so none is added. The shell side is not in this lane: `src-tauri` must register the dialog plugin (`tauri-plugin-dialog`, MIT or Apache-2.0) and allow `dialog:allow-open` in its capability; until it does, the call fails, the answer is `unavailable`, and the panes fall back to the typed path they always show. Whether the Choose button exists is decided at mount from `__TAURI_INTERNALS__`, before the window is revealed, so it never appears or disappears on screen.

---

## The checks module: one run per project, heard by both panes · 0.2.0 (src/shell/checks.ts, src/shell/types.ts, src/shell/shell.ts, src/shell/index.ts, src/strings.ts)

`POST /api/projects/{id}/check` answers the contract report whose shape is `kit/schema/contract-report.schema.json`: `ok`, `counts` (`checked`, `must_failed`, `should_failed`, `review`), `problems` (`clause`, `level`, `rule`, `message`, `file`, `line`, MUST first, in clause order) and `review` (`clause`, `rule`). `ctx.checks.run(id)` calls it with a two-minute wait, checks the body is a report (its `format` and the two arrays) and keeps the last run per project: `idle`, `running`, `done` with the report and when, or `error` with the sentence and the previous report kept. A second run asked for while one is running for the same project returns the running one. Every change is told to every subscriber, so the Check pane that ran it and the Project pane that shows the clause states move together. The engine keeps no last report for a project yet, so after a reload the clause states show "not checked" until the check is run again; a `GET` for the last report would let the window show it at once.

---

## The contract's clauses come from the kit at build time · 0.2.0 (src/shell/contract.ts, vite.config.ts)

The Project pane shows the Form App Contract clause by clause with each clause's state, and the Check pane groups the report by section. The report (`kit/schema/contract-report.schema.json`) names only the clauses that failed and those left to review, and counts the rest, so the window needs the whole list from somewhere else. The engine has no route for it, and the engine and the window ship from one commit of this repository with one `kit/`, so the window imports `kit/CONTRACT.md` as text at build time (`?raw`) and reads it with two patterns: `## N. Title` opens a section, and `- **N.M** MUST|SHOULD, tool|review. text` is a clause (a later indented line continues it; `**` and backticks are dropped). That gives 12 sections and 100 clauses at the time of writing, each with its level, whether the tool or an owner checks it, and its words. The list is known before any data arrives, so both panes draw every clause's row in its final box at mount and a check only changes states.

Vite serves only files under the window's folder in development, so `server.fs.allow` adds that one file and nothing else in `kit/`. A build bundles the text. If the engine later serves the clause list itself (for an app checked against another contract version), this module is the one place to change. The text is read, never copied into this folder, so `kit/` stays the only home of the contract.

---

## The projects module: the engine's list and the window's choice · 0.2.0 (src/shell/projects.ts, src/shell/types.ts, src/shell/shell.ts, src/shell/index.ts)

The engine owns the projects: `GET /api/projects` lists them (`id`, `name`, `path`, `version`, `licence`, `kind`, `opened_at`, `exists`), `POST /api/projects/new` and `POST /api/projects/open` (`{path}`) answer `{project}`, and `DELETE /api/projects/{id}` forgets one and deletes no file. `ctx.projects` is the window's one door to those routes and holds the last list the engine gave, the way the engine watcher holds the last health, so Home, New, Project and Check read the same answer instead of each asking. Subscribers hear only a change (the state is compared as a whole before it is sent), so a refresh that returns the same list causes no work in any pane.

The one thing the window keeps is which project it is showing, `currentId`, in `localStorage['formanything.project']`; that is a view choice, like the open pane, not engine state. Opening a recent project goes through `POST /api/projects/open` with its path, so the engine records the open (`opened_at`) and the CLI and MCP server see the same recent list. Making a project waits up to 60 s. The list is fetched when the engine first answers and again each time it comes back; while the engine is down at start the list's state is `error` with a plain sentence, and a list already shown is kept through a failed refresh rather than blanked.

---

## One strings module · 0.2.0 (src/strings.ts)

Every sentence and label the 0.2.0 panes and the modules under them show lives in `src/strings.ts`, as one object `S` with a section per pane and a `common` section, so the words of the window can be read and reworded in one place and a later translation has one file to replace. Sentences that take a value are small functions in the same object. Modules import `S` and never write interface text inline. The 0.1.0 shell's few labels (the status bar, the theme switch) stay where they are until those files change for another reason.

---

## A pane can be opened with arguments · 0.2.0 (src/shell/bus.ts, src/shell/shell.ts, src/shell/types.ts, src/shell/index.ts)

Check opens a file at a line in the Project pane, and New opens the project it made; both need to hand the next pane something. form.ext does this with `ctx.openPane(id, args)` and a `pane.open` event every pane hears. Here `ctx.openPane(id, args)` shows the pane and then calls the handlers that pane registered with `ctx.onOpen(id, cb)`; only the named pane hears it, and nothing is called when there are no arguments, so the sidebar's plain `openPane(id)` is unchanged. A handler that throws is logged and does not stop the others. `onOpen` returns its unsubscribe for the pane's cleanup. Arguments are not put in the hash: a reload opens the pane, not the file at the line, which is the state the engine does not keep either.

---

## Lists are patched by key, in a box that does not change · 0.2.0 (src/shell/keyed.ts, src/styles/lists.css, src/shell/index.ts, src/main.ts)

Every list in the window (recent projects, tree rows, findings, review clauses) goes through `patchList(box, items, spec)`. The box holds only keyed children (`data-key`). A row whose key is gone is removed; a new key gets a row from `spec.create`; every row is passed to `spec.update`, which writes through the compare-first helpers, so a row whose data did not change is not touched; a row is moved only when it is not already where the order puts it. The box is never emptied and refilled, so a second answer equal to the first changes nothing in the page, and focus and scroll stay where they were.

`.list` is the box around the rows and one `.list-state` overlay. The overlay sits on the reserved area (`--list-min-rows` rows of `--row-h`), and `listState` flips the list's `data-state` between `loading`, `empty`, `error` and `ready` and writes the overlay's sentence; loading, empty and error therefore all hold the same box, and the first rows replace the overlay without moving what follows. `.list.fixed` keeps that height for good and scrolls inside, for a list with something under it (Home's recent projects), so a long list never pushes the next card down either. `aria-busy` follows the loading state.

---

## Buttons and fields · 0.2.0 (src/styles/controls.css, src/main.ts)

form.ext's `.btn` and `.field` come over now that panes have actions and a form, adapted to this window's tokens: `.btn` (28 px), `.btn.primary` in the app's accent with `--on-accent` ink, `.btn.ghost`, `.btn.lg` (32 px), `.btn.icon` (square), and `.btn-row`. A field is a label, the `.input`, a `.field-hint` that reserves one line, and a `.field-error` that is always `--error-h` tall and one line with an ellipsis, so a refusal from the engine appears under its field without moving the field below it. `.field-line` puts an input and a button on one row (the folder and its Choose button). An invalid input only changes its border colour. form.ext's select carries its arrow as an image with a colour written into it; no select is used here (the kind is typed), so none is copied. The sheet loads after `components.css`.

---

## Sizes for lists, the tree and the viewer · 0.2.0 (src/styles/tokens.css)

The new panes' boxes are fixed before data arrives, so their sizes are tokens: `--page-wide` (the Project and Check panes, which need room for a tree beside a viewer and for a file column), `--row-h` (a recent project: two lines of text and its buttons), `--finding-h` (a finding: the rule over the message), `--clause-h` (one contract clause), `--tree-row-h` and `--tree-indent` (one tree row and one level's step), `--tree-w` and `--browser-h` (the tree column and the height of the tree and viewer together, which scroll inside themselves and never grow the page), `--code-line-h` and `--gutter-w` (the viewer's line height, which is also how far one line scrolls, and its line number column), `--error-h` (the line under each field that holds the engine's refusal, reserved when empty), and `--list-min-rows` (how many rows a list reserves while it loads or is empty, so the list holds the same box in all three states). `--line-mark` is the accent at 16%, the viewer's mark on the line a finding points at; it follows the theme through `--accent`.

---

## Icons for projects, files and the check · 0.2.0 (src/icons.ts)

Fourteen icons join the set, each a hand-written path set on the same 24 grid at stroke 1.75 in `currentColor`: `plus` and `new` (a square holding a plus, the New pane), `folder` and `folder-open` (a folder in the tree, and the Open folder action), `file`, `chevron` (a tree row's expander, turned by CSS when open), `close` (forget a project), `play` (run the check), `arrow`, `project` (a framed layout, the Project pane), `contract` (a page with a tick, the Check pane), `shield` (a clause that holds), `review` (a clause left to an owner), and `warn` (a SHOULD that does not hold). None is borrowed art, and none is a three-star sparkle.

---

## Delete, and a longer wait where the work is long · 0.2.0 (src/engine.ts, src/shell/types.ts, src/shell/shell.ts)

`engine.del` sends `DELETE` with the window key, for `DELETE /api/projects/{id}`, which forgets a project and deletes no file. `get` and `post` take an optional wait in milliseconds: the 3 s default suits health and lists on loopback, but making an app from the template and running the contract check read and write many files, so their callers pass a longer one. A wait that runs out is now told apart from no answer at all (`code` `timeout` against `unreachable`), so a slow check does not say the engine is down. `ShellContext.engine` gains `del` and the two optional waits.

---

## Engine errors carry a code and a field · 0.2.0 (src/engine.ts)

The engine's project routes answer a refusal as `{"error": {"code", "message", "field"}}`, where `field` names the request field at fault (`name`, `id`, `folder` and so on) or is empty. `EngineError` now carries `code` and `field` beside the status and the message, so the New pane can put a refusal beside the field it belongs to instead of in one line at the foot of the form. A body in FastAPI's own shape (`detail`) or with a top-level `message` is still read as before, so the health route and the window key route are unchanged.

---

## Ports move to 6269, 6270 and 8269 · 0.2.0 (vite.config.ts, src/engine.ts)

The owner chose new ports on 26 November 2026: the window serves on 6269, previews on 6270 and proxies `/api` to the engine on 8269, replacing 5660, 5661 and 8660. `engine.ts` names the same engine origin and treats 6269 and 6270 as the window's own ports, so `engineAddress()` still tells the Vite server and the preview apart from an engine that serves the built window. `FORMANYTHING_PORT` still moves the proxy target. The entries below that describe the current ports are corrected in place; the 0.1.0 entry on the move to the 5660 block is left as the record of that move. The engine, the setup scripts and the desktop shell are moved by their own lanes.

---

## Spacing and sizes come from tokens · 0.1.0 (src/styles/tokens.css, src/styles/components.css, src/styles/statusbar.css, src/styles/sidebar.css, src/panes/home/home.css)

A review found raw lengths in component CSS. Spacing: the note glyph's `margin-top: 2px` and the sidebar nav's `gap: 2px` had no step on the scale (`--sp-1` is 4px), so one step was added below it, `--sp-hair: 2px`, and both use it. Sizes: the chip's 22px height, the chip icon's 12px, the status bar button's 20px height and the Home mark's 48px had no size token; `--chip-h`, `--icon-xs`, `--status-item-h` and `--icon-xl` were added beside the existing size tokens rather than borrowing spacing steps of the same number, so a change to the spacing scale never resizes a control. Rendered sizes are unchanged. A grep of every CSS file outside `tokens.css` then found no raw length left in a margin, padding, gap or inset and no raw colour; what remains are 1px borders, the 2px focus ring, the scrollbar's 8px width and the 7px status light, which are line and mark widths, not spacing. `index.html` keeps its two literal ground colours on purpose: they paint before any style sheet loads, which is the zero-flash rule. `npm run typecheck` and `npm run build` pass.

---

## The splash page · 0.1.0 (public/splash.html)

`tauri.conf.json` declares a `splash` window on `splash.html` (360 by 200, transparent, undecorated), and `src-tauri/src/reveal.rs` runs `window.formanythingSplashDone && window.formanythingSplashDone()` in it once the main window has painted and 2.6 s have passed since launch, waits 220 ms, then shows the main window and closes the splash. The page was missing, so the splash had nothing to load. It is form.ext's `frontend/public/splash.html` adapted as a new file: a 16 px rounded card on `#0a0a0a` (the shell's `BACKGROUND`, so the native ground and the page agree and no frame of another colour shows), the words "Starting FormAnything" and the family gradient bar, which eases from 4% to 92% over 2.6 s, the same length as the shell's `SPLASH_MIN`. `formanythingSplashDone` freezes the bar where the ease has it, then lets it run to full width in 200 ms, inside the shell's 220 ms wait. With reduced motion the bar sits at 92% and fills without a transition.

The mark is the top bar's own (`MARK` in `src/icons.ts`), inline as SVG with `currentColor`, no image file. The splash cannot load the style sheets, so the token colours are written in: the mark in `--hue-app` (`#8fe147`), the words in `--ink-soft` (`#a4a4a4`), the bar's track in `--edge` (`#2a2a2a`), the type in `--font-ui`'s stack. Nothing on it blinks or changes colour; the only motion is the bar's one ease.

---

## One variable moves the engine and the proxy · 0.1.0 (vite.config.ts)

Vite read `FORMANYTHING_ENGINE_PORT` for its proxy target while the engine, its boot scripts and the desktop shell read `FORMANYTHING_PORT`, so an engine moved with `FORMANYTHING_PORT` left the window proxying to the default port and every `/api` call failed. form.ext names the engine's variable `FORMEXT_PORT` in its engine, shell, launcher and documents, which gives `FORMANYTHING_PORT` here; its Vite config reads a second name, `FORMEXT_BACKEND_PORT`, which is the same split and is not copied. `vite.config.ts` now reads `FORMANYTHING_PORT`, and `setup/lib.sh` exports it, so one setting moves both.

---

## Ports move to the 5660 block · 0.1.0 (vite.config.ts, src/engine.ts)

The window and its preview were first given the two lowest ports of formsubstrate's block, which owns 5650 to 5659 (formslot's contract, section Ports, and formsubstrate's own `vite.config.ts`), so the two apps could not run side by side; the engine sat in the matching 8000s place. The family keeps its blocks by tens: 5620 formMCP, 5630 formskills, 5640 formslot and form.ext, 5650 formsubstrate, 5660 FormAnything. The window now serves on 5660, previews on 5661 and proxies `/api` to the engine on 8660; `engine.ts` names the same engine address and treats 5660 and 5661 as the window's own ports. The older entries below are corrected in place.

---

## Checks run · 0.1.0 (the whole folder)

Ran here: `npm install` (22 packages, 0 vulnerabilities), `npm run typecheck` (no errors), `npm run build` (30 modules; the index, one style sheet, the entry script and the desktop shell's ready call as a separate chunk). `npm run dev` served the index on the window's port, `/src/main.ts` and a font answered 200, and `/api/health` answered 502 through the proxy with no engine; with a stand-in on the engine's port answering the agreed health body, the same request through the proxy answered 200 with that body. The server was then stopped.

Not run: the window in a browser or in the desktop shell, so neither the reveal nor the Engine card's change from down to up was seen, and the zero-flash check under 4x CPU throttling was not done. No docs pane was made: there is no manual yet to show.

---

## Home · 0.1.0 (src/panes/home/index.ts, src/panes/home/home.css)

The first pane, order 0. A head with the mark, the name, one line on what the app is and the window's version; an Engine card; and an "In this build" card that says in plain words what FormAnything does and that this build is the window and the engine, with the operations to come as their own panes. There are no buttons: New, Project, Check and the rest arrive with the engine's operations, and a button before then would do nothing.

The Engine card shows what the engine says about itself, nothing the window decides: a chip and a State row (Checking, Reachable, Not reachable), the address the window calls, the engine's version and the app name it answers as, and a note. The note tells a person what to do: when the engine is down, the reason and how to start it (`./formanything` from the repository folder) and that the page updates by itself; when it is up but its version is not the window's, that the two differ and should be started from the same folder; when both agree, that they do. The markup is written once at mount and holds every row with a placeholder ("Not known yet"); after that the pane only writes text, `data-tone` and `data-empty`, through the compare-first helpers, so a health answer changes words and colours in boxes that were already their final size (the chip has a minimum of 13 characters, rows are fixed height, the note reserves two lines). The pane subscribes to the engine watcher and returns the unsubscribe as its cleanup.

---

## The note's glyph has its own box · 0.1.0 (src/styles/components.css)

A `.note` is now `.note-glyph` (a fixed 16 px box) and `.note-text`. Changing the note's icon replaces only the SVG inside the glyph box and changing its sentence only the text node, so neither touches the other and the paragraph itself is never rebuilt.

---

## setHtml compares with what it wrote · 0.1.0 (src/shell/dom.ts)

`setHtml` compared the new markup with `innerHTML`, but the browser serialises SVG differently from the source string (`<path/>` reads back as `<path></path>`), so every icon write looked like a change and replaced the element. It now remembers, per element, the last string it wrote and skips an equal one. Markup is only ever written into an element through this helper, so the remembered string is the element's content.

---

## The index, the theme before first paint and zero flash · 0.1.0 (index.html, src/main.ts)

The index holds every shell region in its final element: `header.fa-top` (the brand button, the drag region, the theme switch), `aside.fa-side` with its `nav`, `main.fa-main` (the pane host) and `footer.fa-status` (engine, address, version). Script never adds or removes a region; it fills them. `main.ts` imports the style sheets in cascade order (tokens, base, scrollbars, layout, top bar, sidebar, status bar, components) and calls `boot()`.

How the first frame is the final frame, as designed (it was not looked at in a browser here, see below):

1. Theme. An inline script in the head, before any style sheet, reads `localStorage['formanything.theme']`, sets `data-theme` and `color-scheme` on the root, and on macOS inside the desktop shell adds `has-overlay-titlebar`. The inline critical style paints the page ground in the chosen theme (`#111111` or `#ecebe6`, the only colour literals outside `tokens.css`, kept equal to `--ground` because no sheet is loaded yet). So the very first paint is the right ground in the right theme, never white and never the other theme.
2. Hidden until whole. `#app` is `visibility: hidden` in the critical style, which keeps its layout (so fonts load and boxes are measured) but draws nothing. In development Vite injects the sheets from script, so before script runs the regions have no styles; hiding them means that state is never seen. `boot()` builds the panes, the sidebar and the status texts, mounts every pane, and only after the fonts are ready and the first health answer is in (or 600 ms) adds `app-ready` on the next frame. The window appears once, complete.
3. Fonts. All five faces are preloaded and `font-display: block`, so no text is drawn in a fallback face and then reflowed.
4. Reserved space. Every box that script fills later has its size before it is filled: the status bar's engine item is a fixed 22 characters, the fact list's rows are fixed height with one-line values, the note reserves two lines, chips have a fixed height, icons sit in fixed boxes, and panes keep a stable scrollbar gutter. A later engine answer only changes text, an attribute and colours.
5. No re-render. Writes compare first (`setText`, `setAttr`, `setHtml`), the engine watcher tells the page only of a change, and switching pane or theme flips one attribute; no live container is emptied and rebuilt.

Not done: the visual check. No browser can be throttled in this sandbox, so a hard reload under 4x CPU throttling (the Phase 1 exit criterion) was not watched or measured. It should be done on a desktop with the engine up and with it down, in both themes.

---

## Components · 0.1.0 (src/styles/components.css)

The shared pieces a pane builds from, only those a pane uses today: `.pane-page` (a centred column of `--page-max`), `.card` with `.card-head`, `.chip` with a `data-tone` of `up`, `down`, `wait` or `accent`, `.kv` (a two-column list of facts) and `.note` (an icon and a sentence). Each is sized so that what script writes into it cannot change its box: a chip has a fixed height, every `.kv` row is `--ctl-md` tall with its value on one line and an ellipsis, and a `.note` reserves two lines of text whether it holds one line or two. A tone changes colour, never size. form.ext's buttons, fields, tabs and tables come over when a pane first needs them.

---

## Boot · 0.1.0 (src/shell/shell.ts, src/shell/index.ts)

`boot()` runs in this order while `#app` is still hidden: find the panes, build one section per pane and one sidebar button per pane, paint the top bar's mark and the theme switch, fill the status bar's address and version, mount every pane, open the first pane (hash, then the last pane, then Home), start the window key and the engine watcher. It then waits for the fonts and the first health answer, at most 600 ms, and reveals the window on the next animation frame by adding `app-ready` to the body. If the engine answers within that time (it normally does, on loopback), the first frame shows its real state and version; if not, the first frame shows "starting" in boxes already sized for the answer, which is then written in place. Inside the desktop shell the window also calls the shell's `app_ready` command on the frame after the reveal, so the native window can stay hidden until the page is complete; the call is ignored if the shell has no such command.

`src/shell/index.ts` is the surface a pane imports from (`../../shell`): the two types, the compare-before-write helpers, `icon`, `mark` and `VERSION`. Panes reach the engine only through `ctx.engine`.

---

## The status bar · 0.1.0 (src/shell/status.ts, src/styles/statusbar.css)

Three items, all present in the index at their final size: the engine (a dot and a label), the engine's address in the code face, and the app's name and version at the right. The engine item has a fixed width of 22 characters, wider than its longest label ("Engine not reachable"), so "Engine starting" becoming "Engine 0.1.0" moves nothing beside it; the address and version items keep minimum widths for the same reason. The dot is amber while the first check runs, green when the engine answers as FormAnything, red otherwise. The item is a button that checks again at once (the watcher also checks on its own), and its tooltip carries the reason when the engine is down. Only the dot's `data-state`, the label's text and the tooltip are ever written, each only when it changes.

---

## The sidebar · 0.1.0 (src/shell/sidebar.ts, src/styles/sidebar.css)

One button per discovered pane, in pane order, built while the window is still hidden, so the list is complete in the first frame. A pane's `icon` is a name from `icons.ts` or a whole `<svg>` string. Each button has a fixed height (`--nav-h`) and an ellipsis label, so a long title never wraps or pushes the next row. The current pane is marked with `aria-current="page"` (the raised row and the accent icon), changed on the two buttons concerned and nowhere else. The column is a fixed `--sidebar-w`; a rail mode like form.ext's waits until there are enough panes to need it.

---

## The top bar · 0.1.0 (src/shell/topbar.ts, src/styles/topbar.css)

Three columns: the app's mark and name (a button that opens Home, as the app name does in every family title row), a drag region that takes the rest, and the right-hand group, which in 0.1.0 holds only the theme switch, a 28 px cell. On macOS inside the desktop shell the title bar is an overlay, so the index's inline script adds `has-overlay-titlebar` before first paint and the bar starts after the traffic lights (`--traffic-w`); doing it later would slide the brand sideways on the first frame. The mark and the switch's icon are painted into boxes whose size the sheet fixes. No menu bar and no command palette yet: they come with Phase 4's command catalogue, and an empty menu would be a control that does nothing.

---

## Panes and the pane host · 0.1.0 (src/shell/types.ts, src/shell/panes.ts, src/styles/layout.css)

A pane is a folder `src/panes/<name>/` whose `index.ts` exports `pane: PaneDef` (`id`, `title`, `icon`, `order`, `mount(el, ctx)`, which may return a cleanup) and imports its own style sheet. The shell finds every pane with `import.meta.glob('../panes/*/index.ts', { eager: true })`, so adding a pane is adding a folder and no core file changes; a module without a pane, or a second pane with an id already taken, is skipped with a console warning. Panes are sorted by `order`, then title. Phase 4's suggested orders: home 0, new 10, project 20, spec 30, check 40, family 50, build 60, submit 70, docs 80, preferences 90.

The host is `main.fa-main`, a grid cell of fixed size. Each pane gets one `section.fa-pane[data-pane=id]` absolutely filling it, and every pane is mounted before the window is shown, so the first paint already holds each pane's final skeleton and switching panes only flips `data-active` (one attribute on the old section, one on the new). A pane that throws in `mount` shows an error state in its own section and the rest of the window keeps working. The selected pane is in the hash (`#/home`) and in `localStorage['formanything.pane']`, and the page title follows it.

`ShellContext` gives a pane `engine.get`, `engine.post`, `engine.address()`, `engine.watch(cb)`, `openPane(id)` and `version`; it is the only door from a pane to the engine, which keeps the rule that the window renders engine state and dispatches and holds no truth of its own.

`layout.css` is the window grid: top bar `--title-h`, sidebar `--sidebar-w`, status bar `--statusbar-h`, all from tokens, with `minmax(0, 1fr)` tracks so a long word in a pane can never widen a column.

---

## The theme switch · 0.1.0 (src/shell/theme.ts)

Two themes, dark (the default) and light, chosen by the button at the right of the top bar. Switching sets `data-theme` and `color-scheme` on the root and stores the choice in `localStorage['formanything.theme']`; every colour follows through the tokens, so no element is rebuilt or re-rendered, only restyled. The button shows the theme it switches to (a sun in dark, a moon in light), its label says so, and `aria-pressed` is true in light; its icon is replaced only when it changes. A second window of the same origin follows a switch through the `storage` event. The choice is read again before first paint by the index's inline script, which this module mirrors.

---

## The engine client · 0.1.0 (src/engine.ts)

`engine.ts` is the only file that calls `fetch`. The engine is `http://127.0.0.1:8269` and the address is found as form.ext finds it. When the page was loaded over http (the Vite server on 6269, the preview on 6270, or the engine itself serving the built window, which is how form.ext's desktop shell opens its window) every call goes to `/api/...` on the page's own origin: Vite's proxy carries it to 8269 in development, and in the packaged app the origin already is the engine, so the browser never makes a cross-origin call and the engine needs no CORS rule. When the page was loaded any other way (a `tauri:` or `file:` origin, should the shell ever load the bundled files directly) calls go to `ENGINE_ORIGIN` itself. `engineAddress()` names the engine for the interface: the page's host when the engine served it, otherwise `127.0.0.1:8269`.

The window key follows form.ext's `window-key.ts` with this app's names. The desktop shell injects `window.__FORMANYTHING_WINDOW_KEY` for the engine's origin only; the window reads it once and deletes it. A source run has no shell, so the window keeps the key in `sessionStorage` (`formanything.window-key`) or claims it once with `POST /api/window/key`. Every write (any method but GET and HEAD) carries `X-Formanything-Window-Key`; a 403 on a write in a source run claims once more and retries once, which recovers after the engine restarts with a new key. Unlike form.ext, a key that could not be claimed because the engine was still starting is claimed again on the next write instead of never. 0.1.0 makes no write, but the guard is in place before the first one lands, because a route without it opens the engine to any local page.

Health is `GET /api/health`, answering `{"ok": true, "app": "formanything", "version": "0.1.0"}`. The watcher asks at boot, every 10 s while the engine is up, every 3 s while it is down, and when the window regains focus or the network; at most one probe runs at a time. A body without `ok`, `app` and `version` counts as down with a sentence saying so, and an engine of another app on the port counts as down and names that app, because a person who started form.ext's engine on the wrong port should be told, not shown a green light. A proxy error (status 500 and up) is the same as no answer. Subscribers hear only a change: a status equal to the last one is not sent, so a steady engine causes no work in the page. Every call times out after 3 s.

---

## Writing into the page without re-rendering · 0.1.0 (src/shell/dom.ts, src/shell/storage.ts)

Every write the shell and the panes make into a live element goes through `setText`, `setAttr` or `setHtml`, which compare first and write only when the value differs. A health check that answers the same thing every few seconds therefore touches nothing: no text node is replaced, no attribute mutation fires, no style is recalculated. `esc` escapes anything placed into markup. `storage` wraps `localStorage` because it throws in some private modes and in a webview with storage off; a failed read is the default and a failed write is dropped. Keys are prefixed `formanything.`.

---

## Icons · 0.1.0 (src/icons.ts)

Every icon is a hand-written 24 by 24 stroke path set, drawn with `currentColor` at stroke 1.75 inside one `<svg>` template, so an icon takes the colour of the text around it and follows the theme with no rule of its own. `home`, `sun` and `moon` are form.ext's paths; `engine` (two stacked units), `check`, `error`, `wait` and `panes` (the fallback for a pane that names an icon the set does not have) are new. The app mark is a rounded square holding a capital A, stroke only, drawn on a 32 grid. There is no icon library and no three-star sparkle glyph, which the family bans. Icons are only ever placed into a box whose size the style sheet fixes, so painting one never moves anything.

---

## The version site · 0.1.0 (src/version.ts)

`VERSION` is the window's one version string; the status bar and Home read it. It is written by hand at each release beside `package.json` and `src-tauri/tauri.conf.json` (the site formcompiler reads), never read from `package.json` at build time, so a release bump is a visible single-line change in each file.

---

## Scrollbars · 0.1.0 (src/styles/scrollbars.css)

Thin scrollbars in the edge colour on a transparent track, in both engines' syntaxes, so a scrolled pane looks the same in the desktop webview and in a browser. form.ext hides scrollbars outright; this window shows them, because Phase 4's file tree and check report are long lists a person needs to see the extent of. A pane reserves the gutter (`scrollbar-gutter: stable` on `.fa-pane` in the shell sheet), so content that grows past the pane's height does not narrow the page by a scrollbar's width.

---

## Fonts and the base sheet · 0.1.0 (public/fonts, src/styles/base.css)

Inter 400, 500 and 600 and JetBrains Mono 400 and 500, latin woff2, are copied from the two `@fontsource` packages into `public/fonts` (the same bytes form.ext ships) and declared with `font-display: block`. The index preloads every one of them, so the first text is drawn in its final face and never reflows when a font arrives; with `block` the browser keeps text invisible for the short wait instead of drawing a fallback and swapping it. Both faces are OFL-1.1. The base sheet is the reset, the type defaults read from tokens and four small utilities; no colour in it is a literal.

---

## Tokens · 0.1.0 (src/styles/tokens.css)

One file holds every colour, space, radius, type size, control size and layer of the window. The palette is the family's Studio Dark as form.ext and FormPortal carry it (`#111111` ground, `#050505` main, `#0c0c0c` bars, `#2a2a2a` edges, `#f7f7f7` ink), cut down to the names this window reads; the light theme is the family's warm paper (`#ecebe6`) under `:root[data-theme="light"]`, overriding the same names, so no rule anywhere knows which theme is on. Dark is the default whatever the system says.

FormAnything's hue `--hue-app` is `#8fe147` in dark and `#4d9310` in light: hue 92, the middle of the widest free gap (74 to 109) between the saturated hues in FormPortal's `app-hues.json` (FormSlide and FormDAM sit on either side). It is the accent here (the focus ring, the current page's icon, the app mark and the version chip), with dark ink on it in dark and white in light. The owner may change it; it is one line per theme, and FormPortal's file will need the same value when the app is listed.

Layers are one named scale: `--z-base` 0, `--z-raised` 100, `--z-shell` 300, `--z-menu` 400, `--z-scrim` 500, `--z-dialog` 600, `--z-palette` 700, `--z-toast` 800, `--z-tooltip` 900, with `--z-pane` an alias of the base. The numbers match the family's site scale, so a module copied from another app keeps its place. No other file writes a number into `z-index`.

---

## Ports, proxy and the compiler · 0.1.0 (vite.config.ts, tsconfig.json)

The window serves on 6269 and previews on 6270, both with `host: false` (loopback only) and `strictPort`, so a busy port fails loudly instead of moving the window somewhere the engine and the desktop shell do not expect. `/api` is proxied, WebSocket included, to the engine on `127.0.0.1:8269`, so in the browser the window calls the engine on its own origin, exactly as the packaged app does when the engine serves the built window (form.ext's arrangement). `FORMANYTHING_PORT`, the variable the engine itself reads, moves the proxy target with it when an engine runs on another port. TypeScript is strict with unused locals, unused parameters and missing returns as errors; `vite.config.ts` is outside the checked set because it reads `process.env` and the window carries no Node types.

---

## Package and pinned versions · 0.1.0 (package.json, package-lock.json)

The window depends on three runtime packages and three build packages, each pinned to the exact version form.ext 0.11.0 uses: `@fontsource/inter` 5.3.0 and `@fontsource/jetbrains-mono` 5.3.0 (OFL-1.1, the family's two faces), `@tauri-apps/api` 2.11.1 (MIT or Apache-2.0, only for the desktop shell's ready call), and for building `vite` 8.3.5 (MIT), `typescript` 7.0.2 (Apache-2.0) and `@tauri-apps/cli` 2.11.4 (MIT or Apache-2.0). form.ext's editor, terminal and test packages are left out: there is no editor in this app, the dock arrives in Phase 4 and no tests are written. `npm install` resolved 22 packages; the lock file is committed so every machine gets the same tree. Among Vite's transitive packages the CSS minifier's platform builds are MPL-2.0, used unedited as in every family app.
