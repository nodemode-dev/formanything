import json
import os
import re
import secrets
import threading
from datetime import datetime, timezone
from pathlib import Path

from app.services import paths, summary_rule
from app.services.bus import bus
from app.services.errors import OpError

FOLDER = "ideas"
FILE = "brief.json"
FORMAT = "formanything-brief"
IDEA_RE = re.compile(r"^i[a-z0-9]{6,15}\Z")
PROJECT_RE = re.compile(r"^[a-z][a-z0-9-]{1,31}\Z")
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9]{1,39}\Z")
ID_RE = re.compile(r"^[a-z][a-z0-9]{1,31}\Z")
KIND_RE = re.compile(r"^[a-z][a-z-]{1,23}\Z")
LINE_BAD = re.compile(r"[\x00-\x1f\x7f  ‪-‮⁦-⁩]")
BLOCK_BAD = re.compile(r"[\x00-\x09\x0b-\x1f\x7f  ‪-‮⁦-⁩]")
STATES = ("todo", "doing", "done", "stuck", "proposed")
ADD_STATES = ("todo", "proposed")
ITEMS_MAX = 40
ROUND_MAX = 99
PROPOSE_MAX = 20
REVIEWS_MAX = 100
NOTES_MAX = 4000
IDEAS_MAX = 200
FILE_MAX = 4 * 1024 * 1024
LIMITS = {"words": 2000, "summary": summary_rule.MAX, "instead_of": 120, "who_for": 300, "rules": 2000, "title": 120, "detail": 600, "evidence": 600, "notes": NOTES_MAX}
LINES = ("summary", "instead_of", "title")
BLOCKS = ("words", "who_for", "rules", "detail", "evidence", "notes")
FIELDS = ("name", "id", "kind", "summary", "instead_of", "who_for", "rules", "words")
NEEDS = (("name", "a name"), ("id", "an id"), ("kind", "a kind"), ("summary", "a one-line summary"), ("who_for", "who it is for"), ("items", "at least one thing a person must be able to do"))
_lock = threading.RLock()


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _root() -> Path:
    return paths.sub(FOLDER)


def _idea_dir(idea: str) -> Path:
    if not isinstance(idea, str) or not IDEA_RE.match(idea):
        raise OpError("not_found", f"No idea has the id {idea!r}: use an id from idea_list, or start one with idea_start.", "idea")
    return _root() / idea


def folder(idea: str) -> Path:
    place = _idea_dir(idea)
    if not (place / FILE).is_file():
        raise OpError("not_found", f"No idea has the id {idea}: use an id from idea_list, or start one with idea_start.", "idea")
    return place


def _read(place: Path) -> dict | None:
    target = place / FILE
    try:
        if target.is_symlink() or target.stat().st_size > FILE_MAX:
            return None
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and data.get("format") == FORMAT else None


