import json
import os
import re
from pathlib import Path

from app.services import build_steps, paths, projects

LIST = "fixes.json"
FORMAT = "form-app-kit-fixes"
READ_CAP = 2 * 1024 * 1024
SKIP = {"node_modules", "venv", ".venv", "dist", "target", "__pycache__", ".git", "dist-engine", "build"}


def _list() -> list[dict]:
    try:
        data = json.loads((paths.kit_dir() / LIST).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        return []
    return [f for f in data.get("fixes") or [] if isinstance(f, dict) and isinstance(f.get("id"), str)]


def _pattern(glob: str) -> re.Pattern:
    out = ""
    i = 0
    while i < len(glob):
        if glob.startswith("**/", i):
            out += "(?:.*/)?"
            i += 3
        elif glob[i] == "*":
            out += "[^/]*"
            i += 1
        else:
            out += re.escape(glob[i])
            i += 1
    return re.compile(out + r"\Z")


def _all(root: Path) -> list[str]:
    found = []
    for top, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not d.startswith("."))
        base = Path(top).relative_to(root).as_posix()
        found += [n if base == "." else f"{base}/{n}" for n in sorted(names)]
    return found


def _files(root: Path, pattern: str, every: list[str] | None = None) -> list[Path]:
    rx = _pattern(pattern)
    return [root / rel for rel in (every if every is not None else _all(root)) if rx.match(rel)]


def _text(path: Path) -> str:
    try:
        with path.open("rb") as handle:
            return handle.read(READ_CAP).decode("utf-8", "replace")
    except OSError:
        return ""


def _present(root: Path, probe: dict, every: list[str]) -> bool:
    texts = [_text(p) for pattern in probe.get("look") or [] for p in _files(root, pattern, every)]
    for marker in probe.get("present") or []:
        rx = re.compile(marker, re.MULTILINE)
        if not any(rx.search(t) for t in texts):
            return False
    for marker in probe.get("absent") or []:
        rx = re.compile(marker, re.MULTILINE)
        if any(rx.search(t) for t in texts):
            return False
    return True


def _recorded(root: Path, every: list[str]) -> str:
    return "\n".join(_text(p) for p in _files(root, "**/HASHOUT_LOG.md", every))


def _words(value) -> str:
    if isinstance(value, list):
        return " ".join(str(v) for v in value)
    return str(value or "")


def missing_in(root: Path) -> list[dict]:
    out = []
    logs = None
    fixes = _list()
    every = _all(root) if fixes else []
    other = build_steps.stack(root) != "python"
    for fix in fixes:
        probe = fix.get("probe")
        if not isinstance(probe, dict) or (other and any(str(p).startswith("backend/") for p in probe.get("look") or [])):
            continue
        try:
            when = probe.get("when")
            if isinstance(when, dict) and not _present(root, when, every):
                continue
            if _present(root, probe, every):
                continue
        except re.error:
            continue
        if logs is None:
            logs = _recorded(root, every)
        if re.search(r"\bkit fix " + re.escape(fix["id"]) + r"\b", logs, re.IGNORECASE):
            continue
        files = fix.get("files")
        out.append({
            "id": fix["id"],
            "since": str(fix.get("since") or ""),
            "title": _words(fix.get("title")),
            "sees": _words(fix.get("sees")),
            "files": [str(f) for f in files] if isinstance(files, list) else [],
            "how": _words(fix.get("how")),
        })
    return out


def missing(project_id: str) -> list[dict]:
    return missing_in(projects.folder(project_id))
