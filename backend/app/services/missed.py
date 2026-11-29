import json
import secrets
import threading
import time

from app.services.bus import bus
from app.services.errors import OpError

HOLD = 30 * 60
KEPT = 20
SHOWN = ("id", "operation", "title", "target", "summary", "ask", "why", "who", "program", "project", "project_name", "arguments", "at", "state", "until")
NOT_FOUND = "No missed question has that id: it was dismissed, or the engine restarted since. Missed questions are kept only while the engine runs."
ALWAYS = "This question is asked every time, trust or no trust (making a new app, a Submit step, stopping a build the tab did not start), so it cannot be allowed ahead. Answer it when the agent asks again."

_lock = threading.Lock()
_kept: dict[str, dict] = {}


def caller(tab: dict | None, agent: str) -> str:
    return f"tab:{tab['program']}" if tab else f"outside:{agent}"


def _same(args: dict) -> str:
    return json.dumps(args, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _expire(now: float) -> list[str]:
    changed = []
    for row in _kept.values():
        if row["state"] == "allowed" and row["until"] <= now:
            row["state"], row["until"] = "missed", 0.0
            changed.append(row["project"])
    return changed


def _told(projects) -> None:
    for project in sorted(set(projects)):
        bus.emit("missed.changed", {"project": project, "count": count(project)})


def keep(item: dict, args: dict, who: str, project: str) -> dict:
    row = {k: item.get(k) for k in SHOWN if k in item}
    row.update({
        "id": secrets.token_urlsafe(12), "project": project, "at": item["at"], "state": "missed", "until": 0.0,
        "key": (project, who, item["operation"], _same(args)), "always": bool(item.get("always")),
    })
    with _lock:
        same = [k for k, r in _kept.items() if r["key"] == row["key"]]
        for k in same:
            del _kept[k]
        _kept[row["id"]] = row
        mine = sorted((r for r in _kept.values() if r["project"] == project), key=lambda r: r["at"])
        for old in mine[:-KEPT]:
            del _kept[old["id"]]
    _told([project])
    return {k: row[k] for k in SHOWN}


def take(project: str, who: str, operation: str, args: dict) -> dict | None:
    key = (project, who, operation, _same(args))
    now = time.time()
    with _lock:
        changed = _expire(now)
        hit = next((r for r in _kept.values() if r["key"] == key and r["state"] == "allowed" and r["until"] > now), None)
        if hit is not None:
            del _kept[hit["id"]]
            changed.append(project)
    _told(changed)
    if hit is not None:
        bus.emit("missed.used", {"id": hit["id"], "project": project, "operation": operation})
    return hit


def answered(project: str, who: str, operation: str, args: dict) -> None:
    key = (project, who, operation, _same(args))
    with _lock:
        gone = [k for k, r in _kept.items() if r["key"] == key and r["state"] == "missed"]
        for k in gone:
            del _kept[k]
    if gone:
        _told([project])


def count(project: str | None = None) -> int:
    with _lock:
        return sum(1 for r in _kept.values() if project is None or r["project"] == project)


def listing(project: str | None = None) -> dict:
    with _lock:
        changed = _expire(time.time())
        rows = sorted((r for r in _kept.values() if project is None or r["project"] == project), key=lambda r: -r["at"])
        out = [{k: r[k] for k in SHOWN} for r in rows]
    _told(changed)
    return {"missed": out, "count": len(out), "hold": HOLD}


def allow(qid: str) -> dict:
    now = time.time()
    with _lock:
        row = _kept.get(qid) if isinstance(qid, str) else None
        if row is None:
            raise OpError("not_found", NOT_FOUND, "id")
        if row["always"]:
            raise OpError("bad_request", ALWAYS, "id")
        row["state"], row["until"] = "allowed", now + HOLD
        shown = {k: row[k] for k in SHOWN}
    _told([row["project"]])
    return {"missed": shown}


def dismiss(qid: str) -> dict:
    with _lock:
        row = _kept.pop(qid, None) if isinstance(qid, str) else None
    if row is None:
        raise OpError("not_found", NOT_FOUND, "id")
    _told([row["project"]])
    return {"id": qid, "dismissed": True}
