import hashlib
import json
import os
import re
import threading
import time
from datetime import date
from pathlib import Path

from app.services import licences, project_files, projects, sources
from app.services.bus import bus
from app.services.errors import OpError

TEMPLATES = Path(__file__).resolve().parents[1] / "templates" / "spec"
FILES = ("SPEC.md", "PROVENANCE.md")
FOLDER = "spec"
ENTRY = re.compile(r"^(\d+)\. \*\*\[S(\d+)\]\*\* (.*)$")
TAG = re.compile(r"\[([^\[\]]*(?:S\d+|our own design)[^\[\]]*)\]")
SOURCE = re.compile(r"\bS\d+\b")
UNSOURCED_SHOWN = 50
READ_ON = re.compile(r"\bRead (\d{1,2} [A-Z][a-z]+ \d{4})\b")
DAY = re.compile(r"^(\d{4})-(\d{2})-(\d{2})\Z")
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
LIMITS = {"address": 600, "kind": 120, "title": 200, "established": 2000, "used_for": 400}
HEADING = re.compile(r"^## (.+?)\s*$")
FENCE = re.compile(r"^\s*`{3,}[^`]*$")
BORROWED = re.compile(r"^- \*\*\[B(\d+)\]\*\* (.*)$")
BORROWED_REPO = re.compile(r"\(`([^`]+)`\)")
BORROWED_PATH = re.compile(r" · `([^`]+)` · ")
BORROWED_COMMIT = re.compile(r" at ([0-9a-f]{7,40})\b")
BORROWED_LICENCE = re.compile(r" · ([A-Za-z0-9.+-]+)\. Taken ")
CODE_SPAN = re.compile(r"`[^`]*`")
PLACEHOLDER = re.compile(r"^(?:[-*] )?\(.*\)(?:\s*\[[^\]]*\])?$")
ROW = "apps/products-row.json"
SECTIONS = (
    {"key": "goal", "title": "Goal", "file": "SPEC.md"},
    {"key": "non_goals", "title": "Non-goals", "file": "SPEC.md"},
    {"key": "audience", "title": "Who it is for", "file": "SPEC.md"},
    {"key": "instead_of", "title": "Instead of", "file": ROW},
    {"key": "features", "title": "Features", "file": "SPEC.md"},
    {"key": "open_questions", "title": "Open questions", "file": "SPEC.md"},
    {"key": "statement", "title": "Clean-room statement", "file": "PROVENANCE.md", "fallback": True},
    {"key": "sources", "title": "Sources", "file": "PROVENANCE.md"},
    {"key": "borrowed", "title": "Borrowed parts", "file": "PROVENANCE.md"},
)
SECTION = {m["key"]: m for m in SECTIONS}
PAPER_TITLES = frozenset(m["title"].lower() for m in SECTIONS if m["file"] != ROW)
PROSE = ("Goal", "Non-goals", "Who it is for", "Open questions")
SECTION_MAX = 60000
ALT_MAX = 60
JOURNAL_MAX = 100
_journal: dict[str, list[dict]] = {}
NUMBERED = re.compile(r"^\d+(?:\.\d+)*\.?\s+")
_locks: dict[str, threading.Lock] = {}
_guard = threading.Lock()


def _lock(pid: str) -> threading.Lock:
    with _guard:
        return _locks.setdefault(pid, threading.Lock())


def _spoken(day: date) -> str:
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def _template(name: str) -> str:
    try:
        return (TEMPLATES / name).read_text(encoding="utf-8")
    except OSError as exc:
        raise OpError("kit_missing", f"the spec template {name} is not here: {TEMPLATES}") from exc


def _folder(root: Path) -> Path:
    where = root / FOLDER
    if where.is_symlink():
        raise OpError("symbolic_link", "the project's spec folder is a symbolic link, which is not followed", "id")
    if where.exists() and not where.is_dir():
        raise OpError("path_taken", "the project has a file named spec where the spec folder belongs", "id")
    return where


def _write_new(path: Path, text: str) -> bool:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags, 0o644)
    except FileExistsError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return True


