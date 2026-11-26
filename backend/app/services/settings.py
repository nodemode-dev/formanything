import copy
import json
import os
import threading
from typing import Any

from app.services import licences, paths
from app.services.bus import bus

DEFAULTS: dict[str, Any] = {
    "theme": "dark",
    "licence": licences.DEFAULT,
}
THEMES = ("dark", "light")

_lock = threading.Lock()


def _read() -> dict:
    try:
        data = json.loads(paths.settings_file().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _write(data: dict) -> None:
    target = paths.settings_file()
    tmp = target.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
    os.replace(tmp, target)


def _known(data: dict) -> dict:
    return {k: v for k, v in data.items() if k in DEFAULTS}


def get() -> dict:
    with _lock:
        return {**copy.deepcopy(DEFAULTS), **_known(_read())}


def update(patch: dict) -> dict:
    if not isinstance(patch, dict):
        raise ValueError("settings must be an object")
    unknown = sorted(k for k in patch if k not in DEFAULTS)
    if unknown:
        raise ValueError(f"unknown settings: {', '.join(unknown)}")
    if "theme" in patch and patch["theme"] not in THEMES:
        raise ValueError(f"theme is one of {', '.join(THEMES)}")
    if "licence" in patch and patch["licence"] not in licences.LICENCES:
        raise ValueError(f"licence is one of {', '.join(licences.LICENCES)}")
    with _lock:
        stored = {**_known(_read()), **patch}
        _write(stored)
        merged = {**copy.deepcopy(DEFAULTS), **stored}
    bus.emit("settings.changed", merged)
    return merged
