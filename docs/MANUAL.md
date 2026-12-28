# The FormAnything manual

FormAnything is the Form family's app studio: you and your agent make a whole Form app in it, from a working template to a submission to formanything-registry. This manual walks through the window as it looks now: the menu bar, the sidebar, the project workspace with its toolbar, columns and bottom panel, then each pane in the order a person meets them, then the agent dock. Every pane is also a set of tools an agent can call; `skills/formanything-driving` tells an agent how, and `AGENTS.md` where to start.

## Contents

- [From an idea to an app](#from-an-idea-to-an-app)
- [The window](#the-window)
- [Ideas](#ideas)
- [Home](#home)
- [Projects](#projects)
- [New](#new)
- [The project workspace](#the-project-workspace)
- [Overview](#overview)
- [Brief](#brief)
- [Family](#family)
- [Spec](#spec)
- [Check](#check)
- [Build](#build)
- [Submit](#submit)
- [Docs](#docs)
- [Preferences](#preferences)
- [The menus](#the-menus)
- [The Form App Contract](#the-form-app-contract)
- [The command palette and keys](#the-command-palette-and-keys)
- [The agent dock](#the-agent-dock)
- [On Android](#on-android)
- [Missed questions](#missed-questions)
- [Bringing an app up to the starter](#bringing-an-app-up-to-the-starter)
- [Follow](#follow)
- [What is not proven](#what-is-not-proven)

## From an idea to an app

This is a walk for a person who has never built software and has only an idea. You do not write code. You say what you want, an agent does the work in front of you, and you decide, try and tick. Every pane named here has its own section further down.

### Before you start

- Start FormAnything with `./formanything` from its folder, or open the desktop app. With no project yet, the window opens on Ideas.
- Install at least one agent program: Claude Code, Codex, Cursor, Antigravity or Grok (the dock's Install button runs the maker's install line for you when you press it). Open it once in an ordinary terminal and sign in, as its own instructions say. FormAnything never signs in for you.
- Press **Agents** in the status bar at the foot of the window (or Ctrl+J, Cmd+J on a Mac) to see the dock. A button for each installed program shows in its head.
- A folder for your apps: any folder that already exists, such as `Documents/apps`.

### 1. Say the idea

Open **Ideas** in the sidebar. Under "What do you want to make?" write the idea in your own words, as long or short as you like. "A viewer for tide tables that shows one day on one screen, free and open" is enough to start.

Choose a program beside **Work it out with an agent** and press the button. A tab opens in the dock with FormAnything's own first message, and the agent asks you a few questions, one at a time. Answer them in the tab, in plain words. You can say "I don't know" and ask what it would suggest.

While you answer, the window shows the brief fill in on the Ideas page: the name, the kind, a one-line summary, who it is for, what it stands in for, your rules, and a list of what a person must be able to do. You do not have to use an agent: every field can be typed by hand.

### 2. Read the brief and settle it

Read every field. Change anything that is not what you meant: each field saves itself as you type. The list is the most important part. Put the item to build first at the top, and word each one as something a person can do and you can see, such as "Open a tide table file".

When the line beside **Settle the brief** has nothing left that is needed, press it. Only you can settle; an agent cannot. FormAnything takes you to New. If you change your mind later, **Reopen to change** makes the brief a draft again.

### 3. Make the app

**New** is already filled in from your brief. Choose the **Folder**, press **Create app**, and FormAnything writes a working app from its template and opens it in its own workspace, on Overview. The brief is tied to the app and stays with it. If the agent in the idea's tab offers to make the app and you agree, you answer one question, which always asks, and the app is made the same way. The new folder is not a git repository yet; the Submit step needs one, and it is yours to make.

### 4. Hand each stage to the agent

Under the toolbar of the project workspace, the **guide** is one line: where the app is on the way (Idea, Made, Spec, Items, Check, Run, Desktop, Papers or Submit), what to do next, and one button for it. The steps on the toolbar carry a small dot that says where each stands. After a new app, the next thing is the specification.

Press **Hand the specification to Claude Code** (or the program you chose in the menu at its right). Press **Read the text** first if you want to see what the agent will be told. A tab opens in the dock in the app's folder and the agent starts. You never copy a prompt: FormAnything writes it from your brief.

The specification is the app's clean-room papers: what it does and where every behaviour came from. The agent reads public sources and writes them.

### 5. Watch the window follow

While the agent works, the window goes to the page its work concerns: Spec while it writes the specification, Family when it reads the family's apps, Check, Build, Submit. The status bar says who is doing what, for example "Claude Code · checking", and the page the agent is on has a dot, on its toolbar button or in the sidebar.

The window never moves while you are typing or just after you chose a page yourself. When the agent asks you a question, the window shows the page the question is about behind it. To stop it moving at all, press **Follow** in the status bar (Alt+Shift+F). The Follow section below says all of it.

### 6. Answer the agent's questions

When the agent wants to change your files, FormAnything asks in a box in the middle of the window: who is asking, in which project, what it will do, and why it asks. There are three answers.

- **Deny** says no.
- **Allow once** runs that one step. The specification alone can ask dozens of times.
- **Always allow in this project** runs this program's steps in this project without asking, until you take it back in Preferences, under Trusted agents. Each step is still listed in Agent calls in the dock.

Choose Always allow when you are happy with what the agent is doing. Three kinds of step still ask every time, and the box shows no Always button for them: making a new app, anything in Submit, and stopping a build that agent did not start. It is only for an agent in the dock, only for this project, and only you can give it.

If you are away and a question waits 90 seconds, nothing is run and the agent is told you did not answer, that you can see what it asked, and that it may ask again once. The status bar then shows "1 missed question". Open it to read what was asked and press **Allow when it asks again** to let that one exact step run once, or **Dismiss**. The section "Missed questions" below says all of it.

### 7. Read the specification

When the agent is done, press **Spec** on the toolbar. The checklist "What the registry will ask for" says what is done. Read the Goal, the Non-goals and the Features. If something is wrong, write the section yourself and press **Save**, or say so to the agent in its tab. The specification is yours.

### 8. Try each item and tick it

The guide now says "Next is item 1 of N" and offers **Build the next item** with its title. Press it. The agent builds that one thing and marks it "being built" in the guide's list. It cannot mark it done.

When it stops, try the item for real. In **Build**, press **Start** on Install if you have not, then **Start** on Run: the card shows the address where your app answers. Press **Open** on it, once, and do the thing the item says in the window that opens; if you need a fresh look, reload that window. Press **Stop** when you have done.

If it works, open **Items** in the guide and tick the box. The guide moves to the next item. Then press the button again. Go on until every item is ticked.

### 9. Say what went wrong

If it does not work, do not guess the cause. Press **Say what went wrong** and fill the three boxes in your own words: **What I did** (the steps, in order), **What I saw** (what happened, word for word where there was a message) and **What I expected**. Fill at least the first two and press **Send to** the program. The agent finds the cause and fixes it. **Continue** just tells it to carry on if it stopped early. Try the item again and tick it when it works.

### 10. Check

Open **Check** and press **Run the check**. It reads your app against the Form App Contract, clause by clause. "The contract passes: build it." means you can go on. When it fails, press **Hand the failed check to** your agent: the text lists the clauses that failed and the agent fixes them. Run the check again until it passes.

### 11. Build

Open **Build**. Press **Start** on **Doctor** first: it reads this computer and says what it lacks, such as a tool, and where to get it. Then press **Build all**, which runs each step this computer can run, one after the other, and stops at the first failure. Each step keeps a log.

If a step fails, press **Hand the failed step to** your agent. If a step says **Cannot run here**, that is the computer, not the app: install the tool it names. The desktop app is made for the system you are on only.

### 12. The papers, and submitting

Open **Submit**. It lists twenty-one things the registry needs and says what is missing. The papers are the clean-room statement, the sources and the instead-of line: if they are what is missing, press **Hand the papers to** your agent. For the other missing items press **Hand what Submit lacks to** it. The items that are only yours are not given to the agent: the public repository on GitHub, pushing the app to it, and your name and contact under **Save credit**.

When nothing is missing, press **Prepare** and then **Check**. FormAnything writes the submission folder from your own files, runs the registry's checks on this computer, and gives you the git commands to run yourself. FormAnything never pushes, never signs, and never opens the pull request: you do those, in your own terminal.

An agent's calls to Prepare, Check and Choose always ask you first, even if you chose Always allow. That is the last of the three kinds that always ask.

### 13. Round after round

An agent builds exactly the list you gave it, and a list written before the app exists is never the whole of what a person needs. So the work goes in rounds. The items you settled are round 1. When you have ticked every one, the guide's next thing is **Review round 1**: the agent starts the app and uses it as a person who has never seen it, walks each item and says what such a person would trip on, goes through a list of what people expect of any desktop app (undo and redo, copy and paste, keys they can change, settings remembered, recent files, help inside the app and so on), and, if the brief says what the app stands in for, compares what a person can do there, from public descriptions only. It changes nothing and builds nothing. It ends by proposing what round 2 should add.

Press **Brief** on the toolbar. The proposals wait at the foot of the list under "Proposed for round 2", with what the review said. **Accept** takes one into the brief, **Drop** leaves it out, and the arrows move any item. When nothing waits and round 2 has items, **Start round 2** becomes pressable, and the guide offers the first item of round 2. An agent proposes; only you accept, order and start. Each round ends in a review, and you decide when the app is enough: no review is forced on you, and Check, Build and Submit stay open the whole time.

### 14. Bringing an app that already exists

An app made before FormAnything kept a brief, such as one made with an earlier version, has none. In **Ideas**, find it under "Your ideas" as "Made before briefs: no brief yet" and press **Write this project's brief**; **Write a Brief** is also on **Brief** in the project's own workspace. The agent reads the README, the specification and the app itself, and writes the brief from what the app is. Each item it finds already working carries a line saying where the agent saw it work, shown as "Found built:". Items it thinks are missing are proposed, not added. Look at what it found, then press **Tick what the agent found built**: a list shows every item first, and pressing **Tick these** marks them all done. Settle the brief, then Review the round as above.

Apps made from the starter before some of its faults were fixed show **Starter fixes** with a count in the guide. Press it and the agent is handed those fixes one at a time, with what a person sees when each is missing. The count falls as the fixes land. Section "Bringing an app up to the starter" below says how FormAnything tells.

### If something looks wrong

- Nothing moves when the agent works: Follow may be off. Press **Follow** in the status bar.
- Agent calls in the dock show what each agent asked for and how each ended, trusted or not.
- The Docs pane is this manual. Alt+Shift+H opens it at the page you are on.

## The window

Start FormAnything from its folder with `./formanything` (on Windows `formanything.bat`); the window opens on http://localhost:6269 and the engine answers on 127.0.0.1:8269. The desktop app opens the same window. Started a second time on the same data folder, it hands over to the copy already running and exits; started with another `FORMANYTHING_HOME`, it opens its own window and engine. When it cannot start (a data folder that cannot be written, one another copy holds, or the engine missing), a dialog says what to do. It keeps its window's stored state between starts because its engine answers on the port it had last time. Run on Linux only so far; not run on macOS or Windows.

- **The title bar** is one bar across the top. At the left are the name and the menus **File**, **Edit**, **View**, **Project**, **Build** and **Help** (see "The menus"). In the middle is the open project's name, and a sentence appears there when something needs saying, such as that the window can only read (below). At the right are five square buttons: **Home**, **Search** (the command palette), **the agent dock**, **the theme** and **Preferences**. The window is dark by default; the theme button turns it light and back. In the desktop app on a Mac the menus are the Mac's own, at the top of the screen, and the in-window menu row is not shown.
- **The sidebar** starts with FormAnything's mark, its name and "by nodemode.ai". Under it are **Home**, **Ideas** and **Projects**, each of the last two with a count, and **Family**. A group called **Learn** holds **Docs**, which shows this manual. At the foot are **Preferences** and **Help**, which opens Docs at the keys. The pane you are on is marked. **Ctrl+K** opens the command palette, and Alt with a number goes to a pane (see below).
- **The project workspace** is what the main area becomes when you open an app, from Projects, from Home or from the sidebar's Family. It has a toolbar at the top, a one-line guide under it, three columns, and a bottom panel. The steps of the work, Overview, Brief, Family, Spec, Check, Build and Submit, are buttons on the toolbar and no longer rows of the sidebar. "The project workspace" below describes it.
- **The status bar** at the foot has a fixed place for each thing, so a text that changes never moves the next one. From the left it shows whether the engine answers and its version, the open project, the pane or file you are on, the problems found by the last check, **Follow**, **Agents**, which opens the agent dock (once tabs are open in the dock it shows how many, as "Agents · 1"), and FormAnything's own version. When an agent's question timed out unanswered, it also shows "1 missed question" (see Missed questions), and while a trust is in force it names it.

**From the keyboard.** The first press of Tab on a fresh page lands on **Skip to the pane**, which shows at the top left; Enter takes the focus into the pane you are on, past the title bar and the sidebar. F10 opens the menus from the keyboard. A text box shows a ring where the focus is, as a button does, and the focus stays on **Run the check** while a check runs. Changes the window makes by itself are announced to a screen reader without taking the focus: a finished check ("The check of TideTwo finished: the contract passes."), and a lost or returning engine. The announcements were read from the page's live regions, not heard with a screen reader.

**When the engine stops answering.** If the engine is stopped or crashes while the window is open, the title bar says "The engine stopped answering. What you see stays as it was, and the window picks up again by itself when the engine is back." and the status bar reads "Engine not reachable" (seen a few seconds after the engine was stopped). When the engine is started again on the same address the window reconnects without a reload, and says "The engine answers again."

**One window at a time.** The engine works with one window. If FormAnything is already open in another browser tab or window, a second one opens with the sentence "FormAnything is already open in another window. Use that one: this window can look but not change anything." It shows everything but cannot change anything. In a browser the window takes its key from the address `./formanything serve` or `./formanything` prints at start (it ends in `#claim=` and a code), once per start; to work in another tab, quit FormAnything and start it again. Reloading the window you are using never loses its hold.

## Ideas

Ideas is a list at the left, one row for each brief FormAnything keeps, and the chosen one at the right. It is for a person who has only an idea. You say what you want to make in your own words, work out with an agent what the app must do, or write it down yourself, and settle it. Settling takes you to New with every field filled in, and New makes the app. What you settle is called the brief: it stays with the app, and every later stage works from it.

- **What do you want to make?** is a box for the idea in your own words, as long or short as you like. An app like one you know ("a program like the one I use to sort my photos, but free and open") and something new ("a way to plan a garden bed by bed") both work. The brief starts with your first word, and nothing is lost if you stop.
- **Work it out with an agent** opens the agent you choose beside it (Claude Code, Codex, Cursor, Antigravity or Grok) as a tab in the dock, with FormAnything's own first message for it. The agent asks you a few questions, one at a time, and writes your answers into the brief through FormAnything's tools while you read the brief here. It works in a folder of FormAnything's data folder, not in any app, and the tools it uses for the brief write only inside that data folder. Sign in to the program once in a terminal first; FormAnything never signs in for you.
- **The brief** has a state beside its title: Not started, Draft, Settled, or Tied to an app, and whether the last change is Saved. Each field saves itself as you type, whether you or the agent wrote it, and an agent's change appears in place without moving what you are typing.
- **What kind of idea is it?** is a choice between An app like one I know and An original app. Only the first has an **Instead of** field: the program a person uses today that your app stands in for, which is the one place another product's name may go. An original app stands in for nothing.
- The other fields are **Name** (one word, Form and a noun, such as FormDemo), **Id** (made from the name, lower case), **Kind** (a word or two, such as viewer, with the family's kinds offered), **One-line summary**, **Who it is for** and **Rules every stage keeps**, for anything the agent must always respect, such as a licence rule or something the app must never do.
- **What a person must be able to do** is the ordered list at the heart of the brief. **Add one** adds an item with a title and, if it helps, one or two sentences; the arrows move it and the cross removes it. The first item is built first, and each is a step the build works through. At most 40 items.
- **Rounds.** Items are grouped by round: round 1 is built first, and a later round holds what is planned for after it. The round being built is marked, and each round says whether it is built and tried, being built, next or later. When an app stands in for something (the Instead of field is not empty), the agent that works out the idea also lays out, from public descriptions only, what a person does with that product, groups it, and asks you which groups go in round 1 and which later; the later ones become items of round 2 or more.
- **Proposed for round N.** After a round is built and reviewed, the agent's proposals show apart at the foot of the list with **What the review said**. **Accept** makes one an item of that round, **Drop** removes it, and the arrows move any item, settled or not. **Start round N** is pressable when the round before it is all ticked, nothing proposed is waiting and the round has items; otherwise the line beside it says why not. **What the reviews said** lists every review's notes.
- **Found built.** The brief of an app that already exists can carry, for an item, a line "Found built:" saying where the agent saw it work. **Tick what the agent found built (n)** first shows every such item and then ticks them all at once with **Tick these**; **Not now** leaves them.
- **Settle the brief** needs a name, an id, a kind, a one-line summary (at most 160 characters, with no long dash and no emoji, as New and the registry take it), who it is for and at least one thing a person must be able to do; the line beside it says what is still missing. Only you can settle: an agent's request to settle or reopen is refused. Settling goes to New. **Reopen to change** makes a settled brief a draft again.
- **The agent may make the app.** After you settle, the agent in the idea's tab may offer to make the app from the brief. If you say yes, one question appears, naming the app and where it goes, and it asks every time: allow it once and the app is made with the brief tied to it. New then says "FormMoon was made from this brief by the agent, after you allowed it. It is in Home and Project; the fields are clear for another app." (with your app's name), and Idea shows the brief as tied to the app. You can also make the app yourself in New.
- **Your ideas** lists every brief FormAnything keeps, newest changed first, each with its state; **Open** shows one in the brief, and **New idea** starts another. A project made before briefs existed is listed too, as "Made before briefs: no brief yet", with **Write this project's brief**, which starts a brief for that app and, with the agent, writes it from the app itself: its README, its specification, its files and its commands, each item with where the agent saw it work. Nothing in the app's folder changes.

You can skip the agent: fill in the brief by hand and settle it. You can also leave Ideas out and use New directly; an app made that way has no brief until you write one.

## Home

Home is the page for coming back. FormAnything opens on the page you were last on; the very first time, with no project yet, that is Ideas, and a person who has used it before lands where they left off. Home reads from the top down.

- **The greeting** says good morning, afternoon or evening by the time of day, with one line on what FormAnything does.
- **The hero**, "Make a Form app", has the family's kinds as a small label, a short file tree of an app that was made, the icons of the family's apps, and four ways in. **Start from an Idea** takes you to Ideas. **New App** takes you to New with the cursor in the Name field. **Open Folder** shows a **Folder path** field: type the full path of a folder on this computer that already holds a Form app, then **Open**. FormAnything adds it to your projects; nothing in the folder is changed. **Read the App Contract** opens Docs at the contract.
- **Recent** is a grid of cards, newest opened first. Each card has a banner tinted by the app's kind, the app's own icon if it has one (a plain glyph if not; FormAnything never draws one), its name, its kind and id, its version, when it was opened, and **Open**, which makes it the open project and goes to its workspace. **See all** goes to Projects.
- **Ideas in progress** shows the briefs not yet settled as cards, with **See all** to Ideas.
- **The family** shows the family's apps as tiles; a tile opens Family at that app.
- **The foot line** says whether the engine answers, its address and version, what it answers as, and whether the window and the engine are the same version.

## Projects

Projects is the full list of the projects FormAnything remembers, the list that Home used to show. **Cards** and **Table** change how it is drawn. Each project has **Open**, which makes it the open project and goes to its workspace, **Copy Path**, and **Forget**: the project leaves the list and no file is deleted or moved. A project whose app or build step is still running is not forgotten until you stop it in Build. **New App** is beside them. With no projects the page says how to make one. The sidebar's Projects row shows how many there are.

## New

New writes a working Form app from the template: it boots, it keeps the Form App Contract from its first minute, and it opens looking like the family's apps, with the mark, name and menus in the top bar, the sidebar with its pages and Preferences and Help at its foot, a Home page in the family's layout, the 26 themes with FORM-DARK, its own hue as accent, interface size, and the five agent programs in its dock. The page has two columns. At the left is the form, in three numbered parts: **Start from** (an idea to start from, or nothing), **The app** and **Where it goes**. At the right is **What will be made**, a live preview of the folder, identifier, kind, licence, ports and the first files, which follows what you type. Fill the form and press **Create App**.

When you come from Ideas, New is already filled in from the settled brief: the name, id, kind and summary, and a line under the form says "Filled in from the settled brief of" the app's name. Choose the folder and press **Create app**: the app is made and the brief is tied to it, so it stays with the app and every later stage works from it. You can change any field first. Without a brief the form is empty and works as it always did, and the app has no brief until you write one in Idea.

| Field | What to put |
| --- | --- |
| Name | The app's display name, one word of letters and digits, such as TideChart. |
| Id | The registry name and catalogue id. It is made from the name as you type; change it if you like. Lower-case letters and digits, no hyphen. |
| Folder | The full path of a folder that already exists. The app is made in a new folder inside it, named by the id. In the desktop app you can also choose the folder. |
| Identifier | The desktop bundle identifier, in reverse domain form. It is made from the id; use your own domain if you have one. |
| Kind | One word or two for the kind of work, such as charts. Empty, it is the id without form. |
| Summary | One line that says what the app does. Apostrophes, quotes and other signs are fine. |
| Starter kit | What the engine, the part that does the work, is written in: **Python** (documents, data, AI, imaging), **Go** (servers, sync, networking, small downloads), **Rust** (speed, large files, graphics) or **Web** (small tools with no engine process). The window, menus, settings and dock are the same in all four. FormAnything suggests one from what you wrote and says why in a sentence; take another if you like. Python is the choice when nothing points elsewhere. Choose before you make the app, because changing the engine later means writing it again. |
| Hue | The app's colour, written #rrggbb: its accent and its colour in FormPortal. Empty, the kit picks one far from every family app's; one another family app has is refused. |
| Licence | A menu of the eight licences the registry accepts (Apache-2.0, MIT, BSD-2-Clause, BSD-3-Clause, ISC, MPL-2.0, GPL-3.0-only, GPL-3.0-or-later), starting on the default licence set in Preferences (Apache-2.0, the family's default, until you set another), and Another SPDX id, which opens a box for any other id such as EUPL-1.2. A sentence under it, in space kept for it, says what the choice means as you make it. |
| Window port, Engine port | Filled in for you: the first block from 6300 and 8300 that no family app, no other project and nothing running on this computer uses. The preview takes the window's next port. Change the pair if you like; a port outside 1024 to 65535 is refused. |

Each field says under it what it wants, and a value the template would refuse is named there before anything is written. While the app is written the button says "Writing the app"; then FormAnything opens the new app in Project.

**What the licence changes.** New writes the chosen licence's full text as the app's `LICENSE`, names it in the app's `README.md` (badge and Licensing section), `NOTICE.md`, `CONTRIBUTING.md`, `CLAUDE.md`, window package and registry entry, and carries the Apache-2.0 text in `LICENSES/Apache-2.0.txt`: the files an app takes from the template, above all the agent dock, stay under Apache-2.0 whatever the app's own licence is.

The three copyleft choices (MPL-2.0, GPL-3.0-only, GPL-3.0-or-later) are marked as such: an app under one cannot share code with the family's Apache-2.0 apps, and none of its code may be taken into them. A licence outside the eight is not refused: the app is made with a `LICENSE` file that is only a placeholder, and the contract's clause 8.1 fails on it until you replace the whole file with the licence's full text from its steward. The owners decide on an unlisted licence at review. Any licence other than Apache-2.0 is weighed by the owners too.

The new folder has no git repository. Make one, commit and push to a public GitHub repository before the Submit step.

## The project workspace

When an app is open, the main area beside the sidebar becomes its workspace. The same frame holds every step, so you always know where things are.

- **The toolbar** is at the top. At its left is the **project chip**: the app's own icon if it has one, otherwise a plain glyph, its name, its kind as a small badge, and an arrow that opens a menu to switch to another project, open or make one, or close this one. Then come the steps as buttons: **Overview**, **Brief**, **Family**, **Spec**, **Check** and **Build**. Each has a small dot for where that step stands: a faint dot for nothing yet, a hollow one for to do, orange while it is under way, a tick colour when done, red when it failed or is stuck, and amber when it cannot go yet. At the right is **Submit**, the primary button, in white. With no project open the chip says "No Project Open", and every step but Family says to open one.
- **The guide** is one slim line of fixed height under the toolbar: where the app is, the next thing, and its button, with **Read the text**, **Items**, the choice of agent program and the rest of what "The guide" below describes. Read the text, Items and the fault form open as a sheet under the line, over the page, and move nothing.
- **Three columns** fill the middle. The left and right widths are yours: drag the thin splitter between columns, and double-click it to reset. FormAnything keeps the widths, and they stay the same from one step to the next. Each column has a black strip at its head, with tabs where there is more than one thing to show. What each step puts in its columns is in its own section below.
- **The bottom panel** has three tabs: **Problems** (the findings of the last check, with counts; choose one to open it in Check), **Build Log** (the log of the step Build is running) and **Activity** (what agents are doing in this project, from Follow). It opens and closes from the arrow at its right, from **Bottom Panel** in the View menu, and keeps its height.

Every operation of earlier versions is still here: the steps and the guide were moved, not removed. Where a thing was and where it is now:

| Before | Now |
| --- | --- |
| The sidebar rows Idea, Home, New and Project | Ideas, Home and Projects in the sidebar; New from Home, File and the palette; Project is **Overview** on the toolbar |
| The sidebar rows Family, Spec, Check, Build and Submit | the toolbar buttons of the workspace (Family also stays in the sidebar) |
| The guide at the top of each step | the one line under the toolbar, on every step |
| The nine marks of the guide | the dots on the toolbar's step buttons |
| The theme switch in the top bar | the theme button at the right of the title bar |
| Docs and Preferences at the foot of the sidebar | Docs under Learn; Preferences and Help at the foot; both also in the title bar and the menus |

## Overview

Overview is the open app. The step panes all work on the project open here; with none open, the workspace says so and points to Open a Project and New App.

- **The left column** has two tabs. **Files** shows the app's folder as a tree, and **Brief** shows its brief in short with **Open Brief**.
- **The guide**, the line under the toolbar, says where the app is on the way from an idea to a submission and hands the next stage to an agent. It is described under "The guide" below, and it is on every step.
- **Project**, the first tab at the right, lists Name, Id, Folder, Version, Identifier, Ports (window, preview and engine, as the app's own files set them), Licence, Kind and when it was opened. If the folder has been moved or deleted, a line says the folder is not there any more.
- **Notes from making the app** appear under the details, in a list, when New had something to say, such as, for a licence outside the eight, that `LICENSE` is a placeholder to replace and that the owners decide on the licence at review.
- **Icon** shows the app's icon, small, and says whether it is set: "Your own image is set", "A plain square in the app's accent colour, a stand-in until you choose your own image", or that there is none and the desktop steps of Build cannot start without one. It is yours to set, never the agent's, and FormAnything never draws, generates, downloads or borrows art for it. **Choose an image** takes the full path of your own PNG (square, at least 1024 pixels on each side; in the desktop app a file chooser opens) and runs the app's own Tauri icon tool to make every size under `src-tauri/icons`, which takes a few seconds. **Use a plain square for now** makes a flat square in the app's accent colour the same way and marks it as a stand-in (a small file, `formanything-stand-in.json`, beside the icons); Submit's App icon item goes on saying so until you choose an image. Both need the app's window packages: run Build's Install first. An agent that needs an icon is told to ask you for the image.
- **The Check tab**, the second at the right, leads on from the last check: before the app has been checked it asks you to check it first, since the build is for an app that keeps the contract; once it passes it says so. **Open Build** goes to Build.
- **Files**, in the left column, shows the app's folder as a tree (installs and build output are left out; a link is shown as a link and never followed), and the centre is a read-only viewer: choose a file to read it, with line numbers. A file that is not text, or the start of a very large one, is said so. **Refresh** reads the folder again. **Claude Code here** opens Claude Code in the dock, in the app's folder, with FormAnything's tools connected.
- **The Form App Contract**, on the Check tab, lists every clause, section by section, each with MUST or SHOULD, whether the checker or an owner's review checks it, and its state from the last check (Not checked, Holds, Fails, Does not hold, At review). **Run the check** checks the app here; **Open Check** goes to the full report.

### The guide

The guide is a quiet line under the toolbar, on every step. With no project open it says to open one from Home or to start with an idea in Ideas. With a project open it names where the app is on the path, which has nine places: **Idea**, **Made**, **Spec**, **Items** (with how many are done, such as Items 1/2), **Check**, **Run**, **Desktop**, **Papers** and **Submit**. Whether each part is done, to do, under way, failed, stuck or cannot run here shows as the dots on the toolbar's step buttons (hover a button for the state in words), and the line says the one next thing to do. FormAnything works the path out from the brief and the app's files each time you look, so it is never out of date and never asks you to keep a list.

- **The main button** hands that stage to an agent, and its name says which: **Hand the specification to Claude Code**, **Build the next item** with the item's title, **Hand the next part to** the program, **Hand the failed check to**, **Hand the failed step to**, **Hand the papers to**, **Hand what Submit lacks to**, **Review round N with** the program, or **Hand the starter's fixes to** it. The menu at its right chooses the program: Claude Code, Codex, Cursor, Antigravity or Grok. Pressing the button opens that program as a tab in the dock, in the app's folder, with FormAnything's own text for the stage as its first message; if a tab of that program is already open in the app's folder, it shows that tab and puts the text into it. A tab opened elsewhere, such as the one that worked out your idea, is left alone. The guide then says "Handed to" the program and to watch its tab in the dock. Sign in to the program once, in a terminal, first.
- **Read the text** shows the whole text first. Nothing goes to the agent until you press **Send to** the program, so you can read it, or close it. **Copy the text** copies it. A program that asks you to sign in first may not show the text afterwards: open Read the text and paste it into its tab yourself. What a program does with the text after sign-in was not seen here.
- **The text** is FormAnything's own, written from your brief and your app's files: what the app is and who it is for, what it stands in for, your items in order, your rules, how the work runs, and which of FormAnything's tools to use for the stage. It names no plan file and asks the agent for no tests. Stages: the specification, an item (the next one not done), continue, a fault, a failed check, a failed build step, the papers, what Submit lacks, a round's review and the starter's fixes.
- **Rounds in the guide.** The Items mark counts the round being built, such as Items 2/5. When every item of the round is ticked and it has no review, the next thing is **Review round N**. When proposals wait, the main button reads **Accept what the review proposed** and opens Idea at them; when they are accepted, **Start round N in Idea**; then the guide offers the new round's first item. A step Build found already done on this computer is not offered as the next thing. Check, Build, the papers and Submit stay reachable all along, from their own panes.
- **Starter fixes (n)** sits beside the main button when the app lacks fixes the starter has gained since it was made. It is left out while another secondary button is shown, so the strip keeps its height, except Write a brief: an app with no brief that lacks fixes is offered the fixes there, and the sentence still says to write a brief in Idea. When every item of a round is ticked and the check has not passed, the second button is **Open Check**, beside Review round N.
- **Items** opens the brief's list with a box for each. While an agent builds an item the list says "being built". When the agent stops, try the item in the app and tick its box when it works. Only you tick an item done: an agent can say it is building one or that it is stuck, but not that it is done. Ticking moves the guide to the next item.
- **Say what went wrong** opens three boxes, **What I did**, **What I saw** and **What I expected**, in your own words. Fill at least the first two and press **Send to** the program: the agent is told what you did, what you saw and what you expected, and finds the cause. **Continue** tells the agent to carry on.
- **No brief.** An app made before briefs existed has no items: the guide says so and offers **Write a brief**, which goes to Brief. Its stages still work, written from the README and the specification.

## Brief

Brief is the brief of the open app, inside its workspace: the Ideas page, narrowed to this project. The brief lives in the data folder and stays with the app, and every field, round, proposal and review described under Ideas works here the same way. It has the brief's items by round in the centre, the brief's fields and the agent's controls beside it, **Proposed for round N** with **What the review said** at the foot of the list, and **Accept**, **Drop**, **Start round N** and **Tick what the agent found built**. An app made before briefs shows **Write a Brief**. The guide's **Review round N**, **Accept what the review proposed** and **Write a brief** open this page.

## Family

Family is the Form family seen as a source of working parts: which public Form apps there are, what your app may take from each, and their source to read. It opens from the sidebar's Family row or the toolbar, with a project open or without one.

In the workspace the left column, **Apps**, lists the apps, with a filter and the button that fetches the list in its head. The centre has two tabs, **App** (the chosen app) and **Search Sources**. The right column has **Rights** (where code may come from, and the family list) and **Sources** (what is pulled here).

- **Fetch the list** (the download button in the head of the Apps column) reads one public file, `family.json`, and keeps a copy on this computer. FormAnything asks first, in a small dialog that names the address: no code is fetched and nothing is sent. **The family list** card then says where the list is read from, when it was fetched, how many public apps there are, how many sources are pulled here, and the folder of local clones when one is set. Without the network the kept copy is used and the card says so.
- **Where code may come from** gives three counts for the open project, **take**, **read only** and **review**, the project's licence, and the rule in one sentence: an Apache-2.0 app takes code only from Apache-2.0 family repositories; a GPL-3.0-only app may take from any; anything else is for the owners' review. A licence outside the registry's eight is named here too.
- **Apps** lists every public app with a filter by name, kind or licence: its kind, licence, the verdict for your app (Take, Read only, Review), what it offers (MCP, Skills, Dock, Ext, crossed out where it offers none) and whether its source is here. Choose a row to see the app in the centre.
- **The chosen app** shows its summary, repository, licence, newest release, any folder with a licence of its own, and once pulled the tag and commit, where it came from, when, and how many files and how large. **Pull the source** brings the source at the released tag into FormAnything's data folder, read only, never into your project; FormAnything asks first, saying what will be fetched. **Pull again** and **Remove** follow; Remove deletes only that copy.
- **Pulled source** lists the sources on this computer with their tag and commit, where they came from and when.
- **Search pulled source** searches every pulled source at once, or one app, for a symbol or phrase, optionally only in files matching a pattern such as `*.py`. Results come by app and file, with the tag and commit read and two lines around each match, and each file carries the verdict for your app. **Record as borrowed** opens the Spec step with that file ready to record as a borrowed part, after you have taken code from it; it needs a project open.

A part whose verdict is Read only is for reading: describe what it does in your own words and write your own code. Recording it does not make it allowed, and the Spec checklist fails while it is in the app.

## Spec

Spec is the app's clean-room specification: what the app does, who it is for, and where every behaviour came from. It lives in the project, in `spec/SPEC.md` and `spec/PROVENANCE.md`, so it travels with the app's repository, and the registry reads it at submission.

The left column has two tabs, **Sections** (the eight sections, each with its state) and **Checklist** (what the registry will ask for). The centre is the specification, one section at a time. The right column has **Sources** and **Borrowed**, each with its count and the form that adds one.

- **Start the spec** writes the two files from FormAnything's templates when the project has none. A file already there is kept as it is.
- **What the registry will ask for** is a checklist read by the engine from the project's files, the same list an agent sees, with "n of 8 done". The first four carry the mark **Registry**: the instead-of line, the clean-room statement, every borrowed part has its provenance, every cited source is listed. Then the goal, the non-goals, who it is for and the features. Each says Done, To do, Needs a look or Fails, with a sentence, and **Open** takes you to its section.
- **One card per section**, each with the file it is saved in and its state: Template hint (still the template's words in brackets), Not in the file, Not saved, Saving, Saved, Changed elsewhere. Write in the box; a preview shows it as it will read. **Save** writes that one section into the file, **Revert** puts back what is in the file. Ctrl+S saves the section you are in. The sections are Goal, Non-goals, Who it is for, Instead of, Features, Open questions (in `SPEC.md`), and Clean-room statement, Sources and Borrowed parts (in `PROVENANCE.md`). Each card says under its title what belongs in it.
- **Features** are outcomes a person can observe, one per line, each ending with its source such as `[S1]`, or `[our own design]`. Use `###` for parts.
- **Instead of** is the one line that says what a person might use instead of your app, at most 60 characters, counted as you type. It is the one place another product may be named, and it is saved as `alt_of` in `apps/products-row.json`, where the registry reads it, never in `SPEC.md`. Saving changes only that one value in the file and leaves the rest of it as it was, and Undo puts the file back as it was before. Save it empty when the app stands in for nothing; the card then says "Stands in for nothing."
- **Add a source**, under Sources: the address, the kind (such as a public help page), the title and what it established. **Add** writes the next `[Sn]` entry. Cite only public pages, documents, standards, videos or your own use, never another product's code, binary, help text or data.
- **Add a borrowed part**, under Borrowed parts: choose a pulled source (pull one in Family first), the path in it and what it is used for here. **Record** writes the next `[Bn]` entry with the repository, tag, commit and licence FormAnything knows from the pull, and says when the part is one your app may only read.
- **Undo** (top) puts back the last section saved since the engine started, one step each press; it counts how many there are. While that section holds text that is not saved, Undo asks you to save or revert it first.

If a section was changed elsewhere since you opened it, by an agent or another window, Save does not overwrite it: the card says so, and Revert shows the new text so you can make your change again. While sections are not saved, a line says how many, and the window asks before the page closes. You can open another project in between: the text is there, still not saved, when you come back. Long dashes, emoji and a code block that is never closed are refused in every section.

## Check

Check reads the open app against the Form App Contract, clause by clause, with the contract's own checker, and keeps the report as the project's last check. The left column lists the **Findings**, with their count, grouped by section. The centre shows the chosen finding: its clause as the contract writes it, what the checker read and what to change. The right column, **Contract**, has the result, the button that runs the check and the contract's sections. The same findings are in **Problems** in the bottom panel, and choosing one there opens it here.

- **Run the check** (in the right column, and **Run the Check** in the Project menu) checks the app's folder as it is now.
- **Result** gives the contract's version, the app, its version, how many clauses were checked, how many MUST clauses failed, how many SHOULD clauses do not hold, how many are left to an owner's review, and when it was checked, with a state on the right (Passes, or not). A sentence says what the result means. When the check fails, **Hand the failed check to** the program chosen in the guide (Claude Code to start with) opens that program in the dock with FormAnything's own text for a failed check, which names the findings, to fix them in the app; it is not offered while the check passes.
- **The line under the result** leads on: "The contract passes: build it." with **Open Build**, or the MUST clauses that block the build, with what to do.
- **Findings** lists every finding, grouped by section, each with its clause, its rule and the file and line it is about; choose one to open that file at that line in Overview. A MUST or SHOULD finding ends in a small arrow: it opens, under the row, the clause as the contract writes it, what the checker read and what to change, the same sentences as `--explain` below. Clauses an owner checks at review are listed as Review, and so are the checker's marked items, the places where it found something it leaves to the owners' decision, such as a licence outside the registry's eight or a `LICENSE` text it does not recognise (on an app under EUPL-1.2 with a real `LICENSE`, the count read "0 found · 29 to review": the 27 clauses and two marked items). A marked item does not fail the check. Under it, every section of the contract with its state.
- **A warning for now** ends a finding about a MUST clause in a place earlier versions of the checker did not read: a source folder named `build`, `dist` or `target`, or a line of `requirements.txt` that points to other packages (`-r`, `-c`, `-e`). It stands with the SHOULD findings and does not fail the check; put it right all the same.

**In a terminal**, the contract's own checker says more about a finding than the pane does. From FormAnything's folder, `python3 -I kit/tools/formapp.py validate path/to/app` prints each finding with a line that begins "to change:", one sentence on what to do about it; for example, for a version site that disagrees with the others, to write the version of `tauri.conf.json` at the site the finding names, by hand, in the same commit as the others. `python3 -I kit/tools/formapp.py validate path/to/app --explain 7.2` prints a clause's text, what the checker reads for it, what it found in the folder (or that the clause holds there) and what to change; without a folder it explains the clause alone. The same sentences are in the report an agent receives, under `explain`.

A check of the app's folder is not yet a check of the submission: the Submit step checks the contract again on the commit you will submit.

## Build

Build runs the app's own launcher, step by step, in the app's folder. FormAnything has no build recipe of its own: each step is one command the app's launcher already offers, in the order formcompiler, the family's build pipeline, takes them, plus the `cargo check` it runs on the desktop shell. So a build that passes here is the build that will be asked for later. The launcher's name is shown at the top right.

The left column, **Steps**, lists the steps in order with **Build all** in its head. The centre has three tabs: **Step** (the chosen step and what it did), **Desktop** (bundles and the Rust build folder) and **Run App**. The step's log is not in the centre: it streams into **Build Log** in the bottom panel, which opens when a step starts, with the line count, Copy and the jump to the end in its head.

- **The line at the top of the centre** comes from the last check: run the check first, or the contract passes, or which MUST clauses block, with a button to Check.
- **Steps** lists the steps in order, each with its command, the launcher's own words for it, its state (Not run, Running, Passed, Failed, Cancelled, Not ready, Cannot run here) and **Start**:

| Step | Command | What it does |
| --- | --- | --- |
| Doctor | `./[app] doctor` | checks the toolchain, installs and ports; FormAnything adds what it read of this computer |
| Install | `./[app] install --lite` | the engine's environment and the window's packages |
| Desktop toolchain | `./[app] install-desktop` | the desktop packager, and checks Rust and the desktop toolchain |
| Window build | `./[app] build` | the window's production build |
| Engine freeze | `./[app] freeze` | the engine frozen for the desktop app; when it passes, the frozen engine has answered its own `--selfcheck` |
| Cargo check | `cargo check --locked` in `src-tauri` | the desktop shell's Rust compiles against its lock file |
| Desktop build | `./[app] desktop build` | the desktop app for this computer's system, unsigned |
| Run | `./[app] boot` | the app's engine and window on its own ports |

- **Where tools are found.** FormAnything finds Node, Python and Cargo the way the agent dock finds programs: in its own path, in the path your shell gives, and in the usual install folders (`/opt/homebrew/bin`, `/usr/local/bin`, the version managers' shims, Cargo's own folder and, on Windows, the standard install places). A program started from the Dock on a Mac has only a short path, and without this the tools in `/usr/local/bin` were never found. Doctor, Install, the window build, the engine freeze, the desktop build and Run all get that same path, and so does the app's own launcher. New, Check and Submit's checker look for Python the same way. When a tool is not found, the reason lists every folder looked in, in order; when it is, Doctor's log and the line under the steps say which file each tool is and where it was found. **Where tools are** in Preferences lets you name one yourself.
- **Found on this computer, made outside FormAnything.** A step you or an agent ran in a terminal, not here, still shows. FormAnything reads the disk and never runs anything to find out: the installs (`backend/venv` and `frontend/node_modules`), the desktop packager, the built window (`frontend/dist/index.html`), the frozen engine, the Rust build and the bundles. A step whose output is there, and which this pane did not run, shows **Found** with "Found on this computer, made outside FormAnything", what was found and when; the bundles card lists them with their sizes and where they are. Its log says FormAnything did not run it, so it has none. Press **Start** to run it here whenever you like: the step's own record then replaces the note. The guide does not offer a step as the next thing when it is found done.
- **The desktop steps need an icon.** Cargo check and the desktop build cannot start without the app's icon set, so before anything runs the step says **Not ready** and where to set it: Overview, the Icon card. FormAnything never makes art for it.
- **Run Doctor first.** Until Doctor has read this computer, FormAnything cannot say what it lacks. Then a step this computer cannot run (no Rust, or the platform's web view missing, which a desktop build on Linux needs as WebKitGTK 4.1 and its development files) says **Cannot run here** with the reason, naming the missing tool and where to get it, and a step that needs another first (Install before the freeze and Run, the app's own icons before the desktop build) says **Not ready** with what to do. Neither can be started. A line under the steps says what Doctor last read: the versions of Node, Python and Rust, and whether the web view is there.
- **`./formanything doctor`** in a terminal is the same check for FormAnything itself. It lists, line by line, Node, npm, Python, the engine's environment and packages, the window's packages, and for a desktop build Rust, a C compiler, `webkit2gtk-4.1`, `javascriptcoregtk-4.1`, `libsoup-3.0`, `gtk+-3.0` and `dbus-1` on Linux, the kit's tool, the agents' files, the desktop icons and PyInstaller, each marked ok, warn or what is missing, and the window and preview ports (6269 and 6270) and the engine's port. PyInstaller warns until `./formanything install-desktop` has run; a warning about a port means a running FormAnything holds it, which is fine.
- **One step runs at a time.** **Build all** runs every step this computer can run, up to the desktop build, stopping at the first failure; it does not include Run.
- **The log** keeps at most about 4000 rows on screen however long the step's output is, holds still while you read it, and has a button that jumps to the end. It shows the chosen step's output as it comes, with its line count, **Copy log**, and a download of the whole log. Each step keeps its last log, so a step that ended earlier can still be read; choose a step, or move between steps with the arrow keys, to see its log. Under the log, a failed step's last sentence, which is the first error of a failed compile and not the last line, or how long a passed one took.
- **Stop and come back.** A running step's **Start** becomes **Cancel**; "Install was stopped after 18 s, with every process it started" is the sentence after it, and no process of the step was left running. A program that put itself outside the step, such as a compiler's cache server, is the exception: the step ends when its own command does, and its log or the sentence says that a process is still running. When the engine itself is closed or loses its terminal while a step runs, it stops that step first and writes its record; a kill that gives the engine no time (SIGKILL) still leaves a Run's app running. Reloading the window, or opening it again, shows the step still running, "Running for 17 s", with its log so far and its Cancel button.
- **Run** has its own card: where the running app answers, its window and engine ports, its identifier and version. Before it starts, FormAnything checks that nothing already listens on those ports and says which one is taken if one is. The address of an app with an engine ends in `#claim=` and a code: it gives the app's key to the first window that opens it, once for each run. That window keeps the key when you reload it; a second window opened with the same address can do nothing, so stop Run and start it again to open the app elsewhere. Run serves until you press **Stop**.
- **Bundles** lists what the last desktop build made for this computer's system, each by file or folder, kind and size, with where it is. Another app's build may empty the folder they share; a bundle whose file is no longer there is greyed and says so. Before a desktop build it reads "None yet".
- **The Rust build folder** is where `cargo check` and the desktop build compile Rust, and how many jobs they use. Empty means each app's own `src-tauri/target`, and 0 jobs means cargo's own choice; set them and press **Save** to share one folder between apps on a small disk. The folder reaches the app's own scripts as its prefix and `_CARGO_TARGET_DIR` (for TideTwo, `TIDETWO_CARGO_TARGET_DIR`).
- **What this computer cannot do**, a card with the limits in plain words. On Linux the desktop build makes a `.deb`, an `.rpm` and an AppImage and nothing for macOS or Windows, which are made on those systems; nothing is signed or notarised and the updater's files are not made; the signed releases for every system are made by formai-build, and FormAnything does not push, sign or start a release build. The signing variables are taken out of every step's environment.

When a step fails, Build offers **Hand the failed step to** your agent beside the steps, and the guide offers it too: the text names the step, the command it ran, what the pane says and the end of its log, and asks the agent to find the cause in the app, fix it and tell you, without starting the step itself. A failure that is the missing tool of this computer, which says Cannot run here, is yours to fix, not the agent's.

Starting a step asks nothing in the window when you press Start yourself. When an agent starts one, stops one that is running, or changes where Rust builds, FormAnything asks you first, naming the step or the folder.

## Submit

Submit is the white button at the right of the toolbar. It sends your app to formanything-registry, the place the Form family takes new apps from: it prepares the submission, checks it, and gives you the commands that open the pull request. You run them yourself. FormAnything never pushes, never signs and never opens the pull request, and nothing in this pane sends anything over the network.

The left column is the **Checklist**, with its count and **Read again** in its head. The centre has four tabs: **Item** (the chosen item and what fixes it), **Registry** (the clone and the credit), **Checks** (the registry's checks) and **After** (what comes after the commands). The right column has **Files** (the submission files) and **Commands** (the pull request commands), and **Prepare** and **Check** are in its head.

- **The head** has **Read again**, **Prepare** and **Check**, and a sentence saying what is not ready yet, or how the last check went.
- **What the submission needs** lists twenty-one items, each with a sentence, a value and a state (Ready, Missing, Note, Not known), and a count of what is missing. Choose an item to see what fixes it; where a file and line are named, **Open** shows them in Overview. The items, in order, are in the table below.

| Item | What it asks |
| --- | --- |
| Public repository | the app's folder is a git repository with a remote on GitHub |
| Commit to review | there is a commit (HEAD): the one the registry will review; it holds no archive file (a zip or the like), which the registry's check 6 refuses |
| Clean tree | nothing is uncommitted |
| Commit pushed | that commit is on the remote, as far as this computer knows; for an app already in nodemode-dev, a Note when the remote's main does not hold it, since the release is built from main |
| Version tag | a tag points at the commit; not needed, but it makes the commit easy to find; an app already in nodemode-dev is asked for none, since the release build makes the tag |
| Version | the version in `src-tauri/tauri.conf.json`, which must be one the family's rule accepts |
| Form App Contract at the commit | the contract passes on the commit itself, not on the folder |
| Proposed registry entry | `apps/[id].json` names the app, its identifier and the platforms to build |
| Products row | `apps/products-row.json` agrees with the entry on id, kind, identifier and licence |
| NOTICE rows for dependencies | every direct dependency, build tools included, has a row in `NOTICE.md` and a lock file |
| Instead of | the line from the Spec step, which is `alt_of` in the products row; a Note when there is none |
| Clean-room statement | `spec/PROVENANCE.md` holds the statement |
| Provenance | `spec/PROVENANCE.md` names the public sources the behaviour was specified from |
| Licence | `LICENSE` reads as one of the registry's eight |
| Names | the id, name and identifier follow the rules, are not taken and name no other product |
| README with network section | `README.md` has What it is and a section saying what the app sends over the network |
| Screenshot | one image of the app at this commit, named with "screenshot", in `docs/` or `assets/`, as PNG, JPEG or WebP of at most 5 MiB, whose first bytes are the type its name says; a file that is not taken is named with the reason |
| App icon | the icon set is under `src-tauri/icons`; a Note, never a block, when it is missing or is still FormAnything's plain square stand-in, with the sentence that says where to set it (Project, the Icon card) |
| Changelog entry | `CHANGELOG.md` has an entry for the version, found as a markdown heading (indented, any level to six, underlined); a Note when a newer version heads the file than the one submitted |
| Credit | author, contact and the person's GitHub login are known; see below |
| Registry clone | a local clone of formanything-registry is chosen; a Note when none is; Missing, naming the files, when its `tools/`, `kit/`, `schema/` or `registry/` have local changes, and a Note with the commands to start from main when they differ from its main |

- **Handing it over.** When items are missing, Submit offers a button for your agent: **Hand the papers to** it when the clean-room papers are what is missing, and **Hand what Submit lacks to** it for the rest. The text splits the items into those that are the agent's to fix in the app, such as a commit or a changelog entry, and those left for you, such as the public repository, the push and your credit, which it tells the agent not to try. It never asks the agent to prepare the submission, push or open the pull request, and an agent's own calls to Prepare, Check and Choose ask you every time, whatever you have allowed (see "When an agent asks" under the agent dock).
- **Registry folder** is where Prepare writes. With a local clone of formanything-registry chosen (**Use**), it writes `submissions/[id]/` in that clone, and Check runs the clone's own checker. With none (**Clear**), it writes into the app's own `dist/submission/[id]/`, and Check runs what FormAnything can check itself. A clone that sits beside the app's folder is put in the field for you to confirm with **Use**. When a clone cannot be used as it is, the pane says why and gives the commands: a checkout of formcompiler, formadaptor or FormPortal that the registry's checker needs is missing, or the clone's HEAD lacks the registry's main.
- **The credit** the submission gives, under it: **Author**, **Contact** (an email address or a web address), **GitHub login of a person**, **Submitted repository**, **Original repository to credit** and **Fork in nodemode-dev**, each showing under it where FormAnything found the value ("From NOTICE.md line 4", "Not known: type it here and save", "Given here and saved") until you set it, and **Save credit**. Only the values you typed are saved; a value FormAnything found is never written back as yours. The login is offered from the repository's owner, or, for an app already in nodemode-dev, from the author of the newest commit that is not a merge; it is a suggestion for you to confirm with **Save credit**. An app made with **New** starts with the template's `NOTICE.md`, which names NodeAgentc, Inc.; while that is the author found and the repository is not in nodemode-dev, **Credit** is a note that asks for the name you want to be credited by.
- **The login and the repositories.** The login must be a person's: `nodemode-dev` is refused on its field with the reason. The original repository follows the submitted one until you name another, and the fork is named after the submitted repository. An app whose repository is already in nodemode-dev is not forked: the Fork field says "The repository itself, already in nodemode-dev: no fork is made", and the commands clone the registry itself and open the pull request from the branch.
- **Prepare** writes the submission: `submission.json`, `README.md`, `PROVENANCE.md`, `CHANGELOG.md` and the screenshot. Every word comes from your app's own files (its registry entry, its desktop configuration, its README, `spec/PROVENANCE.md`, `NOTICE.md` and its changelog). A part that has no source is left out and named with the file that would hold it, never made up; fix that file in the app, commit, push, and Prepare again. Prepare is refused while a file it takes words from, the README for one, has changes that are not committed, and the pane names the file and the commit ("README.md is changed in the app's folder but not in the commit ..."), because the submission names the commit and a changed line would read as if it were in it. Files an earlier Prepare wrote that this one does not, such as a screenshot that changed its name, are removed. Other files already in the folder are named too, because the registry refuses anything but the four files and one screenshot.
- **What Prepare says.** The cards beside the folder say where Prepare wrote, how many files, when and at which commit ("5 files, just now, at a3cb72a"), what was left out ("Nothing: every part had a source") and what Check runs with. A README section whose heading names the licence is taken into the submission's README together with What it is and the network section, and the relative links of `spec/PROVENANCE.md` are made to point at the app's repository at the commit.
- **Registry checks** shows the registry's eight checks, Shape, Repository, The Form App Contract, The proposed registry entry, Dependencies, Refusals, Names and Block list, each Pass, Fail or Not run, with each error's rule, file and line. A check that did not run does not pass.
- **Without and with a clone.** With no registry clone chosen, FormAnything runs what it can itself and four of the eight say "Not run" with the reason (in a run on an app with no clone: the proposed registry entry, Refusals, Names and Block list), and a line says which checker ran, when and at which commit. With a clone, Check also runs the clone's own hand-off in its read-only preview and shows the three entries the owners' hand-off would write; nothing is written anywhere.
- **A private repository.** The registry's own check of the pull request cannot read it: check 2 fails with `repository.access` and checks 3 to 6 are not run, while the local check reads the checkout. Which of two paths counts then is the owners' choice and not decided here: they approve on the local report with the reviewer's own run beside it, or wait to run the registry's check again once the repository is public. The pane says both. That wording is read from the engine; a private repository was not available to run it against.
- **Older results.** When Shape fails, the other seven wait for it. A prepared folder or a check older than your latest commit is marked as older, so an old green check is never read as the new commit's. When files of the app are changed and not committed, the first line under the checks says which, before you press Check: the registry's checker reads your app's folder and refuses one that differs from the commit, so Repository fails until you commit and push them, or set them aside, and the result names them again.
- **Submission files** shows the four files as Prepare last wrote them, and a fifth tab, **Pull request text**: the registry's pull request template already filled in from the prepared files and the last check (what the app does, repository and commit, network, licence, the eight checks with their notes), with the boxes only you can tick left for you. The tabs move with the arrow keys.
- **Pull request** lists the commands, in order, each with **Copy**: when the app's own commit is not pushed yet, first the app's own push (`git push -u origin main` in the app's folder, since the registry fetches the app from its repository), then clone your fork of the registry and go into it, copy the prepared folder in, make a branch for this submission, add and commit only the submission's folder, push to your fork, and the address that starts the pull request, which carries the filled-in text. When `gh` is on this computer, each step that has one also shows its one-line `gh` form with **Copy gh**. The commands are bash; on Windows run them in Git Bash. Fill in the pull request's template: what the app does, what it sends over the network, and its licence.

When an agent asks to change the registry clone or the credit, to Prepare or to Check, FormAnything asks you first. `docs/FIRST_SUBMISSION.md` walks through a whole submission, screen by screen and command by command, as a runbook for the owners' first one.

## Docs

Docs shows this manual, `docs/MANUAL.md`, inside the window, so you can read about a pane without leaving FormAnything. The engine reads the file and the window draws it; nothing is fetched from the network.

- **The head** names the file, its size and when it was last changed; in the desktop app, whose manual is built in, it names the version it was built into instead. The button beside it, **Read the manual again**, reads the file again and redraws only the sections whose text changed, so a section you are reading stays where it is.
- **The page has three columns.** The head and **Contents** are at the left, the text in the middle, and **On this page** at the right, which lists the headings of the section you are reading; choose one to go to it. Contents is a column listing the manual's sections. Choose one to read it; the sections open in place, one at a time, with no page jump. With the focus in the column, the Up and Down arrow keys move through the sections, and Home and End go to the first and the last.
- **The text** is the manual as written: headings, paragraphs, lists, code, tables and links. A link to another section of the manual opens that section in place. A link to a web address opens outside the app: in a new browser tab, or with the system in the desktop window.
- **From any pane**, **Alt+Shift+H** opens Docs at the section of the pane you are on (Home, Ideas, Projects, New, Overview, Brief, Family, Spec, Check, Build, Submit or Preferences). **Help**, in the sidebar and in the Help menu, opens it at the keys.

## Preferences

Preferences is at the foot of the sidebar, and a button at the right of the title bar opens it too. It opens over the page you are on, as the family's apps have it: two floating panels joined by a wire. The left panel holds a tab for each of the sections below; the right panel holds every section, one card under the other, as rows of a label, a control and a hint. Drag the head of the right panel to move it. Pressing a tab scrolls to its section, and scrolling marks the section you are reading, with the wire running from its tab to the right panel. The button under the tabs folds them to their icons and back. **Done**, Escape or a click outside closes it and puts you back where you were. FormAnything remembers the section you were on. It has no Save button: each change is saved at once.

- **Appearance** has **Theme**, the family's 26 themes with FORM-DARK first (the theme button in the title bar switches between a dark one and Light), **Accent**, the Form spectrum (FormAnything's own colour) or a colour you pick, **Interface size** (75% to 150%, or a size of your own from 50% to 200%; Zoom In, Zoom Out and Actual Size in View, with Ctrl or Cmd and plus, minus or 0), **Applications menu** (in the Linux AppImage only: whether FormAnything is in the desktop's applications menu), and **Agent dock** (At the bottom or At the right), the side the dock opens on, the same as the dock's own button. The engine keeps the theme.
- **New apps** has **Default licence**, a menu of the eight licences the registry accepts and a box for any other SPDX id. An agent that makes an app without naming a licence gets this one, and the New pane opens on it, after a reload too, until you choose another licence there.
- **Data folder** shows where FormAnything keeps its settings, the projects list, pulled sources, check reports, build logs and submissions (a project itself stays in its own folder), with **Copy path**, the size in total, the largest parts listed, and **Measure again**.
- **Where tools are** has a box for Node and one for Python: the folder that holds the program, or the program's own file. Empty means FormAnything finds it, as Build's "Where tools are found" says. Under the boxes is what it found for each (the version, the file and where it looked) and the folders it looks in, in order. **Save** checks what you typed: a path that is not there, a file that will not run, Node older than 22.12 or Python older than 3.12 is refused with a sentence and nothing is changed. A change counts at once for Build and for the app's own launcher, with no restart. If you name a Python file and a newer `python3.x` sits in the same folder, the launcher may pick the newer one, and the card says so. Only you change it, here: an agent or the command line may read it, and is refused if it tries to change it.
- **Providers** holds the language model the Assistant uses. **Turn the assistant on** is off until you tick it. **Provider** lists OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, your own providers, and **Your own provider (OpenAI-compatible)…** to add one with its name, address, key and model. The address of a hosted preset is fixed; Ollama's and LM Studio's can be any address on your network. **List models** fills the model from the provider's own list. **Save key** keeps the key in your computer's password store (macOS Keychain, Windows Credential Manager, the Secret Service or KWallet on Linux), or in a sealed file where there is none, and the card says which. It is sent only to that provider; the box never shows it again, only that one is saved and its last four characters.
- **Agent dock** has the button that shows the dock's tour again. The tour shows once, the first time you open the dock; finishing it or Skip ends it, across restarts and updates.
- **Titlebar** (Linux only, under Appearance): **Use the desktop's titlebar** brings back the desktop's own titlebar, with the menus in the row under it; off, FormAnything draws its own. It switches at once.
- **Registry clone** shows the clone Submit uses for the open project, with **Choose in Submit**; the clone is chosen per project, in Submit, and there is no one setting for all of them.
- **Keys** lists every key the window answers, from the same list as the command palette (below).
- **Trusted agents** lists each agent program you answered Always allow in this project for, with the project, when it was given, and **Take back**. A trust whose folder was moved or replaced says it is not in force. With none, it says that no agent is trusted and every step that changes something asks you first.

## The menus

On Linux and Windows the title bar is FormAnything's own: the mark, the menus, the open app's name in the middle, the tools, then **Minimise**, **Maximise** or **Restore**, and **Close** at the far right. Drag the bar's empty space to move the window, double-click it to maximise, and drag any edge to resize. The menu row holds **File**, **Edit**, **View**, **Project**, **Build**, **Window** and **Help**. Every item in a menu is a command: it runs the same way as from the palette and with the same key, and the key is written beside it. An item that does not apply is greyed, with the reason, such as "Open a project first". F10 opens the menus from the keyboard, the arrow keys move between and within them, Enter runs, and Escape closes.

- **File** has Home, Projects, New App, Start from an Idea, Open Folder, **Open Recent** (the last eight projects), Close Project and Preferences.
- **Edit** has Undo, Redo, Cut, Copy, Paste and Select All, which work on the box you are in.
- **View** has Search, the theme, **Hide the Side Panel** or **Show the Side Panel** (Alt+Shift+B), **Bottom Panel**, the zoom, Follow and Go Where the Agent Is, and Ask the Engine Again.
- **Window** has Minimise, Maximise or Restore, the agent dock, the Assistant, the dock's side and **Show the Agent Dock Tour Again**.
- **Project** has the steps (Overview, Brief, Family, Spec, Check, Build, Submit), then Write the Brief, Review, Run the Check and Claude Code in the Project.
- **Build** has each of the launcher's steps (Doctor, Install, Desktop Toolchain, Window Build, Engine Freeze, Cargo Check, Desktop Build), **Build All**, **Run** and **Stop**.
- **Help** has Docs, Keys, The App Contract, Help for This Pane and About FormAnything.

In the desktop app on a Mac, the same menus are the Mac's own at the top of the screen, with FormAnything's application menu (About, Hide, Quit) at the left, and the in-window menu row is never shown, not even when the menu bar cannot be built (the bar then says that every command is in Search). Only the keys with Cmd are native shortcuts there. This was written from the code and from a Linux run with a stand-in for the Mac's menu: it was not run on a Mac.

## The Form App Contract

The Form App Contract is the family's rule for what a Form app is, in clauses marked MUST or SHOULD, each checked by the checker or left to the owners' review. FormAnything keeps every MUST clause of its own contract, and an app made from its template passes with no MUST failure. **Read the App Contract** on Home opens Docs at this section, **The App Contract** in the Help menu opens Check, and the clauses with their state are listed on Overview and Check. The full text is `kit/CONTRACT.md`, and `python3 -I kit/tools/formapp.py validate path/to/app --explain 7.2` says what one clause wants.

## The command palette and keys

**Ctrl+K** opens the command palette (**Cmd+K** on a Mac), the **Search** button at the right of the title bar does the same: a box that lists every command the window has, each with the menu it is in and its key. Type to narrow the list (when nothing matches it says so), Up and Down choose, Enter runs the command, Escape closes the palette. Every command has a key but a few, which are in the palette and the menus only: Claude Code in the open project, asking the engine again, going where the agent is working, and the steps of Build.

| Key | What it does |
| --- | --- |
| Alt+1 | go to Home |
| Alt+0 | go to Ideas |
| Alt+2 to Alt+9 | go to Projects, New, Overview, Brief, Family, Spec, Check and Build |
| Ctrl+, | open Preferences |
| F10 | open the menus from the keyboard |
| Alt+Shift+N | make a new app |
| Alt+Shift+O | open a folder that holds a Form app |
| Alt+Shift+C | run the check on the open project |
| Ctrl+K | show every command |
| Ctrl+J | open or close the agent dock (the dock's own key) |
| Alt+Shift+D | move the dock to the right, or back to the bottom |
| Alt+Shift+T | switch between the dark and the light theme |
| Alt+Shift+H | read about this pane in the manual |
| Alt+Shift+F | follow the agent, or stop following it |

On a Mac, Cmd stands where this manual writes Ctrl and Option where it writes Alt, and the window writes its keys in the Mac's order and words: Cmd+K, Cmd+, and Option+1 for the palette, Preferences and Home, and Option+Shift+N for a new app. The palette and the Keys list in Preferences show them that way, with a line above the list saying so. The window tells a Mac from its browser's own platform answer once, when it opens. A chord works only with exactly the modifiers it names, so Control with a letter does nothing on a Mac. The system's and text editing's keys (Cmd+Q, W, H, M, and Cmd+C, V, X, A and Z) are never the window's.

In a text box on a Mac, Option with a key types a character, so the Option keys are left to the box there. Saving a spec section is Ctrl+S, or Cmd+S on a Mac. This was seen only in headless Chrome told it is a Mac (Cmd and Option chords ran the commands and the same chords with Control did nothing); it was not run on a Mac, with a Mac keyboard or in the desktop app on macOS. The keys do nothing while a question or a dialog is open.

**Keys and the agent dock.** While a terminal tab of the dock has the focus, the keys are the program's: Ctrl+K, Ctrl+C, Ctrl+D, Ctrl+R, the arrows, Alt with a letter or a number and Alt+Shift with a letter all reach the shell or the agent program in it. Only two keys reach the window from there, because a terminal never passes them to its program: Ctrl+J, which closes the dock and puts the focus back in the pane, and Ctrl+, for Preferences (on a Mac, Cmd+K, Cmd+J and Cmd+, all do). Preferences marks these "also in a terminal". In the dock's other places (Chat's line, its buttons and tabs) every key in the table works. When the window opens with the dock open, the focus is in the pane, unless you were last working in the dock; the dock never takes the focus by itself while you work in a pane.

## The agent dock

The dock is the panel where you work with agents. Open it with **Agents** in the status bar, or Ctrl+J (Cmd+J on a Mac); the same keys hide it, and the programs in it keep running. It opens at the bottom of the window; **Move the terminal to the right** puts it on the right side (from a window 960 px wide), and the same button brings it back. It remembers its side, its size, whether it was open and the tab in front.

- **Chat** talks to Claude Code in the panel. Its line says whether Claude Code is installed and signed in. Choose a mode (Ask, Auto-accept edits, Plan), type in the line at the foot and press Enter. **Stop** ends a turn, **New Chat** starts afresh, and **Continue in Claude Code** opens the same conversation in a Claude Code tab. Chat works in the open project's folder, with FormAnything's tools and skill packs, and every call it makes shows in the dock.
- **New Terminal** (the plus) opens a shell tab in the open project's folder, or in your home folder with no project open. A shell tab gets no access to FormAnything's tools.
- **Assistant** is FormAnything's own small assistant, off until you turn it on in Preferences, Providers. Ask it in words; it answers with the model you chose there and runs FormAnything's own commands, the ones the menus and keys run, listing each one it ran. Anything that asks you first still asks. Window, Assistant opens it.
- **Claude Code, Codex, OpenCode, Grok Build, Cursor, Antigravity and Ollama.** Each program has a button in the dock's head once it is installed on this computer. Its tab runs the program in the open project's folder, already connected to FormAnything's tools with a key of its own that ends when the tab closes. **More agents** (the three dots) has a row for each program: installed, or not on this computer yet with an **Install** button: pressing it runs the maker's own install command in a new tab, where you see it and its output, and opens the program when it is done. The palette has Install Claude Code, Install Codex and so on too. Sign in to a program once in a terminal, as its own instructions say; FormAnything never signs in for you. `docs/AGENT_DOCK.md` says how each program is found and connected.
- **Agent calls** appears at the first call an agent makes to FormAnything, from a dock tab, from an agent outside the window or from the command line, and lists each call with its time, who made it and what it asked, then how it ended (done, or refused or failed with the reason). It only reads.
- **Restart this tab** starts the tab's program again; the cross on a tab closes it and ends its program. The head shows how the tab in front ended, such as its exit code.

**Starting a program outside the window.** From a terminal in FormAnything's folder, `./formanything claude`, `codex`, `cursor` or `antigravity` starts that program with FormAnything's server for that run only; `--in <folder or project id>` starts it in an app's folder. A first message goes after `--`, as in `./formanything claude --in tidechart -- "list the failing clauses"`, or in the variable `FORMANYTHING_MESSAGE`, or in a file named by `FORMANYTHING_MESSAGE_FILE` (owner-only on macOS and Linux). The message reaches the program as one piece of text, with its `&`, `%`, `$` and a leading dash intact.

`./formanything agents status` says, for each of the five programs, whether it is on this computer and signed in, where FormAnything's server is registered, and the line that starts it. On Windows, `formanything.bat` does the same with the message in `FORMANYTHING_MESSAGE` or its file rather than on the command line; no `.bat` file was run here, so that is written from the design, not from a Windows run.

**When an agent asks.** An agent may read anything at once. When it asks to run a program, bring code from the network or write outside FormAnything's own data folder (make an app, open a new folder, write the spec, pull source, start or stop a build step, change where Rust builds, prepare or check a submission), the window shows a question in the middle of the window. Its title says who is asking and in which project, such as "Claude Code in the dock is asking, in FormGarden", one plain sentence says what will happen ("Add a source to the app's list of sources: https://example.org/tides."), and "Why it asks" says why it asks. Writing the brief in Idea and reading anything never ask, since they write only inside FormAnything's own data folder.

- **Deny** does not run it, and the agent is told no. Escape denies.
- **Allow once** runs that one call; the next one asks again. When another question is already waiting, its Allow buttons come on after a moment, so a second click cannot answer it unread.
- **Always allow in this project** runs this program's steps in this project without asking, from now on (below).
- **More about this** opens the step's name, the tool, what it was asked to act on, the tool's own description and every argument, for when you want to be sure.

A question nobody answers within 90 seconds is refused and kept as a missed question (see below), and one whose agent hung up goes away by itself.
**Always allow in this project.** The third answer is for the steps of one agent program, in one project. Say you trust Claude Code in FormGarden: its later steps in FormGarden run with no question, and each is still listed in Agent calls, marked "done, allowed by trust". The answer is kept by the engine, for the project's folder and that program. It survives closing the tab, opening another tab of the same program, and restarting FormAnything; it ends if the folder is moved or replaced by another copy, and then FormAnything asks again. One Always answer also answers every question of that program and project that was waiting, so a person in the middle of many questions answers once. The status bar says "Claude Code trusted in FormGarden" while a trust is in force, and Preferences lists each under **Trusted agents** with **Take back**, which takes effect at once: the next step asks again, in a tab that is already open too.

**What Always allow never does.**

- Three kinds of step ask every time, whatever you have allowed: **making a new app**, **every Submit step** (choosing the registry copy and the credit, preparing, checking), and **stopping a build that this tab did not start**. Their questions say so and show no Always button.
- It is never given to an agent outside the dock, from the command line or from an outside MCP client: those questions have Deny and Allow once only.
- It is never given by an agent: only you, in the window, by pressing the button.
- It is never carried across projects. A step about another project or about every project, such as adding a new folder to your projects or changing where every app's Rust builds, asks every time and shows no Always button. A tab opened outside your listed projects cannot be trusted either.

**The guide.** The first time the dock opens, a short guide of a few steps shows what is where; **Close the guide** ends it, and More agents can show it again.

## On Android

FormAnything runs on Android 14 and newer, on tablets, Samsung DeX, Chromebooks and phones, with the same window and the same engine inside the app. On a wide window with a mouse it has the desktop layout; on a tablet the controls are sized for touch; on a phone it is one column. The menu row is there on every one of them, and slides sideways when the window is too narrow to show it whole; the last button of the top bar also opens every command. Share text from any app to FormAnything and it becomes the words of a new idea.

Ideas, New, the project's files, Spec, Check, Docs, Preferences and the Assistant work as on a computer. Build, Submit's git steps, pulling a family app's source, terminal tabs and Chat need programs Android does not have, and each says so: do those steps on a computer.

Your apps are kept inside FormAnything, where other apps cannot see them, and removing FormAnything removes them. To take one out, open it, choose **File**, **Save a Copy** and pick a folder; FormAnything says when the copy is there, or how many files are missing. Copy that folder to a computer to build and submit the app. Your settings are kept when you close the app. If FormAnything cannot start, the screen says why and has a **Try again** button. The Android app was checked on a computer that imitates Android, not on a phone or tablet.

The agent dock has two tabs there. **Assistant** is as above. **Termux agents** lists Claude Code, Codex, OpenCode and Grok Build when Termux has them, each with **Start**, which opens it in a Termux session. Termux needs two things once, and the tab shows them until they are done: allow FormAnything to run commands in Termux (**Allow running commands in Termux**), and add `allow-external-apps=true` to `~/.termux/termux.properties`. Ollama is reached by its address in Preferences, Providers. Cursor and Antigravity have no Android build.

## Missed questions

A question waits 90 seconds for you. If nobody answers, nothing is run, and FormAnything keeps what was asked, in the engine's memory, until the engine stops or you dismiss it. The agent is told that the person did not answer, that they can see what it asked, and that it should ask once more and not work around it.

- **The sign** "1 missed question" (or "3 missed questions") appears in the status bar once one is kept. Press it to open the card **Missed questions**. When a question arrives while the window is in the background, the title of the window starts with "A question is waiting" until you look; nothing else is added for it.
- **Each row** says who asked and in which project, what was asked in the words the question used, the step's arguments and when it was asked. **Allow when it asks again** lets that same step, with exactly the same arguments, from the same agent program in the same project, run once without a question if it comes within 30 minutes. It is used once and then gone; it allows nothing broader, and it does not run the step by itself. **Dismiss** forgets the row and any allowance on it.
- **It is only Allow once, given late.** It is never "Always", so it does not change what is trusted. The three kinds that ask every time (making a new app, every Submit step, stopping a build that tab did not start) cannot be allowed ahead at all: their row can only be dismissed, Allow says so, and the step asks you again when it comes back.
- **Only you give it.** An agent, the command line and an outside MCP client are refused when they try to allow or dismiss. An agent may read the list (`formanything_missed_list`) to see what it is waiting for.

The allowance is kept in memory, not on disk: restarting FormAnything ends it and the list.

## Bringing an app up to the starter

FormAnything's kit carries a list of faults of the starter that have been fixed since an app was made, in `kit/fixes.json`. Each entry says what a person sees while the fault is in an app, the files it concerns, how to fix it in plain words, and a probe that lets FormAnything tell from the app's files, without running it, that the fix is absent. The first list has eight entries: the Mac window buttons over the title, a command line that answers for an engine serving another data folder, a running engine older than its code giving no sign, a window-only command asked about before it is refused, an approval question that names only the tool, a read-only command run from the palette showing nothing, the app's rules not opening with its own summary, and the app's logs naming another app.

- **The count** shows in the guide as "Starter fixes (3)" beside the main button whenever the open app lacks some, read each time from the files. `./formanything cli kit-fixes <project>` lists them, and the tool `formanything_kit_fixes` gives an agent the same list.
- **Hand the starter's fixes** gives the agent the missing ones, one at a time: read the files it names, make the fix by the app's own laws, run the app and see what a person saw is gone, check, commit, one fix per commit. The agent never copies the starter's files over the app's.
- **When the app already does it another way,** the agent writes `kit fix <id>` in a `HASHOUT_LOG.md` beside the code; the probe then counts that fix as made and the count falls.

An app made by this version has none missing. A fix is never forced into an app: the count only says what is not there.

## Follow

While an agent works through FormAnything's tools, the window can go to the page its work concerns, so you see each stage as it happens instead of a window that stays on one page. This is called following. It is on to begin with.

- **The sign** is in the middle of the status bar, an eye and the word **Follow**. While an agent works it adds who and what, such as "Claude Code · checking". It turns amber, "Claude Code · waits for you to allow adding a source", while a question waits for your answer. Pressing it goes to the page the agent is working on.
- **The switch** is the same sign: press **Follow** to stop following, and again to follow. The window remembers the choice, after a restart too. The palette has **Follow the agent** and **Stop following the agent**, and the key is **Alt+Shift+F**, **Option+Shift+F** on a Mac.
- **Which page.** An agent's step goes to the page of its kind: the brief's steps to Ideas, a project's steps to Overview (or to New while an app is made), the family's and source's steps to Family, the spec's to Spec, the check and the contract to Check, the build's to Build and Submit's to Submit. The stage texts and the guide's own reads go nowhere. The page shows the change in place: a section changed by the agent appears in its box, a result in the report, a step in the list.
- **What you see.** A dot appears beside the page, on its toolbar button or in the sidebar, while the agent is there, and the page says "Claude Code is working here: checking", then "Claude Code was just here". A burst of steps settles on one page, and each page is kept at least two and a half seconds, so the window does not flick.
- **When it holds still.** The window does not move while a field on the page has the focus or you typed in one or in the dock's terminal in the last four seconds, while the guide tour or the command palette is open, for five seconds after you chose a page yourself, while Follow is off, or when the agent works in another project than the one open here. Then the sign says why it did not move ("Not moved while you type", "Not moved, because you just chose a page yourself", "Not moved, because the agent works in another project"), and pressing it takes you there, opening that project first if need be. The agent's changes still appear in their pages while you are elsewhere.
- **Agents outside the window.** An agent started from the command line or by another program that calls FormAnything's tools is followed in the same way.

## What is not proven

This manual describes what was seen in the window, from a Linux computer, in a browser and in the Linux desktop app. These things were not run, so nothing in this manual about them is more than a reading of the files.

- **macOS.** No part of FormAnything was run on a Mac: not the window in a Mac browser, not the desktop app, not a Mac keyboard, not the Mac's application menu with Cmd+Q, W, H and M, and not Option typing a character in a text box. The Cmd keys were seen only in headless Chrome told it is a Mac.
- **Windows.** Nothing was run on Windows, so no path with a backslash, no `cmd.exe`, no `winpty` terminal and no desktop installer.
- **Every `.bat` file.** `formanything.bat`, `formanything_oc_install.bat`, `build_app.bat` and the twins in an app you make were compared with their shell scripts by reading, never run.
- **The starter kits as desktop apps.** An app from each of the four kits was made, checked, built and opened on Linux, in a browser. The desktop shell of all four compiles on Linux, and an unpackaged build of the Rust and the Web app was opened there on a virtual display. No packaged desktop app of any of the four was run, and the desktop shells of the Python and Go apps were not opened.
- **A real password store.** Provider keys were saved and read with a stand-in for the system's store and with the sealed file, not with a Keychain, Credential Manager or Secret Service.
- **The idea walk with a real agent.** Nobody has yet gone from an idea to a submission through the walk above with a signed-in agent. The Idea questions, Always allow in this project and Follow were run with a stand-in that calls the same operations over `./formanything mcp`, and with real, unsigned agent tabs in the dock: the tab, its folder and the text handed to it were seen (Codex's tab received the stage text), the agent's answers were not.
- **Rounds and the review with a real agent.** The review text, the proposals and the existing-app brief were walked with a stand-in that makes the same calls over `./formanything mcp` and `./formanything cli`; what a signed-in agent does with the review text, whether it proposes well and whether it uses the app as a newcomer would was not seen.
- **Tools found from the Dock on a Mac.** The short path a Dock-started program has on a Mac was stood in for on Linux with an engine started with only `/usr/bin:/bin`; Node and Python in `/usr/local/bin` were then found. A real Dock start, `/opt/homebrew/bin`, and the desktop app's file chooser for the icon were not run.
- **A signed-in agent.** Claude Code, Codex, Cursor and Antigravity (and Grok, with a stand-in) were started in the dock and from the launcher, and given the tools and the packs, but never signed in. No Chat turn and no agent's call from a real signed-in session was seen. All four programs were real ones (Claude Code 2.1.332, Codex 0.172.0, Cursor 2026.11.22 and Antigravity 1.5.18). Cursor listed the 42 tools through its dock tab; the other three started no server before sign-in. Before sign-in Antigravity was seen reading only the file in your own home folder, `~/.gemini/config/mcp_config.json`, not the project's `.agents/mcp_config.json`; what it does after sign-in is not known.
- **Anything on GitHub.** No pull request was opened and no release was built or published; the workflows of the repositories were not run on GitHub. A submission was checked on one computer against a local clone of formanything-registry, never taken through to a merged pull request.
- **Signed and published apps.** The Linux desktop packages are unsigned, nothing is notarised, and no installer has been published.
- **A screen reader.** The announcements were read from the page's live regions, not heard.

A check that did not run is never shown as a pass: in Submit, a registry check that did not run says Not run.
