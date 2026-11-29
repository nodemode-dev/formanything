# Lessons from a first real build

What the first app made whole with this pack taught, as rules, each with its reason. They hold for any app. Open this file before the engine, the command line and the window are built, and again before measuring.

## Working

- **Change an existing file with one hand-made edit to one region; write a whole file only when it is new.** Reason: a rewritten file hides the real change from review and can lose lines nobody meant to touch. If a tracked file was rewritten whole by mistake, restore it from git and make the change again as one edit before committing.
- **Stop only the processes you started, by the process id you recorded, after checking it with `ps`.** Never stop programs by name or by pattern. Reason: other apps' servers share the machine, a broad stop can end them, and a safety check will refuse it anyway.
- **A source too long to read whole is marked as partly read, and what rests on it as provisional.** Reason: a summary drops the details a rule needs, and a later reader must be able to tell what is settled from what is a guess. See `sub-skills/clean-room-spec/SUB-SKILL.md`.
- **Check the specification for rules that contradict each other before building on it.** Two keys with one job, two commands owning one outcome. Reason: a contradiction found after the build costs a rebuilt feature; found before, it costs a sentence.

- **A finished list is not a finished app.** After the last item, start the app and use it as a person who has never seen it, and write down what such a person would reach for and not find, then plan another round. Reason: an agent builds the items it was given and stops, so what nobody listed is simply missing.
- **An app's icon is the person's.** Ask for their image; never draw, generate, download or borrow art for it, and say that the desktop build waits for it. Reason: the desktop build cannot start without icons, and art taken from elsewhere is someone else's mark.

## The engine and the command line

- **A command line that is one process per run loses background work and anything held only in memory.** Each `cli run` is a new process: a thread started to build an index dies when the command returns. Make the command wait for the work it started before it exits. Reason: the first build's index was never written because the process ended first.
- **State a person expects to last lives in the data folder, not in memory.** Selection, the current view and undo history must survive one command line run and the next, as well as a restart. Store undo as compact differences, not a whole document per step. Reason: a whole model per step meant tens of megabytes written per change at a thousand parts.
- **A running engine does not pick up edited code.** After changing engine code, restart the engine before judging the change, and say so when reporting a fix. Reason: fixes looked broken until the app was restarted.
- **Refuse a command that only the window can run before anything asks the person.** Reason: an approval question that ends in a refusal wastes the person's two minutes and the agent's wait.
- **An approval question says the command and its arguments, not only the tool.** Reason: a person cannot decide on "run a command".
- **A command the window or an agent waits on must not hold the document's lock while it waits for the window.** Give it a flag that releases the lock. Reason: a save that held the lock while waiting for the picture it needed deadlocked.

## The window

- **Measure on the built window, never on a development server.** Under 4x CPU and a slow network a development server took tens of seconds to deliver a large library that the built window delivered in a few. Reason: the numbers on a development server say nothing about what a person gets.
- **Preload the fonts the first frame needs**, in the page head, for every face the first paint uses, including the monospace face of any code, number or part column. Reason: without it the first frame showed blanks where text belonged and then jumped.
- **Hide a container by hiding it, and never set a child to visible inside a hidden parent.** A child with `visibility: visible` shows through a hidden parent. Reason: a hint showed through a closed card.
- **Give buttons and labels whose text changes a fixed width.** A colour button that grew and shrank with its colour's name moved everything beside it. Reason: a layout shift of any size is a flash, and fixed widths cost nothing.
- **Count what the list shows.** A status line, a title or a badge takes its number from the same list the person sees, not from the whole store. Reason: "407 of 408" with no filter set looked like a fault.
- **Match a person's typing leniently.** Compare sizes and codes as one phrase, ignoring case and extra spaces. Reason: a search for "1x1" found nothing against names written "1 x  1".

## Checking in a browser

- **Frame the thing first, wait for the request to arrive, then judge.** Reason: clicks and drags that missed their target, and results read before a throttled request returned, gave false failures.
- **A test part that looks wrong is first suspected of being wrong itself.** Generate it again with the winding or the name the engine expects before editing the renderer or the finder. Reason: a suspected renderer fault in the first build was a hand-made part with its faces wound inward.
- **Say what was not run.** A library that only the person may fetch, a desktop app that was never opened and systems that were not at hand are listed under "never run", not left out. Reason: the next person must know where the real risk is.
