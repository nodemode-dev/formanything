import os
import time
from pathlib import Path

from app.services import paths

MOST_ENTRIES = 400_000
MOST_SECONDS = 8.0


def _walk(top: Path, budget: dict) -> tuple[int, int]:
    size = 0
    files = 0
    stack = [top]
    while stack:
        if budget["left"] <= 0 or time.monotonic() > budget["until"]:
            budget["partial"] = True
            break
        folder = stack.pop()
        try:
            with os.scandir(folder) as found:
                for entry in found:
                    budget["left"] -= 1
                    try:
                        if entry.is_symlink():
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            stack.append(Path(entry.path))
                        elif entry.is_file(follow_symlinks=False):
                            size += entry.stat(follow_symlinks=False).st_size
                            files += 1
                    except OSError:
                        budget["skipped"] += 1
        except OSError:
            budget["skipped"] += 1
    return size, files


def usage() -> dict:
    home = paths.home()
    started = time.monotonic()
    budget = {"left": MOST_ENTRIES, "until": started + MOST_SECONDS, "partial": False, "skipped": 0}
    parts: list[dict] = []
    loose_bytes = 0
    loose_files = 0
    try:
        children = sorted(os.scandir(home), key=lambda e: e.name)
    except OSError as exc:
        return {"path": str(home), "bytes": 0, "files": 0, "parts": [], "partial": False, "skipped": 0, "problem": f"the data folder could not be read: {exc.strerror or exc}", "took_ms": 0}
    for entry in children:
        try:
            if entry.is_symlink():
                continue
            if entry.is_dir(follow_symlinks=False):
                size, files = _walk(Path(entry.path), budget)
                parts.append({"name": entry.name, "bytes": size, "files": files})
            elif entry.is_file(follow_symlinks=False):
                loose_bytes += entry.stat(follow_symlinks=False).st_size
                loose_files += 1
        except OSError:
            budget["skipped"] += 1
    parts.sort(key=lambda p: (-p["bytes"], p["name"]))
    total = loose_bytes + sum(p["bytes"] for p in parts)
    files = loose_files + sum(p["files"] for p in parts)
    return {
        "path": str(home),
        "bytes": total,
        "files": files,
        "parts": parts,
        "loose": {"bytes": loose_bytes, "files": loose_files},
        "partial": budget["partial"],
        "skipped": budget["skipped"],
        "problem": None,
        "took_ms": round((time.monotonic() - started) * 1000),
    }
