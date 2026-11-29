import json
import re
from pathlib import Path

from app.services import paths, projects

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


def _files(root: Path, pattern: str) -> list[Path]:
    found = []
    for path in sorted(root.glob(pattern)):
        rel = path.relative_to(root).parts
        if path.is_file() and not SKIP.intersection(rel):
            found.append(path)
    return found


def _text(path: Path) -> str:
    try:
        with path.open("rb") as handle:
            return handle.read(READ_CAP).decode("utf-8", "replace")
    except OSError:
        return ""


def _present(root: Path, probe: dict) -> bool:
    texts = [_text(p) for pattern in probe.get("look") or [] for p in _files(root, pattern)]
    for marker in probe.get("present") or []:
        rx = re.compile(marker, re.MULTILINE)
        if not any(rx.search(t) for t in texts):
            return False
    for marker in probe.get("absent") or []:
        rx = re.compile(marker, re.MULTILINE)
        if any(rx.search(t) for t in texts):
            return False
    return True


def missing_in(root: Path) -> list[dict]:
    out = []
    for fix in _list():
        probe = fix.get("probe")
        if not isinstance(probe, dict):
            continue
        try:
            if _present(root, probe):
                continue
        except re.error:
            continue
        out.append({k: fix.get(k) for k in ("id", "since", "title", "sees", "files", "how")})
    return out


def missing(project_id: str) -> list[dict]:
    return missing_in(projects.folder(project_id))