def init(pid: str) -> dict:
    row = projects.find(pid)
    root = projects.folder(pid)
    created, kept = [], []
    with _lock(pid):
        where = _folder(root)
        where.mkdir(exist_ok=True)
        for name in FILES:
            rel = f"{FOLDER}/{name}"
            target = where / name
            if target.is_symlink() or target.exists():
                kept.append(rel)
                continue
            text = _template(name).replace("{{name}}", row.get("name") or pid).replace("{{id}}", pid).replace("{{version}}", row.get("version") or "0.1.0").replace("{{date}}", _spoken(date.today()))
            (created if _write_new(target, text) else kept).append(rel)
    if created:
        bus.emit("spec.changed", {"id": pid, "files": created})
    return {"id": pid, "folder": str(root / FOLDER), "created": created, "kept": kept}


def entries(text: str) -> list[dict]:
    out = []
    for line in text.splitlines():
        found = ENTRY.match(line.strip())
        if not found:
            continue
        body = found.group(3)
        read_on = READ_ON.search(body)
        _before, sep, established = body.partition("Established: ")
        out.append({"number": int(found.group(1)), "source": f"S{found.group(2)}", "read": read_on.group(1) if read_on else None, "established": established.strip() if sep else None, "text": body})
    return out


def read(pid: str) -> dict:
    root = projects.folder(pid)
    out: dict = {"id": pid, "folder": str(root / FOLDER)}
    for name in FILES:
        key = name.split(".")[0].lower()
        target = root / FOLDER / name
        if not target.exists() and not target.is_symlink():
            out[key] = {"path": f"{FOLDER}/{name}", "exists": False, "text": None}
            continue
        found = project_files.read_text(root, f"{FOLDER}/{name}")
        out[key] = {"path": found["path"], "exists": True, "text": found["text"], "truncated": bool(found.get("truncated"))}
    text = out["provenance"]["text"]
    out["sources"] = entries(text) if text else []
    others = []
    where = root / FOLDER
    if where.is_dir() and not where.is_symlink():
        for page in sorted(where.glob("*.md")):
            if page.name in FILES or page.is_symlink() or not page.is_file():
                continue
            try:
                others.append(project_files.read_text(root, f"{FOLDER}/{page.name}")["text"])
            except OpError:
                continue
    spec_text = out["spec"]["text"] or ""
    out["checks"] = cross(spec_text, out["sources"], others, _prose_lines(spec_text))
    out["borrowed"] = borrowed(text)
    out["sections"] = sections(root)
    out["others"] = _others(out)
    out["undo"] = journal(pid)
    out["checklist"] = checklist(root, projects.find(pid).get("licence"), out)
    return out


def _item(key: str, label: str, state: str, detail: str, section: str | None, registry: bool) -> dict:
    return {"key": key, "label": label, "state": state, "detail": detail, "section": section, "registry": registry}


def _notice(root: Path) -> str:
    try:
        return project_files.read_text(root, "NOTICE.md")["text"].lower()
    except OpError:
        return ""


def _borrowed_item(root: Path, licence: str | None, parts: list[dict]) -> dict:
    label = "Every borrowed part has its provenance"
    if not parts:
        return _item("borrowed", label, "done", "No part taken from family code is recorded. Record each one with Add a borrowed part when you take code.", "borrowed", True)
    notice = _notice(root)
    fails, warns = [], []
    for part in parts:
        name = part["part"]
        if not part["repository"] or not part["commit"] or not part["licence"]:
            fails.append(f"{name} lacks its repository, commit or licence")
            continue
        verdict = licences.rights(licence, part["licence"])
        if verdict["verdict"] == licences.READ:
            fails.append(f"{name} is {part['licence']} code, which this {licence} app may only read")
        elif verdict["verdict"] == licences.REVIEW:
            warns.append(f"{name} ({part['licence']}) is for the owners' review")
        repo = part["repository"].split("/")[-1].lower()
        if repo not in notice:
            warns.append(f"NOTICE.md does not credit {part['repository']} for {name}")
    if fails:
        return _item("borrowed", label, "fail", "; ".join(fails + warns) + ".", "borrowed", True)
    if warns:
        return _item("borrowed", label, "warn", "; ".join(warns) + ".", "borrowed", True)
    return _item("borrowed", label, "done", f"{len(parts)} recorded, each with repository, commit and a licence this app may take from.", "borrowed", True)


