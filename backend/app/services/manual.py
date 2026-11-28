import hashlib
from datetime import datetime, timezone
from pathlib import Path

from app import __version__
from app.services import paths

REL = "docs/MANUAL.md"
LIMIT = 2 * 1024 * 1024


def location() -> Path:
    packed = paths.resource_dir() / REL
    if packed.is_file():
        return packed
    return paths.repo_root() / REL


def read() -> dict:
    target = location()
    out: dict = {"found": False, "path": REL, "text": "", "bytes": 0, "modified": None, "digest": None, "packed": None, "problem": None}
    try:
        if target.is_symlink() or not target.is_file():
            out["problem"] = f"{REL} is not in this build of FormAnything"
            return out
        size = target.stat().st_size
        if size > LIMIT:
            out["problem"] = f"{REL} is larger than {LIMIT // (1024 * 1024)} MB, so it is not shown"
            return out
        raw = target.read_bytes()
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        out["problem"] = f"{REL} is not UTF-8 text"
        return out
    except OSError as exc:
        out["problem"] = f"{REL} could not be read: {exc.strerror or exc}"
        return out
    packed = paths.frozen()
    out.update(
        found=True,
        text=text.replace("\r\n", "\n"),
        bytes=len(raw),
        modified=None if packed else datetime.fromtimestamp(target.stat().st_mtime, tz=timezone.utc).isoformat(timespec="seconds"),
        digest=hashlib.sha256(raw).hexdigest()[:16],
        packed=__version__ if packed else None,
    )
    return out
