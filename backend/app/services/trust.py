import json
import os
import threading
import time
from pathlib import Path

from app.services import paths, projects
from app.services.bus import bus
from app.services.errors import OpError

NAME = "trust.json"
FORMAT = "formanything-trust"
PROGRAMS = {"claude": "Claude Code", "codex": "Codex", "cursor": "Cursor", "antigravity": "Antigravity", "grok": "Grok Build", "opencode": "OpenCode"}
NEW_APP, SUBMIT, OTHERS_BUILD = "new_app", "submit", "others_build"
OUTSIDE, NO_PROJECT, OTHER_PROJECT = "outside", "no_project", "other_project"
IN_TAB_PROJECT = ("source_get",)
FIXED = {
    NEW_APP: "Making a new app always asks, even for an agent you trust.",
    SUBMIT: "Submit always asks, even for an agent you trust.",
    OTHERS_BUILD: "This agent did not start the build, so stopping it always asks.",
}
WRITES_APP = "This writes a file in your app's folder."
ASKS = {
    "projects_new": ("Make a new app called {name} in a new folder, {where}.", ""),
    "projects_open": ("Add the folder {path} to your projects.", "Agents can then read every file in it."),
    "build_start": ("Build this app: {target}.", "This runs the app's own build script, which starts programs on your computer."),
    "build_options": ("Change where every app's desktop build keeps its files: {target}.", "This changes later builds of all your apps, not only this one."),
    "build_cancel": ("{stop}.", "This ends programs that are running."),
    "source_get": ("Download the published code of {app} into FormAnything's own folder, to read how it does things.", "This fetches code from the internet. It never goes into your app's folder."),
    "spec_init": ("Start the spec: make SPEC.md and PROVENANCE.md in the app's spec folder.", WRITES_APP),
    "spec_cite": ("Add a source to the app's list of sources: {address}.", WRITES_APP),
    "spec_write": ("Rewrite the {section} part of the app's spec.", WRITES_APP),
    "spec_undo": ("Undo the last change to the app's spec.", WRITES_APP),
    "spec_borrow": ("Write down that the app uses code from {app} ({path}).", WRITES_APP),
    "submit_choose": ("Choose the registry copy, and the name and login, this app is submitted with.", ""),
    "submit_prepare": ("Write the files that submit this app: its entry, its read-me and its papers.", ""),
    "submit_check": ("Run the registry's own checks on the prepared submission.", ""),
}
SHOWN_MAX = 120
_lock = threading.Lock()
_started: dict[str, tuple[str, str]] = {}


def always_asks(op, args: dict, tab: str | None) -> str | None:
    if op.name == "projects_new":
        return NEW_APP
    if op.feature == "submit":
        return SUBMIT
    if op.name == "build_cancel" and not started_here(tab, args.get("id")):
        return OTHERS_BUILD
    return None


def concerns(op, args: dict, tab: dict | None) -> str | None:
    if any(p.name == "id" for p in op.params):
        value = args.get("id")
        return value if isinstance(value, str) and value else None
    if op.name in IN_TAB_PROJECT and tab:
        return tab["project"]
    return None


def _plain(value) -> str:
    text = " ".join(str(value).split()) if isinstance(value, (str, int)) else ""
    text = "".join(c for c in text if c.isprintable())
    return text if len(text) <= SHOWN_MAX else text[:SHOWN_MAX] + "..."


def ask_words(op, args: dict, target: str, fixed: str | None) -> tuple[str, str]:
    what, why = ASKS.get(op.name, (f"{op.title}.", "This changes something outside FormAnything's own folder."))
    values = {k: _plain(v) for k, v in args.items()}
    values["target"] = target or op.title.lower()
    values["stop"] = "Stop" + values["target"].removeprefix("stopping")
    values["where"] = f"{values.get('folder') or 'your apps folder'}/{values.get('id') or values.get('name', '').lower()}"
    for key in ("name", "path", "address", "section", "app"):
        values.setdefault(key, "")
    values["section"] = values["section"].replace("_", " ")
    said = what.format_map(values)
    return said[:1].upper() + said[1:], FIXED.get(fixed or "", why)


def _same(a: str, b: str) -> bool:
    try:
        return os.path.realpath(a) == os.path.realpath(b)
    except (OSError, ValueError):
        return False


def project_at(folder: str) -> dict | None:
    if not folder:
        return None
    for row in projects.listing():
        if row.get("exists") and _same(row["path"], folder):
            return row
    return None


