---
name: window-and-tokens
description: Builds a Form app's window the family way, in vanilla TypeScript with no framework, where panes register with the shell, every colour, space and layer comes from tokens, icons are inline currentColor SVG, and nothing flashes or shifts. Use when adding a pane, a panel, a top bar tool, a window command with keys, a token or an icon, and when verifying zero DOM flash headless under 4x CPU and network throttling.
---

# Window and tokens

## Purpose

Add the app's own parts to the window so the first frame is already the final layout, every value comes from the one tokens file, and the window keeps no truth of its own. Hands back the new parts, their styles and icons, a clean type check and build, and a throttled reload with a layout shift score of 0 and a screenshot that was looked at.

## Preconditions

An installed app (`sub-skills/start-an-app/SUB-SKILL.md`). The commands the part will call exist in the engine (`sub-skills/engine-and-commands/SUB-SKILL.md`): a pane renders engine state and dispatches commands; it never changes the document itself. Read `frontend/HASHOUT_LOG.md` first.

## How the window is put together

- **`frontend/index.html`** puts `data-theme="dark"` on `html`, sets the page background in a small inline style, reads the stored theme (`localStorage` key `[id].theme`) in an inline script before any stylesheet or module, links every sheet, and keeps `#app` hidden until the shell is mounted and the fonts are ready (contract 4.8).
- **`frontend/src/app.ts`** is the composition root. `startApp()` writes `SHELL` once (top bar with menu and tools, side panel, main area, status bar), then calls every hook registered with `onShellMounted(fn)` with the hosts `topbar`, `tools`, `menu`, `menuButton`, `panel`, `main`, `status`, `root`. Then it loads the catalogue and the document, opens the live channel and reveals the app.
- **Parts register themselves.** Each is a module under `frontend/src/ui/` that calls `onShellMounted`; `frontend/src/main.ts` imports each once for its side effect. Adding a part is a new file and one import line, never an edit spread through the core (contract 4.12).
- **State comes from stores.** `ui/doc-store.ts` (`docStore.onChange` gives the document and the ids that changed or went), `io/catalogue.ts` (`catalogue.onChange`, `catalogue.all()`, `catalogue.find(name)`). Subscribe; never poll.
- **Changes go out as commands.** `ui/run.ts`: `runCommand(name, params)` sends the engine command with the window key and resolves to true or false; `invoke(cmd)` opens the parameter dialog for a catalogue command. The view updates when the revision comes back, not before.
- **Patch in place.** `ui/dom.ts`: `patchList(container, items, {key, create, update})` keeps rows by key and moves or updates only what changed; `setText`, `setClass`, `setHidden`, `setDisabled`, `setTitle`, `setAttr`, `setHtml` write only when the value differs; `el(html)` and `q(root, selector)` build and find.
- **Window commands** (buttons, menu items, keys, the palette) are added once with `commands.add({id, title, summary, icon, group, keys, enabled, run})` from `ui/commands.ts`. Keys are written like `Mod+Shift+Z`, in the order `Mod`, `Alt`, `Shift`, key: `Mod` is Command on a Mac and Ctrl elsewhere, `Alt` is Option on a Mac, a chord matches only with exactly its modifiers, and `keyLabel` writes the words for the system (`Shift+Cmd+Z` on a Mac, `Ctrl+Shift+Z` elsewhere), so no string says Ctrl or Cmd itself. A key the system or text editing owns (Mod+Q, W, H, M, C, V, X, A, Tab, Space and the like) is refused when the command is added. An element with `data-cmd="[id]"` runs that window command on click.

## Tokens

`frontend/src/styles/tokens.css` is the only place a value is defined: colours (`--bg-*`, `--text-*`, `--accent-*`, `--surface-*`, `--line-*`, `--ok`, `--warn`, `--danger`), spacing (`--space-*`), radii, fonts and sizes (`--fs-*`, `--fw-*`), control and icon sizes, the shell's measures (`--topbar-h`, `--panel-w`, `--status-h`, `--row-h`), and the layer scale `--z-under` to `--z-overlay`. The dark values sit on `:root` and `[data-theme="dark"]`, the light values on `[data-theme="light"]`.