def checklist(root: Path, licence: str | None, data: dict) -> list[dict]:
    by = {s["key"]: s for s in data.get("sections") or []}
    papers = data["spec"]["exists"] and data["provenance"]["exists"]
    items = []
    alt = by.get("instead_of") or {}
    if not alt.get("file_exists"):
        items.append(_item("instead_of", "The instead-of line", "fail", f"The project has no readable {ROW}, where the registry reads it as alt_of.", "instead_of", True))
    elif not alt.get("present"):
        items.append(_item("instead_of", "The instead-of line", "todo", "Say what the app stands in for, in at most 60 characters, or save it empty when it stands in for nothing.", "instead_of", True))
    else:
        items.append(_item("instead_of", "The instead-of line", "done", f"Instead of {alt['text']}." if alt["text"] else "Saved empty: the app stands in for nothing.", "instead_of", True))
    statement = by.get("statement") or {}
    words = (statement.get("text") or "").lower()
    if not papers or not statement.get("present") or statement.get("placeholder"):
        items.append(_item("statement", "The clean-room statement", "todo", "Write how the app was specified and that nothing of another product was used.", "statement", True))
    elif not ("clean room" in words or "clean-room" in words) or not all(w in words for w in ("code", "binary", "data")):
        items.append(_item("statement", "The clean-room statement", "warn", "Say that the app was specified clean room and that no other product's source code, binary, help text, artwork or data was used.", "statement", True))
    else:
        items.append(_item("statement", "The clean-room statement", "done", "Written.", "statement", True))
    items.append(_borrowed_item(root, licence, data.get("borrowed") or []) if papers else _item("borrowed", "Every borrowed part has its provenance", "todo", "Start the spec first.", "borrowed", True))
    checks = data.get("checks") or {}
    count = len(data.get("sources") or [])
    if not papers:
        items.append(_item("sources", "Every cited source is listed", "todo", "Start the spec first.", "sources", True))
    elif checks.get("missing"):
        items.append(_item("sources", "Every cited source is listed", "fail", f"Cited in spec/ but not in Sources: {', '.join(checks['missing'])}.", "sources", True))
    elif not count:
        items.append(_item("sources", "Every cited source is listed", "todo", "No public source is listed yet. Add each page you read with Add a source.", "sources", True))
    elif checks.get("unused"):
        items.append(_item("sources", "Every cited source is listed", "warn", f"{count} listed; not cited anywhere: {', '.join(checks['unused'])}.", "sources", True))
    else:
        items.append(_item("sources", "Every cited source is listed", "done", f"{count} listed, each cited.", "sources", True))
    for key, label in (("goal", "The goal"), ("non_goals", "The non-goals"), ("audience", "Who it is for")):
        sec = by.get(key) or {}
        done = sec.get("present") and not sec.get("placeholder")
        items.append(_item(key, label, "done" if done else "todo", "Written." if done else "Still the template's hint.", key, False))
    feats = by.get("features") or {}
    hints = sum(1 for line in (feats.get("text") or "").splitlines() if PLACEHOLDER.match(line.strip()))
    unsourced = checks.get("unsourced_count") or 0
    older = [o["title"] for o in data.get("others") or [] if o["file"] == "SPEC.md"]
    if not feats.get("present") and older:
        items.append(_item("features", "The features", "warn", f"SPEC.md keeps {len(older)} sections from an older template ({', '.join(older[:3])}{', ...' if len(older) > 3 else ''}); move their rules under Features.", "features", False))
    elif not feats.get("present") or feats.get("placeholder"):
        items.append(_item("features", "The features", "todo", "Write each feature as outcomes, one per line, each with its source.", "features", False))
    elif hints:
        items.append(_item("features", "The features", "todo", f"{hints} {'line still holds' if hints == 1 else 'lines still hold'} the template's hint.", "features", False))
    elif unsourced:
        items.append(_item("features", "The features", "warn", f"{unsourced} {'rule has' if unsourced == 1 else 'rules have'} no source tag such as [S1] or [our own design].", "features", False))
    else:
        items.append(_item("features", "The features", "done", "Every rule has its source.", "features", False))
    return items


