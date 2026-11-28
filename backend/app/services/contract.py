import re
import threading

from app.services import paths
from app.services.errors import OpError

TITLE = re.compile(r"^# (.+?), version (\d+)\s*$")
HEAD = re.compile(r"^## (\d+)\. (.+)$")
SUB = re.compile(r"^### (.+)$")
ITEM = re.compile(r"^- \*\*(\d+)\.(\d+)\*\* (MUST|SHOULD), ([a-z ,]+)\. (.*)$")
_lock = threading.Lock()
_cache: dict = {"stamp": None, "data": None}


def _plain(text: str) -> str:
    return text.replace("**", "").replace("`", "").strip()


def parse(source: str) -> dict:
    title, version = "Form App Contract", None
    sections: list[dict] = []
    at: dict | None = None
    group = ""
    last: dict | None = None
    for line in source.splitlines():
        found = TITLE.match(line)
        if found and version is None:
            title, version = found.group(1), int(found.group(2))
            continue
        head = HEAD.match(line)
        if head:
            at = {"number": int(head.group(1)), "title": _plain(head.group(2)), "clauses": []}
            sections.append(at)
            group, last = "", None
            continue
        if line.startswith("## "):
            at, last = None, None
            continue
        sub = SUB.match(line)
        if sub and at is not None:
            group, last = _plain(sub.group(1)), None
            continue
        item = ITEM.match(line)
        if item and at is not None:
            how = item.group(4)
            last = {
                "number": f"{item.group(1)}.{item.group(2)}",
                "section": int(item.group(1)),
                "group": group,
                "level": item.group(3),
                "tool": "tool" in how,
                "review": "review" in how,
                "text": _plain(item.group(5)),
            }
            at["clauses"].append(last)
            continue
        if last is not None and re.match(r"^\s{2,}\S", line):
            last["text"] = f"{last['text']} {_plain(line)}"
        elif not line.strip():
            last = None
    kept = [s for s in sections if s["clauses"]]
    clauses = [c for s in kept for c in s["clauses"]]
    return {
        "title": title,
        "version": version,
        "sections": kept,
        "counts": {
            "sections": len(kept),
            "clauses": len(clauses),
            "must": sum(1 for c in clauses if c["level"] == "MUST"),
            "should": sum(1 for c in clauses if c["level"] == "SHOULD"),
            "tool": sum(1 for c in clauses if c["tool"]),
            "review": sum(1 for c in clauses if c["review"]),
        },
    }


def read() -> dict:
    source = paths.kit_dir() / "CONTRACT.md"
    try:
        info = source.stat()
    except OSError as exc:
        raise OpError("kit_missing", f"The kit's contract is not at {source}: install FormAnything again, or start the engine from a whole copy of the repository.") from exc
    stamp = (info.st_mtime_ns, info.st_size)
    with _lock:
        if _cache["stamp"] != stamp:
            _cache["data"] = parse(source.read_text(encoding="utf-8"))
            _cache["stamp"] = stamp
        return _cache["data"]


def clause(number: str) -> dict:
    for section in read()["sections"]:
        for item in section["clauses"]:
            if item["number"] == number:
                return {**item, "section_title": section["title"]}
    raise OpError("not_found", f"The contract has no clause {number}: give a clause number from kit/CONTRACT.md, such as 7.2.", "clause")
