# FormAnything wiki

FormAnything is the Form family's app studio. You and an agent program make a whole Form app in it, and you can start with nothing but an idea: work it out into a brief, then start from a template that already boots, write the spec clean room, check it against the Form App Contract, build it, and prepare its submission to formanything-registry. It never pushes, signs or opens the pull request; you run the last commands yourself.

FormAnything is live: the family's compiler builds it for macOS, Windows and Linux, and FormPortal installs and updates it. These pages are a way in: the full walk through the window is `docs/MANUAL.md`, which the window itself shows under Docs.

## Start here

- [[Getting-Started]] · install, start the window, make a first app
- [[From-an-Idea]] · the brief, the guide that hands each stage to an agent, trust and follow
- [[The-Steps]] · New, Family, Spec, Check, Build and Submit in one page each way: window, command line, agent tool
- [[Agents]] · the dock, the five programs, the command line and what asks you first
- [[Building]] · the build steps, the desktop build and what a computer needs for it
- [[Submitting]] · what a submission needs, the registry folder, the commands you run
- [[Troubleshooting]] · refusals and messages seen while running it, and what each means

For how the branches and releases of this repository work, read `.docs/BRANCHING.md`.

## Three facts worth knowing early

1. The engine owns all state and work. The window draws what the engine says and sends your clicks back, and the command line and an agent's tools reach the same engine, so a project an agent makes is on the Home pane at once.
2. A change that runs a program, brings code from the network or writes outside FormAnything's data folder waits for you when an agent asks for it. The window shows who asked, in which project, what for and why, and Deny, Allow once or, for a dock tab in one of your projects, Always allow in this project. With no window open the call is refused as `no_window`. Making a new app, every Submit step and stopping a build the tab did not start ask every time, and trust never goes to an agent outside the dock.
3. An app you make is yours. It starts under Apache-2.0 unless you choose another licence in New, and the files it takes from the template, above all the agent dock, stay Apache-2.0.
