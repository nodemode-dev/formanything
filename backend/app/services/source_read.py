import fnmatch
import os
import re
import stat
from pathlib import Path

from app.services import project_files, sources
from app.services.errors import OpError

SKIPPED = frozenset({".git", "node_modules", "venv", ".venv", "target", "__pycache__"})
LIST_LIMIT = 2000
LIST_MAX = 20000
LINES = 400
LINES_MAX = 2000
SEARCH_LIMIT = 60
SEARCH_MAX = 500
CONTEXT_MAX = 5
QUERY_MAX = 200
LINE_SHOWN = 300
FILE_MAX = 1024 * 1024
SNIFF = 8192


def _matches(rel: str, pattern: str | None) -> bool:
    if not pattern:
        return True
    return fnmatch.fnmatchcase(rel, pattern) or fnmatch.fnmatchcase(rel.rsplit("/", 1)[-1], pattern)


def _under(folder: Path, under: str | None) -> tuple[Path, str]:
    if not under or under.strip() in ("", ".", "/"):
        return folder, ""
    start, clean = project_files.inside(folder, under)
    if not start.is_dir():
        raise OpError("not_found", f"{clean} is not a folder of this source", "under")
    return start, clean


def _walk(folder: Path, start: Path):
    base = folder.resolve()
    for current, dirs, names in os.walk(start, followlinks=False):
        here = Path(current)
        dirs[:] = sorted(d for d in dirs if d not in SKIPPED and not (here / d).is_symlink())
        for name in sorted(names):
            full = here / name
            try:
                info = full.lstat()
            except OSError:
                continue
            if stat.S_ISREG(info.st_mode):
                yield full.relative_to(base).as_posix(), full, info.st_size


def files(app: str, under: str | None = None, glob: str | None = None, limit: int | None = None) -> dict:
    key, entry, folder = sources.find(app)
    start, clean = _under(folder, under)
    cap = limit or LIST_LIMIT
    rows, total = [], 0
    for rel, _full, size in _walk(folder, start):
        if not _matches(rel, glob):
            continue
        total += 1
        if len(rows) < cap:
            rows.append({"path": rel, "size": size})
    return {"app": key, "tag": entry.get("tag"), "under": clean, "glob": glob or "", "total": total, "truncated": total > len(rows), "files": rows}


def read(app: str, path: str, start: int | None = None, lines: int | None = None) -> dict:
    key, entry, folder = sources.find(app)
    found = project_files.read_text(folder, path)
    text = found["text"]
    every = text.splitlines()
    first = max(1, start or 1)
    count = min(lines or LINES, LINES_MAX)
    chosen = every[first - 1 : first - 1 + count]
    last = first + len(chosen) - 1 if chosen else first - 1
    return {
        "app": key,
        "tag": entry.get("tag"),
        "path": found["path"],
        "start": first,
        "end": last,
        "total_lines": len(every),
        "more": last < len(every),
        "file_truncated": bool(found.get("truncated")),
        "text": "\n".join(chosen),
    }


def _text_of(full: Path, size: int) -> str | None:
    if size > FILE_MAX:
        return None
    try:
        fd = os.open(full, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    except OSError:
        return None
    with os.fdopen(fd, "rb") as handle:
        raw = handle.read(FILE_MAX)
    if b"\x00" in raw[:SNIFF]:
        return None
    return raw.decode("utf-8", "replace")


def _pattern(query: str, regex: bool, case: bool) -> re.Pattern:
    if not isinstance(query, str) or not query.strip():
        raise OpError("bad_request", "query names what to find", "query")
    if len(query) > QUERY_MAX:
        raise OpError("bad_request", f"query is at most {QUERY_MAX} characters", "query")
    flags = 0 if case else re.IGNORECASE
    try:
        return re.compile(query if regex else re.escape(query), flags)
    except re.error as exc:
        raise OpError("bad_request", f"query is not a regular expression Python reads: {exc}", "query") from exc


def _shown(line: str) -> str:
    return line.rstrip().expandtabs(4)[:LINE_SHOWN]


def _scan(folder: Path, start: Path, pattern: re.Pattern, glob: str | None, room: int, context: int):
    searched, found, count, full_stop = 0, [], 0, False
    for rel, full, size in _walk(folder, start):
        if not _matches(rel, glob):
            continue
        text = _text_of(full, size)
        if text is None:
            continue
        searched += 1
        lines = text.splitlines()
        hits = []
        for index, line in enumerate(lines):
            if not pattern.search(line):
                continue
            if count + len(hits) >= room:
                full_stop = True
                break
            hit = {"line": index + 1, "text": line.strip()[:LINE_SHOWN]}
            if context:
                hit["before"] = [{"line": n + 1, "text": _shown(lines[n])} for n in range(max(0, index - context), index)]
                hit["after"] = [{"line": n + 1, "text": _shown(lines[n])} for n in range(index + 1, min(len(lines), index + 1 + context))]
                hit["shown"] = _shown(line)
            hits.append(hit)
        if hits:
            found.append((rel, hits))
            count += len(hits)
        if full_stop:
            break
    return searched, found, full_stop


def search(app: str, query: str, glob: str | None = None, regex: bool = False, case: bool = False, limit: int | None = None, under: str | None = None, context: int | None = None) -> dict:
    key, entry, folder = sources.find(app)
    start, clean = _under(folder, under)
    pattern = _pattern(query, regex, case)
    cap = min(limit or SEARCH_LIMIT, SEARCH_MAX)
    room = min(context or 0, CONTEXT_MAX)
    searched, found, truncated = _scan(folder, start, pattern, glob, cap, room)
    matches = [{"path": rel, **hit} for rel, hits in found for hit in hits]
    files = [{"path": rel, "matches": hits} for rel, hits in found]
    return {"app": key, "tag": entry.get("tag"), "commit": entry.get("commit"), "under": clean, "query": query, "regex": regex, "case": case, "context": room, "files_searched": searched, "truncated": truncated, "matches": matches, "files": files}


def search_all(query: str, apps: str | None = None, glob: str | None = None, regex: bool = False, case: bool = False, limit: int | None = None, context: int | None = None) -> dict:
    pattern = _pattern(query, regex, case)
    wanted = [a.strip().lower() for a in (apps or "").split(",") if a.strip()]
    held = [s for s in sources.listing()["sources"] if s["present"]]
    if wanted:
        chosen = []
        for name in wanted:
            key, _entry, _folder = sources.find(name)
            chosen.extend(s for s in held if s["app"] == key and s not in chosen)
        held = chosen
    cap = min(limit or SEARCH_LIMIT, SEARCH_MAX)
    room = min(context or 0, CONTEXT_MAX)
    files, searched, truncated, count = [], 0, False, 0
    for place, source in enumerate(held):
        folder = Path(source["path"])
        seen, found, stopped = _scan(folder, folder, pattern, glob, cap - count, room)
        searched += seen
        for rel, hits in found:
            files.append({"app": source["app"], "tag": source.get("tag"), "commit": source.get("commit"), "path": rel, "matches": hits})
            count += len(hits)
        if stopped or count >= cap:
            truncated = stopped or place < len(held) - 1
            break
    return {
        "query": query,
        "regex": regex,
        "case": case,
        "context": room,
        "sources": [{"app": s["app"], "name": s.get("name"), "tag": s.get("tag"), "commit": s.get("commit")} for s in held],
        "files_searched": searched,
        "match_count": count,
        "truncated": truncated,
        "files": files,
    }
