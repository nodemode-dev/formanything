import errno
import json
import logging
import os
import re
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from app.services import kit_tool, licences, paths, settings, stacks, summary_rule
from app.services.bus import bus
from app.services.errors import OpError

LIST_NAME = "projects.json"
LOCK_NAME = "projects.lock"
FORMAT = "formanything-projects"
LOCK_WAIT = 5.0
LOCK_STALE = 30.0
CONF = Path("src-tauri") / "tauri.conf.json"
ID_RE = re.compile(r"^[a-z][a-z0-9-]{1,31}\Z")
NEW_ID_RE = re.compile(r"^[a-z][a-z0-9]{1,31}\Z")
NEW_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9]{1,39}\Z")
IDENTIFIER_RE = re.compile(r"^[a-z][a-z0-9-]*(?:\.[a-z][a-z0-9-]*){2,}\Z")
KIND_RE = re.compile(r"^[a-z][a-z-]{1,23}\Z")
HUE_RE = re.compile(r"^#[0-9a-fA-F]{6}\Z")
CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")
NAME_MAX = 64
IDENTITY_MAX = 1024 * 1024
log = logging.getLogger("formanything")
_lock = threading.RLock()
_UNSEEN = object()
_seen: dict = {"stamp": _UNSEEN}


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _list_file() -> Path:
    return paths.home() / LIST_NAME


class _FileLock:
    def __init__(self) -> None:
        self.path = paths.home() / LOCK_NAME

    def __enter__(self):
        _lock.acquire()
        try:
            self._take()
        except BaseException:
            _lock.release()
            raise
        return self

    def _take(self) -> None:
        end = time.monotonic() + LOCK_WAIT
        while True:
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            except FileExistsError:
                try:
                    if time.time() - self.path.stat().st_mtime > LOCK_STALE:
                        self.path.unlink()
                        continue
                except OSError:
                    pass
                if time.monotonic() > end:
                    raise OpError("bad_request", "The projects list is busy with another change: try again in a moment.")
                time.sleep(0.05)
                continue
            except OSError as exc:
                if os.name == "nt" and isinstance(exc, PermissionError) and time.monotonic() <= end:
                    time.sleep(0.05)
                    continue
                raise self._cannot(exc) from exc
            try:
                os.write(fd, str(os.getpid()).encode())
            except OSError as exc:
                os.close(fd)
                self.path.unlink(missing_ok=True)
                raise self._cannot(exc) from exc
            os.close(fd)
            return

    def _cannot(self, exc: OSError) -> OpError:
        return OpError("failed", f"The projects list could not be changed ({exc.strerror or exc}): see that the disk is not full and that FormAnything may write in {self.path.parent}, then try again.")

    def __exit__(self, *_exc) -> None:
        try:
            self.path.unlink()
        except OSError:
            pass
        _lock.release()


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _read_inside(folder: Path, *parts: str):
    current = folder
    for part in parts:
        current = current / part
        if current.is_symlink():
            return None
    try:
        if current.stat().st_size > IDENTITY_MAX:
            return None
    except OSError:
        return None
    return _read_json(current)


def _load() -> list[dict]:
    data = _read_json(_list_file())
    rows = data.get("projects") if isinstance(data, dict) else None
    return [r for r in rows if isinstance(r, dict) and isinstance(r.get("id"), str) and isinstance(r.get("path"), str)] if isinstance(rows, list) else []


def _keep_unread(target: Path) -> None:
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("projects"), list):
            return
    except FileNotFoundError:
        return
    except OSError as exc:
        raise OpError("failed", f"The projects list could not be read ({exc.strerror or exc}), so nothing was saved over it: see that FormAnything may read {target}, then try again.") from exc
    except ValueError:
        pass
    aside = target.with_name(f"{LIST_NAME}.unreadable-{time.strftime('%Y%m%d-%H%M%S')}")
    try:
        if aside.exists():
            raise FileExistsError(errno.EEXIST, f"{aside.name} is there already")
        os.rename(target, aside)
    except OSError as exc:
        raise OpError("failed", f"The projects list is damaged and could not be moved aside ({exc.strerror or exc}), so nothing was saved over it: move {target} away, then try again.") from exc
    log.warning("the projects list was damaged: it is kept as %s, and a new list was started", aside)