def tab_info(sid: str | None) -> dict | None:
    if not sid:
        return None
    from app.services import chat, terminal

    if sid == chat.CHAT_ID:
        if not chat.AGENT.running():
            return None
        kind, project = "claude", chat.AGENT.project
        try:
            row = projects.find(project) if project else None
        except OpError:
            row = None
        row = row if row and row.get("exists") else None
    else:
        session = terminal.SESSIONS.get(sid)
        if session is None or session.kind not in PROGRAMS or not session.alive:
            return None
        kind, row = session.kind, project_at(session.cwd)
    return {"tab": sid, "program": kind, "title": PROGRAMS[kind], "project": row["id"] if row else None, "name": (row.get("name") or row["id"]) if row else None}


def _file() -> Path:
    return paths.home() / NAME


def _read() -> list[dict]:
    try:
        data = json.loads(_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    rows = data.get("trusts") if isinstance(data, dict) and data.get("format") == FORMAT else None
    keep = ("project", "program", "folder", "device", "inode", "given")
    return [r for r in rows if isinstance(r, dict) and all(k in r for k in keep) and r["program"] in PROGRAMS] if isinstance(rows, list) else []


def _write(rows: list[dict]) -> None:
    target = _file()
    tmp = target.with_name(f"{NAME}.{os.getpid()}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(json.dumps({"format": FORMAT, "format_version": 1, "trusts": rows}, indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, target)


def _folder_now(pid: str) -> dict | None:
    try:
        real = os.path.realpath(projects.folder(pid))
        info = os.stat(real)
    except (OpError, OSError, ValueError):
        return None
    return {"folder": real, "device": info.st_dev, "inode": info.st_ino}


def _in_force(row: dict) -> bool:
    now = _folder_now(row["project"])
    return now is not None and all(row[k] == now[k] for k in ("folder", "device", "inode"))


def holds(pid: str | None, program: str | None) -> bool:
    if not pid or not program:
        return False
    with _lock:
        rows = [r for r in _read() if r["project"] == pid and r["program"] == program]
    return any(_in_force(r) for r in rows)


def grant(pid: str, program: str) -> dict:
    if program not in PROGRAMS:
        raise OpError("bad_request", "Trust is given only to one of the dock's agent programs.", "program")
    now = _folder_now(pid)
    if now is None:
        raise OpError("folder_missing", f"The folder of {pid} is not where the projects list says, so it cannot be trusted.", "id")
    row = {"project": pid, "program": program, **now, "given": time.time()}
    with _lock:
        rows = [r for r in _read() if not (r["project"] == pid and r["program"] == program)]
        rows.append(row)
        _write(rows)
    bus.emit("trust.changed", {"project": pid, "program": program, "trusted": True})
    return row


def revoke(project: str, program: str) -> dict:
    with _lock:
        rows = _read()
        left = [r for r in rows if not (r["project"] == project and r["program"] == program)]
        if len(left) == len(rows):
            raise OpError("not_found", f"{PROGRAMS.get(program, program)} is not trusted in {project}: there is nothing to take back.", "project")
        _write(left)
    bus.emit("trust.changed", {"project": project, "program": program, "trusted": False})
    return {"project": project, "program": program, "trusted": False}


def listing(project: str | None = None) -> dict:
    with _lock:
        rows = _read()
    out = []
    for r in sorted(rows, key=lambda r: -float(r["given"] or 0)):
        if project and r["project"] != project:
            continue
        try:
            name = projects.find(r["project"]).get("name") or r["project"]
        except OpError:
            name = r["project"]
        given = float(r["given"] or 0)
        out.append({
            "project": r["project"], "name": name, "program": r["program"], "title": PROGRAMS[r["program"]], "folder": r["folder"],
            "given": given, "given_at": time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(given)), "in_force": _in_force(r),
        })
    return {"trusts": out}


def ran(op, args: dict, tab: str | None, data) -> None:
    if op.name != "build_start" or not tab or not isinstance(data, dict):
        return
    job = (data.get("build") or {}).get("job") if isinstance(data.get("build"), dict) else None
    if isinstance(job, str) and isinstance(args.get("id"), str):
        with _lock:
            _started[args["id"]] = (job, tab)


def started_here(tab: str | None, pid) -> bool:
    if not tab or not isinstance(pid, str):
        return False
    from app.services import build

    with _lock:
        mine = _started.get(pid)
    if mine is None or mine[1] != tab:
        return False
    try:
        live = build.status(pid, lines=1).get("build") or {}
    except OpError:
        return False
    return live.get("job") == mine[0] and live.get("state") == "running"
