import os
import re
import threading
from datetime import date
from pathlib import Path

from app.services import project_files, projects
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
    out["checks"] = cross(out["spec"]["text"] or "", out["sources"], others)
    return out


def _ordered(ids: set[str]) -> list[str]:
    return sorted(ids, key=lambda s: int(s[1:]))


def cross(spec_text: str, sources: list[dict], others: list[str] | None = None) -> dict:
    cited: set[str] = set()
    for text in others or []:
        for mark in TAG.findall(text):
            cited.update(SOURCE.findall(mark))
    unsourced = []
    fenced = False
    for number, line in enumerate(spec_text.splitlines(), 1):
        if line.strip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        marks = TAG.findall(line)
        for mark in marks:
            cited.update(SOURCE.findall(mark))
        if line.startswith("- ") and not marks:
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


def _split(text: str) -> tuple[list[str], list[dict]]:
    lines = text.splitlines()
    parts: list[dict] = []
    fenced = False
    for number, line in enumerate(lines):
        if line.strip().startswith("```"):
            fenced = not fenced
            continue
        found = None if fenced else HEADING.match(line)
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
