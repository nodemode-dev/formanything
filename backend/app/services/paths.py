import os
import sys
from pathlib import Path

APP_ID = "ai.nodemode.formanything"
HOME_ENV = "FORMANYTHING_HOME"
DIST_ENV = "FORMANYTHING_DIST"


PLATFORM_ENV = "FORMANYTHING_PLATFORM"
RESOURCES_ENV = "FORMANYTHING_RESOURCES"
ON_ANDROID = "{what} are not available on Android: they run programs that Android does not have. Do this step on a computer."


def frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def android() -> bool:
    return os.environ.get(PLATFORM_ENV) == "android"


def backend_dir() -> Path:
    return Path(__file__).resolve().parents[2]


def repo_root() -> Path:
    return backend_dir().parent


def resource_dir() -> Path:
    meipass = getattr(sys, "_MEIPASS", None) or os.environ.get(RESOURCES_ENV)
    if meipass:
        return Path(meipass)
    return repo_root()


def home() -> Path:
    env = os.environ.get(HOME_ENV)
    if env:
        base = Path(env).expanduser()
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support" / APP_ID
    elif os.name == "nt":
        root = os.environ.get("APPDATA") or os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Roaming")
        base = Path(root) / APP_ID
    else:
        xdg = os.environ.get("XDG_DATA_HOME")
        base = (Path(xdg) if xdg else Path.home() / ".local" / "share") / APP_ID
    base.mkdir(parents=True, exist_ok=True)
    return base


def sub(name: str) -> Path:
    folder = home() / name
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def settings_file() -> Path:
    return home() / "settings.json"


def _bundled(name: str) -> Path:
    packed = resource_dir() / name
    if packed.exists():
        return packed
    return repo_root() / name


def kit_dir() -> Path:
    return _bundled("kit")


def frontend_dist() -> Path | None:
    env = os.environ.get(DIST_ENV)
    candidates = [Path(env)] if env else []
    candidates += [resource_dir() / "frontend_dist", repo_root() / "frontend" / "dist"]
    for candidate in candidates:
        if (candidate / "index.html").is_file():
            return candidate
    return None
