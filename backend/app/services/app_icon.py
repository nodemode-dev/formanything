import hashlib
import json
import re
from pathlib import Path

ICONS = Path("src-tauri") / "icons"
LISTED = ["icons/32x32.png", "icons/128x128.png", "icons/128x128@2x.png", "icons/icon.icns", "icons/icon.ico"]
MARKER = "formanything-stand-in.json"
MARKER_FORMAT = "formanything-icon-stand-in"
NONE_SAID = "The desktop steps need the app's icon, and it has none yet. Set one in Project, in the Icon card: choose a square PNG of your own, at least 1024 pixels, or use a plain square for now."
STAND_IN_SAID = "The app's icon is still the plain square stand-in. Choose your own image in Project, in the Icon card, before you share the app."
PART_SAID = "The app's icon set is not complete: {missing} is missing from src-tauri/icons. Set the icon again in Project, in the Icon card."


def listed(root: Path) -> list[str]:
    try:
        conf = json.loads((root / "src-tauri" / "tauri.conf.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return LISTED
    icons = (conf.get("bundle") or {}).get("icon") if isinstance(conf, dict) else None
    good = [i for i in icons if isinstance(i, str) and re.fullmatch(r"icons/[A-Za-z0-9@._-]+", i)] if isinstance(icons, list) else []
    return good or LISTED


def digest(path: Path) -> str:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return ""


def marker(root: Path) -> dict | None:
    try:
        data = json.loads((root / ICONS / MARKER).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and data.get("format") == MARKER_FORMAT else None


def state(root) -> dict:
    root = Path(root)
    missing = [name for name in listed(root) if not (root / "src-tauri" / name).is_file()]
    if missing and len(missing) == len(listed(root)):
        return {"set": False, "stand_in": False, "said": NONE_SAID}
    if missing:
        return {"set": False, "stand_in": False, "said": PART_SAID.format(missing=", ".join(missing))}
    mark = marker(root)
    stand_in = mark is not None and mark.get("source") == digest(root / ICONS / "icon.png") != ""
    return {"set": True, "stand_in": stand_in, "said": STAND_IN_SAID if stand_in else ""}
