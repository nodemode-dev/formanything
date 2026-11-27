---
name: extension-host
description: Decides whether a Form app should host form.ext extensions yet and, when it should, says what hosting takes under the Form Extension Contract, API 1, and form.ext's Apache-2.0 contract kit, from finding installed packages to the sandboxed frame, the postMessage protocol, permissions, the Extensions menu and panel, agent access and the manifest's host_api. Use when someone asks for plugins, extensions or add-ons in a Form app.
---

# Extension host

## Purpose

Answer "should this app load extensions, and what does that take", and when the answer is yes, list the work in the order it is done. Hands back a decision with its reason and, for a host, the plan, the files reused from form.ext's contract kit, and the manifest change.

## Preconditions

An app whose command catalogue is settled: an extension changes the document only through the app's own commands, so a catalogue that is still moving means every extension breaks with it. The contract this sub-skill follows is `contract/CONTRACT.md` in the form.ext repository, Form Extension Contract API 1, read at a released tag.

## When to leave it for later

Leave `extensions` null (the template's value) and say so in the README when any of these holds, which for a new app is the usual case:

- The app has not been approved and released yet. A host is a large surface (a file server, a sandbox, a consent dialog, a protocol) to review on top of the app itself.
- The catalogue is still changing (above).
- There is no extension anyone has asked for. The app's commands, the MCP server and the agent dock already let a person's agent extend what the app does without code inside the app.
- The app has no product id in the extension contract's product list (its section 1). Packages name the product they are for; a product the family's catalogue does not list has no packages. The owners add a product, not the author.

FormAnything itself hosts no extensions in this pass (`extensions` is null in its manifest), for the same reasons.

## What hosting takes

In the order to build it. Section numbers are the extension contract's.

1. **Find extensions (section 3).** At start, and whenever the files change (checked at least every 2 seconds while the window has focus, and on Reload Extensions), read `extensions/[product]/enabled.json` (written by FormPortal) and `extensions/[product]/dev.json` (written by form.ext's Run in App) under FormPortal's root folder. Refuse, with the reason shown, a manifest that is not `formai-package`, names another product or id, asks for an API other than `"1"`, is native, has a bad `entry.ui`, or needs a newer app (`minimum_app`).
2. **Serve their files (section 4)** from the engine under `GET /api/extensions/files/{id}/{version}/{path}`: inside the extension's folder only, no symbolic links, only the listed file types, 404 with no detail otherwise, and the exact headers and content security policy the section gives. This prefix is the one place the engine's origin guard lets any origin read, for GET and HEAD only, on loopback; every other route keeps its guard.
3. **Run each page in a sandbox (section 5):** an iframe with `sandbox="allow-scripts"` and nothing else, `allow=""`, `referrerpolicy="no-referrer"`, a relative `src`. The host never injects script into the frame or reads its DOM.
4. **Speak the protocol (section 6):** JSON-RPC 2.0 over `postMessage` with `"formext": 1`, only from that frame. Extension to host: `host.hello`, `ui.*`, `storage.*`, `document.read`, `document.apply` (ops are the app's own commands, run as one undo step), `app.commands`, `app.run`, `files.open`, `files.save`, `net.fetch`, `ext.done`. Host to extension: `ext.activate`, `ext.theme` (the app's tokens), `ext.event`, `ext.deactivate`. Errors use the section's codes.
5. **Ask before running (section 7).** The first activation of an extension version shows the host's own consent dialog listing its permissions in plain words, before any frame exists. Allow is stored per id, version and permission set; a call without a granted permission fails with -32001 and never prompts mid-call.
6. **Show four things (section 8):** an Extensions menu (each contributed command, then Extensions Panel, Reload Extensions, Manage in FormPortal); the Extensions panel (one row per extension with name, version, source, permission chips and state); contributed panels, docked or as dialogs; and agent access, two MCP tools `[id]_extensions_list` and `[id]_extension_command` under the same consent rules, plus the contributed commands in the palette. All of it in its final layout before the first paint (`sub-skills/window-and-tokens/SUB-SKILL.md`).
7. **Document the app's side** in `docs/EXTENSIONS.md`: what `document.read` returns, which commands `document.apply` and `app.run` reach, and which `ext.event` names the app sends.
8. **Say so in the manifest.** Set `EXTENSIONS = {"host_api": "1"}` in `setup/agents.py` with one hand-made edit, run `./[id] agents sync`, and commit the manifest with it (contract 6.6).

## Code to reuse

form.ext's `contract/` folder is Apache-2.0 (form.ext's `NOTICE.md` says so; the rest of form.ext is GPL-3.0-only and is never copied into an Apache-2.0 app). It carries the shared parts so every host behaves the same:

| Kit file | Use in the app |
| --- | --- |
| `host/python/formext_host.py` | Standard library only: `portal_root()`, `resolve()`, `check()`, `stamp()`, `file_for()`, `csp_for()`, `headers_for()`. The engine's service behind steps 1 and 2. |
| `host/host-bridge.ts` | The window's side of steps 3 to 5: frames, message routing, origin and permission checks, timeouts; the app passes handlers and a consent function. |
| `schema/*.json` | Package, index, `enabled.json` and `dev.json` shapes. |
| `examples/hello` | The smallest working extension, to test the host with. |
| `tools/formpkg.py` | Validates and builds a deterministic `.formpkg`, for making test packages. |

Copy files unchanged, keep their headers, and add a `NOTICE.md` row naming the Form Extension Contract kit, its licence and where it is used (`sub-skills/licences-and-notice/SUB-SKILL.md`). Adapt in the app's own files around them, not inside them, so a new kit version replaces them whole.

## Gate

Done when the decision is written (in the README and `backend/HASHOUT_LOG.md`) with its reason. For a host: the hello example installs through `dev.json`, its panel opens in the sandbox, its command runs and is one undo step, a call without permission fails with -32001, `formapp.py validate` and `agents check` pass with `extensions` set, and the throttled check shows no shift with the Extensions panel open.

## Hands back

The decision and its reason; for a host, the files added, the kit files reused with their `NOTICE.md` row, and the checks run.
