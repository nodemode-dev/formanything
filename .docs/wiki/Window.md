# Window

The window is FormAnything's interface: vanilla TypeScript built by Vite, with no framework. It holds no state of its own beyond layout choices. It reads everything from the engine, draws it, sends the person's clicks back, and listens on the engine's live channel to patch what changed in place. The user-facing description is [[Manual-Window-and-Menus]].

## Layout

| Path | What lives there |
| --- | --- |
| `frontend/src/main.ts` | the entry |
| `frontend/src/engine.ts` | the engine client: the address, the window key, requests and refusals |
| `frontend/src/shell/` | the frame: `shell.ts`, `titlebar.ts` and `topbar.ts`, `menubar.ts` and `menus.ts` (the seven menus as data), `native-menu.ts` (the macOS menu bar), `commands.ts` and `command-sets.ts` (the command registry and every command with its key), `keys.ts`, `sidebar.ts`, `status.ts`, `panes.ts`, `approval.ts` (the question an agent's call raises), `missed.ts`, `theme.ts`, `ui-scale.ts`, `browser-menu.ts` (no browser menu on right-click but where text is typed), `platform.ts` and `android.ts` (the form factor), `live.ts` (the engine's live channel), `announce.ts` (screen reader announcements) |
| `frontend/src/panes/` | one folder per pane: `home`, `idea`, `projects`, `new`, `project` (Overview), `brief`, `family`, `spec`, `check`, `build`, `submit`, `docs`, `prefs` |
| `frontend/src/workspace/` | the project workspace: `toolbar.ts` (the project chip and the step buttons), `columns.ts`, `bottom.ts` with `problems.ts` and `activity.ts`, `steps.ts` |
| `frontend/src/guide/` | the guide line: the path from idea to submission (`path.ts`), its store, Items and the fault form; the stage texts it hands to agents come from the engine (`backend/app/templates/stages/`) |
| `frontend/src/follow/` | Follow: going to the page an agent works on, and when not to |
| `frontend/src/palette/palette.ts` | the command palette |
| `frontend/src/dock/`, `frontend/src/dock-adapter.ts` | the family's shared agent dock (its contract is `frontend/src/dock/CONTRACT.md`) and FormAnything's wiring of it |
| `frontend/src/assistant/` | the Assistant and the Termux agents tab on Android |
| `frontend/src/providers.ts` | the language model providers client |
| `frontend/src/strings.ts`, `frontend/src/version.ts` | every sentence the window shows, and the version |
| `frontend/src/styles/`, `frontend/src/assets/` | the tokens and stylesheets, the inline icons |

## How it works

`shell.ts` builds the frame once: title bar, sidebar, the pane host, the status bar and the dock. Each pane is a `PaneDef` (id, title, icon, group, order) mounted when first opened and patched afterwards. The sidebar's order gives the panes their Alt+digit keys; Ideas has Alt+0 and Preferences Ctrl+, of their own.

Every menu item, palette entry and key is a command in `command-sets.ts`. `menus.ts` lists the menus as command ids, so the in-window menu bar, the macOS native menu, the palette, Preferences, Keys, Help for This Pane and the Assistant all read one list. A command can be blocked with a reason, which the menu shows greyed with that reason.

When an agent's call needs the person, the engine says so on the live channel and `approval.ts` shows the question with Deny, Allow once and, where allowed, Always allow in this project. The window never decides for the person.

On Android the Kotlin shell sets `window.__FORM_PLATFORM__` (os, form, keyboard) before the first script, and the window lays out for desktop, tablet or phone from it.

## The contract

1. The window holds no state the engine does not have. A pane reads from the engine and patches in place; it never re-renders wholesale, so nothing flashes.
2. Every action is a command with a title, a menu label, and a key where it has one, so the palette, the menus, Keys and the Assistant see it.
3. Every sentence the window shows is in `strings.ts`.
4. Colours, spacing and every `z-index` come from the tokens; icons are inline `currentColor` SVG.
5. Source files carry no comments; the reasoning is in `frontend/HASHOUT_LOG.md`.

## Gotchas

- The guide's program menu lists Grok Build as Grok (`frontend/src/guide/strings.ts`), while the dock and the palette say Grok Build.
- A browser window claims the engine's window key once per engine start, from the `#claim=` address the launcher prints. A second tab can only look.

## Related

[[Architecture]] · [[Engine]] · [[Manual-Window-and-Menus]] · [[Manual-Keyboard-Shortcuts]]
