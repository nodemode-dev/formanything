# FormAnything MCP tools

Written by `./formanything agents sync` from the answer of FormAnything's own MCP server (`./formanything mcp`, `tools/list`). Never edit it by hand: change the engine, then run the sync; `./formanything agents check` fails while this file and the server differ.

27 tools: 17 only read, 10 can change something, 6 of which wait for the person's approval in the window.

## What the server tells an agent first

FormAnything is the Form family's app studio: it makes a new Form app from the kit's template, checks it against the Form App Contract, keeps its clean-room papers, builds it with the app's own launcher, and reads how the family's released apps do things. The loop: formanything_contract once; formanything_projects_new (or formanything_projects_open) for the app; formanything_spec_init, then formanything_spec_cite for every public source you read; write the app's code in its folder with your own tools; formanything_check until ok is true; formanything_build_start and formanything_build_status to install and build it. To learn how a real Form app does something, formanything_family lists the public apps, formanything_source_get pulls one at its released tag into FormAnything's data folder (read only, never into the project), and formanything_source_search, formanything_source_read and formanything_skills_list read it. Never copy another vendor's product; cite only public pages, documents, standards, videos or the author's own use. Tools marked read-only change nothing and never ask. A tool that runs a program, brings code from the network or writes outside FormAnything's data folder (formanything_projects_new, formanything_projects_open of a folder not yet listed, formanything_spec_init, formanything_spec_cite, a formanything_source_get that fetches, formanything_build_start) waits for the person to allow it in the FormAnything window, and is refused when no window is open or the person declines: say so and do not retry on your own.

## Contents

