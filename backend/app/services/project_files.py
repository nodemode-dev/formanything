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
        raise OpError("invalid_path", "Give the path of a file inside the project, such as README.md.", "path")
    text = rel.replace("\\", "/")
    if text.startswith("/") or DRIVE_RE.match(text):
        raise OpError("outside_project", "The path is absolute: give it from the project's folder, such as docs/MANUAL.md.", "path")
    parts = [p for p in PurePosixPath(text).parts if p not in ("", ".")]
    if not parts or ".." in parts:
        raise OpError("outside_project", "The path leaves the project's folder: give a path inside it, such as README.md, without '..'.", "path")
    joined = "/".join(parts)
    if len(joined) > PATH_MAX:
        raise OpError("invalid_path", f"The path is longer than {PATH_MAX} characters: give a shorter path inside the project.", "path")
    return joined


def inside(root: Path, rel: str) -> tuple[Path, str]:
    clean = clean_rel(rel)
    base = root.resolve()
    current = base
    for part in clean.split("/"):
        current = current / part
        if current.is_symlink():
            how = "is" if current == base / clean else "goes through"
            raise OpError("symbolic_link", f"{clean} {how} a symbolic link, and FormAnything never follows one: open the file the link points to from where it is.", "path")
    resolved = current.resolve()
    if resolved != base and base not in resolved.parents:
        raise OpError("outside_project", "The path leaves the project's folder: give a path inside it, such as README.md.", "path")
    return current, clean


def _listing(here: Path) -> list[tuple[str, os.stat_result]]:
    out = []
    try:
        names = sorted(os.listdir(here))
    except OSError:
        return out
    for name in names:
        try:
            out.append((name, (here / name).lstat()))
        except OSError:
            continue
    return out


def tree(root: Path) -> dict:
    base = root.resolve()
    entries: list[dict] = []
    truncated = False
    level = [base]
    depth = 0
    while level and not truncated:
        deeper = []
        for here in level:
            for name, info in _listing(here):
                full = here / name
                rel = full.relative_to(base).as_posix()
                if name in SKIPPED and not stat.S_ISREG(info.st_mode):
                    continue
                if stat.S_ISLNK(info.st_mode):
                    entries.append({"path": rel, "type": "link", "size": None})
                elif stat.S_ISDIR(info.st_mode):
                    entries.append({"path": rel, "type": "dir", "size": None})
                    if depth + 1 < MAX_DEPTH:
                        deeper.append(full)
                elif stat.S_ISREG(info.st_mode):
                    entries.append({"path": rel, "type": "file", "size": info.st_size})
            if len(entries) > MAX_ENTRIES:
                truncated = True
                break
        level = deeper
        depth += 1
    if len(entries) > MAX_ENTRIES:
        entries = entries[:MAX_ENTRIES]
        truncated = True
    entries.sort(key=lambda e: e["path"])
    return {"entries": entries, "truncated": truncated}


def read_text(root: Path, rel) -> dict:
    target, clean = inside(root, rel)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    try:
        fd = os.open(target, flags)
    except FileNotFoundError as exc:
        raise OpError("not_found", f"There is no file {clean} in the project: choose one from its files, or check the path's spelling.", "path") from exc
    except OSError as exc:
        if os.path.islink(target):
            raise OpError("symbolic_link", f"{clean} is a symbolic link, and FormAnything never follows one: open the file it points to from where it is.", "path") from exc
        raise OpError("not_found", f"{clean} cannot be read ({exc.strerror}): check that you may read it, then try again.", "path") from exc
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        raise OpError("not_found", f"{clean} is a folder or a device, not a file: choose a file inside it.", "path")
    with os.fdopen(fd, "rb") as handle:
        data = handle.read(MAX_TEXT + 1)
    truncated = len(data) > MAX_TEXT
    data = data[:MAX_TEXT]
    if b"\x00" in data[:SNIFF]:
        raise OpError("not_text", f"{clean} is not a text file, and only text is shown here: open it with the program made for it.", "path")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        if not truncated or exc.start < len(data) - 4:
            raise OpError("not_text", f"{clean} is not UTF-8 text, and only UTF-8 is shown here: save it as UTF-8 in an editor to read it here.", "path") from exc
        text = data[: exc.start].decode("utf-8")
    return {"path": clean, "text": text, "truncated": truncated}
