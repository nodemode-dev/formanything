# The window and the menus

This page names every part of FormAnything's window and every menu item, as v0.15.0 shows them. The sections "The window", "The project workspace" and "The menus" of `docs/MANUAL.md` say the same at more length.

## The parts of the window

| Part | What is in it |
| --- | --- |
| Title bar | at the left the mark and the menus; in the middle the open project's name, and a sentence when something needs saying (for example that this window can only look); at the right **Home**, **Search** (the command palette), **the agent dock**, **the theme** (dark and light) and **Preferences**. On Windows and Linux, then Minimise, Maximise or Restore and Close |
| Sidebar | the mark, the name and "by nodemode.ai"; **Home**, **Ideas** and **Projects** (each with a count), **Family**; the group **Learn** with **Docs**; **Preferences** and **Help** at the foot. Drag its edge to make it 180 to 420 pixels wide; the arrow on the edge hides and shows it |
| Project workspace | the toolbar with the project chip (switch, open, make or close a project) and the steps **Overview**, **Brief**, **Family**, **Spec**, **Check**, **Build**, with **Submit** at the right; the guide line; three columns whose side widths you drag (double-click a splitter to reset); and the bottom panel with **Problems**, **Build Log** and **Activity** |
| Status bar | the engine and its version, the open project, the pane or file, the last check's problems, **Follow**, **Agents** (with the number of tabs), missed questions, a trust in force, and FormAnything's version |

Each step button has a dot: faint for nothing yet, hollow for to do, orange while under way, the tick colour when done, red when failed or stuck, amber when it cannot go yet.

## The menus

On Linux and Windows the menus are in FormAnything's own title bar. On a Mac they are the Mac's own at the top of the screen, after the FormAnything menu (About FormAnything, Hide FormAnything, Quit FormAnything). An item that does not apply is greyed, with the reason, such as "Open a project first". F10 opens the menus from the keyboard; the arrow keys move, Enter runs and Escape closes.

### File

| Item | Keys |
| --- | --- |
| Home | Alt+1 |
| Projects | Alt+2 |
| New App | Alt+Shift+N |
| Start from an Idea | Alt+0 |
| Open Folder | Alt+Shift+O |
| Open Recent (the last eight projects, or No Recent Projects) | |
| Save a Copy (only on Android, where Open Folder is left out) | |
| Close Project | |
| Preferences | Ctrl+, |

### Edit

Undo (Ctrl+Z), Redo (Ctrl+Shift+Z), Cut (Ctrl+X), Copy (Ctrl+C), Paste (Ctrl+V) and Select All (Ctrl+A). They work on the box you are typing in.

### View

| Item | Keys |
| --- | --- |
| Search (the command palette) | Ctrl+K |
| Switch to Light Theme, or Switch to Dark Theme | Alt+Shift+T |
| Hide the Side Panel, or Show the Side Panel | Alt+Shift+B |
| Show the Bottom Panel, or Fold the Bottom Panel | |
| Zoom In, Zoom Out, Actual Size | Ctrl+=, Ctrl+-, Ctrl+0 |
| Follow the agent, or Stop following the agent | Alt+Shift+F |
| Go Where the Agent Is | |
| Ask the Engine Again | |

### Project

Overview, Brief, Family, Spec, Check, Build and Submit (the steps; all but Family need an open project), then **Write the Brief**, **Review**, **Run the Check** (Alt+Shift+C) and **Claude Code in the Project**.

### Build

The launcher's steps for the open app: **Doctor**, **Install**, **Desktop Toolchain**, **Window Build**, **Engine Freeze**, **Cargo Check** and **Desktop Build**; then **Build All**; then **Run** and **Stop**. One step runs at a time; a step that cannot run says why.

### Window

**Minimise**, **Maximise or Restore**, **Agent Dock** (Ctrl+J), **Assistant**, and **Move the Dock to the Right** or **Move the Dock to the Bottom** (Alt+Shift+D), and **Show the Agent Dock Tour Again**. This menu is new in v0.13.0; the dock's items used to be in View.

### Help

**Docs**, **Keys** (Preferences at the list of keys), **The App Contract** (opens Check), **Help for This Pane** (Alt+Shift+H) and **About FormAnything**.

## Commands that are only in the palette

The command palette (Ctrl+K) lists every command with its menu and key. A few are only there: **Install Claude Code**, **Install Codex**, **Install Cursor**, **Install Antigravity**, **Install Grok Build**, **Install OpenCode** and **Install Ollama**, and going to each pane by name. See [[Manual-Keyboard-Shortcuts]].

## One window at a time, and a lost engine

The engine works with one window. A second window or tab shows "FormAnything is already open in another window. Use that one: this window can look but not change anything." If the engine stops answering, the title bar says so and the status bar reads "Engine not reachable"; the window picks up again by itself when the engine is back.

Related: [[User-Manual]] · [[Manual-Preferences]] · [[Manual-Agent-Dock]]
