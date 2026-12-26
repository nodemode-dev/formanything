import secrets
import shutil
from pathlib import Path

from app.services import paths, projects
from app.services.errors import OpError


def root() -> Path:
    return paths.home() / "Outbox"


def clear() -> None:
    shutil.rmtree(root(), ignore_errors=True)


def _links(folder: str, names: list[str]) -> set[str]:
    return {name for name in names if (Path(folder) / name).is_symlink()}


def put_project(pid: str) -> dict:
    source = projects.folder(pid)
    clear()
    target = root() / secrets.token_hex(8) / source.name
    try:
        shutil.copytree(source, target, ignore=_links)
    except OSError as err:
        clear()
        raise OpError("failed", f"The copy of {pid} could not be made: {err.strerror or 'a file could not be read'}. Check that this device has free space, then try again.") from err
    return {"path": str(target)}
