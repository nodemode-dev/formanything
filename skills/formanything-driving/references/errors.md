# Refusal codes

Every refusal from FormAnything's engine, its MCP server and its command line is one shape:

```json
{"error": {"code": "invalid_id", "message": "id must be 2 to 32 lower-case letters and digits, starting with a letter, such as formdemo; no hyphen, since the template writes the id into Python, Rust and tool names", "field": "id"}}
```

Branch on `code`. `message` is for the person and may change wording; `field` names the argument at fault, or is null. A code that is not in this table is newer than this page: read its message, act on it, and tell the person.

## The request

| Code | Status | Meaning | Next step |
| --- | --- | --- | --- |
| `bad_request` | 400 | the body or an argument is malformed, or the projects list was busy | fix the argument; for a busy list, call once more |
| `invalid_name` | 400 | the display name is empty, has a space or anything but letters and digits | one word of letters and digits, such as `TideChart` (`make-a-project`) |
| `invalid_id` | 400 | the id breaks the id rule | lower-case letters and digits, starting with a letter |
| `invalid_folder` | 400 | the folder is missing, not absolute, or not a folder | an absolute path to an existing folder |
| `invalid_identifier` | 400 | not a reverse-domain identifier | such as `io.example.tidechart` |
| `invalid_kind` | 400 | the kind breaks its rule | 2 to 24 lower-case letters and hyphens |
| `invalid_summary` | 400 | the summary is too long or not one line | one plain line |
| `invalid_licence` | 400 | the licence is not on the list | Apache-2.0 |
| `invalid_port` | 400 | a port outside 1024 to 65535, or the window and engine share one | two different free ports |
| `invalid_path` | 400 | a path is empty or not absolute | an absolute path |
| `outside_project` | 400 | a file path leaves the project folder | a path inside the project, such as `README.md` |
| `symbolic_link` | 400 | the path is or passes through a symbolic link | use the real folder or file |
| `not_text` | 415 | the file is not UTF-8 text | the viewer reads text only |

## The project

| Code | Status | Meaning | Next step |
| --- | --- | --- | --- |
| `not_a_project` | 422 | the folder has no readable `src-tauri/tauri.conf.json`, or its id is not a Form app id | open the app's root folder |
| `not_found` | 404 | no project with that id, or no folder at that path | list the projects; check the data folder in use |
| `folder_missing` | 404 | the project's folder was moved or deleted | open the new location, forget the stale row |
| `id_taken` | 409 | another folder on the list has that id | another id |
| `folder_exists` | 409 | the destination already holds files | another folder or id; never empty it for the person |
| `path_taken` | 409 | something already exists at the path to be written | choose another path |

## Access

| Code | Status | Meaning | Next step |
| --- | --- | --- | --- |
| `window_key` | 403 | a write reached the engine without the window's key | use the MCP server or the command line, never a raw HTTP write |
| `origin` | 403 | the request came from another site or host name | call from this computer through the MCP server or the command line |
| `agent_token` | 401 | a call reached the engine's `/mcp` without the agent token | use `./formanything mcp`, which sends it; never read or copy the token yourself |

## Approval

| Code | Status | Meaning | Next step |
| --- | --- | --- | --- |
| `no_window` | 409 | the tool needs the person's approval and no FormAnything window is open to ask (always so from the command line with no engine running, or with `--local`) | ask the person to open FormAnything, then call again |
| `declined` | 403 | the person chose deny, or the operation is the person's own and an agent may not call it (`idea_settle`, `idea_reopen`) | stop; do not call again unless they ask; for a settle, read the brief back and ask the person to press Settle the brief |
| `unanswered` | 408 | nobody answered in the window within two minutes | ask the person to look at the window, then call again |

## Family, source, spec, build and submit

| Code | Status | Meaning | Next step |
| --- | --- | --- | --- |
| `family_unreachable` | 503 | the family list could not be fetched and none is kept | report it; try later |
| `no_release` | 404 | the app has no published release, so no tag to read | pick another app; never fetch its working branch another way |
| `no_source` | 404 | that app's source is not on this computer yet | `formanything_source_get` first |
| `source_busy` | 409 | the same source is being pulled already | call again in a moment |
| `source_failed` | 502 | git could not pull the tag, or ran too long | report the message; do not loop |
| `git_missing` | 503 | no git on this computer, for a pull or for the Submit step's reading of the app's history | the person installs git |
| `no_spec` | 409 | the project has no `spec/SPEC.md` or `spec/PROVENANCE.md` yet | `formanything_spec_init` first |
| `bad_request` on `base` | 400 | `spec_write`: the section changed since it was read | read the spec again, show the difference, write on the new base (`spec-step`) |
| `build_busy` | 409 | a step of that project is already running | follow it with `formanything_build_status`, or `formanything_build_cancel` |
| `no_launcher` | 422 | the project has no runnable launcher at its root | fix the launcher in the project (`check-and-fix`, section 2) |
| `not_offered` | 422 | the launcher has no such step, `all` found no step this computer can run, or Run cannot read the window port | read the message; fix the launcher (`build-step`) |
| `cannot_run_here` | 422 | this computer lacks what the step needs, a step before it has not run, or the desktop build has no icons | install or run what the message names, then Doctor again |
| `port_busy` | 409 | Run found something already listening on the app's window or engine port | stop what holds it, or change the app's ports |
| `invalid_folder` on `registry` | 400 | `submit_choose` or Prepare: the path is not a clone of formanything-registry | give the clone's own folder, or an empty string to forget it (`submit-step`) |
| `invalid_folder` on `id` | 400 | Prepare: a file it reads, such as the README, is changed in the app's folder and not committed | commit and push the change, or set it aside, then Prepare (`submit-step`) |
| `not_found` from `submit_check` | 404 | nothing has been prepared yet | `formanything_submit_prepare` first |

## The kit and the engine

| Code | Status | Meaning | Next step |
| --- | --- | --- | --- |
| `tool_failed` | 502 | the kit's tool refused or stopped; the message is the kit's own sentence | follow that sentence; for `new` it names the value at fault |
| `tool_timeout` | 504 | the kit's tool ran too long | call once more; if it repeats, report it |
| `kit_missing` | 503 | the engine cannot find its `kit/` | the install is damaged; ask the person to reinstall |
| `python_missing` | 503 | no Python to run the kit's tool, or none with `jsonschema` for the registry's checker in `submit_check` | Python 3.12 or newer, then the install again; for the registry, the clone's `tools/requirements.txt` |
| `failed` | 500 | the engine hit an error it did not expect | report the message and what was called |

## Command line only

| Code | Exit | Meaning | Next step |
| --- | --- | --- | --- |
| `engine_gone` | 3 | the running engine stopped answering mid-call | call once more |
| `engine_failed` | 3 | the engine answered something that is not JSON | report it with the status |
| `engine_refused` | 1 or 3 | the engine refused without the usual shape | read the message |

Exit codes of `./formanything cli`: 0 done, 1 a refusal or a check with a failed MUST clause, 2 a usage error, 3 the engine stopped or failed.