def _write(place: Path, data: dict) -> None:
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if len(text.encode("utf-8")) > FILE_MAX:
        raise OpError("bad_request", f"The brief would grow past {FILE_MAX // 1024 // 1024} MB, the most FormAnything reads, so this change was not kept: shorten or remove something first.", "idea")
    place.mkdir(parents=True, exist_ok=True)
    target = place / FILE
    tmp = target.with_name(f"{FILE}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, target)


def _clean_items(raw) -> list[dict]:
    out = []
    for item in raw if isinstance(raw, list) else []:
        if not isinstance(item, dict) or not isinstance(item.get("title"), str):
            continue
        state = item.get("state") if item.get("state") in STATES else "todo"
        out.append({"title": item["title"], "detail": item.get("detail") if isinstance(item.get("detail"), str) else "", "state": state, "round": _round_of(item.get("round")), "evidence": item.get("evidence") if isinstance(item.get("evidence"), str) else ""})
    return out[:ITEMS_MAX]


def _round_of(value) -> int:
    return value if isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= ROUND_MAX else 1


def _clean_reviews(raw) -> list[dict]:
    out = []
    for row in raw if isinstance(raw, list) else []:
        if isinstance(row, dict) and isinstance(row.get("notes"), str):
            out.append({"round": _round_of(row.get("round")), "when": row.get("when") if isinstance(row.get("when"), str) else "", "notes": row["notes"]})
    return out[-REVIEWS_MAX:]


def rounds(view: dict) -> dict:
    current = view["round"]
    mine = [i for i in view["items"] if i["round"] == current and i["state"] != "proposed"]
    done = sum(1 for i in mine if i["state"] == "done")
    all_done = bool(mine) and done == len(mine)
    proposed = sum(1 for i in view["items"] if i["state"] == "proposed")
    ready = sum(1 for i in view["items"] if i["round"] == current + 1 and i["state"] != "proposed")
    reviewed = any(r["round"] == current for r in view["reviews"])
    found = sum(1 for i in view["items"] if i["evidence"].strip() and i["state"] not in ("done", "proposed"))
    blocked = ""
    if view["state"] != "settled":
        blocked = "The brief is a draft: settle it first."
    elif not all_done:
        blocked = f"Round {current} still has {len(mine) - done} of {len(mine)} items not ticked done." if mine else f"Round {current} has no items yet."
    elif proposed:
        blocked = f"{proposed} proposed {'item waits' if proposed == 1 else 'items wait'}: accept or drop {'it' if proposed == 1 else 'each one'} first."
    elif not ready:
        blocked = f"Round {current + 1} has no items yet: accept a proposed item for it first."
    elif current >= ROUND_MAX:
        blocked = f"A brief has at most {ROUND_MAX} rounds."
    return {"current": current, "total": len(mine), "done": done, "all_done": all_done, "reviewed": reviewed, "proposed": proposed, "next_ready": ready, "can_start": not blocked, "blocked": blocked, "found": found}


def _shape(data: dict) -> dict:
    out = {key: data.get(key) if isinstance(data.get(key), str) else "" for key in FIELDS}
    out["items"] = _clean_items(data.get("items"))
    out["round"] = _round_of(data.get("round"))
    out["reviews"] = _clean_reviews(data.get("reviews"))
    out["state"] = "settled" if data.get("state") == "settled" else "draft"
    out["idea"] = data.get("idea") if isinstance(data.get("idea"), str) else ""
    out["project"] = data.get("project") if isinstance(data.get("project"), str) and PROJECT_RE.match(data["project"]) else None
    out["revision"] = data.get("revision") if isinstance(data.get("revision"), int) else 0
    out["created_at"] = data.get("created_at") if isinstance(data.get("created_at"), str) else None
    out["updated_at"] = data.get("updated_at") if isinstance(data.get("updated_at"), str) else None
    out["missing"] = missing(out)
    out["rounds"] = rounds(out)
    return out


def missing(view: dict) -> list[str]:
    out = [said for key, said in NEEDS if not (any(i["title"] and i["state"] != "proposed" for i in view["items"]) if key == "items" else view.get(key))]
    if any(not i["title"] for i in view["items"]):
        out.append("a title for every item")
    return out


def _changed(view: dict, what: str) -> None:
    bus.emit("idea.changed", {"idea": view["idea"], "project": view["project"], "revision": view["revision"], "what": what})


def _all() -> list[dict]:
    rows = []
    root = _root()
    for entry in sorted(root.iterdir()) if root.is_dir() else []:
        if entry.is_symlink() or not entry.is_dir() or not IDEA_RE.match(entry.name):
            continue
        data = _read(entry)
        if data is not None and data.get("idea") == entry.name:
            rows.append(_shape(data))
    return rows


def _tied(rows: list[dict], project: str) -> dict | None:
    return max((r for r in rows if r["project"] == project), key=lambda r: (r["created_at"] or "", r["idea"]), default=None)


def _check_text(key: str, value) -> str:
    if not isinstance(value, str):
        raise OpError("bad_request", f"Write the {key.replace('_', ' ')} as text.", key)
    value = value.strip()
    if key == "summary":
        return summary_rule.check(value)
    limit = LIMITS[key]
    if len(value) > limit:
        raise OpError("bad_request", f"The {key.replace('_', ' ')} is at most {limit} characters: shorten it.", key)
    bad = LINE_BAD if key in LINES else BLOCK_BAD
    if bad.search(value):
        raise OpError("bad_request", f"The {key.replace('_', ' ')} is plain text" + (" on one line, with no control or direction characters." if key in LINES else ", with no control or direction characters."), key)
    return value


def _check(key: str, value) -> str:
    if key == "name":
        if not isinstance(value, str) or (value.strip() and not NAME_RE.match(value.strip())):
            raise OpError("invalid_name", "Write the name as one word of 2 to 40 letters and digits, starting with a letter, such as FormDemo (not \"Form Demo\").", "name")
        return value.strip()
    if key == "id":
        if not isinstance(value, str) or (value.strip() and not ID_RE.match(value.strip())):
            raise OpError("invalid_id", "Write the id as 2 to 32 lower-case letters and digits, starting with a letter, such as formdemo, with no hyphen.", "id")
        return value.strip()
    if key == "kind":
        if not isinstance(value, str) or (value.strip() and not KIND_RE.match(value.strip())):
            raise OpError("invalid_kind", "Write the kind as 2 to 24 lower-case letters and hyphens, such as viewer.", "kind")
        return value.strip()
    return _check_text(key, value)


def id_from_name(name: str) -> str:
    made = re.sub(r"[^a-z0-9]", "", name.lower())
    return made[:32] if ID_RE.match(made[:32]) else ""


def _item(raw) -> dict:
    if not isinstance(raw, dict):
        raise OpError("bad_request", "Give each item as an object with a title and, if you like, a detail and a state.", "items")
    title = _check_text("title", raw.get("title", "") or "")
    detail = _check_text("detail", raw.get("detail", "") or "")
    evidence = _check_text("evidence", raw.get("evidence", "") or "")
    state = raw.get("state", "todo") or "todo"
    if state not in STATES:
        raise OpError("bad_request", f"An item's state is one of {', '.join(STATES)}.", "state")
    number = raw.get("round", 1)
    if not isinstance(number, int) or isinstance(number, bool) or not 1 <= number <= ROUND_MAX:
        raise OpError("bad_request", f"An item's round is a whole number from 1 to {ROUND_MAX}.", "round")
    return {"title": title, "detail": detail, "state": state, "round": number, "evidence": evidence}


def _load(idea: str) -> tuple[Path, dict]:
    place = folder(idea)
    data = _read(place)
    if data is None:
        raise OpError("not_found", f"The brief of the idea {idea} cannot be read: start a new idea.", "idea")
    return place, data


def _save(place: Path, data: dict, what: str) -> dict:
    data["revision"] = (data.get("revision") if isinstance(data.get("revision"), int) else 0) + 1
    data["updated_at"] = _now()
    _write(place, data)
    view = _shape(data)
    _changed(view, what)
    return view


def start(words: str = "", project: str | None = None) -> dict:
    text = _check_text("words", words or "")
    if project is not None and (not isinstance(project, str) or not PROJECT_RE.match(project)):
        raise OpError("not_found", f"No project has the id {project!r}.", "project")
    with _lock:
        rows = _all()
        if project is not None:
            held = _tied(rows, project)
            if held is not None:
                return held
        if len(rows) >= IDEAS_MAX:
            raise OpError("bad_request", f"FormAnything keeps at most {IDEAS_MAX} ideas: remove an old idea's folder from the data folder's {FOLDER} folder first.")
        while True:
            idea = "i" + secrets.token_hex(5)
            if not (_root() / idea).exists():
                break
        stamp = _now()
        data = {"format": FORMAT, "format_version": 1, "idea": idea, "words": text, "name": "", "id": "", "kind": "", "summary": "", "instead_of": "", "who_for": "", "items": [], "rules": "", "state": "draft", "project": project, "revision": 0, "created_at": stamp}
        return _save(_root() / idea, data, "started")


def read(idea: str) -> dict:
    with _lock:
        return _shape(_load(idea)[1])


def listing() -> list[dict]:
    with _lock:
        rows = _all()
    rows.sort(key=lambda r: str(r.get("updated_at") or ""), reverse=True)
    return rows


def _draft(data: dict, idea: str) -> None:
    if data.get("state") == "settled":
        raise OpError("bad_request", f"The brief of {idea} is settled: the person reopens it in Ideas or in the project's Brief before it changes.", "idea")


def write(idea: str, fields: dict, items=None) -> dict:
    if not isinstance(fields, dict):
        raise OpError("bad_request", "Give the fields as one object, such as {\"name\": \"FormDemo\"}.", "fields")
    unknown = [k for k in fields if k not in FIELDS]
    if unknown:
        raise OpError("bad_request", f"A brief has no field {unknown[0]!r}: the fields are {', '.join(FIELDS)} and items.", unknown[0])
    clean = {key: _check(key, value) for key, value in fields.items()}
    new_items = None
    if items is not None:
        if not isinstance(items, list) or len(items) > ITEMS_MAX:
            raise OpError("bad_request", f"Give items as a list of at most {ITEMS_MAX}.", "items")
        new_items = [_item(i) for i in items]
    with _lock:
        place, data = _load(idea)
        _draft(data, idea)
        if "name" in clean and "id" not in clean and clean["name"] and (not data.get("id") or data.get("id") == id_from_name(data.get("name") or "")):
            clean["id"] = id_from_name(clean["name"])
        data.update(clean)
        if new_items is not None:
            data["items"] = new_items
        return _save(place, data, "fields")


def item(idea: str, action: str, index: int | None = None, title=None, detail=None, state=None, to: int | None = None, evidence=None, round=None) -> dict:
    with _lock:
        place, data = _load(idea)
        rows = _clean_items(data.get("items"))
        if action != "state":
            _draft(data, idea)
        if action == "add":
            if len(rows) >= ITEMS_MAX:
                raise OpError("bad_request", f"A brief keeps at most {ITEMS_MAX} items: join or remove some first.", "items")
            if state is not None and state not in ADD_STATES:
                raise OpError("bad_request", "A new item starts todo, or proposed when the person has not agreed to it yet.", "state")
            current_round = _round_of(data.get("round"))
            made = _item({"title": title or "", "detail": detail or "", "state": state or "todo", "evidence": evidence or "", "round": (current_round + 1 if state == "proposed" else current_round) if round is None else round})
            at = len(rows) if index is None else max(0, min(index, len(rows)))
            rows.insert(at, made)
        else:
            if not isinstance(index, int) or not 0 <= index < len(rows):
                raise OpError("bad_request", f"index is the place of an item, from 0 to {len(rows) - 1}." if rows else "The brief has no items yet: add one first.", "index")
            if action == "edit":
                current = rows[index]
                rows[index] = _item({"title": current["title"] if title is None else title, "detail": current["detail"] if detail is None else detail, "state": current["state"] if state is None else state, "evidence": current["evidence"] if evidence is None else evidence, "round": current["round"] if round is None else round})
            elif action == "state":
                if state not in STATES:
                    raise OpError("bad_request", f"state is one of {', '.join(STATES)}.", "state")
                rows[index]["state"] = state
            elif action == "remove":
                rows.pop(index)
            elif action == "move":
                if not isinstance(to, int) or not 0 <= to < len(rows):
                    raise OpError("bad_request", f"to is the new place, from 0 to {len(rows) - 1}.", "to")
                rows.insert(to, rows.pop(index))
            else:
                raise OpError("bad_request", "action is add, edit, state, move or remove.", "action")
        data["items"] = rows
        return _save(place, data, "items")


def settle(idea: str) -> dict:
    with _lock:
        place, data = _load(idea)
        view = _shape(data)
        if view["missing"]:
            raise OpError("bad_request", "The brief still needs " + ", ".join(view["missing"]) + " before it is settled.", "idea")
        if not view["project"]:
            summary_rule.check(view["summary"])
        data["state"] = "settled"
        return _save(place, data, "settled")


def reopen(idea: str) -> dict:
    with _lock:
        place, data = _load(idea)
        data["state"] = "draft"
        return _save(place, data, "reopened")


def tie(idea: str, project: str) -> dict:
    if not isinstance(project, str) or not PROJECT_RE.match(project):
        raise OpError("not_found", f"No project has the id {project!r}.", "project")
    with _lock:
        for row in _all():
            if row["project"] == project and row["idea"] != idea:
                raise OpError("id_taken", f"The project {project} already has a brief (idea {row['idea']}).", "project")
        place, data = _load(idea)
        data["project"] = project
        return _save(place, data, "tied")


def _of_project(project_id: str) -> tuple[Path, dict] | None:
    if not isinstance(project_id, str) or not PROJECT_RE.match(project_id):
        return None
    row = _tied(_all(), project_id)
    if row is None:
        return None
    place = _root() / row["idea"]
    data = _read(place)
    return None if data is None else (place, data)


def read_brief(project_id: str) -> dict | None:
    with _lock:
        found = _of_project(project_id)
        return _shape(found[1]) if found else None


def set_item_state(project_id: str, index: int, state: str) -> dict:
    if state not in STATES:
        raise OpError("bad_request", f"state is one of {', '.join(STATES)}.", "state")
    with _lock:
        found = _of_project(project_id)
        if found is None:
            raise OpError("not_found", f"The project {project_id} has no brief yet: write one in Brief.", "id")
        rows = _clean_items(found[1].get("items"))
        if 0 <= index < len(rows) and rows[index]["state"] == "proposed":
            raise OpError("bad_request", f"Item {index + 1} is only proposed: accept it in Brief before it is built or ticked.", "item")
        return item(found[1]["idea"], "state", index=index, state=state)


def _settled_of(project_id: str) -> tuple[Path, dict]:
    found = _of_project(project_id)
    if found is None:
        raise OpError("not_found", f"The project {project_id} has no brief yet: the person writes one in Brief.", "project")
    if found[1].get("state") != "settled":
        raise OpError("bad_request", f"The brief of {project_id} is not settled: proposals wait until the person settles it in Brief.", "project")
    return found


def propose(project_id: str, items, notes: str = "") -> dict:
    if not isinstance(items, list) or len(items) > PROPOSE_MAX:
        raise OpError("bad_request", f"Give items as a list of at most {PROPOSE_MAX}, each {{\"title\": ..., \"detail\": ...}}.", "items")
    said = _check_text("notes", notes or "")
    for raw in items:
        if isinstance(raw, dict) and (set(raw) - {"title", "detail"}):
            raise OpError("bad_request", "A proposed item has only a title and a detail: the round and the state are FormAnything's.", "items")
    with _lock:
        place, data = _settled_of(project_id)
        current = _round_of(data.get("round"))
        made = [_item({**r, "state": "proposed", "round": min(current + 1, ROUND_MAX)} if isinstance(r, dict) else r) for r in items]
        if any(not m["title"] for m in made):
            raise OpError("bad_request", "Every proposed item needs a title: what a person must be able to do, in a few words.", "items")
        if not made and not said:
            raise OpError("bad_request", "Give at least one proposed item or the review's notes.", "items")
        rows = _clean_items(data.get("items"))
        if len(rows) + len(made) > ITEMS_MAX:
            raise OpError("bad_request", f"A brief keeps at most {ITEMS_MAX} items and has {len(rows)}: propose at most {ITEMS_MAX - len(rows)}, the ones that matter most.", "items")
        data["items"] = rows + made
        if said:
            data["reviews"] = (_clean_reviews(data.get("reviews")) + [{"round": current, "when": _now(), "notes": said}])[-REVIEWS_MAX:]
        return _save(place, data, "proposed")


def _at(rows: list[dict], index) -> dict:
    if not isinstance(index, int) or not 0 <= index < len(rows):
        raise OpError("bad_request", f"index is the place of an item, from 0 to {len(rows) - 1}." if rows else "The brief has no items yet.", "index")
    return rows[index]


def accept(idea: str, index: int) -> dict:
    with _lock:
        place, data = _load(idea)
        rows = _clean_items(data.get("items"))
        row = _at(rows, index)
        if row["state"] != "proposed":
            raise OpError("bad_request", f"Item {index + 1} is not proposed: it is already in the brief.", "index")
        row["state"] = "todo"
        data["items"] = rows
        return _save(place, data, "accepted")


def drop(idea: str, index: int) -> dict:
    with _lock:
        place, data = _load(idea)
        rows = _clean_items(data.get("items"))
        if _at(rows, index)["state"] != "proposed":
            raise OpError("bad_request", f"Item {index + 1} is not proposed: only a proposed item is dropped here. Reopen the brief to remove an accepted one.", "index")
        rows.pop(index)
        data["items"] = rows
        return _save(place, data, "dropped")


def order(idea: str, index: int, to: int) -> dict:
    with _lock:
        place, data = _load(idea)
        rows = _clean_items(data.get("items"))
        _at(rows, index)
        if not isinstance(to, int) or not 0 <= to < len(rows):
            raise OpError("bad_request", f"to is the new place, from 0 to {len(rows) - 1}.", "to")
        rows.insert(to, rows.pop(index))
        data["items"] = rows
        return _save(place, data, "ordered")


def round_start(idea: str) -> dict:
    with _lock:
        place, data = _load(idea)
        view = _shape(data)
        if not view["rounds"]["can_start"]:
            raise OpError("bad_request", view["rounds"]["blocked"], "idea")
        data["round"] = view["round"] + 1
        return _save(place, data, "round")


def tick_found(idea: str) -> dict:
    with _lock:
        place, data = _load(idea)
        rows = _clean_items(data.get("items"))
        ticked = [n for n, r in enumerate(rows) if r["evidence"].strip() and r["state"] not in ("done", "proposed")]
        if not ticked:
            raise OpError("bad_request", "No item has evidence that is not ticked already: there is nothing to tick.", "idea")
        for n in ticked:
            rows[n]["state"] = "done"
        data["items"] = rows
        return {"brief": _save(place, data, "found"), "ticked": ticked}
