# FormAnything MCP tools

Written by `./formanything agents sync` from the answer of FormAnything's own MCP server
(`./formanything mcp`, `tools/list`). Never edit it by hand: change the engine, then run the sync;
`./formanything agents check` fails while this file and the server differ.

62 tools: 37 only read, 25 can change something, 18 of which wait for the person's approval in the
window.

## What the server tells an agent first

FormAnything is the Form family's app studio: it makes a new Form app from the kit's template,
checks it against the Form App Contract, keeps its clean-room papers, builds it with the app's own
launcher, and reads how the family's released apps do things. The loop: formanything_contract once;
formanything_projects_new (or formanything_projects_open) for the app; formanything_spec_init, then
formanything_spec_cite for every public source you read; write the app's code in its folder with
your own tools; formanything_check until ok is true; formanything_build_start and
formanything_build_status to install and build it. To learn how a real Form app does something,
formanything_family lists the public apps, formanything_source_get pulls one at its released tag
into FormAnything's data folder (read only, never into the project), and formanything_source_search,
formanything_source_read and formanything_skills_list read it. Never copy another vendor's product;
cite only public pages, documents, standards, videos or the author's own use. Tools marked read-only
change nothing and never ask. A tool that runs a program, brings code from the network or writes
outside FormAnything's data folder (formanything_projects_new, formanything_projects_open of a
folder not yet listed, formanything_spec_init, formanything_spec_cite, a formanything_source_get
that fetches, formanything_build_start) waits for the person to allow it in the FormAnything window,
and is refused when no window is open or the person declines: say so and do not retry on your own.
In a FormAnything dock tab the person may answer Always allow in this project; then those tools run
in that tab's project without asking (formanything_trust_list says where), except
formanything_projects_new, every formanything_submit_ tool and stopping a build your tab did not
start, which always ask. Leave that choice to the person: never ask them to trust you.

## Contents

- `formanything_projects_list` (reads only): The projects FormAnything remembers, newest opened
  first, each with its folder, version, licence and kind, and whether the folder is still there.
  limit gives only the newest few (the recent projects).
- `formanything_projects_new` (can change something): Make a new Form app from one of the kit's
  starter kits in [folder]/[id] and add it to the projects. The app starts Apache-2.0 unless another
  licence is chosen: one of the registry's eight (projects_licences lists them) or any other SPDX
  id, which is allowed and marked for the owners' decision, never refused. The kit writes the chosen
  licence into LICENSE and everywhere the app names it. Answers the project, its starter kit
  (stack), the licence written, whether it is copyleft, the note on review and the kit's own notes.
  Needs the person's approval in the FormAnything window.
- `formanything_projects_ports` (reads only): The window, preview and engine ports New gives an app
  when none are named: the first block from 6300 and 8300, in steps of ten, that no family app or
  known project uses and nothing on this computer listens on, so two made apps never share ports.
