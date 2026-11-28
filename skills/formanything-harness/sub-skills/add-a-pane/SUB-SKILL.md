---
name: add-a-pane
description: "Adding or changing a pane of FormAnything's window without a flash: a folder under frontend/src/panes/[name]/ that exports its PaneDef with its sidebar group (Studio or Steps) and order and registers itself, markup in its final layout before the first paint, filling nodes in place from engine state, strings in strings.ts, icons as inline currentColor SVG in icons.ts, colours, spacing and layers from tokens.css, and the throttled headless look that proves it. Use for a new pane, a change to Home, New, Project, Family, Spec, Check, Build or Submit, or any window change that shifts, flickers or keeps its own state."
---

# add-a-pane

## Purpose

Add a view of the engine's state that paints complete in its first frame and never moves. Hands back the pane folder, the engine routes it reads and writes, and the look that shows a layout shift of 0.

## Preconditions

`laws-and-logs` is loaded and `frontend/HASHOUT_LOG.md` read. The engine already has the operations the pane needs (`add-an-operation`): a pane never computes or keeps what the engine owns.

## How panes are found

`frontend/src/shell/panes.ts` finds every `frontend/src/panes/[name]/index.ts` with `import.meta.glob`, takes its exported `pane`, sorts by `order` (then title), gives each one a `section.fa-pane` in the pane host, and mounts every pane once at boot. The sidebar is built from the same list. Adding a pane is adding a folder; no core file lists panes.

## The sidebar's groups and the order

The sidebar has two labelled groups, in the order a person works, **Studio** and **Steps** (since 0.4.0), and since 0.5.0 a third, unlabelled group under a rule at the foot, `foot`, which holds Docs and Preferences. Both group containers and their headings are already in `frontend/index.html` (`.fa-side-group[data-group="studio"]` and `[data-group="steps"]`), so the first paint has the final height; `frontend/src/shell/sidebar.ts` only appends each pane's button into the group its `group` field names, in `order`. Set both fields on every pane:

| Pane | `order` | `group` |
| --- | --- | --- |
| Home | 0 | studio |
| New | 10 | studio |
| Project | 20 | studio |
| Family | 30 | steps |
| Spec | 35 | steps |
| Check | 40 | steps |
| Build | 50 | steps |
| Submit | 60 | steps |
| Docs | 90 | foot |
| Preferences | 95 | foot |

Pick an `order` between the neighbours it belongs between (a step between Check and Build takes 45). `group` is `'studio'`, `'steps'` or `'foot'` (the `PaneGroup` type in `frontend/src/shell/types.ts`); a pane that leaves it out falls into Steps when its `order` is 30 or more and Studio below that, but a pane should say its group. A fourth group is a change to `index.html`, the type and `sidebar.css` together, with its heading in place before the first paint, and is logged in `frontend/HASHOUT_LOG.md`. The `icon` is a name in `frontend/src/icons.ts`.

```ts
import './tides.css';
import { qs, S, setText } from '../../shell';
import type { PaneDef, ShellContext } from '../../shell';

function node(tag: string, cls: string, text = ''): HTMLElement {
  const el = document.createElement(tag);
  el.className = cls;
  el.textContent = text;
  return el;
}

function render(el: HTMLElement): void {
  const page = node('div', 'pane-page tides');
  const head = node('header', 'pane-head');
  head.append(node('h1', 'tides-title', S.tides.title), node('p', 'muted tides-lead', S.tides.noProject));
  page.append(head, node('dl', 'kv tides-rows'));
  el.append(page);
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  render(el);
  const lead = qs(el, '.tides-lead');
  return ctx.projects.watch(() => {
    const open = ctx.projects.current();
    setText(lead, open ? open.name : S.tides.noProject);
  });
}

export const pane: PaneDef = { id: 'tides', title: 'Tides', icon: 'tides', order: 45, group: 'steps', mount };
```

The existing panes write their markup as one template string with `esc()` around every value and `icon()` for each glyph (read `render` in `frontend/src/panes/check/index.ts`); either way, the whole layout exists before `mount` returns.

