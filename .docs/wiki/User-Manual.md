# User Manual

This manual is for the person using FormAnything. FormAnything is the Form family's app studio: you and an agent program make a whole Form app in it, from an idea or a working template, through a clean-room specification, the Form App Contract check and the build, to a submission for formanything-registry. It never pushes, signs or opens the pull request; you run those last commands yourself.

The full manual, with every button's name, is `docs/MANUAL.md` in the repository. The window shows the same file under **Docs** (Help, Docs), and **Alt+Shift+H** opens it at the pane you are on. These wiki pages follow it, describe FormAnything v0.13.0, and link back to it. In these pages Ctrl means Cmd on a Mac and Alt means Option.

## The window at a glance

| Part | Where | What it does |
| --- | --- | --- |
| Title bar | the top | the mark and the menus (File, Edit, View, Project, Build, Window, Help), the open project's name, and five buttons: Home, Search, the agent dock, the theme and Preferences. On Windows and Linux also Minimise, Maximise or Restore and Close |
| Sidebar | the left | Home, Ideas, Projects, Family, and under Learn, Docs; Preferences and Help at the foot |
| Project workspace | the main area, once an app is open | a toolbar with the steps (Overview, Brief, Family, Spec, Check, Build, and Submit at the right), a one-line guide, three columns and a bottom panel with Problems, Build Log and Activity |
| Status bar | the bottom | the engine, the open project, the pane, the problems found, Follow, Agents, missed questions and the version |
| Agent dock | bottom or right, Ctrl+J | Chat, terminals, the agent programs, the Assistant and Agent calls |

[[Manual-Window-and-Menus]] has every part and every menu item.

## The pages of this manual

| Page | What it covers |
| --- | --- |
| [[Manual-From-an-Idea]] | from an idea to an app: the brief, the guide that hands each stage to an agent, rounds, trust and Follow |
| [[Manual-The-Steps]] | New, Family, Spec, Check, Build and Submit, each by the window, the command line and an agent tool |
| [[Manual-Building]] | the Build pane's steps, the desktop build and what a computer needs for it |
| [[Manual-Submitting]] | what a submission needs, the registry folder, and the commands you run |
| [[Manual-Window-and-Menus]] | the title bar, sidebar, workspace, status bar, and every menu |
| [[Manual-Keyboard-Shortcuts]] | the command palette and every key |
| [[Manual-Preferences]] | every section of Preferences |
| [[Manual-Agent-Dock]] | the dock, the agent programs, the Assistant, and the questions agents ask you |
| [[Manual-Android]] | FormAnything on an Android tablet or phone |

## Common tasks

### Make an app from an idea

1. Open **Ideas** (Alt+0). Type the idea in **What do you want to make?**
2. Press **Work it out with an agent**, choose the program, and answer its questions; or fill in the brief yourself.
3. Press **Settle the brief**. New opens filled in. Choose the folder and press **Create app**.
4. In the workspace, press the guide's main button to hand the next stage to the agent. Try each item when the agent stops and tick it in **Items** when it works.

### Make an app without an idea

1. Press **New App** (Alt+Shift+N). Type a one-word name such as TideChart, a folder that exists, a kind and a summary.
2. Press **Create App**. The app opens on Overview.
3. Press **Run the Check** (Alt+Shift+C). A new app passes every MUST clause.

### Open an app you already have

1. On Home press **Open Folder** (Alt+Shift+O), type the folder's full path and press **Open**. Nothing in the folder is changed.

### Build and run the app

1. Open **Build** (Alt+9). Choose a step at the left (Doctor first, then Install) and press **Start**; **Build all** runs the steps in order. The **Run App** tab's **Run** starts the app and **Stop** ends it. See [[Manual-Building]].

### Prepare a submission

1. Make the app's folder a git repository and push it to a public GitHub repository.
2. Open **Submit**, choose the **Registry folder** (a clone of formanything-registry) and fill in **The credit**, then press **Prepare** and **Check**. The **Commands** tab prints what to run; run it yourself. See [[Manual-Submitting]].

## Desktop differences

- **macOS:** the menus are the Mac's own at the top of the screen, with FormAnything's application menu (About, Hide, Quit); the in-window menu row is never shown. Not run on a Mac yet.
- **Windows and Linux:** FormAnything draws its own title bar with the menus and the window buttons; drag it to move, double-click to maximise, drag any edge to resize. On Linux, Preferences, **Use the desktop's titlebar** brings the desktop's own back. Nothing was run on Windows yet.
- **Linux AppImage:** Preferences, Appearance has **Applications menu**, whether FormAnything is in the desktop's applications menu.
- **In a browser:** `./formanything` opens the window at http://localhost:6269. Only one window can change things at a time; a second one can only look.
- **Android:** see [[Manual-Android]].

The developer pages start at [[Home]].