def _others(data: dict) -> list[dict]:
    out = []
    for name, key in (("SPEC.md", "spec"), ("PROVENANCE.md", "provenance")):
        text = data[key]["text"]
        if not text:
            continue
        known = {m["title"].lower() for m in SECTIONS if m["file"] == name}
        _lines, parts = _split(text)
        out.extend({"file": name, "title": p["title"], "line": p["start"] + 1} for p in parts if _norm(p["title"]) not in known)
    return out


def _prose_lines(text: str) -> set[int]:
    _lines, parts = _split(text)
    prose = {t.lower() for t in PROSE}
    found: set[int] = set()
    for part in parts:
        if _norm(part["title"]) in prose:
            found.update(range(part["start"] + 2, part["end"] + 1))
    return found


def _ordered(ids: set[str]) -> list[str]:
    return sorted(ids, key=lambda s: int(s[1:]))


def cross(spec_text: str, sources: list[dict], others: list[str] | None = None, prose: set[int] | None = None) -> dict:
    cited: set[str] = set()
    for text in others or []:
        outside = re.sub(r"^```.*?^```[^\n]*$", "", text, flags=re.M | re.S)
        for mark in TAG.findall(CODE_SPAN.sub("", outside)):
            cited.update(SOURCE.findall(mark))
    unsourced = []
    skip = prose or set()
    lines = spec_text.splitlines()
    code = _code_lines(lines)
    for number, line in enumerate(lines, 1):
        if number - 1 in code or PLACEHOLDER.match(line.strip()):
            continue
        marks = TAG.findall(CODE_SPAN.sub("", line))
        for mark in marks:
            cited.update(SOURCE.findall(mark))
        if line.startswith("- ") and not marks and number not in skip:
            unsourced.append({"line": number, "text": line[2:].strip()[:200]})
    listed = {s["source"] for s in sources}
    return {
        "cited": _ordered(cited),
        "missing": _ordered(cited - listed),
        "unused": _ordered(listed - cited),
        "unsourced": unsourced[:UNSOURCED_SHOWN],
        "unsourced_count": len(unsourced),
    }


def _line(value, field: str, required: bool) -> str:
    if value is None or (isinstance(value, str) and not value.strip()):
        if required:
            raise OpError("bad_request", f"{field} is required", field)
        return ""
    if not isinstance(value, str):
        raise OpError("bad_request", f"{field} is text", field)
    text = " ".join(value.split())
    if len(text) > LIMITS[field]:
        raise OpError("bad_request", f"{field} is at most {LIMITS[field]} characters", field)
    for ch in text:
        code = ord(ch)
        if code in (0x2013, 0x2014):
            raise OpError("bad_request", f"{field} holds a long dash, which the contract keeps out of every Markdown file (clauses 9.8 and 9.10); use a comma, a colon or a new sentence", field)
        if code >= 0x1F000 or 0x2600 <= code <= 0x27BF:
            raise OpError("bad_request", f"{field} holds an emoji or pictograph, which the contract keeps out of every file (clause 9.9)", field)
    return text


def _day(value) -> date:
    if value in (None, ""):
        return date.today()
    found = DAY.match(str(value))
    if not found:
        raise OpError("bad_request", "read is a date written YYYY-MM-DD", "read")
    try:
        return date(int(found.group(1)), int(found.group(2)), int(found.group(3)))
    except ValueError as exc:
        raise OpError("bad_request", f"read is not a real date: {exc}", "read") from exc


def _code_lines(lines: list[str]) -> set[int]:
    titles = {}
    for number, line in enumerate(lines):
        found = HEADING.match(line)
        if found and _norm(found.group(1)) in PAPER_TITLES:
            titles[number] = _norm(found.group(1))
    ends: set[str] = set()
    while True:
        code: set[int] = set()
        start = None
        for number, line in enumerate(lines):
            if titles.get(number) in ends:
                start = None
            elif FENCE.match(line):
                if start is None:
                    start = number
                else:
                    code.update(range(start, number + 1))
                    start = None
        hidden = set(titles.values()) - {title for number, title in titles.items() if number not in code}
        if not hidden:
            return code
        ends |= hidden