`ShellContext` gives the pane `engine` (`get`, `post`, `del`, `address`, `watch`; the window key goes on writes by itself), `projects`, `checks`, `live` (the engine's live channel), `openPane` and `onOpen` (another pane can open this one with arguments, as Family opens Spec with a search hit to record), `dock` (open it, or start Claude Code with a prompt) and `version`. Read `frontend/src/shell/types.ts` for the current shape rather than this example.

## Commands and keys

A pane that a person should reach by key, or that offers an action, adds to the window's one command list rather than listening for keys itself. `frontend/src/shell/commands.ts` holds the list, `command-sets.ts` registers the commands in four groups (go to a pane, project, window, agents), and `ctx.commands` hands the list to panes, so the palette (`frontend/src/palette/`, opened with Ctrl+K) and Preferences' Keys card always show the keys `frontend/src/shell/keys.ts` answers. A command may carry `keys` (`mod` is Ctrl, or Cmd on a Mac; Alt is Option), a `blocked()` that gives the reason it cannot run now, `owner: 'dock'` for a key the dock module answers itself, and `palette: false`.

For the Mac:

- A chord is a physical key code and matches only with exactly the modifiers it names.
- `frontend/src/shell/platform.ts` answers "is this a Mac?" once; nothing else reads the platform.
- A key written in a sentence takes its words from the function the palette uses, never a literal "Ctrl" in `strings.ts`.
- The system's and text editing's chords (Cmd+Q, W, H, M, C, V, X, A and Z) are refused at registration.

Panes take Alt with a digit and actions Alt+Shift with a letter; `keys.ts` does nothing while a dialog or the dock's guide is open or the key's target is inside the dock. Every pane gets an "Open" command made from the panes in sidebar order (`command-sets.ts`), and the first nine take Alt+1 to Alt+9; a tenth has the palette only, so a new pane placed before Docs moves the keys of the panes after it, and the manual, the Preferences card and this skill name the keys in one place each. The palette is markup in `index.html` outside the grid, on the `--z-palette` layer, with a fixed number of rows written in place; never add a node to it while a person types.

## Following an agent, the guide, and handing text to an agent

- **Follow.** The engine names each agent call's pane by the operation's prefix (`add-an-operation`, `backend/app/services/follow.py`), and `frontend/src/follow/` moves the window there, so a pane registers nothing. The pane's job is to show an agent's change in place: re-read on its feature's event on the live channel (`idea.changed`, `project.checked`, `projects.changed` and the family, spec, build and submit events), patch the nodes that changed, and never rebuild the pane or take the focus of a field the person is typing in. The window is held still while a field has the focus, so a pane that reads while the person types must keep their text.
- **The guide strip.** A step pane carries the strip from `frontend/src/guide/`: one store reads the path (`stage_list`) for the open project and every strip paints from it. Mount it in the pane's final layout from the first paint: nine equal cells, two lines reserved for the next sentence, fixed button widths from `tokens.css`. Its panels (items, read, fault) open only on a press and never close by themselves.
- **Handing text to an agent.** The window never writes a prompt: a hand-off reads FormAnything's text from the engine (`stage_prompt`, `idea_prompt`) and sends it through `ctx.dock.program(kind, text)`, which shows an open tab of that program in the current project's folder and puts the text in, or opens one with the text as its first message; `openNext(opener)` makes the next tab open through a route of the pane's own (the Idea pane uses it for a tab in the idea's folder). Nothing goes before a press, and Read shows the exact text first.
- **Approvals.** The approval question is drawn by `frontend/src/shell/approval.ts`, which the dock adapter feeds; a pane never draws its own. Trust is shown there, in the status bar and in Preferences, and is given only by the window's own answer with the window key. A pane must not offer any other way to grant it.
- **Own files.** Put a pane's strings and styles in its own folder (`panes/idea/strings.ts`, its own stylesheet) and edit a shared file (`strings.ts`, `icons.ts`, `tokens.css`, the sidebar's list) for the one line that hooks it in, committed at once.

## Zero flash, in practice

- **Render once, fill in place.** `render` writes the whole pane in its final layout, with every container, label and empty state already there and sized. After that, change nodes with `setText`, `setAttr`, `setHtml` on the one node that changed. Never assign `innerHTML` to a live container to change one value, never remove and re-add a list to change one row (`patchList` from `shell/keyed.ts` patches a list by each row's `data-key`).
- **Reserve space.** A value that arrives later goes into a box that already has its final size (a fixed row in a `dl`, a list with its empty-state height). Text that changes length sits in a fixed-width slot.
- **No pane-owned truth.** The pane shows what the engine said last and dispatches; it re-reads after a `live` event or the answer to its own write. A pane that keeps its own copy breaks `cli` and the MCP server, which must see the same state.
- **Strings** go in `frontend/src/strings.ts` under the pane's key; no sentence is written inline.
- **Icons** are hand-written inline `currentColor` SVG paths added to `frontend/src/icons.ts`, drawn on the same 24 by 24 grid and stroke as their neighbours. No icon library, and never a three-star sparkle.
- **Styles** go in the pane's own CSS file, imported from its `index.ts`. Every colour, space, size, radius, font size and `z-index` is a token from `frontend/src/styles/tokens.css` (layers are `--z-base` to `--z-tooltip`; a new layer is a new token there). Dark is the default; check the light theme too.
- **Controls** are real `button`, `input` and `select` elements with labels, reachable by keyboard; a pane opened from another moves focus to its first useful control.

## Procedure

1. Write `frontend/src/panes/[name]/index.ts` and its CSS whole, and add the strings and icons in single-region edits.
2. `cd frontend && npm run typecheck && npm run build`.
3. Start an engine of your own and look (`verify`, Looking at the window): `scripts/look_window.py --url http://127.0.0.1:$FORMANYTHING_PORT/ --click '[data-nav="[name]"]'` for the sidebar entry, then each control you built with another `--click`. Read the screenshot; check the light theme with `--light`.
4. Every shift above 0, on load or after an interaction you built, is fixed before the commit; so is every console error.
5. A `frontend/HASHOUT_LOG.md` entry in the same commit: what the pane shows, which operations it calls, and what the look measured.

## Common issues

- **A shift when data arrives.** A container was empty with no height before the answer; give its empty state the filled state's size.
- **A shift on the first paint of the whole window.** A font or icon loaded late, or a pane was built after first paint; every container must be in `index.html` or the pane's `render`, before the window is revealed.
- **The pane shows stale data after the command line changed something.** It is not listening to `live`; the engine emits `projects.changed` and `project.checked`.
- **A shift only when a second window is open.** That is the second-window refusal, not the pane (`verify`).

## Gate

The type check and build pass; the look on a freshly started engine shows a shift of 0 on load and after each interaction built, no console error, both themes read; the HASHOUT entry is in the commit.

## Hands back

The pane's folder, the operations it uses, and the look's numbers and screenshot paths.
