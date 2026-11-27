# The FormAnything manual

FormAnything is the Form family's app studio: you and your agent make a whole Form app in it, from a working template to a submission to formanything-registry. This manual walks through the window as it is at version 0.4.0, pane by pane, in the order the sidebar lists them, then the agent dock. Every pane is also a set of tools an agent can call; `skills/formanything-driving` tells an agent how, and `AGENTS.md` where to start.

## Contents

- [The window](#the-window)
- [Home](#home)
- [New](#new)
- [Project](#project)
- [Family](#family)
- [Spec](#spec)
- [Check](#check)
- [Build](#build)
- [Submit](#submit)
- [The agent dock](#the-agent-dock)

## The window

Start FormAnything from its folder with `./formanything` (on Windows `formanything.bat`); the window opens on http://localhost:6269 and the engine answers on 127.0.0.1:8269. The desktop app opens the same window.

- **The top bar** shows the owner's mark and the name on the left and the theme switch on the right. The window is dark by default; the switch turns it light and back. A sentence appears in the middle of the bar when something needs saying, such as that the window can only read (below).
- **The sidebar** has two groups. **Studio** holds Home, New and Project, the places you come back to. **Steps** holds Family, Spec, Check, Build and Submit, in the order an app goes through them. The pane you are on is marked.
- **The status bar** at the foot shows whether the engine answers and its version, its address, FormAnything's own version, and **Agents**, which opens the agent dock; once tabs are open in the dock it shows how many, as "Agents · 1".

**One window at a time.** The engine works with one window. If FormAnything is already open in another browser tab or window, a second one opens with the sentence "FormAnything is already open in another window. Use that one: this window can look but not change anything." It shows everything but cannot change anything. A few seconds after the first window has closed, the second one takes over on its own: the sentence goes and it works fully. Reloading the window you are using never loses its hold.

## Home

Home is where FormAnything opens. Under the large mark and the version are three cards.

- **Start** has **New app**, which takes you to New with the cursor in the Name field, and **Open folder**, with a **Folder path** field: type the full path of a folder on this computer that already holds a Form app, then **Open**. FormAnything adds it to your projects; nothing in the folder is changed.
- **Recent projects** lists the projects FormAnything remembers, newest opened first, with each one's version, kind and when it was opened. **Open** makes it the open project and goes to Project. The cross forgets it: the project leaves the list and no file is deleted or moved. With no projects the card says how to make one.
- **Engine** says whether the engine answers, its address and version, and what it answers as, and whether the window and the engine are the same version.

## New

New writes a working Form app from the template: it boots, and it keeps the Form App Contract from its first minute. Fill the form and press **Create app**.

| Field | What to put |
| --- | --- |
| Name | The app's display name, one word of letters and digits, such as TideChart. |
| Id | The registry name and catalogue id. It is made from the name as you type; change it if you like. Lower-case letters and digits, no hyphen. |
| Folder | The full path of a folder that already exists. The app is made in a new folder inside it, named by the id. In the desktop app you can also choose the folder. |
| Identifier | The desktop bundle identifier, in reverse domain form. It is made from the id; use your own domain if you have one. |
| Kind | One word or two for the kind of work, such as charts. |
| Summary | One line that says what the app does. |
| Licence | Apache-2.0. The template writes this licence; the owners weigh the licence at review. |
| Window port, Engine port | Left empty, the template's own ports are used (window 6280, engine 8280). Choose your own pair, such as 6300 and 8300, so two apps you make do not collide. |

Each field says under it what it wants, and a value the template would refuse is named there before anything is written. While the app is written the button says "Writing the app"; then FormAnything opens the new app in Project.

The new folder has no git repository. Make one, commit and push to a public GitHub repository before the Submit step.

## Project

Project is the open app. The step panes all work on the project open here; with none open, Project says so and points to Home and New.

- **The head** gives the app's name and folder, and its version on the right.
- **The details** list Name, Id, Folder, Version, Identifier, Ports (window, preview and engine, as the app's own files set them), Licence, Kind and when it was opened. If the folder has been moved or deleted, a line says the folder is not there any more.
- **The band under the details** leads on from the last check: before the app has been checked it asks you to check it first, since the build is for an app that keeps the contract; once it passes it says so. **Open Build** goes to Build.
- **Files** shows the app's folder as a tree on the left (installs and build output are left out; a link is shown as a link and never followed) and a read-only viewer on the right: choose a file to read it, with line numbers. A file that is not text, or the start of a very large one, is said so. **Refresh** reads the folder again. **Claude Code here** opens Claude Code in the dock, in the app's folder, with FormAnything's tools connected.
- **The Form App Contract** lists every clause, section by section, each with MUST or SHOULD, whether the checker or an owner's review checks it, and its state from the last check (Not checked, Holds, Fails, Does not hold, At review). **Run the check** checks the app here; **Open Check** goes to the full report.

## Family

Family is the Form family seen as a source of working parts: which public Form apps there are, what your app may take from each, and their source to read.

- **Fetch the list** (top right) reads one public file, `family.json`, and keeps a copy on this computer. FormAnything asks first, in a small dialog that names the address: no code is fetched and nothing is sent. **The family list** card then says where the list is read from, when it was fetched, how many public apps there are, how many sources are pulled here, and the folder of local clones when one is set. Without the network the kept copy is used and the card says so.
- **Where code may come from** gives three counts for the open project, **take**, **read only** and **review**, the project's licence, and the rule in one sentence: an Apache-2.0 app takes code only from Apache-2.0 family repositories; a GPL-3.0-only app may take from any; anything else is for the owners' review. A licence outside the registry's eight is named here too.
- **Apps** lists every public app with a filter by name, kind or licence: its kind, licence, the verdict for your app (Take, Read only, Review), what it offers (MCP, Skills, Dock, Ext, crossed out where it offers none) and whether its source is here. Choose a row to see the app on the left.
- **The chosen app** shows its summary, repository, licence, newest release, any folder with a licence of its own, and once pulled the tag and commit, where it came from, when, and how many files and how large. **Pull the source** brings the source at the released tag into FormAnything's data folder, read only, never into your project; FormAnything asks first, saying what will be fetched. **Pull again** and **Remove** follow; Remove deletes only that copy.
- **Pulled source** lists the sources on this computer with their tag and commit, where they came from and when.
- **Search pulled source** searches every pulled source at once, or one app, for a symbol or phrase, optionally only in files matching a pattern such as `*.py`. Results come by app and file, with the tag and commit read and two lines around each match, and each file carries the verdict for your app. **Record as borrowed** opens the Spec step with that file ready to record as a borrowed part, after you have taken code from it; it needs a project open.

A part whose verdict is Read only is for reading: describe what it does in your own words and write your own code. Recording it does not make it allowed, and the Spec checklist fails while it is in the app.
