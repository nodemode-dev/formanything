# kit · HASHOUT log

Why the Form App Contract and its tools are the way they are. Newest entry first.

## The checker reads and never runs · 0.1.0 (tools/formapp.py)

formanything-registry runs the checker on every stranger's pull request, so it may only read. It opens files as bytes, decodes them as UTF-8 with replacement, parses JSON with the standard library, and never imports, executes or builds anything from the folder; it does not follow a symbolic link out of the folder, and it walks the tree with links unfollowed and the installed folders (`node_modules`, `venv`, `target`, `dist`, `build`, `.git`, `__pycache__`) left out. It needs nothing but Python 3.11 so an author can run it with `python3 -I` before any install. The app's registry name is found from the single `<app>_oc_install` file at the root, because every released app has exactly one and its stem is the launcher's name and the registry entry's file name (`formCAD`, `formvis`, `formsculpt`, `formdeck`); `apps/<app>.json` is the fallback. Each clause's level and short rule live in one table, so the report, the JSON and `CONTRACT.md` cannot disagree on what a number means.