def _split(text: str) -> tuple[list[str], list[dict]]:
    lines = text.splitlines()
    parts: list[dict] = []
    code = _code_lines(lines)
    for number, line in enumerate(lines):
        found = None if number in code else HEADING.match(line)
        if found:
            if parts:
                parts[-1]["end"] = number
            parts.append({"title": found.group(1), "start": number, "end": len(lines)})
    return lines, parts


def _norm(title: str) -> str:
    return NUMBERED.sub("", title).strip().lower()


def _find(parts: list[dict], title: str) -> dict | None:
    wanted = title.lower()
    return next((p for p in parts if _norm(p["title"]) == wanted), None)


def _trim(lines: list[str]) -> list[str]:
    start, end = 0, len(lines)
    while start < end and not lines[start].strip():
        start += 1
    while end > start and not lines[end - 1].strip():
        end -= 1
    return lines[start:end]


def _preamble(lines: list[str], parts: list[dict]) -> tuple[int, int]:
    end = parts[0]["start"] if parts else len(lines)
    start = 1 if lines and lines[0].startswith("# ") else 0
    return start, end


def _body(text: str, title: str, fallback: bool = False) -> str | None:
    lines, parts = _split(text)
    found = _find(parts, title)
    if found:
        return "\n".join(_trim(lines[found["start"] + 1 : found["end"]]))
    if fallback:
        start, end = _preamble(lines, parts)
        return "\n".join(_trim(lines[start:end]))
    return None


def _put(text: str, title: str, body: str, order: list[str], fallback: bool = False) -> str:
    lines, parts = _split(text)
    block = [f"## {title}", ""] + (body.splitlines() if body.strip() else []) + [""]
    found = _find(parts, title)
    if found:
        out = lines[: found["start"]] + block + lines[found["end"] :]
    elif fallback:
        start, end = _preamble(lines, parts)
        out = lines[:start] + [""] + block + lines[end:]
    else:
        later = {t.lower() for t in order[order.index(title) + 1 :]} if title in order else set()
        anchor = next((p for p in parts if _norm(p["title"]) in later), None)
        at = anchor["start"] if anchor else len(lines)
        head = lines[:at]
        while head and not head[-1].strip():
            head.pop()
        out = head + [""] + block + lines[at:]
    return "\n".join(out).rstrip("\n") + "\n"


def _add_line(text: str, title: str, line: str, pattern: re.Pattern) -> str:
    lines, parts = _split(text)
    found = _find(parts, title)
    if not found:
        head = text.rstrip("\n")
        return f"{head}\n\n## {title}\n\n{line}\n"
    body = lines[found["start"] + 1 : found["end"]]
    while body and not body[-1].strip():
        body.pop()
    if body and not pattern.match(body[-1].strip()):
        body.append("")
    body.append(line)
    out = lines[: found["start"] + 1] + body + [""] + lines[found["end"] :]
    return "\n".join(out).rstrip("\n") + "\n"


def _save(target: Path, text: str) -> None:
    if target.is_symlink():
        raise OpError("symbolic_link", f"{target.name} is a symbolic link, which is not followed", "id")
    tmp = target.with_name(f".{target.name}.{os.getpid()}.tmp")
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(tmp, flags, 0o644)
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    os.replace(tmp, target)


