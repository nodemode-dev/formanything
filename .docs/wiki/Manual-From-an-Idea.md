# From an idea to an app

This page is the short way in for a person who has only an idea. The full walk, with every button's name, is the first section of `docs/MANUAL.md`, which the window shows under Docs.

## The path

1. **Ideas.** Write what you want to make, press **Work it out with an agent** and answer its questions in the dock, or fill the brief in by hand. Read it, change it, press **Settle the brief**. Only you can settle; an agent's call to settle is declined.
2. **New.** It is filled in from the settled brief. Choose a folder and press **Create app**. The brief is tied to the app and stays with it, in FormAnything's data folder.
3. **The guide.** One line under the project toolbar, on every step, says where the app is on the path (Idea, Made, Spec, Items, Check, Run, Desktop, Papers, Submit) and the one next thing, with a button that hands that stage to the agent you chose. **Read the text** shows what the agent will be told before anything is sent.
4. **Items.** Each item of the brief is built one at a time. You try it in the app and tick it. An agent can say an item is being built or stuck, never done.
5. **Say what went wrong.** Three boxes, what you did, what you saw and what you expected, go to the agent as they are.
6. **Check, Build, Submit.** A failed check, a failed build step, the papers and what Submit lacks each have a button that hands FormAnything's text for it to the agent. Submit's own steps, the public repository, the push and your credit stay yours.
7. **Review and the next round.** When every item of a round is ticked, the guide offers **Review round N**. The agent starts the app and uses it as a person who has never seen it, goes through what any desktop app is expected to do, and proposes the next round. In Idea you **Accept** or **Drop** each proposal and press **Start round N+1**. An agent never accepts, starts a round or ticks an item.

## An app that already exists

An app made before briefs, or by an earlier FormAnything, has no brief. In Ideas, or on Brief in the app's workspace, press **Write this project's brief** on its row. The agent reads the app and writes the brief, with a line for each item saying where it saw it work. Read the list, press **Tick what the agent found built** and check the items it shows, then **Tick these**. Settle the brief, then review the round. If the guide shows **Starter fixes**, those are faults of the starter that this app still has; the agent fixes them one at a time.

## The brief

A brief is a name, an id, a kind, a one-line summary, who it is for, what it stands in for (empty for an original app), rules every stage keeps, and an ordered list of what a person must be able to do. It is kept as JSON in the ideas folder of the data folder, never inside an app and never in `kit/`. An app made before briefs existed has no brief: Idea lists it as "Made before briefs" and offers **Write this project's brief**. From a terminal: `./formanything cli idea start`, `list`, `read`, `write`, `item`, `prompt`, `project`; `./formanything cli stage list` and `stage prompt <project> --stage <stage>` print where a project is and the text for a stage.

## Trust

The approval question has a third answer, **Always allow in this project**, for one dock program in one project. The program's later steps there run without a question and are still in Agent calls. Preferences lists each trust under Trusted agents with **Take back**. It is never offered for making a new app, any Submit step or stopping a build that tab did not start, never to an agent outside the dock, and never for another project.

## Follow

While an agent works the window goes to the page its work concerns, and the status bar says who is doing what. It holds still while you type, while the command palette is open and just after you chose a page. **Follow** in the status bar, the palette or Alt+Shift+F (Option+Shift+F on a Mac) turns it off and on.

## What was not seen

No signed-in agent took anyone through this path: the agent's side was a stand-in calling the same operations, and real unsigned program tabs showed that each received its text. Nothing was run on macOS or Windows.

The guide's program menu offers Claude Code, Codex, Cursor, Antigravity and Grok Build (the menu still lists it as Grok in v0.13.0). On Android, Ideas and the brief work as on a computer, and text shared to FormAnything from another app becomes the words of a new idea; see [[Manual-Android]].