| Tool | Reads only | What it does |
| --- | --- | --- |
| `formanything_projects_list` | yes | The projects FormAnything remembers, newest opened first, each with its folder, version, licence and kind, and whether the folder is still there. limit gives only the newest few (the recent projects). |
| `formanything_projects_new` | no | Make a new Form app from the kit's template in [folder]/[id] and add it to the projects. The app starts Apache-2.0 unless another licence from the registry's list is chosen; any other licence is weighed by the owners at review. Needs the person's approval in the FormAnything window. |
| `formanything_projects_open` | no | Add an existing Form app folder to the projects. A symbolic link is refused; open the folder it points to. A folder FormAnything does not list yet needs the person's approval in the FormAnything window, because its files become readable through these tools; a listed one is opened again at once. |
| `formanything_projects_show` | yes | One project's row: id, name, folder, version, licence, kind, when it was opened and whether its folder is still there. |
| `formanything_projects_forget` | no | Remove a project from the list. No file is deleted or moved. |
| `formanything_build_start` | no | Run the project's own launcher steps as one job, in its folder, with a fixed argument list and no shell: install --lite, install-desktop, then desktop build (the commands the family's build pipeline calls), or one of them with steps. They install the app's dependencies and build its desktop bundle on this computer, so the person approves it first. Answers at once; build_status follows the log. Needs the person's approval in the FormAnything window. |
| `formanything_build_status` | yes | The project's last build job: its state, each step with its exit code, and the log lines from since on (at most 5000 at a time; next is where to continue). |
| `formanything_build_cancel` | no | Stop the project's running build job: the running step's process group is asked to stop, then ended after five seconds, and the steps after it are skipped. |
| `formanything_check` | no | Check a project against the Form App Contract with the kit's checker and keep the report as the project's last check. The report lists every clause the tool reads with its state, and each finding with its rule, file and line; ok is false when a MUST clause fails. On the command line the target may also be a folder. |
| `formanything_check_last` | yes | A project's last check as the engine kept it: {id, checked_at, report}, with report null when it was never checked. |
| `formanything_check_folder` | yes | Check any app folder against the Form App Contract without adding it to the projects. Nothing is kept. |
| `formanything_contract` | yes | The kit's Form App Contract as data: its title and version, each section with its clauses, and per clause its number, MUST or SHOULD, whether the kit's tool or an owner's review checks it, and its text. clause gives one clause, such as 6.4; section, level and checked_by narrow the list. |
| `formanything_family` | yes | Every public Form app as formadaptor publishes it in family.json: its id, name, repository, kind, launcher, licence, whether it has an MCP server and where its skills live, and its newest release with tag and date. Read from the network at most every ten minutes and kept in the data folder; when the file cannot be reached the answer says so plainly and gives the kept copy, or no app when there is none. |
| `formanything_family_app` | yes | One public Form app from family.json, found by its id, registry name, repository name or launcher, such as formcad or formCAD. |
| `formanything_projects_tree` | yes | A project's files and folders, sorted by path, without installs and build output; a symbolic link is shown as a link and never entered. |
| `formanything_projects_file` | yes | One text file inside a project, read only, at most 1 MB. A path outside the project, a symbolic link and a file that is not text are refused. |
| `formanything_source_get` | no | Bring a public Form app's source onto this computer at its newest released tag: a shallow clone of its public repository into the data folder's sources/, made read only, never into a project. When that tag is already here nothing is fetched. Answers where it is, the tag, the commit and the licence; source_files, source_read and source_search then read it. A pull that fetches needs the person's approval in the FormAnything window, because it brings code from the network onto this computer. |
| `formanything_source_list` | yes | The family apps whose source is on this computer, with tag, commit, licence and folder. |
| `formanything_source_remove` | no | Delete the copy of a family app's source from the data folder. Nothing outside the data folder's sources/ is touched. |
| `formanything_source_files` | yes | The files of a pulled source with their sizes: all of them, one folder (under) or those matching a glob such as *.py or backend/app/*. |
| `formanything_source_read` | yes | Read one text file of a pulled source by lines, 400 at a time unless lines says otherwise. Symbolic links and paths outside the source are refused. |
| `formanything_source_search` | yes | Search a pulled source for words, or a regular expression with regex: each match with its file, line and text. Binary files and files over 1 MB are skipped. |
| `formanything_skills_list` | yes | The skill packs in a pulled family app's source: each pack's name, description, file count and sub-skills, and the skill names its release lists. Pull the source first with source_get. |
| `formanything_skills_read` | yes | Read one file of a skill pack in a pulled family app's source: its SKILL.md by default, or a sub-skill or reference such as sub-skills/agent-dock/SUB-SKILL.md. |
| `formanything_spec_init` | no | Make the project's clean-room papers from FormAnything's templates: spec/SPEC.md (the app's behaviour as outcomes, each with its source) and spec/PROVENANCE.md (each public source, when it was read and what it established). A file that is already there is kept as it is. Needs the person's approval in the FormAnything window. |
| `formanything_spec_read` | yes | The project's spec/SPEC.md and spec/PROVENANCE.md, and the provenance entries as data: source id, date read and what each established. |
| `formanything_spec_cite` | no | Append one public source to the project's spec/PROVENANCE.md as the next [Sn] entry: its address, kind, title, the date it was read and what it established. Cite only public pages, documents, standards, videos or the author's own use; never another product's source, binary, help text or data. Needs the person's approval in the FormAnything window. |

## formanything_projects_list

**Projects**

The projects FormAnything remembers, newest opened first, each with its folder, version, licence and kind, and whether the folder is still there. limit gives only the newest few (the recent projects).

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `limit` | integer | no | Only the newest N projects. |

## formanything_projects_new

**New app**

Make a new Form app from the kit's template in [folder]/[id] and add it to the projects. The app starts Apache-2.0 unless another licence from the registry's list is chosen; any other licence is weighed by the owners at review. Needs the person's approval in the FormAnything window.

This tool can change something, waits for the person's approval in the window.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `name` | string | yes | The app's display name: one word of 2 to 40 letters and digits, starting with a letter, such as FormDemo ("Form Demo" is refused). |
| `id` | string | yes | The app's id: 2 to 32 lower-case letters and digits, starting with a letter, no hyphen, such as formdemo. |
| `folder` | string | yes | An absolute path of the folder to make [folder]/[id] in. |
| `identifier` | string | no | The reverse-domain identifier, such as ai.nodemode.formdemo (default: the kit's). |
| `kind` | string | no | The catalogue kind, 2 to 24 lower-case letters and hyphens. |
| `summary` | string | no | One sentence on what the app does. |
| `licence` | string | no | The SPDX licence (default Apache-2.0). |
| `window_port` | integer | no | The window's development port, 1024 to 65535. |
| `engine_port` | integer | no | The engine's port, 1024 to 65535. |

## formanything_projects_open

**Open folder**

Add an existing Form app folder to the projects. A symbolic link is refused; open the folder it points to. A folder FormAnything does not list yet needs the person's approval in the FormAnything window, because its files become readable through these tools; a listed one is opened again at once.

This tool can change something, waits for the person's approval in the window.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `path` | string | yes | The app's folder, an absolute path. |

## formanything_projects_show

**Project**

One project's row: id, name, folder, version, licence, kind, when it was opened and whether its folder is still there.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `id` | string | yes | The project's id (projects_list lists them). |

## formanything_projects_forget

**Forget project**

Remove a project from the list. No file is deleted or moved.

This tool can change something.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `id` | string | yes | The project's id (projects_list lists them). |

## formanything_build_start

**Build**

Run the project's own launcher steps as one job, in its folder, with a fixed argument list and no shell: install --lite, install-desktop, then desktop build (the commands the family's build pipeline calls), or one of them with steps. They install the app's dependencies and build its desktop bundle on this computer, so the person approves it first. Answers at once; build_status follows the log. Needs the person's approval in the FormAnything window.

This tool can change something, may remove or replace something, waits for the person's approval in the window.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `id` | string | yes | The project's id (projects_list lists them). |
| `steps` | one of `all`, `install`, `install-desktop`, `desktop-build` | no | all (the default), or one step: install, install-desktop or desktop-build. Default `"all"`. |

## formanything_build_status

**Build status**

The project's last build job: its state, each step with its exit code, and the log lines from since on (at most 5000 at a time; next is where to continue).

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `id` | string | yes | The project's id (projects_list lists them). |
| `since` | integer | no | The first log line to give (default 0). |
| `lines` | integer | no | At most this many lines (default and most 5000). |

## formanything_build_cancel

**Cancel build**

Stop the project's running build job: the running step's process group is asked to stop, then ended after five seconds, and the steps after it are skipped.

This tool can change something.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `id` | string | yes | The project's id (projects_list lists them). |

## formanything_check

**Check**

Check a project against the Form App Contract with the kit's checker and keep the report as the project's last check. The report lists every clause the tool reads with its state, and each finding with its rule, file and line; ok is false when a MUST clause fails. On the command line the target may also be a folder.

This tool can change something.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `id` | string | yes | The project's id, or on the command line an app folder. |

## formanything_check_last

**Last check**

A project's last check as the engine kept it: {id, checked_at, report}, with report null when it was never checked.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `id` | string | yes | The project's id (projects_list lists them). |

## formanything_check_folder

**Check folder**

Check any app folder against the Form App Contract without adding it to the projects. Nothing is kept.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `folder` | string | yes | The app's folder, an absolute path. |

## formanything_contract

**Form App Contract**

The kit's Form App Contract as data: its title and version, each section with its clauses, and per clause its number, MUST or SHOULD, whether the kit's tool or an owner's review checks it, and its text. clause gives one clause, such as 6.4; section, level and checked_by narrow the list.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `clause` | string | no | One clause's number, such as 6.4. |
| `section` | integer | no | Only this section, 1 to 12. |
| `level` | one of `MUST`, `SHOULD` | no | Only MUST or only SHOULD clauses. |
| `checked_by` | one of `tool`, `review` | no | Only the clauses the kit's tool checks, or only those an owner checks at review. |

## formanything_family

**Form family**

Every public Form app as formadaptor publishes it in family.json: its id, name, repository, kind, launcher, licence, whether it has an MCP server and where its skills live, and its newest release with tag and date. Read from the network at most every ten minutes and kept in the data folder; when the file cannot be reached the answer says so plainly and gives the kept copy, or no app when there is none.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `refresh` | boolean | no | Fetch the file now even when the kept copy is recent. |
| `query` | string | no | Only apps whose id, name, kind or summary holds every one of these words, such as "3d model". |
| `kind` | string | no | Only apps of this catalogue kind, such as cad. |
| `mcp` | boolean | no | true: only apps with an MCP server; false: only those without. |

## formanything_family_app

**Family app**

One public Form app from family.json, found by its id, registry name, repository name or launcher, such as formcad or formCAD.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `app` | string | yes | The app's id, registry name or repository name. |

## formanything_projects_tree

**Project files**

A project's files and folders, sorted by path, without installs and build output; a symbolic link is shown as a link and never entered.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `id` | string | yes | The project's id (projects_list lists them). |

## formanything_projects_file

**Read project file**

One text file inside a project, read only, at most 1 MB. A path outside the project, a symbolic link and a file that is not text are refused.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `id` | string | yes | The project's id (projects_list lists them). |
| `path` | string | yes | The file's path inside the project, such as README.md. |

## formanything_source_get

**Get source**

Bring a public Form app's source onto this computer at its newest released tag: a shallow clone of its public repository into the data folder's sources/, made read only, never into a project. When that tag is already here nothing is fetched. Answers where it is, the tag, the commit and the licence; source_files, source_read and source_search then read it. A pull that fetches needs the person's approval in the FormAnything window, because it brings code from the network onto this computer.

This tool can change something, waits for the person's approval in the window.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `app` | string | yes | A public Form app's id, registry name or repository name, such as formcad. |

## formanything_source_list

**Sources**

The family apps whose source is on this computer, with tag, commit, licence and folder.

This tool reads only, the same call twice has the effect of one.

No arguments.

## formanything_source_remove

**Remove source**

Delete the copy of a family app's source from the data folder. Nothing outside the data folder's sources/ is touched.

This tool can change something, may remove or replace something.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `app` | string | yes | A public Form app's id, registry name or repository name, such as formcad. |

## formanything_source_files

**Source files**

The files of a pulled source with their sizes: all of them, one folder (under) or those matching a glob such as *.py or backend/app/*.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `app` | string | yes | A public Form app's id, registry name or repository name, such as formcad. |
| `under` | string | no | Only this folder of the source, such as backend/app. |
| `glob` | string | no | Only paths or file names matching this pattern. |
| `limit` | integer | no | At most this many rows (default 2000). |

## formanything_source_read

**Read source file**

Read one text file of a pulled source by lines, 400 at a time unless lines says otherwise. Symbolic links and paths outside the source are refused.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `app` | string | yes | A public Form app's id, registry name or repository name, such as formcad. |
| `path` | string | yes | The file's path inside the source, such as README.md. |
| `start` | integer | no | The first line to read (default 1). |
| `lines` | integer | no | How many lines (default 400, at most 2000). |

## formanything_source_search

**Search source**

Search a pulled source for words, or a regular expression with regex: each match with its file, line and text. Binary files and files over 1 MB are skipped.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `app` | string | yes | A public Form app's id, registry name or repository name, such as formcad. |
| `query` | string | yes | The words to find, or a regular expression with regex. |
| `glob` | string | no | Only files whose path or name matches this pattern, such as *.ts. |
| `under` | string | no | Only this folder of the source, such as backend/app. |
| `regex` | boolean | no | Treat query as a regular expression. |
| `case` | boolean | no | Match upper and lower case exactly. |
| `limit` | integer | no | At most this many matches (default 60, at most 500). |

## formanything_skills_list

**App skills**

The skill packs in a pulled family app's source: each pack's name, description, file count and sub-skills, and the skill names its release lists. Pull the source first with source_get.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `app` | string | yes | A public Form app's id, registry name or repository name, such as formcad. |

## formanything_skills_read

**Read skill**

Read one file of a skill pack in a pulled family app's source: its SKILL.md by default, or a sub-skill or reference such as sub-skills/agent-dock/SUB-SKILL.md.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `app` | string | yes | A public Form app's id, registry name or repository name, such as formcad. |
| `pack` | string | yes | The pack's folder or name, such as formcad-driving. |
| `path` | string | no | A file inside the pack (default SKILL.md). |

## formanything_spec_init

**Start the spec**

Make the project's clean-room papers from FormAnything's templates: spec/SPEC.md (the app's behaviour as outcomes, each with its source) and spec/PROVENANCE.md (each public source, when it was read and what it established). A file that is already there is kept as it is. Needs the person's approval in the FormAnything window.

This tool can change something, waits for the person's approval in the window.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `id` | string | yes | The project's id (projects_list lists them). |

## formanything_spec_read

**Read the spec**

The project's spec/SPEC.md and spec/PROVENANCE.md, and the provenance entries as data: source id, date read and what each established.

This tool reads only, the same call twice has the effect of one.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `id` | string | yes | The project's id (projects_list lists them). |

## formanything_spec_cite

**Add a source**

Append one public source to the project's spec/PROVENANCE.md as the next [Sn] entry: its address, kind, title, the date it was read and what it established. Cite only public pages, documents, standards, videos or the author's own use; never another product's source, binary, help text or data. Needs the person's approval in the FormAnything window.

This tool can change something, waits for the person's approval in the window.

| Argument | Type | Required | What it is |
| --- | --- | --- | --- |
| `id` | string | yes | The project's id (projects_list lists them). |
| `address` | string | yes | Where the source is: its web address, or for the author's own use a short description. |
| `kind` | string | yes | What kind of source it is, such as "vendor help page, public" or "file format standard". |
| `established` | string | yes | What the source established, in your own words. |
| `title` | string | no | The source's title. |
| `read` | string | no | The date it was read, YYYY-MM-DD (default today). |
