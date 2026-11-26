import os
import re
import stat
from pathlib import Path, PurePosixPath

from app.services.errors import OpError

SKIPPED = frozenset({"node_modules", "venv", ".venv", "dist", "target", ".git", "__pycache__"})
MAX_ENTRIES = 5000
MAX_DEPTH = 16
MAX_TEXT = 1024 * 1024
SNIFF = 8192
PATH_MAX = 400
DRIVE_RE = re.compile(r"^[A-Za-z]:")


def clean_rel(rel) -> str:
    if not isinstance(rel, str) or not rel.strip() or "\x00" in rel:
        raise OpError("invalid_path", "path must name a file inside the project", "path")
    text = rel.replace("\\", "/")
    if text.startswith("/") or DRIVE_RE.match(text):
        raise OpError("outside_project", "path must be relative to the project's folder", "path")
    parts = [p for p in PurePosixPath(text).parts if p not in ("", ".")]
    if not parts or ".." in parts:
        raise OpError("outside_project", "path leaves the project's folder", "path")
    joined = "/".join(parts)
    if len(joined) > PATH_MAX:
        raise OpError("invalid_path", f"path is longer than {PATH_MAX} characters", "path")
    return joined


def inside(root: Path, rel: str) -> tuple[Path, str]:
    clean = clean_rel(rel)
    base = root.resolve()
    current = base
    for part in clean.split("/"):
        current = current / part
        if current.is_symlink():
            raise OpError("symbolic_link", f"{clean} goes through a symbolic link, which is not followed", "path")
    resolved = current.resolve()
    if resolved != base and base not in resolved.parents:
        raise OpError("outside_project", "path leaves the project's folder", "path")
    return current, clean


def tree(root: Path) -> dict:
    base = root.resolve()
    entries: list[dict] = []
    truncated = False
    for current, dirs, names in os.walk(base, followlinks=False):
        here = Path(current)
        depth = len(here.relative_to(base).parts)
        keep = []
        for name in sorted(dirs):
            if name in SKIPPED:
                continue
            full = here / name
            rel = full.relative_to(base).as_posix()
            if full.is_symlink():
                entries.append({"path": rel, "type": "link", "size": None})
                continue
            entries.append({"path": rel, "type": "dir", "size": None})
            if depth + 1 < MAX_DEPTH:
                keep.append(name)
        dirs[:] = keep
        for name in sorted(names):
            full = here / name
            try:
                info = full.lstat()
            except OSError:
                continue
            kind = "link" if stat.S_ISLNK(info.st_mode) else "file" if stat.S_ISREG(info.st_mode) else None
            if kind is None:
                continue
            entries.append({"path": full.relative_to(base).as_posix(), "type": kind, "size": info.st_size if kind == "file" else None})
        if len(entries) > MAX_ENTRIES:
            truncated = True
            break
    entries.sort(key=lambda e: e["path"])
    if len(entries) > MAX_ENTRIES:
        entries = entries[:MAX_ENTRIES]
        truncated = True
    return {"entries": entries, "truncated": truncated}


def read_text(root: Path, rel) -> dict:
    target, clean = inside(root, rel)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    try:
        fd = os.open(target, flags)
    except FileNotFoundError as exc:
        raise OpError("not_found", f"there is no file {clean} in the project", "path") from exc
    except OSError as exc:
        raise OpError("symbolic_link" if os.path.islink(target) else "not_found", f"{clean} cannot be read: {exc.strerror}", "path") from exc
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        raise OpError("not_found", f"{clean} is not a file", "path")
    with os.fdopen(fd, "rb") as handle:
        data = handle.read(MAX_TEXT + 1)
    truncated = len(data) > MAX_TEXT
    data = data[:MAX_TEXT]
    if b"\x00" in data[:SNIFF]:
        raise OpError("not_text", f"{clean} is not a text file", "path")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        if not truncated or exc.start < len(data) - 4:
            raise OpError("not_text", f"{clean} is not UTF-8 text", "path") from exc
        text = data[: exc.start].decode("utf-8")
    return {"path": clean, "text": text, "truncated": truncated}