def cite(pid: str, address: str, kind: str, established: str, title: str | None = None, read: str | None = None) -> dict:
    address = _line(address, "address", True)
    kind = _line(kind, "kind", True)
    established = _line(established, "established", True).rstrip(".") + "."
    title = _line(title, "title", False).rstrip(".")
    day = _day(read)
    root = projects.folder(pid)
    with _lock(pid):
        where = _folder(root)
        target = where / "PROVENANCE.md"
        if not where.is_dir() or target.is_symlink() or not target.is_file():
            raise OpError("no_spec", f"{pid} has no spec/PROVENANCE.md yet; spec_init makes it", "id")
        current = project_files.read_text(root, f"{FOLDER}/PROVENANCE.md")
        if current.get("truncated"):
            raise OpError("bad_request", "spec/PROVENANCE.md is over 1 MB, so FormAnything does not append to it", "id")
        found = entries(current["text"])
        number = max([e["number"] for e in found] + [int(e["source"][1:]) for e in found] + [0]) + 1
        head = f"{title}. {address}" if title else address
        entry = f"{number}. **[S{number}]** {head} · {kind}. Read {_spoken(day)}. Established: {established}\n"
        _save(target, _add_line(current["text"], "Sources", entry.strip(), ENTRY))
    bus.emit("spec.changed", {"id": pid, "files": [f"{FOLDER}/PROVENANCE.md"], "source": f"S{number}"})
    return {"id": pid, "source": f"S{number}", "entry": entry.strip(), "path": f"{FOLDER}/PROVENANCE.md"}


def _digest(text: str | None) -> str:
    return hashlib.sha256((text if text is not None else "\x00none").encode("utf-8")).hexdigest()[:16]


def _row(root: Path) -> tuple[dict | None, str | None]:
    target = root / ROW
    if not target.exists() and not target.is_symlink():
        return None, None
    try:
        data = json.loads(project_files.read_text(root, ROW)["text"])
    except (OpError, ValueError):
        return None, f"{ROW} could not be read as JSON"
    return (data, None) if isinstance(data, dict) else (None, f"{ROW} is not one JSON object")


def _paper(root: Path, name: str) -> str | None:
    target = root / FOLDER / name
    if not target.exists() and not target.is_symlink():
        return None
    return project_files.read_text(root, f"{FOLDER}/{name}")["text"]


def _current(root: Path, key: str) -> tuple[bool, str | None]:
    meta = SECTION[key]
    if meta["file"] == ROW:
        row, _problem = _row(root)
        if row is None or "alt_of" not in row:
            return row is not None, None
        value = row.get("alt_of")
        return True, value if isinstance(value, str) else ""
    text = _paper(root, meta["file"])
    if text is None:
        return False, None
    return True, _body(text, meta["title"], meta.get("fallback", False))


def sections(root: Path) -> list[dict]:
    out = []
    for meta in SECTIONS:
        exists, body = _current(root, meta["key"])
        path = meta["file"] if meta["file"] == ROW else f"{FOLDER}/{meta['file']}"
        out.append({"key": meta["key"], "title": meta["title"], "path": path, "file_exists": exists, "present": body is not None, "text": body or "", "base": _digest(body), "placeholder": _placeholder(body)})
    return out


def _placeholder(body: str | None) -> bool:
    if body is None:
        return True
    lines = [line.strip() for line in body.splitlines() if line.strip() and not line.strip().startswith("#")]
    if not lines:
        return True
    return all(PLACEHOLDER.match(line) for line in lines)


def _clean_text(value, key: str) -> str:
    if not isinstance(value, str):
        raise OpError("bad_request", "text is text", "text")
    if "\x00" in value:
        raise OpError("bad_request", "text holds a NUL character", "text")
    text = value.replace("\r\n", "\n").replace("\r", "\n")
    limit = ALT_MAX if key == "instead_of" else SECTION_MAX
    if len(text) > limit:
        raise OpError("bad_request", f"text is at most {limit} characters for this section", "text")
    for ch in text:
        code = ord(ch)
        if code in (0x2013, 0x2014):
            raise OpError("bad_request", "text holds a long dash, which the contract keeps out of every Markdown file (clauses 9.8 and 9.10); use a comma, a colon or a new sentence", "text")
        if code >= 0x1F000 or 0x2600 <= code <= 0x27BF:
            raise OpError("bad_request", "text holds an emoji or pictograph, which the contract keeps out of every file (clause 9.9)", "text")
    if key == "instead_of":
        text = " ".join(text.split())
    elif any(HEADING.match(line) or line.startswith("# ") for line in text.splitlines()):
        raise OpError("bad_request", "a section's text cannot hold a heading of level one or two; use ### for its parts", "text")
    elif sum(1 for line in text.splitlines() if FENCE.match(line)) % 2:
        raise OpError("bad_request", "text opens a code block that is never closed, which would take in the sections after it; put a line of three backticks where the code ends", "text")
    return "\n".join(_trim(text.split("\n")))