- `formanything_projects_licences` (reads only): The licences New offers, from the one list the
  engine keeps: the registry's eight accepted SPDX ids with Apache-2.0 the default, each with
  whether it is copyleft (such an app cannot share code with the family's Apache-2.0 apps) and the
  sentence on review shown when it is chosen. Any other SPDX id may be typed instead: with licence,
  the answer also says of that id whether it is well formed, listed and copyleft, and its sentence.
- `formanything_projects_open` (can change something): Add an existing Form app folder to the
  projects. A symbolic link is refused; open the folder it points to. A folder FormAnything does not
  list yet needs the person's approval in the FormAnything window, because its files become readable
  through these tools; a listed one is opened again at once.
- `formanything_projects_show` (reads only): One project's row: id, name, folder, version, licence,
  kind, bundle identifier, the window, preview and engine ports its files set, when it was opened
  and whether its folder is still there.
- `formanything_projects_forget` (can change something): Remove a project from the list. No file is
  deleted or moved. Refused as build_busy while one of its build steps, or the app that Run serves,
  is running. Needs the person's approval in the FormAnything window.
- `formanything_icon_state` (reads only): Whether the app has its icon set under src-tauri/icons
  (set), whether it is still FormAnything's plain square stand-in (stand_in), the sentence to show
  when it is not ready (said), the app's accent colour, and whether the app's window packages, which
  hold its Tauri icon tool, are installed. The desktop steps need an icon. An agent never sets an
  app's icon. Ask the person to choose an image of their own in Overview, in the Icon card, or to
  use the plain square for now. Never take, draw or download art for it.
- `formanything_build_steps` (reads only): The build steps for the project, in the order
  formcompiler builds an app (doctor, install, install-desktop, build, freeze, cargo-check,
  desktop-build, then run), read from the launcher against the contract's command list: each with
  its command, the launcher's own words for it, whether it is offered (and why not), whether this
  computer cannot run it (as the last doctor found: Rust, the platform's web view, Node, Python) or
  is not ready for it, and its last run: state (none, waiting, running, passed, failed, cancelled),
  when, how long, the exit code, for a failure one sentence from the end of its log, and for a
  desktop build the bundles it made (name, kind, size in bytes, path). Each step also has evidence,
  read from the disk and never run: {found, what, when} for a step whose output is there even if
  FormAnything did not run it (the installs, the built window, the frozen engine, the Rust build,
  the bundles); bundles lists every bundle found. machine says which file each tool is and where it
  was found, or where FormAnything looked (chosen is what Where tools are holds, build_tools). Also
  the app's ports, Run's address while it serves (one that ends in #claim= and a code gives the
  app's key to the first window that opens it, once for each run, so leave it to the person unless
  they ask you to open the app), where Rust builds (rust), and what the build cannot do on this
  computer (limits: signing, notarising, other systems' bundles).
- `formanything_build_start` (can change something): Run one build step in the project's folder,
  with a fixed argument list, no shell, and FormAnything's own settings and any signing keys removed
  from the environment: doctor, install (--lite), install-desktop, build (the window), freeze (the
  engine, then the frozen engine's own --selfcheck), cargo-check (cargo check --locked in
  src-tauri), desktop-build (this computer's own bundles, unsigned, the updater's files off, through --config),
  or run (the app's engine and window on the ports its files set; it serves until build_cancel stops
  it). all runs every offered step up to the desktop build that this computer can run, in that
  order, stopping at the first failure. One build runs at a time for a project; a second is refused
  as build_busy. Rust builds in the folder build_options names. The person approves it first.
  Answers at once; build_status follows the log. Needs the person's approval in the FormAnything
  window.
- `formanything_build_options` (can change something): Where the desktop build and cargo check build
  Rust, for every project: the target folder (a full path; empty for each app's own
  src-tauri/target) and the number of jobs (0 for cargo's own choice). With neither, reads them.
  Unset, they come from CARGO_TARGET_DIR and CARGO_BUILD_JOBS in the engine's environment. The
  folder reaches the app's own scripts as [APP]_CARGO_TARGET_DIR. Kept in the data folder; nothing
  is built. A change decides where later builds write, so an agent's change waits for the person's
  approval in the window; reading does not.
- `formanything_build_tools` (can change something): Where Build finds Node and Python, for every
  project: a folder that holds the program, or the program's file; empty means FormAnything finds
  it, in its own path, the person's shell path and the usual install folders. With neither, reads
  them and says where FormAnything looks. A wrong value is refused with a sentence (not there, not
  runnable, or older than Node 22.12 or Python 3.12). A change takes effect at once, for Build's
  readiness, its steps and the app's own launcher. Kept in the data folder; nothing is built. A
  change decides which programs later builds run, so only the person changes it, in Preferences; an
  agent and the command line may read it.
- `formanything_build_status` (reads only): One step's log and its last run: the running step, or
  the step named, or the one that ran last. The engine keeps each step's last log, so this also
  reads a step that ended before the engine restarted. Lines from since on (at most 5000 at a time;
  next is where to continue; total is how many there are).
- `formanything_build_cancel` (can change something): Stop the project's running step, or stop the
  app that run is serving: the step's whole process group is asked to stop, then ended after five
  seconds, and any steps after it are skipped. An agent's stop waits for the person's approval in
  the window; with nothing running it answers at once.
- `formanything_check` (can change something): Check a project against the Form App Contract with
  the kit's checker and keep the report as the project's last check. The report lists every clause
  the tool reads with its state, and each finding with its rule, file and line; ok is false when a
  MUST clause fails. On the command line the target may also be a folder.
- `formanything_check_last` (reads only): A project's last check as the engine kept it: {id,
  checked_at, report}, with report null when it was never checked.
- `formanything_check_folder` (reads only): Check any app folder against the Form App Contract
  without adding it to the projects. Nothing is kept. A folder that is not inside a listed project
  waits for the person's approval in the window, because the report quotes its files.
- `formanything_contract` (reads only): The kit's Form App Contract as data: its title and version,
  each section with its clauses, and per clause its number, MUST or SHOULD, whether the kit's tool
  or an owner's review checks it, and its text. clause gives one clause, such as 6.4; section, level
  and checked_by narrow the list.
- `formanything_family` (reads only): Every public Form app as formadaptor publishes it in
  family.json: its id, name, repository, kind, launcher, licence, what it offers (MCP tools, skill
  packs, the agent dock, an extension host; null where its manifest does not say), and its newest
  release with tag and date. Read from the network at most every ten minutes and kept in the data
  folder; with cached the network is never reached. When the file cannot be reached the answer says
  so plainly and gives the kept copy, or no app when there is none.
- `formanything_family_app` (reads only): One public Form app from family.json, found by its id,
  registry name, repository name or launcher, such as formcad or formCAD.
- `formanything_family_rights` (reads only): For one project, every family app from the kept family
  list with its licence and a verdict by the family's licence rule: take (its code may be copied and
  adapted, keeping attribution), read (read it and describe it in your own words; copy nothing) or
  review (the owners decide). The rule: an Apache-2.0 project takes code only from Apache-2.0
  repositories; a GPL-3.0-only project may take from any; anything else is for review. Where an
  app's source has been pulled, folders whose own licence file names another licence (such as
  form.ext's Apache-2.0 sdk/ and templates/) get a verdict of their own in folders. Never reaches
  the network; fetch the list with family first.
- `formanything_idea_start` (can change something): Start a new brief from the person's own words,
  kept in FormAnything's data folder. With project, start the brief of an app made before
  FormAnything kept briefs (or answer the one it has). Answers the brief, with its idea id.
- `formanything_idea_list` (reads only): Every brief FormAnything keeps, newest changed first:
  drafts, settled ones and those tied to a project.
- `formanything_idea_read` (reads only): One brief: name, id, kind, summary, instead_of, who_for,
  items (each title, detail, state todo, doing, done, stuck or proposed, its round and any
  evidence), rules, state draft or settled, the round being built, the reviews, the project it is
  tied to, its revision and what it still needs before it can be settled.
- `formanything_idea_write` (can change something): Write one or more fields of a draft brief;
  fields not given are left as they are, and an empty text clears a field. Text is plain text.
  Writes only inside FormAnything's data folder.
- `formanything_idea_item` (can change something): Change the ordered list of what a person must be
  able to do: add (title, detail, at index or at the end), edit (index, title and or detail), move
  (index to to) or remove (index). At most 40 items; a new item starts todo. An item's state is the
  stages' business: an agent marks it doing or stuck with stage_item, and only the person ticks it
  done in the window.
- `formanything_idea_propose` (can change something): After a review of a settled brief's round:
  propose what a person still needs, as items for the next round, and the review's notes. Each item
  lands proposed, after the others, and waits for the person to accept or drop it in the Idea pane;
  no existing item changes. An agent never accepts an item, starts a round or ticks an item done.
- `formanything_idea_settle` (can change something): Mark a brief settled, so New can make the app
  from it. The person's own step in the window: an agent's call is refused.
- `formanything_idea_reopen` (can change something): Make a settled brief a draft again, so it can
  change. The person's own step in the window: an agent's call is refused.
- `formanything_idea_prompt` (reads only): The first message FormAnything gives an agent tab that
  works out this idea with the person.
- `formanything_idea_of_project` (reads only): The brief tied to a project, or null for a project
  made before FormAnything kept briefs.
- `formanything_kit_fixes` (reads only): The fixes to the kit's app template that this project's app
  lacks, read from the app's files without running it: {id, count, missing}, each missing fix as
  {id, since, title, sees, files, how}, where how says in plain words what to change and where the
  template does it. An app that does a fix its own way names it in a HASHOUT_LOG.md as kit fix [id].
- `formanything_missed_list` (reads only): The questions FormAnything asked the person for an
  agent's call and nobody answered within two minutes, newest first, kept only while the engine
  runs: what was asked in the words the window used, the operation and its arguments, who asked, the
  project, when, and state, missed or allowed (the person chose Allow when it asks again; until is
  when that ends). An agent reads this to see what it is waiting for; only the person answers.
- `formanything_projects_tree` (reads only): A project's files and folders, sorted by path, without
  installs and build output; a symbolic link is shown as a link and never entered.
- `formanything_projects_file` (reads only): One text file inside a project, read only, at most 1
  MB. A path outside the project, a symbolic link and a file that is not text are refused.
- `formanything_source_get` (can change something): Bring a public Form app's source onto this
  computer at its newest released tag: a shallow clone of its public repository into the data
  folder's sources/, made read only, never into a project. When FORMANYTHING_SOURCES_FROM names a
  folder holding a git clone of the repository under its own name, the copy is taken from that clone
  instead, at the released tag when the clone has it and at its checked-out commit when it does not,
  and the answer says so. When that tag is already here nothing is fetched. Answers where it is, the
  tag, the commit, how and from where it was pulled, when, its file count and size, and the licence;
  source_files, source_read and source_search then read it. A pull that fetches needs the person's
  approval in the FormAnything window, because it brings code from the network onto this computer.
- `formanything_source_list` (reads only): The family apps whose source is on this computer, with
  tag, commit, licence and folder.
- `formanything_source_remove` (can change something): Delete the copy of a family app's source from
  the data folder. Nothing outside the data folder's sources/ is touched. Needs the person's
  approval in the FormAnything window.
- `formanything_source_files` (reads only): The files of a pulled source with their sizes: all of
  them, one folder (under) or those matching a glob such as *.py or backend/app/*.
- `formanything_source_read` (reads only): Read one text file of a pulled source by lines, 400 at a
  time unless lines says otherwise. Symbolic links and paths outside the source are refused.
- `formanything_source_search` (reads only): Search a pulled source for words, or a regular
  expression with regex: each match with its file, line and text. Binary files and files over 1 MB
  are skipped.
- `formanything_source_search_all` (reads only): Search every pulled family source at once (or those
  named in apps) for a symbol or phrase: results grouped by app and file, each match with its line,
  a few lines of context around it, and the tag and commit it was read at. Reads only what
  source_get already brought onto this computer; never reaches the network.
- `formanything_skills_list` (reads only): The skill packs in a pulled family app's source: each
  pack's name, description, file count and sub-skills, and the skill names its release lists. Pull
  the source first with source_get.
- `formanything_skills_read` (reads only): Read one file of a skill pack in a pulled family app's
  source: its SKILL.md by default, or a sub-skill or reference such as
  sub-skills/agent-dock/SUB-SKILL.md.
- `formanything_spec_init` (can change something): Make the project's clean-room papers from
  FormAnything's templates: spec/SPEC.md (the app's behaviour as outcomes, each with its source) and
  spec/PROVENANCE.md (each public source, when it was read and what it established). A file that is
  already there is kept as it is. Needs the person's approval in the FormAnything window.
- `formanything_spec_read` (reads only): The project's spec/SPEC.md and spec/PROVENANCE.md, and the
  provenance entries as data: source id, date read and what each established.
- `formanything_spec_cite` (can change something): Append one public source to the project's
  spec/PROVENANCE.md as the next [Sn] entry: its address, kind, title, the date it was read and what
  it established. Cite only public pages, documents, standards, videos or the author's own use;
  never another product's source, binary, help text or data. Needs the person's approval in the
  FormAnything window.
- `formanything_spec_write` (can change something): Replace one section of the project's
  specification with new plain text (Markdown, no heading of level one or two). Sections: goal,
  non_goals, audience and features, open_questions in spec/SPEC.md; statement (the clean-room
  statement), sources and borrowed in spec/PROVENANCE.md; instead_of, the one line saying what the
  app stands in for, kept as alt_of in apps/products-row.json (at most 60 characters; empty means
  nothing). A missing section is added in its place. Give base, the section's base from spec_read,
  so a change made since is not overwritten. Each write can be undone with spec_undo while the
  engine runs. Long dashes, emoji and a code block that is not closed are refused. Needs the
  person's approval in the FormAnything window.
- `formanything_spec_undo` (can change something): Undo the last section write made through
  spec_write since the engine started, one step each call, putting the section back as it was.
  Refused when the section has been changed in another way since. Needs the person's approval in the
  FormAnything window.
- `formanything_spec_borrow` (can change something): Record in the project's spec/PROVENANCE.md,
  under Borrowed parts, one piece of code taken from a pulled Form family source: the next [Bn]
  entry with the app, its repository, the path, the tag and commit it was pulled at, its licence (a
  folder's own licence file wins over the repository's) and what it is used for. The answer gives
  the family rule's verdict for this project (take, read or review); a part the rule says to read
  only is recorded all the same and the spec's checklist fails until it is gone. Pull the source
  first with source_get. Needs the person's approval in the FormAnything window.
- `formanything_stacks_list` (reads only): The starter kits projects_new can make an app from, and
  the default: each with its id, name, one-line summary, what it is good for and not for, its
  languages and the toolchains it needs. Every kit has the same window, menus, dock and desktop
  shell; only the engine differs.
- `formanything_stacks_suggest` (reads only): The starter kit that suits an app, from what the
  person wrote about it: {id, why}, why being one sentence that names the words it went by. It
  matches plain words and runs no model. The person chooses; tell them the reason and that another
  kit can be taken.
- `formanything_stage_list` (reads only): Where the project is on FormAnything's path from an idea
  to a submission, worked out from its brief and its files: the idea, the app made, the
  specification, each item of the brief's current round, the round's review, the check, build and
  run, the desktop app, the papers and Submit, each with its state and a sentence, and next, the one
  next thing to do: the stage text to hand an agent (stage_prompt gives it) or the pane where the
  person does it. A project with no brief still has a path; next says so and offers to write a
  brief. kit_fixes counts the kit's fixes the app lacks.
- `formanything_stage_prompt` (reads only): FormAnything's own text for one stage of the project,
  filled from its brief and its files, for the person to hand to an agent: specification, build_item
  (the next item not done, or item), continue, fault (with did, saw and expected: what the person
  did, saw and expected), check_failed (the last check's failed clauses), build_step_failed (the
  failed step, or step, and where its log is), papers, submit_blocked (what Submit lacks), review
  (use the app as a first-time person once a round is ticked, then propose the next round with
  idea_propose), kit_fixes (the kit's fixes this app was made before). Only reads.
- `formanything_stage_item` (can change something): Mark one item of the project's brief as doing
  while you build it, or stuck when you cannot go on. Only the person marks an item done, in the
  window, after trying it.
- `formanything_submit_status` (reads only): Everything a submission to formanything-registry needs
  for the project, each item with its state (ready, missing, warn or unknown), a sentence and the
  pane or file that fixes it: the public repository and the commit to review (clean tree, pushed as
  far as this computer knows, a version tag), the Form App Contract at that commit, the proposed
  registry entry and products row, a NOTICE row for every direct dependency, the instead-of line,
  the clean-room statement and provenance, the licence against the accepted list, the names, the
  README, screenshot and changelog, the credit and the chosen registry clone. Also the
  submission.json it would write and the fields it has no source for, and dock_entries: the files in
  the project holding an open dock tab's own temporary MCP entry, which the clean-tree item does not
  count as a change. Reads only; nothing leaves the computer.
- `formanything_submit_choose` (can change something): Remember, for this project, the local clone
  of formanything-registry that Prepare writes into and Check runs, and the credit the submission
  gives: author, contact (an email address or a URL) and GitHub login. Also the submitted
  repository, when it is not the one the app's git remote names, and the original repository to
  credit, when the submitted repository is itself a fork of someone else's work; the fork is always
  nodemode-dev/[repo] after the submitted repository, which for an app already in nodemode-dev is
  that repository itself. An empty registry forgets the clone, so Prepare writes into the project's
  own dist/submission/[id]/; an empty value forgets what was given. Values left out stay as they
  are. All of it is kept in the data folder's submission state. Answers the new status. Needs the
  person's approval in the FormAnything window.
- `formanything_submit_prepare` (can change something): Write the submission folder:
  submission.json, README.md, PROVENANCE.md and CHANGELOG.md and the app's screenshot, into
  submissions/[id]/ of the chosen registry clone, or into the project's own dist/submission/[id]/
  when none is chosen. Every word comes from the project's own files (its registry entry,
  tauri.conf.json, README, spec/PROVENANCE.md, NOTICE.md and CHANGELOG.md); a part with no source is
  left out and listed in missing with the file that would hold it, never made up. It is refused
  while a file it reads is changed in the app's folder and not committed, since the files would then
  say what the commit does not. A file the previous Prepare wrote there and this one does not (an
  old screenshot's name) is removed and listed in removed; nothing else in the folder is touched,
  and files already there that Prepare did not write are listed in extra, since the registry refuses
  them. It also writes the pull request's text, the registry's template filled in from these files,
  into the data folder. Nothing leaves the computer. Needs the person's approval in the FormAnything
  window.
- `formanything_submit_check` (can change something): Run the registry's eight checks (Shape,
  Repository, The Form App Contract, The proposed registry entry, Dependencies, Refusals, Names,
  Block list) on the prepared folder: with a registry clone chosen, its own tools/check.py from that
  clone, which only reads files, with --source pointing at the project so the commit is read locally
  and nothing is fetched, and with formcompiler, formadaptor and formportal when their checkouts sit
  beside the clone; with no clone, FormAnything's own checks for what it can (Shape, Repository, the
  contract at the commit, the entry, Dependencies) and NOT RUN for the rest. Answers each check's
  status (PASS, FAIL, NOT RUN) with its errors (rule, file, line, message) and notes. With a clone,
  once Shape passes, it also runs the clone's tools/handoff.py --preview into a temporary folder and
  answers handoff: the three files approval would write for formcompiler, FormPortal and
  formadaptor, read only. The pull request's text is written again with the report. It runs a
  program, so the person approves it first. Needs the person's approval in the FormAnything window.
- `formanything_submit_commands` (reads only): The exact commands that branch, commit and push the
  prepared submission and open the pull request to formanything-registry, in order, for the person
  to run themselves: When the app's own commit is not pushed yet, its push comes first. FormAnything
  never pushes, never signs and never opens the pull request. Each step has its command, a sentence
  and, when the gh program is on the path, its gh one-line form as text; nothing is run. The last is
  the address that opens the pull request with its title and the prepared text (the gh form passes
  the text's file with --body-file).
- `formanything_submit_files` (reads only): The submission files as Prepare last wrote them, read
  back from their folder, with where and when they were written, what was missing and what else is
  in the folder, and the pull request's text (body) with the file it is kept in (body_file).
- `formanything_trust_list` (reads only): Which agent programs the person trusts, each in one
  project: the project's id and name, the program (claude, codex, cursor, antigravity or grok) and
  its name, the folder the trust was given for, when it was given, and in_force, false when that
  folder has moved or been replaced since, so the trust no longer applies. A trusted program's calls
  in a dock tab of its project run without the person's question, except making a new app, every
  Submit operation and stopping a build that tab did not start, which always ask. Trust is given
  only by the person in the FormAnything window and is never given to an agent outside the dock.

## formanything_projects_list

**Projects**

The projects FormAnything remembers, newest opened first, each with its folder, version, licence and
kind, and whether the folder is still there. limit gives only the newest few (the recent projects).

This tool reads only, the same call twice has the effect of one.

Arguments:

- `limit` (integer, optional): Only the newest N projects.

## formanything_projects_new

**New app**

Make a new Form app from one of the kit's starter kits in [folder]/[id] and add it to the projects.
The app starts Apache-2.0 unless another licence is chosen: one of the registry's eight
(projects_licences lists them) or any other SPDX id, which is allowed and marked for the owners'
decision, never refused. The kit writes the chosen licence into LICENSE and everywhere the app names
it. Answers the project, its starter kit (stack), the licence written, whether it is copyleft, the
note on review and the kit's own notes. Needs the person's approval in the FormAnything window.

This tool can change something, waits for the person's approval in the window.

Arguments:

- `name` (string, required): The app's display name: one word of 2 to 40 letters and digits,
  starting with a letter, such as FormDemo ("Form Demo" is refused).
- `id` (string, required): The app's id: 2 to 32 lower-case letters and digits, starting with a
  letter, no hyphen, such as formdemo.
- `folder` (string, required): An absolute path of the folder to make [folder]/[id] in.
- `identifier` (string, optional): The reverse-domain identifier, such as ai.nodemode.formdemo
  (default: the kit's).
- `kind` (string, optional): The catalogue kind, 2 to 24 lower-case letters and hyphens (default:
  the id without form, never the template's starter).
- `summary` (string, optional): One sentence on what the app does, at most 160 characters, without
  long dashes or emoji.
- `hue` (string, optional): The app's hue, its accent and its colour in FormPortal, #rrggbb
  (default: one the kit picks from the id, far from every family app's hue).
- `licence` (string, optional): The SPDX licence id: Apache-2.0, MIT, BSD-2-Clause, BSD-3-Clause,
  ISC, MPL-2.0, GPL-3.0-only, GPL-3.0-or-later (default Apache-2.0), or any other SPDX id, marked
  for the owners' decision.
- `window_port` (integer, optional): The window's development port, 1024 to 65535 (default, with
  engine_port: the block projects_ports proposes).
- `engine_port` (integer, optional): The engine's port, 1024 to 65535.
- `stack` (string, optional): The starter kit, what the engine is written in: python (the default),
  go, rust or web (no engine process). stacks_suggest says which suits the idea, stacks_list what
  each is good for.
- `idea` (string, optional): A settled brief's idea id (idea_list): the new app's brief, tied to the
  project so the stages work through its items.

## formanything_projects_ports

**Ports for a new app**

The window, preview and engine ports New gives an app when none are named: the first block from 6300
and 8300, in steps of ten, that no family app or known project uses and nothing on this computer
listens on, so two made apps never share ports.

This tool reads only, the same call twice has the effect of one.

No arguments.

## formanything_projects_licences

**Licences for a new app**

The licences New offers, from the one list the engine keeps: the registry's eight accepted SPDX ids
with Apache-2.0 the default, each with whether it is copyleft (such an app cannot share code with
the family's Apache-2.0 apps) and the sentence on review shown when it is chosen. Any other SPDX id
may be typed instead: with licence, the answer also says of that id whether it is well formed,
listed and copyleft, and its sentence.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `licence` (string, optional): An SPDX id to judge, such as EUPL-1.2.

## formanything_projects_open

**Open folder**

Add an existing Form app folder to the projects. A symbolic link is refused; open the folder it
points to. A folder FormAnything does not list yet needs the person's approval in the FormAnything
window, because its files become readable through these tools; a listed one is opened again at once.

This tool can change something, waits for the person's approval in the window.

Arguments:

- `path` (string, required): The app's folder, an absolute path.

## formanything_projects_show

**Project**

One project's row: id, name, folder, version, licence, kind, bundle identifier, the window, preview
and engine ports its files set, when it was opened and whether its folder is still there.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_projects_forget

**Forget project**

Remove a project from the list. No file is deleted or moved. Refused as build_busy while one of its
build steps, or the app that Run serves, is running. Needs the person's approval in the FormAnything
window.

This tool can change something, may remove or replace something, waits for the person's approval in
the window.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_icon_state

**The app's icon**

Whether the app has its icon set under src-tauri/icons (set), whether it is still FormAnything's
plain square stand-in (stand_in), the sentence to show when it is not ready (said), the app's accent
colour, and whether the app's window packages, which hold its Tauri icon tool, are installed. The
desktop steps need an icon. An agent never sets an app's icon. Ask the person to choose an image of
their own in Overview, in the Icon card, or to use the plain square for now. Never take, draw or
download art for it.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_build_steps

**Build steps**

The build steps for the project, in the order formcompiler builds an app (doctor, install,
install-desktop, build, freeze, cargo-check, desktop-build, then run), read from the launcher
against the contract's command list: each with its command, the launcher's own words for it, whether
it is offered (and why not), whether this computer cannot run it (as the last doctor found: Rust,
the platform's web view, Node, Python) or is not ready for it, and its last run: state (none,
waiting, running, passed, failed, cancelled), when, how long, the exit code, for a failure one
sentence from the end of its log, and for a desktop build the bundles it made (name, kind, size in
bytes, path). Each step also has evidence, read from the disk and never run: {found, what, when} for
a step whose output is there even if FormAnything did not run it (the installs, the built window,
the frozen engine, the Rust build, the bundles); bundles lists every bundle found. machine says
which file each tool is and where it was found, or where FormAnything looked (chosen is what Where
tools are holds, build_tools). Also the app's ports, Run's address while it serves (one that ends in #claim=
and a code gives the app's key to the first window that opens it, once for each run, so leave it to
the person unless they ask you to open the app), where Rust builds (rust), and what the build cannot
do on this computer (limits: signing, notarising, other systems' bundles).

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_build_start

**Build**

Run one build step in the project's folder, with a fixed argument list, no shell, and FormAnything's
own settings and any signing keys removed from the environment: doctor, install (--lite),
install-desktop, build (the window), freeze (the engine, then the frozen engine's own --selfcheck),
cargo-check (cargo check --locked in src-tauri), desktop-build (this computer's own bundles,
unsigned, the updater's files off, through --config), or run (the app's engine and window on the
ports its files set; it serves until build_cancel stops it). all runs every offered step up to the
desktop build that this computer can run, in that order, stopping at the first failure. One build
runs at a time for a project; a second is refused as build_busy. Rust builds in the folder
build_options names. The person approves it first. Answers at once; build_status follows the log.
Needs the person's approval in the FormAnything window.

This tool can change something, may remove or replace something, waits for the person's approval in
the window.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).
- `steps` (one of `all`, `doctor`, `install`, `install-desktop`, `build`, `freeze`, `cargo-check`,
  `desktop-build`, `run`, optional): all (the default), or one step: doctor, install,
  install-desktop, build, freeze, cargo-check, desktop-build or run. Default `"all"`.

## formanything_build_options

**Build options**

Where the desktop build and cargo check build Rust, for every project: the target folder (a full
path; empty for each app's own src-tauri/target) and the number of jobs (0 for cargo's own choice).
With neither, reads them. Unset, they come from CARGO_TARGET_DIR and CARGO_BUILD_JOBS in the
engine's environment. The folder reaches the app's own scripts as [APP]_CARGO_TARGET_DIR. Kept in
the data folder; nothing is built. A change decides where later builds write, so an agent's change
waits for the person's approval in the window; reading does not.

This tool can change something, may remove or replace something, waits for the person's approval in
the window.

Arguments:

- `target_dir` (string, optional): The Rust target folder, a full path; an empty string goes back to
  each app's own.
- `jobs` (integer, optional): Compile jobs, 1 to 256; 0 for cargo's own choice.

## formanything_build_tools

**Where tools are**

Where Build finds Node and Python, for every project: a folder that holds the program, or the
program's file; empty means FormAnything finds it, in its own path, the person's shell path and the
usual install folders. With neither, reads them and says where FormAnything looks. A wrong value is
refused with a sentence (not there, not runnable, or older than Node 22.12 or Python 3.12). A change
takes effect at once, for Build's readiness, its steps and the app's own launcher. Kept in the data
folder; nothing is built. A change decides which programs later builds run, so only the person
changes it, in Preferences; an agent and the command line may read it.

This tool can change something, may remove or replace something, waits for the person's approval in
the window.

Arguments:

- `node` (string, optional): Node's folder or file, a full path; an empty string lets FormAnything
  find it.
- `python` (string, optional): Python's folder or file, a full path; an empty string lets
  FormAnything find it.

## formanything_build_status

**Build status**

One step's log and its last run: the running step, or the step named, or the one that ran last. The
engine keeps each step's last log, so this also reads a step that ended before the engine restarted.
Lines from since on (at most 5000 at a time; next is where to continue; total is how many there
are).

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).
- `step` (one of `doctor`, `install`, `install-desktop`, `build`, `freeze`, `cargo-check`,
  `desktop-build`, `run`, optional): The step to read (default: the running one, else the last one
  run).
- `since` (integer, optional): The first log line to give (default 0).
- `lines` (integer, optional): At most this many lines (default and most 5000).

## formanything_build_cancel

**Cancel build**

Stop the project's running step, or stop the app that run is serving: the step's whole process group
is asked to stop, then ended after five seconds, and any steps after it are skipped. An agent's stop
waits for the person's approval in the window; with nothing running it answers at once.

This tool can change something, may remove or replace something, waits for the person's approval in
the window.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_check

**Check**

Check a project against the Form App Contract with the kit's checker and keep the report as the
project's last check. The report lists every clause the tool reads with its state, and each finding
with its rule, file and line; ok is false when a MUST clause fails. On the command line the target
may also be a folder.

This tool can change something.

Arguments:

- `id` (string, required): The project's id, or on the command line an app folder.

## formanything_check_last

**Last check**

A project's last check as the engine kept it: {id, checked_at, report}, with report null when it was
never checked.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_check_folder

**Check folder**

Check any app folder against the Form App Contract without adding it to the projects. Nothing is
kept. A folder that is not inside a listed project waits for the person's approval in the window,
because the report quotes its files.

This tool reads only, the same call twice has the effect of one, waits for the person's approval in
the window.

Arguments:

- `folder` (string, required): The app's folder, an absolute path.

## formanything_contract

**Form App Contract**

The kit's Form App Contract as data: its title and version, each section with its clauses, and per
clause its number, MUST or SHOULD, whether the kit's tool or an owner's review checks it, and its
text. clause gives one clause, such as 6.4; section, level and checked_by narrow the list.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `clause` (string, optional): One clause's number, such as 6.4.
- `section` (integer, optional): Only this section, 1 to 12.
- `level` (one of `MUST`, `SHOULD`, optional): Only MUST or only SHOULD clauses.
- `checked_by` (one of `tool`, `review`, optional): Only the clauses the kit's tool checks, or only
  those an owner checks at review.

## formanything_family

**Form family**

Every public Form app as formadaptor publishes it in family.json: its id, name, repository, kind,
launcher, licence, what it offers (MCP tools, skill packs, the agent dock, an extension host; null
where its manifest does not say), and its newest release with tag and date. Read from the network at
most every ten minutes and kept in the data folder; with cached the network is never reached. When
the file cannot be reached the answer says so plainly and gives the kept copy, or no app when there
is none.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `refresh` (boolean, optional): Fetch the file now even when the kept copy is recent.
- `query` (string, optional): Only apps whose id, name, kind or summary holds every one of these
  words, such as "3d model".
- `kind` (string, optional): Only apps of this catalogue kind, such as cad.
- `mcp` (boolean, optional): true: only apps with an MCP server; false: only those without.
- `cached` (boolean, optional): Never reach the network: answer from the kept copy, or with no app
  when nothing has been fetched yet.

## formanything_family_app

**Family app**

One public Form app from family.json, found by its id, registry name, repository name or launcher,
such as formcad or formCAD.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `app` (string, required): The app's id, registry name or repository name.

## formanything_family_rights

**Where code may come from**

For one project, every family app from the kept family list with its licence and a verdict by the
family's licence rule: take (its code may be copied and adapted, keeping attribution), read (read it
and describe it in your own words; copy nothing) or review (the owners decide). The rule: an
Apache-2.0 project takes code only from Apache-2.0 repositories; a GPL-3.0-only project may take
from any; anything else is for review. Where an app's source has been pulled, folders whose own
licence file names another licence (such as form.ext's Apache-2.0 sdk/ and templates/) get a verdict
of their own in folders. Never reaches the network; fetch the list with family first.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_idea_start

**Start an idea**

Start a new brief from the person's own words, kept in FormAnything's data folder. With project,
start the brief of an app made before FormAnything kept briefs (or answer the one it has). Answers
the brief, with its idea id.

This tool can change something.

Arguments:

- `words` (string, optional): The idea in the person's own words, at most 2000 characters.
- `project` (string, optional): A project's id, to write the brief of an existing app.

## formanything_idea_list

**Ideas**

Every brief FormAnything keeps, newest changed first: drafts, settled ones and those tied to a
project.

This tool reads only, the same call twice has the effect of one.

No arguments.

## formanything_idea_read

**Read a brief**

One brief: name, id, kind, summary, instead_of, who_for, items (each title, detail, state todo,
doing, done, stuck or proposed, its round and any evidence), rules, state draft or settled, the
round being built, the reviews, the project it is tied to, its revision and what it still needs
before it can be settled.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `idea` (string, required): The idea's id (idea_list lists them, idea_start makes one).

## formanything_idea_write

**Write brief fields**

Write one or more fields of a draft brief; fields not given are left as they are, and an empty text
clears a field. Text is plain text. Writes only inside FormAnything's data folder.

This tool can change something.

Arguments:

- `idea` (string, required): The idea's id (idea_list lists them, idea_start makes one).
- `name` (string, optional): The app's name: one word, Form and a noun, 2 to 40 letters and digits,
  such as FormDemo. The id is made from it.
- `id` (string, optional): The app's id, 2 to 32 lower-case letters and digits; made from the name
  when not given.
- `kind` (string, optional): The kind of work it does, 2 to 24 lower-case letters and hyphens, such
  as viewer.
- `summary` (string, optional): One line, at most 160 characters, on what the app does, without long
  dashes or emoji.
- `instead_of` (string, optional): What a person uses today that this app stands in for, at most 120
  characters; empty for an original app. The only field that may name another product.
- `who_for` (string, optional): Who the app is for, at most 300 characters.
- `rules` (string, optional): What every stage must respect, such as a licence rule, at most 2000
  characters.
- `words` (string, optional): The idea in the person's own words, at most 2000 characters.

## formanything_idea_item

**Change the brief's list**

Change the ordered list of what a person must be able to do: add (title, detail, at index or at the
end), edit (index, title and or detail), move (index to to) or remove (index). At most 40 items; a
new item starts todo. An item's state is the stages' business: an agent marks it doing or stuck with
stage_item, and only the person ticks it done in the window.

This tool can change something.

Arguments:

- `idea` (string, required): The idea's id (idea_list lists them, idea_start makes one).
- `action` (one of `add`, `edit`, `move`, `remove`, required): add, edit, move or remove.
- `index` (integer, optional): The item's place, from 0.
- `title` (string, optional): What a person must be able to do, in a few words, at most 120
  characters.
- `detail` (string, optional): One or two sentences on it, at most 600 characters.
- `to` (integer, optional): With move: the new place, from 0.
- `evidence` (string, optional): For the brief of an app that already exists: where you saw this
  item working (the command, the menu entry or the file), at most 600 characters. The person ticks
  such items done after looking.
- `round` (integer, optional): The round the item belongs to, from 1 (default the brief's round, or
  the next one for a proposed item). Things the person wants later go in round 2 or more.
- `state` (one of `todo`, `proposed`, optional): With add only: todo (the default), or proposed for
  something missing that the person has not agreed to yet.

## formanything_idea_propose

**Propose the next round**

After a review of a settled brief's round: propose what a person still needs, as items for the next
round, and the review's notes. Each item lands proposed, after the others, and waits for the person
to accept or drop it in the Idea pane; no existing item changes. An agent never accepts an item,
starts a round or ticks an item done.

This tool can change something.

Arguments:

- `project` (string, required): The project's id (projects_list lists them).
- `items` (array of object, optional): The proposed items, at most 20, in the order that matters:
  each {"title": what a person must be able to do, at most 120 characters, "detail": one or two
  sentences, at most 600}.
- `notes` (string, optional): The review's notes in plain text, at most 4000 characters: what a
  first-time person tripped on, what is missing and why the items are proposed.

## formanything_idea_settle

**Settle the brief**

Mark a brief settled, so New can make the app from it. The person's own step in the window: an
agent's call is refused.

This tool can change something.

Arguments:

- `idea` (string, required): The idea's id (idea_list lists them, idea_start makes one).

## formanything_idea_reopen

**Reopen the brief**

Make a settled brief a draft again, so it can change. The person's own step in the window: an
agent's call is refused.

This tool can change something.

Arguments:

- `idea` (string, required): The idea's id (idea_list lists them, idea_start makes one).

## formanything_idea_prompt

**Ideation prompt**

The first message FormAnything gives an agent tab that works out this idea with the person.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `idea` (string, required): The idea's id (idea_list lists them, idea_start makes one).

## formanything_idea_of_project

**A project's brief**

The brief tied to a project, or null for a project made before FormAnything kept briefs.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_kit_fixes

**Kit fixes missing**

The fixes to the kit's app template that this project's app lacks, read from the app's files without
running it: {id, count, missing}, each missing fix as {id, since, title, sees, files, how}, where
how says in plain words what to change and where the template does it. An app that does a fix its
own way names it in a HASHOUT_LOG.md as kit fix [id].

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_missed_list

**Missed questions**

The questions FormAnything asked the person for an agent's call and nobody answered within two
minutes, newest first, kept only while the engine runs: what was asked in the words the window used,
the operation and its arguments, who asked, the project, when, and state, missed or allowed (the
person chose Allow when it asks again; until is when that ends). An agent reads this to see what it
is waiting for; only the person answers.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `project` (string, optional): Only this project's missed questions (its id).

## formanything_projects_tree

**Project files**

A project's files and folders, sorted by path, without installs and build output; a symbolic link is
shown as a link and never entered.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_projects_file

**Read project file**

One text file inside a project, read only, at most 1 MB. A path outside the project, a symbolic link
and a file that is not text are refused.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).
- `path` (string, required): The file's path inside the project, such as README.md.

## formanything_source_get

**Get source**

Bring a public Form app's source onto this computer at its newest released tag: a shallow clone of
its public repository into the data folder's sources/, made read only, never into a project. When
FORMANYTHING_SOURCES_FROM names a folder holding a git clone of the repository under its own name,
the copy is taken from that clone instead, at the released tag when the clone has it and at its
checked-out commit when it does not, and the answer says so. When that tag is already here nothing
is fetched. Answers where it is, the tag, the commit, how and from where it was pulled, when, its
file count and size, and the licence; source_files, source_read and source_search then read it. A
pull that fetches needs the person's approval in the FormAnything window, because it brings code
from the network onto this computer.

This tool can change something, waits for the person's approval in the window.

Arguments:

- `app` (string, required): A public Form app's id, registry name or repository name, such as
  formcad.

## formanything_source_list

**Sources**

The family apps whose source is on this computer, with tag, commit, licence and folder.

This tool reads only, the same call twice has the effect of one.

No arguments.

## formanything_source_remove

**Remove source**

Delete the copy of a family app's source from the data folder. Nothing outside the data folder's
sources/ is touched. Needs the person's approval in the FormAnything window.

This tool can change something, may remove or replace something, waits for the person's approval in
the window.

Arguments:

- `app` (string, required): A public Form app's id, registry name or repository name, such as
  formcad.

## formanything_source_files

**Source files**

The files of a pulled source with their sizes: all of them, one folder (under) or those matching a
glob such as *.py or backend/app/*.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `app` (string, required): A public Form app's id, registry name or repository name, such as
  formcad.
- `under` (string, optional): Only this folder of the source, such as backend/app.
- `glob` (string, optional): Only paths or file names matching this pattern.
- `limit` (integer, optional): At most this many rows (default 2000).

## formanything_source_read

**Read source file**

Read one text file of a pulled source by lines, 400 at a time unless lines says otherwise. Symbolic
links and paths outside the source are refused.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `app` (string, required): A public Form app's id, registry name or repository name, such as
  formcad.
- `path` (string, required): The file's path inside the source, such as README.md.
- `start` (integer, optional): The first line to read (default 1).
- `lines` (integer, optional): How many lines (default 400, at most 2000).

## formanything_source_search

**Search source**

Search a pulled source for words, or a regular expression with regex: each match with its file, line
and text. Binary files and files over 1 MB are skipped.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `app` (string, required): A public Form app's id, registry name or repository name, such as
  formcad.
- `query` (string, required): The words to find, or a regular expression with regex.
- `glob` (string, optional): Only files whose path or name matches this pattern, such as *.ts.
- `under` (string, optional): Only this folder of the source, such as backend/app.
- `regex` (boolean, optional): Treat query as a regular expression.
- `case` (boolean, optional): Match upper and lower case exactly.
- `limit` (integer, optional): At most this many matches (default 60, at most 500).
- `context` (integer, optional): Lines of context before and after each match (default 0, at most 5).

## formanything_source_search_all

**Search all pulled source**

Search every pulled family source at once (or those named in apps) for a symbol or phrase: results
grouped by app and file, each match with its line, a few lines of context around it, and the tag and
commit it was read at. Reads only what source_get already brought onto this computer; never reaches
the network.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `query` (string, required): The symbol or phrase to find, or a regular expression with regex.
- `apps` (string, optional): Only these pulled apps, comma separated, such as formcad,formvis.
- `glob` (string, optional): Only files whose path or name matches this pattern, such as *.ts.
- `regex` (boolean, optional): Treat query as a regular expression.
- `case` (boolean, optional): Match upper and lower case exactly.
- `limit` (integer, optional): At most this many matches in all (default 60, at most 500).
- `context` (integer, optional): Lines of context before and after each match (default 0, at most 5).

## formanything_skills_list

**App skills**

The skill packs in a pulled family app's source: each pack's name, description, file count and
sub-skills, and the skill names its release lists. Pull the source first with source_get.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `app` (string, required): A public Form app's id, registry name or repository name, such as
  formcad.

## formanything_skills_read

**Read skill**

Read one file of a skill pack in a pulled family app's source: its SKILL.md by default, or a
sub-skill or reference such as sub-skills/agent-dock/SUB-SKILL.md.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `app` (string, required): A public Form app's id, registry name or repository name, such as
  formcad.
- `pack` (string, required): The pack's folder or name, such as formcad-driving.
- `path` (string, optional): A file inside the pack (default SKILL.md).

## formanything_spec_init

**Start the spec**

Make the project's clean-room papers from FormAnything's templates: spec/SPEC.md (the app's
behaviour as outcomes, each with its source) and spec/PROVENANCE.md (each public source, when it was
read and what it established). A file that is already there is kept as it is. Needs the person's
approval in the FormAnything window.

This tool can change something, waits for the person's approval in the window.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_spec_read

**Read the spec**

The project's spec/SPEC.md and spec/PROVENANCE.md, and the provenance entries as data: source id,
date read and what each established.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_spec_cite

**Add a source**

Append one public source to the project's spec/PROVENANCE.md as the next [Sn] entry: its address,
kind, title, the date it was read and what it established. Cite only public pages, documents,
standards, videos or the author's own use; never another product's source, binary, help text or
data. Needs the person's approval in the FormAnything window.

This tool can change something, waits for the person's approval in the window.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).
- `address` (string, required): Where the source is: its web address, or for the author's own use a
  short description.
- `kind` (string, required): What kind of source it is, such as "vendor help page, public" or "file
  format standard".
- `established` (string, required): What the source established, in your own words.
- `title` (string, optional): The source's title.
- `read` (string, optional): The date it was read, YYYY-MM-DD (default today).

## formanything_spec_write

**Write a spec section**

Replace one section of the project's specification with new plain text (Markdown, no heading of
level one or two). Sections: goal, non_goals, audience and features, open_questions in spec/SPEC.md;
statement (the clean-room statement), sources and borrowed in spec/PROVENANCE.md; instead_of, the
one line saying what the app stands in for, kept as alt_of in apps/products-row.json (at most 60
characters; empty means nothing). A missing section is added in its place. Give base, the section's
base from spec_read, so a change made since is not overwritten. Each write can be undone with
spec_undo while the engine runs. Long dashes, emoji and a code block that is not closed are refused.
Needs the person's approval in the FormAnything window.

This tool can change something, waits for the person's approval in the window.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).
- `section` (one of `goal`, `non_goals`, `audience`, `instead_of`, `features`, `open_questions`,
  `statement`, `sources`, `borrowed`, required): Which section.
- `text` (string, required): The section's new text, at most 60000 characters; empty empties it.
- `base` (string, optional): The section's base from spec_read; a section changed since is refused.

## formanything_spec_undo

**Undo the last spec edit**

Undo the last section write made through spec_write since the engine started, one step each call,
putting the section back as it was. Refused when the section has been changed in another way since.
Needs the person's approval in the FormAnything window.

This tool can change something, waits for the person's approval in the window.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_spec_borrow

**Record a borrowed part**

Record in the project's spec/PROVENANCE.md, under Borrowed parts, one piece of code taken from a
pulled Form family source: the next [Bn] entry with the app, its repository, the path, the tag and
commit it was pulled at, its licence (a folder's own licence file wins over the repository's) and
what it is used for. The answer gives the family rule's verdict for this project (take, read or
review); a part the rule says to read only is recorded all the same and the spec's checklist fails
until it is gone. Pull the source first with source_get. Needs the person's approval in the
FormAnything window.

This tool can change something, waits for the person's approval in the window.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).
- `app` (string, required): The pulled family app the code came from, such as formcad.
- `path` (string, required): The file or folder inside that source, such as
  backend/app/core/guard.py.
- `used_for` (string, required): What it is used for in this app, in a few words.

## formanything_stacks_list

**Starter kits**

The starter kits projects_new can make an app from, and the default: each with its id, name,
one-line summary, what it is good for and not for, its languages and the toolchains it needs. Every
kit has the same window, menus, dock and desktop shell; only the engine differs.

This tool reads only, the same call twice has the effect of one.

No arguments.

## formanything_stacks_suggest

**Suggest a starter kit**

The starter kit that suits an app, from what the person wrote about it: {id, why}, why being one
sentence that names the words it went by. It matches plain words and runs no model. The person
chooses; tell them the reason and that another kit can be taken.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `text` (string, optional): What the app is meant to do, in the person's own words.
- `kind` (string, optional): The app's kind, one word, such as viewer or audio.

## formanything_stage_list

**The path**

Where the project is on FormAnything's path from an idea to a submission, worked out from its brief
and its files: the idea, the app made, the specification, each item of the brief's current round,
the round's review, the check, build and run, the desktop app, the papers and Submit, each with its
state and a sentence, and next, the one next thing to do: the stage text to hand an agent
(stage_prompt gives it) or the pane where the person does it. A project with no brief still has a
path; next says so and offers to write a brief. kit_fixes counts the kit's fixes the app lacks.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_stage_prompt

**Stage text**

FormAnything's own text for one stage of the project, filled from its brief and its files, for the
person to hand to an agent: specification, build_item (the next item not done, or item), continue,
fault (with did, saw and expected: what the person did, saw and expected), check_failed (the last
check's failed clauses), build_step_failed (the failed step, or step, and where its log is), papers,
submit_blocked (what Submit lacks), review (use the app as a first-time person once a round is
ticked, then propose the next round with idea_propose), kit_fixes (the kit's fixes this app was made
before). Only reads.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).
- `stage` (one of `specification`, `build_item`, `continue`, `fault`, `check_failed`,
  `build_step_failed`, `papers`, `submit_blocked`, `review`, `kit_fixes`, required): Which stage's
  text.
- `did` (string, optional): For fault: what the person did, step by step.
- `saw` (string, optional): For fault: what happened, word for word where there was a message.
- `expected` (string, optional): For fault: what should have happened.
- `step` (one of `doctor`, `install`, `install-desktop`, `build`, `freeze`, `cargo-check`,
  `desktop-build`, `run`, optional): For build_step_failed: the build step (default the one that
  failed).
- `item` (integer, optional): For build_item and fault: the item's place in the brief, counted from
  1 (default the next not done).

## formanything_stage_item

**Mark an item**

Mark one item of the project's brief as doing while you build it, or stuck when you cannot go on.
Only the person marks an item done, in the window, after trying it.

This tool can change something.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).
- `item` (integer, required): The item's place in the brief, counted from 1.
- `state` (one of `doing`, `stuck`, required): doing or stuck.

## formanything_submit_status

**Submission status**

Everything a submission to formanything-registry needs for the project, each item with its state
(ready, missing, warn or unknown), a sentence and the pane or file that fixes it: the public
repository and the commit to review (clean tree, pushed as far as this computer knows, a version
tag), the Form App Contract at that commit, the proposed registry entry and products row, a NOTICE
row for every direct dependency, the instead-of line, the clean-room statement and provenance, the
licence against the accepted list, the names, the README, screenshot and changelog, the credit and
the chosen registry clone. Also the submission.json it would write and the fields it has no source
for, and dock_entries: the files in the project holding an open dock tab's own temporary MCP entry,
which the clean-tree item does not count as a change. Reads only; nothing leaves the computer.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_submit_choose

**Choose registry clone**

Remember, for this project, the local clone of formanything-registry that Prepare writes into and
Check runs, and the credit the submission gives: author, contact (an email address or a URL) and
GitHub login. Also the submitted repository, when it is not the one the app's git remote names, and
the original repository to credit, when the submitted repository is itself a fork of someone else's
work; the fork is always nodemode-dev/[repo] after the submitted repository, which for an app
already in nodemode-dev is that repository itself. An empty registry forgets the clone, so Prepare
writes into the project's own dist/submission/[id]/; an empty value forgets what was given. Values
left out stay as they are. All of it is kept in the data folder's submission state. Answers the new
status. Needs the person's approval in the FormAnything window.

This tool can change something, may remove or replace something, waits for the person's approval in
the window.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).
- `registry` (string, optional): An absolute path of a local clone of formanything-registry, or
  empty to use the project's dist/submission/[id]/.
- `author` (string, optional): The person or organisation to credit, as they want to be named.
- `contact` (string, optional): An email address or a URL where the owners reach the author during
  the review.
- `login` (string, optional): The GitHub login of the person made a maintainer of the fork after
  approval; for an organisation's app, a person who speaks for it (nodemode-dev itself is refused).
- `repository` (string, optional): The public repository the app is submitted from,
  https://github.com/[owner]/[repo], when it is not the app's git remote; empty uses the remote.
- `origin` (string, optional): The original repository to credit, https://github.com/[owner]/[repo],
  when the submitted repository is a fork of it; empty credits the submitted repository.

## formanything_submit_prepare

**Prepare submission**

Write the submission folder: submission.json, README.md, PROVENANCE.md and CHANGELOG.md and the
app's screenshot, into submissions/[id]/ of the chosen registry clone, or into the project's own
dist/submission/[id]/ when none is chosen. Every word comes from the project's own files (its
registry entry, tauri.conf.json, README, spec/PROVENANCE.md, NOTICE.md and CHANGELOG.md); a part
with no source is left out and listed in missing with the file that would hold it, never made up. It
is refused while a file it reads is changed in the app's folder and not committed, since the files
would then say what the commit does not. A file the previous Prepare wrote there and this one does
not (an old screenshot's name) is removed and listed in removed; nothing else in the folder is
touched, and files already there that Prepare did not write are listed in extra, since the registry
refuses them. It also writes the pull request's text, the registry's template filled in from these
files, into the data folder. Nothing leaves the computer. Needs the person's approval in the
FormAnything window.

This tool can change something, may remove or replace something, waits for the person's approval in
the window.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_submit_check

**Check submission**

Run the registry's eight checks (Shape, Repository, The Form App Contract, The proposed registry
entry, Dependencies, Refusals, Names, Block list) on the prepared folder: with a registry clone
chosen, its own tools/check.py from that clone, which only reads files, with --source pointing at
the project so the commit is read locally and nothing is fetched, and with formcompiler, formadaptor
and formportal when their checkouts sit beside the clone; with no clone, FormAnything's own checks
for what it can (Shape, Repository, the contract at the commit, the entry, Dependencies) and NOT RUN
for the rest. Answers each check's status (PASS, FAIL, NOT RUN) with its errors (rule, file, line,
message) and notes. With a clone, once Shape passes, it also runs the clone's tools/handoff.py --preview
into a temporary folder and answers handoff: the three files approval would write for formcompiler,
FormPortal and formadaptor, read only. The pull request's text is written again with the report. It
runs a program, so the person approves it first. Needs the person's approval in the FormAnything
window.

This tool can change something, waits for the person's approval in the window.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_submit_commands

**Pull request commands**

The exact commands that branch, commit and push the prepared submission and open the pull request to
formanything-registry, in order, for the person to run themselves: When the app's own commit is not
pushed yet, its push comes first. FormAnything never pushes, never signs and never opens the pull
request. Each step has its command, a sentence and, when the gh program is on the path, its gh
one-line form as text; nothing is run. The last is the address that opens the pull request with its
title and the prepared text (the gh form passes the text's file with --body-file).

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_submit_files

**Prepared files**

The submission files as Prepare last wrote them, read back from their folder, with where and when
they were written, what was missing and what else is in the folder, and the pull request's text
(body) with the file it is kept in (body_file).

This tool reads only, the same call twice has the effect of one.

Arguments:

- `id` (string, required): The project's id (projects_list lists them).

## formanything_trust_list

**Trusted agents**

Which agent programs the person trusts, each in one project: the project's id and name, the program
(claude, codex, cursor, antigravity or grok) and its name, the folder the trust was given for, when
it was given, and in_force, false when that folder has moved or been replaced since, so the trust no
longer applies. A trusted program's calls in a dock tab of its project run without the person's
question, except making a new app, every Submit operation and stopping a build that tab did not
start, which always ask. Trust is given only by the person in the FormAnything window and is never
given to an agent outside the dock.

This tool reads only, the same call twice has the effect of one.

Arguments:

- `project` (string, optional): Only this project's trusts (its id).