def _save(rows: list[dict]) -> None:
    target = _list_file()
    _keep_unread(target)
    tmp = target.with_name(f"{LIST_NAME}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps({"format": FORMAT, "format_version": 1, "projects": rows}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, target)
    _seen["stamp"] = _stamp()


def _stamp() -> tuple[int, int] | None:
    try:
        info = _list_file().stat()
    except OSError:
        return None
    return info.st_mtime_ns, info.st_size


def _outside_change() -> bool:
    now = _stamp()
    changed = _seen["stamp"] is not _UNSEEN and now != _seen["stamp"]
    _seen["stamp"] = now
    return changed


def _text(value) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def identity(folder: Path) -> dict:
    conf = _read_inside(folder, *CONF.parts)
    if not isinstance(conf, dict):
        raise OpError("not_a_project", f"{folder} has no readable {CONF.as_posix()}, so it is not a Form app folder: open the app's own root folder, the one that holds src-tauri.", "path")
    catalog, row = {}, {}
    apps = folder / "apps"
    if apps.is_dir() and not apps.is_symlink():
        for entry in sorted(apps.glob("*.json")):
            data = _read_inside(folder, "apps", entry.name)
            if not isinstance(data, dict):
                continue
            if entry.name == "products-row.json":
                row = data
            elif isinstance(data.get("catalog"), dict) and not catalog:
                catalog = data["catalog"]
    launchers = sorted(p.name[: -len("_oc_install")] for p in folder.glob("*_oc_install") if p.is_file())
    bundle = conf.get("bundle") if isinstance(conf.get("bundle"), dict) else {}
    package = _read_inside(folder, "frontend", "package.json")
    package = package if isinstance(package, dict) else {}
    pid = _text(catalog.get("id")) or _text(row.get("id")) or (launchers[0] if len(launchers) == 1 else None) or _text(conf.get("mainBinaryName")) or folder.name
    return {
        "id": pid.lower(),
        "name": _text(conf.get("productName")) or _text(catalog.get("name")) or pid,
        "version": _text(conf.get("version")),
        "licence": _text(bundle.get("license")) or _text(package.get("license")) or _text(catalog.get("licence")) or _text(row.get("licence")),
        "kind": _text(catalog.get("kind")) or _text(row.get("kind")),
        "identifier": _text(conf.get("identifier")) or _text(catalog.get("identifier")),
    }


def _ports(folder: Path) -> dict | None:
    from app.services import build_steps

    try:
        found = build_steps.ports(folder)
    except OpError:
        return None
    return {k: found[k] for k in ("window", "preview", "engine")}


def _view(row: dict) -> dict:
    folder = Path(row["path"])
    exists = folder.is_dir() and (folder / CONF).is_file()
    out = {"id": row["id"], "name": row.get("name"), "path": row["path"], "version": row.get("version"), "licence": row.get("licence"), "kind": row.get("kind"), "identifier": row.get("identifier"), "ports": None, "opened_at": row.get("opened_at"), "exists": exists}
    if exists:
        try:
            fresh = identity(folder)
        except OpError:
            return out
        for key in ("name", "version", "licence", "kind", "identifier"):
            out[key] = fresh[key] or out[key]
        out["ports"] = _ports(folder)
    return out


def listing(limit: int | None = None) -> list[dict]:
    with _lock:
        rows = _load()
        outside = _outside_change()
    if outside:
        _changed("outside", None)
    rows.sort(key=lambda r: str(r.get("opened_at") or ""), reverse=True)
    if limit is not None and limit > 0:
        rows = rows[:limit]
    return [_view(r) for r in rows]


def find(pid: str) -> dict:
    if not isinstance(pid, str) or not ID_RE.match(pid):
        raise OpError("not_found", f"No project has the id {pid!r}: use an id from the projects list, or open the app's folder first.", "id")
    with _lock:
        for row in _load():
            if row["id"] == pid:
                return _view(row)
    raise OpError("not_found", f"No project has the id {pid}: use an id from the projects list, or open the app's folder first.", "id")


def folder(pid: str) -> Path:
    row = find(pid)
    path = Path(row["path"])
    if not row["exists"]:
        raise OpError("folder_missing", f"The folder of {pid} is gone or no longer a Form app ({path}): put it back, or forget the project and open the folder where it is now.", "id")
    return path


def _changed(action: str, pid: str | None) -> None:
    bus.emit("projects.changed", {"action": action, "id": pid})


def _absolute(raw, field: str) -> Path:
    if not isinstance(raw, str) or not raw.strip() or CONTROL_RE.search(raw):
        raise OpError("invalid_folder" if field == "folder" else "invalid_path", "Give a folder's full path, on one line, such as /home/you/apps.", field)
    path = Path(raw.strip()).expanduser()
    if not path.is_absolute():
        raise OpError("invalid_folder" if field == "folder" else "invalid_path", f"{raw.strip()} is not a full path: give it from the top, such as /home/you/apps, or start it with ~/.", field)
    return path


def _record(entry: dict) -> dict:
    with _FileLock():
        rows = _load()
        for row in rows:
            if row["id"] == entry["id"] and row["path"] != entry["path"]:
                raise OpError("id_taken", f"The id {entry['id']} is already open from {row['path']}, and the projects list keeps one folder for each id. To work in this folder instead, forget {entry['id']} in Home (its files stay where they are), then open this folder again.", "id")
        rows = [r for r in rows if r["path"] != entry["path"]]
        rows.append(entry)
        _save(rows)
    return _view(entry)


def open_folder(raw) -> dict:
    path = _absolute(raw, "path")
    if path.is_symlink():
        raise OpError("symbolic_link", "The folder is a symbolic link: open the folder it points to.", "path")
    path = path.resolve()
    if not path.is_dir():
        raise OpError("not_found", f"There is no folder at {path}: check the path's spelling, or choose the folder again.", "path")
    found = identity(path)
    if not ID_RE.match(found["id"]):
        raise OpError("not_a_project", f"The app's id {found['id']!r} is not a Form app id (lower case, 2 to 32 letters, digits and hyphens): set it in apps/<id>.json, or name the launcher by it.", "path")
    project = _record({**found, "path": str(path), "opened_at": _now()})
    _changed("opened", project["id"])
    return project


def forget(pid: str) -> dict:
    with _FileLock():
        rows = _load()
        kept = [r for r in rows if r["id"] != pid]
        if len(kept) == len(rows):
            raise OpError("not_found", f"No project has the id {pid}, so there is nothing to forget: use an id from the projects list.", "id")
        _save(kept)
    _changed("forgotten", pid)
    return {"forgotten": pid, "files_deleted": 0}


def _plain(body: dict, key: str, code: str, limit: int, required: bool) -> str | None:
    value = body.get(key)
    if value is None or (isinstance(value, str) and not value.strip() and not required):
        if required:
            raise OpError(code, f"Give the {key}: it is needed to make the app.", key)
        return None
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit or CONTROL_RE.search(value):
        raise OpError(code, f"Write the {key} as plain text of 1 to {limit} characters on one line.", key)
    return value.strip()


FAMILY_FILE = "family.json"
FIRST_WINDOW, FIRST_ENGINE, PORT_STEP, PORT_TRIES = 6300, 8300, 10, 160


def family_ports() -> set[int]:
    try:
        data = json.loads((paths.kit_dir() / FAMILY_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    if not isinstance(data, dict):
        return set()
    found = {p for a in data.get("apps") or [] if isinstance(a, dict) for p in a.get("ports") or [] if isinstance(p, int)}
    reserved = data.get("reserved_ports")
    if isinstance(reserved, dict):
        found |= {p for p in reserved.get("ports") or [] if isinstance(p, int)}
    return found


def propose_ports() -> dict:
    from app.services import build_steps

    taken = family_ports()
    for row in listing():
        for value in (row.get("ports") or {}).values():
            if isinstance(value, int):
                taken.add(value)
    for n in range(PORT_TRIES):
        window, engine = FIRST_WINDOW + n * PORT_STEP, FIRST_ENGINE + n * PORT_STEP
        block = (window, window + 1, engine)
        if any(p in taken for p in block) or any(build_steps.listening(p) for p in block):
            continue
        return {"window": window, "preview": window + 1, "engine": engine,
                "reason": "the first block from 6300 and 8300, in steps of ten, that no family app or known project uses and nothing on this computer listens on"}
    raise OpError("invalid_port", "No free block of ports was found from 6300 to 7900: give the window port and the engine port yourself.", "window_port")


def _port(body: dict, key: str) -> int | None:
    value = body.get(key)
    if value is None or value == "":
        return None
    if isinstance(value, str) and value.isdigit():
        value = int(value)
    if not isinstance(value, int) or isinstance(value, bool) or not 1024 <= value <= 65535:
        raise OpError("invalid_port", f"Give the {key.replace('_', ' ')} as a whole number from 1024 to 65535.", key)
    return value


def validate_new(body) -> dict:
    if not isinstance(body, dict):
        raise OpError("bad_request", "Send the new app's fields as one JSON object, such as {\"name\": \"FormDemo\", \"id\": \"formdemo\", \"folder\": \"/home/you/apps\"}.")
    if isinstance(body.get("idea"), str) and body["idea"]:
        from app.services import brief

        held = brief.read(body["idea"])
        body = {**{k: held[k] for k in ("name", "id", "kind", "summary") if held[k]}, **{k: v for k, v in body.items() if v not in (None, "")}}
    name = _plain(body, "name", "invalid_name", NAME_MAX, True)
    if not NEW_NAME_RE.match(name):
        raise OpError("invalid_name", "Write the name as one word of 2 to 40 letters and digits, starting with a letter, such as FormDemo (not \"Form Demo\").", "name")
    pid = body.get("id")
    if not isinstance(pid, str) or not NEW_ID_RE.match(pid):
        raise OpError("invalid_id", "Write the id as 2 to 32 lower-case letters and digits, starting with a letter, such as formdemo, with no hyphen: the template writes the id into Python, Rust and tool names.", "id")
    parent = paths.sub("Projects") if paths.android() else _absolute(body.get("folder"), "folder")
    if not parent.is_dir():
        raise OpError("invalid_folder", f"There is no folder at {parent}: make it first, or choose a folder that is there.", "folder")
    identifier = body.get("identifier")
    if identifier not in (None, "") and (not isinstance(identifier, str) or not IDENTIFIER_RE.match(identifier)):
        raise OpError("invalid_identifier", "Write the identifier reverse-domain and lower case, such as ai.nodemode.formdemo, or leave it empty for ai.nodemode.<id>.", "identifier")
    kind = body.get("kind")
    if kind not in (None, "") and (not isinstance(kind, str) or not KIND_RE.match(kind)):
        raise OpError("invalid_kind", "Write the kind as 2 to 24 lower-case letters and hyphens, such as viewer, or leave it empty.", "kind")
    summary = _plain(body, "summary", "invalid_summary", summary_rule.MAX, False)
    summary_rule.check(summary or "", "invalid_summary")
    hue = body.get("hue")
    if hue not in (None, "") and (not isinstance(hue, str) or not HUE_RE.match(hue)):
        raise OpError("invalid_hue", "Write the hue as a colour #rrggbb, such as #5fd1b0, or leave it empty and the kit picks one no family app uses.", "hue")
    given = body.get("licence")
    licence = (licences.spelled(given) if isinstance(given, str) else given) or settings.get().get("licence") or licences.DEFAULT
    if not licences.well_formed(licence):
        raise OpError("invalid_licence", licences.SHAPE, "licence")
    stack = body.get("stack") or stacks.BASE
    if stack not in stacks.IDS:
        raise OpError("bad_request", f"Choose the starter kit from {', '.join(stacks.IDS)}, or leave it out for {stacks.BASE}.", "stack")
    window_port = _port(body, "window_port")
    engine_port = _port(body, "engine_port")
    if window_port is None and engine_port is None:
        block = propose_ports()
        window_port, engine_port = block["window"], block["engine"]
    if window_port is not None and window_port == engine_port:
        raise OpError("invalid_port", "The window and the engine need different ports: give the engine another port.", "engine_port")
    idea = body.get("idea") or None
    if idea is not None:
        from app.services import brief

        held = brief.read(idea)
        if held["project"]:
            raise OpError("id_taken", f"The brief {idea} already belongs to the project {held['project']}: start a new idea for another app.", "idea")
        if held["state"] != "settled":
            raise OpError("bad_request", f"The brief {idea} is not settled yet: settle it in Ideas first, or make the app without it.", "idea")
    return {"name": name, "id": pid, "parent": parent.resolve(), "identifier": identifier or None, "kind": kind or None, "summary": summary, "licence": licence, "hue": hue.lower() if hue else None, "window_port": window_port, "engine_port": engine_port, "stack": stack, "idea": idea}


def create(body) -> dict:
    spec = validate_new(body)
    pid = spec["id"]
    dest = spec["parent"] / pid
    with _lock:
        for row in _load():
            if row["id"] == pid:
                raise OpError("id_taken", f"The id {pid} is already used by {row['path']}: choose another id.", "id")
    if dest.is_symlink() or (dest.exists() and (not dest.is_dir() or any(dest.iterdir()))):
        raise OpError("folder_exists", f"{dest} already exists and is not an empty folder: choose another folder or id.", "folder")
    args = ["new", str(dest), f"--id={pid}", f"--name={spec['name']}"]
    for flag, key in (("--identifier", "identifier"), ("--kind", "kind"), ("--summary", "summary"), ("--licence", "licence"), ("--hue", "hue"), ("--window-port", "window_port"), ("--engine-port", "engine_port"), ("--stack", "stack")):
        if spec[key] is not None:
            args.append(f"{flag}={spec[key]}")
    code, made, err = kit_tool.run([*args, "--json"])
    if code != 0 or made is None or "error" in made:
        said = made.get("error") if isinstance(made, dict) and isinstance(made.get("error"), str) else kit_tool.last_line(err)
        raise OpError("tool_failed", said or f"The kit's tool stopped with exit code {code} and said nothing: run python3 -I kit/tools/formapp.py new with the same fields to read why.")
    path = Path(str(made.get("path") or dest)).resolve()
    if not (path / CONF).is_file():
        raise OpError("tool_failed", f"The kit's tool made {path}, but it holds no {CONF.as_posix()}, so it was not added to the projects and is left as it is: remove that folder, then make the app again.", "folder")
    project = _record({**identity(path), "id": pid, "path": str(path), "opened_at": _now()})
    tied = None
    if spec["idea"]:
        from app.services import brief

        try:
            tied = brief.tie(spec["idea"], pid)["idea"]
        except OpError:
            tied = None
    _changed("created", pid)
    files = made.get("files")
    written = made.get("licence") if isinstance(made.get("licence"), str) else spec["licence"]
    kit_notes = [n for n in made.get("notes") or [] if isinstance(n, str)] if isinstance(made.get("notes"), list) else []
    said = licences.notes(written)
    if licences.copyleft(written) and any("copyleft" in n for n in kit_notes):
        said = said[:1]
    return {"project": project, "stack": spec["stack"], "files": files, "licence": written, "copyleft": licences.copyleft(written), "note": " ".join(said) or None, "kit_notes": kit_notes, "brief": tied}


def _report_file(pid: str) -> Path:
    return paths.home() / "checks" / f"{pid}.json"


def check(pid: str) -> dict:
    path = folder(pid)
    report = check_folder(path)
    target = _report_file(pid)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(f"{pid}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps({"format": "formanything-last-check", "format_version": 1, "id": pid, "path": str(path), "checked_at": _now(), "report": report}, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, target)
    return report


def last_check(pid: str) -> dict:
    row = find(pid)
    kept = _read_json(_report_file(pid))
    if not isinstance(kept, dict) or kept.get("path") != row["path"] or not isinstance(kept.get("report"), dict):
        return {"id": pid, "checked_at": None, "report": None}
    return {"id": pid, "checked_at": kept.get("checked_at"), "report": kept["report"]}


def check_folder(path: Path) -> dict:
    if not path.is_dir():
        raise OpError("not_found", f"There is no folder at {path}: give the full path of the app's folder.", "path")
    code, report, err = kit_tool.run(["validate", str(path), "--json"])
    if report is None or code not in (0, 1):
        raise OpError("tool_failed", kit_tool.last_line(err) or f"The kit's checker stopped with exit code {code} and said nothing: run python3 -I kit/tools/formapp.py validate on the folder to read why.")
    return report