def _write_row(root: Path, value: str | None) -> None:
    target = root / ROW
    row, problem = _row(root)
    if row is None:
        raise OpError("not_found", problem or f"the project has no {ROW}, where the registry reads the instead-of line", "section")
    out: dict = {}
    for k, v in row.items():
        if k == "alt_of":
            continue
        out[k] = v
        if k == "name" and value is not None:
            out["alt_of"] = value
    if value is not None and "alt_of" not in out:
        out["alt_of"] = value
    _save(target, _row_text(project_files.read_text(root, ROW)["text"], value, out))


ALT_VALUE = re.compile(r'("alt_of"\s*:\s*)"(?:[^"\\\n]|\\.)*"')
ALT_LINE = re.compile(r'\n[ \t]*"alt_of"\s*:\s*"(?:[^"\\\n]|\\.)*"[ \t]*,')
NAME_LINE = re.compile(r'\n([ \t]*)"name"\s*:\s*"(?:[^"\\\n]|\\.)*"[ \t]*,')


def _row_text(text: str, value: str | None, wanted: dict) -> str:
    said = json.dumps(value, ensure_ascii=False) if value is not None else ""
    if value is not None and len(ALT_VALUE.findall(text)) == 1:
        made = ALT_VALUE.sub(lambda m: m.group(1) + said, text)
    elif value is None and len(ALT_LINE.findall(text)) == 1:
        made = ALT_LINE.sub("", text)
    elif value is not None and len(NAME_LINE.findall(text)) == 1 and not ALT_VALUE.search(text):
        made = NAME_LINE.sub(lambda m: f'{m.group(0)}\n{m.group(1)}"alt_of": {said},', text)
    else:
        made = ""
    try:
        if made and json.loads(made) == wanted:
            return made
    except ValueError:
        pass
    return json.dumps(wanted, indent=2, ensure_ascii=False) + "\n"


def _write(root: Path, key: str, text: str | None) -> None:
    meta = SECTION[key]
    if meta["file"] == ROW:
        _write_row(root, text)
        return
    where = _folder(root)
    target = where / meta["file"]
    if not where.is_dir() or target.is_symlink() or not target.is_file():
        raise OpError("no_spec", f"the project has no {FOLDER}/{meta['file']} yet; spec_init makes it", "id")
    current = project_files.read_text(root, f"{FOLDER}/{meta['file']}")
    if current.get("truncated"):
        raise OpError("bad_request", f"{FOLDER}/{meta['file']} is over 1 MB, so FormAnything does not rewrite it", "id")
    order = [m["title"] for m in SECTIONS if m["file"] == meta["file"]]
    _save(target, _put(current["text"], meta["title"], text or "", order, meta.get("fallback", False)))


def checked(section, text) -> str:
    if not isinstance(section, str) or section not in SECTION:
        raise OpError("bad_request", f"section is one of {', '.join(SECTION)}", "section")
    return _clean_text(text, section)


def write(pid: str, section, text, base=None) -> dict:
    if base is not None and not isinstance(base, str):
        raise OpError("bad_request", "base is the text the section's base was read as", "base")
    clean = checked(section, text)
    root = projects.folder(pid)
    with _lock(pid):
        _exists, before = _current(root, section)
        if base is not None and base != _digest(before):
            raise OpError("bad_request", f"the {SECTION[section]['title']} section changed since it was read; read the spec again and redo the change", "base")
        if before is not None and before == clean:
            return {"id": pid, "section": section, "changed": False, "text": clean, "base": _digest(clean), "undo": len(_journal.get(pid, []))}
        _write(root, section, clean)
        entries_ = _journal.setdefault(pid, [])
        entries_.append({"section": section, "before": before, "after": clean, "at": time.time()})
        del entries_[:-JOURNAL_MAX]
        left = len(entries_)
    bus.emit("spec.changed", {"id": pid, "section": section})
    return {"id": pid, "section": section, "changed": True, "text": clean, "base": _digest(clean), "undo": left}