- Every sheet under `frontend/src/styles/` uses `var(--...)` only. A raw colour outside a custom property definition is reported (4.16); a numeric `z-index` outside the tokens file, or a numeric `zIndex` in TypeScript, fails a MUST (4.7).
- A page that cannot read the tokens file (the splash in `frontend/public/`, a page the desktop shell writes as a string) declares the tokens it uses once, as custom properties under the tokens' own names and values, and reads them with `var()`; a change to a token is copied there by hand. The template's splash and crash page are the form.
- When no token fits, add one to `tokens.css`, in both themes when it is a colour, and log why in `frontend/HASHOUT_LOG.md`.
- `styles/dock-tokens.css` maps the app's tokens onto the dock's; the dock's own sheet is never edited.

## Icons

`frontend/src/ui/icons.ts` holds `ICONS`, each a hand-written 24 by 24 SVG body drawn with `stroke="currentColor"`, and `icon(name)`, which wraps one in a `span.ui-icon`. Add an icon by writing its paths yourself and adding one entry; use it as `icon('[name]')`. No icon package (a dependency whose name contains `icon` fails 4.10), no copied icon art, never another product's glyph, and no three-pointed sparkle.

## Adding a pane, step by step

1. Write `frontend/src/ui/[name].ts`. In `onShellMounted(({ hosts }) => { ... })` write the part's whole structure into its host once, with every heading, empty line, count and button it will ever show, so nothing appears or moves later.
2. Fill it from a store: `docStore.onChange(...)` or `catalogue.onChange(...)`, then call the same paint once with the current value. Patch with `patchList` and the setters; never assign `innerHTML` to a live container to change one node.
3. Send changes with `runCommand('[area].[verb]', {...})`. Disable the control while the promise is open with `setDisabled`, and let the document's change repaint the view.
4. Add `import './ui/[name]';` to `frontend/src/main.ts`, with one edit.
5. Write `frontend/src/styles/[name].css` with tokens only and link it in `frontend/index.html` beside the other sheets, with one edit.
6. Register any button, menu item or key with `commands.add(...)`.
7. A new region of the shell (a second panel, a tab strip) is a change to `SHELL` in `app.ts` and the grid in `styles/shell.css`. Make it only when no host fits; reserve its space in the first frame.
8. Check: in `frontend/`, `npm run typecheck` and `npm run build`; boot the app; run the throttled check in `references/throttle-check.md` on load and on the part's own interactions; look at the screenshot. Log the decision in `frontend/HASHOUT_LOG.md` in the same commit.

The app's harness pack (`skills/[id]-harness/sub-skills/add-pane/SUB-SKILL.md`) carries the same steps for the app's own agents.

## The zero-flash rules

- Every container exists in its final layout before the first paint: the shell is one string written once, each part writes its structure once at mount.
- Data fills nodes in place; a live container is patched, never rebuilt.
- Space for anything that comes later is reserved from the first frame (an empty line with its height, a fixed-width count), or it overlays on a token layer.
- The theme is set before any sheet loads; the app is revealed only after the shell is mounted and the fonts are ready.
- The desktop shell opens a hidden splash first and shows the main window once it has painted (4.9).

## Gate

Done when `npm run typecheck` and `npm run build` exit 0; `formapp.py validate` reports nothing under 4.7, 4.8, 4.10 or 4.16; the throttled check prints a score of 0 on load and on every interaction built, with the screenshot read and described; and `frontend/HASHOUT_LOG.md` has the entry. A check that could not run (no browser) is reported as not run.

## Hands back

The files added, the tokens and icons added, the type check and build result, the throttled check's JSON line, and what the screenshot showed.

## Owned resources

- `references/throttle-check.md`: the headless check under 4x CPU and network throttling, the interaction variant, and the usual causes of a shift. Open before calling any window change done.