def undo(pid: str) -> dict:
    root = projects.folder(pid)
    with _lock(pid):
        entries_ = _journal.get(pid) or []
        if not entries_:
            raise OpError("not_found", "nothing to undo: no section of this project was changed since the engine started", "id")
        last = entries_[-1]
        _exists, now = _current(root, last["section"])
        if now != last["after"]:
            raise OpError("bad_request", f"the {SECTION[last['section']]['title']} section was changed outside this session's last edit, so that edit is not undone; read the spec again", "id")
        _write(root, last["section"], last["before"])
        entries_.pop()
        left = len(entries_)
    bus.emit("spec.changed", {"id": pid, "section": last["section"], "undone": True})
    return {"id": pid, "section": last["section"], "text": last["before"] or "", "base": _digest(last["before"]), "undo": left}


def journal(pid: str) -> dict:
    entries_ = _journal.get(pid) or []
    last = entries_[-1] if entries_ else None
    return {"count": len(entries_), "section": last["section"] if last else None, "at": last["at"] if last else None}


def borrowed(text: str | None) -> list[dict]:
    out = []
    for line in (text or "").splitlines():
        found = BORROWED.match(line.strip())
        if not found:
            continue
        body = found.group(2)
        repository = BORROWED_REPO.search(body)
        commit = BORROWED_COMMIT.search(body)
        licence = BORROWED_LICENCE.search(body)
        path = BORROWED_PATH.search(body)
        _before, sep, used = body.partition("Used for: ")
        out.append({
            "part": f"B{found.group(1)}",
            "repository": repository.group(1) if repository else None,
            "path": path.group(1) if path else None,
            "commit": commit.group(1) if commit else None,
            "licence": licence.group(1) if licence else None,
            "used_for": used.strip().rstrip(".") if sep else None,
            "text": body,
        })
    return out


def _part_licence(entry: dict, rel: str) -> str | None:
    best, depth = entry.get("licence"), -1
    for part in entry.get("licences") or []:
        where = part.get("path") or ""
        if part.get("licence") and where and (rel == where or rel.startswith(where + "/")) and where.count("/") > depth:
            best, depth = part["licence"], where.count("/")
    return best


def borrow(pid: str, app: str, path: str, used_for: str) -> dict:
    key, entry, folder = sources.find(app)
    target, rel = project_files.inside(folder, path)
    if not target.exists():
        raise OpError("not_found", f"{rel} is not in the pulled source of {key}", "path")
    used = _line(used_for, "used_for", True).rstrip(".")
    project = projects.find(pid)
    licence = _part_licence(entry, rel)
    verdict = licences.rights(project.get("licence"), licence)
    commit = entry.get("commit") or ""
    root = projects.folder(pid)
    with _lock(pid):
        where = _folder(root)
        paper = where / "PROVENANCE.md"
        if not where.is_dir() or paper.is_symlink() or not paper.is_file():
            raise OpError("no_spec", f"{pid} has no spec/PROVENANCE.md yet; spec_init makes it", "id")
        current = project_files.read_text(root, f"{FOLDER}/PROVENANCE.md")
        if current.get("truncated"):
            raise OpError("bad_request", "spec/PROVENANCE.md is over 1 MB, so FormAnything does not append to it", "id")
        number = max([int(b["part"][1:]) for b in borrowed(current["text"])] + [0]) + 1
        at = f"{entry.get('tag')} at {commit[:12]}" if commit else f"{entry.get('tag')}, commit not known"
        line = f"- **[B{number}]** {entry.get('name') or key} (`{entry.get('repository')}`) · `{rel}` · {at} · {licence or 'licence not stated'}. Taken {_spoken(date.today())}. Used for: {used}."
        _save(paper, _add_line(current["text"], "Borrowed parts", line, BORROWED))
    bus.emit("spec.changed", {"id": pid, "files": [f"{FOLDER}/PROVENANCE.md"], "part": f"B{number}"})
    return {"id": pid, "part": f"B{number}", "entry": line, "licence": licence, **verdict, "path": f"{FOLDER}/PROVENANCE.md"}
