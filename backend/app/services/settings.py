import copy
import json
import os
import re
import threading
from typing import Any

from app.services import licences, paths
from app.services.bus import bus

DEFAULTS: dict[str, Any] = {
    "theme": "form-dark",
    "accent": "spectrum",
    "licence": licences.DEFAULT,
    "follow": True,
}
THEMES = ("form-dark", "studio", "nodemode-dark", "light", "harbor-dark", "midnight", "forest", "ember", "violet", "slate", "mono", "sand",
          "ocean", "rose", "terminal", "contrast", "amoled", "paper", "mist", "sage", "blossom", "graphite", "dusk", "fjord", "aurora", "cocoa")
KEPT_THEMES = ("dark",)
SECTIONS = ("providers", "assistant")
ACCENT = re.compile(r"^(spectrum|#[0-9a-f]{6})$")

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


def choices() -> dict:
    return {"theme": list(THEMES), "licence": list(licences.LICENCES), "defaults": copy.deepcopy(DEFAULTS)}


def update(patch: dict) -> dict:
    if not isinstance(patch, dict):
        raise ValueError("settings must be an object")
    unknown = sorted(k for k in patch if k not in DEFAULTS)
    if unknown:
        raise ValueError(f"unknown settings: {', '.join(unknown)}")
    if "theme" in patch and patch["theme"] not in THEMES + KEPT_THEMES:
        raise ValueError(f"theme is one of {', '.join(THEMES)}")
    if "accent" in patch and not (isinstance(patch["accent"], str) and ACCENT.match(patch["accent"])):
        raise ValueError("accent is spectrum or a colour written #rrggbb in lower case")
    if "follow" in patch and not isinstance(patch["follow"], bool):
        raise ValueError("follow is true or false")
    if "licence" in patch and not licences.well_formed(patch["licence"]):
        raise ValueError(licences.SHAPE)
    with _lock:
        raw = _read()
        before = _known(raw)
        stored = {**before, **patch}
        merged = {**copy.deepcopy(DEFAULTS), **stored}
        if stored == before:
            return merged
        _write({**{k: v for k, v in raw.items() if k in SECTIONS}, **stored})
    bus.emit("settings.changed", merged)
    return merged


def section(name: str) -> Any:
    with _lock:
        return copy.deepcopy(_read().get(name))


def set_section(name: str, value: Any) -> Any:
    if name not in SECTIONS:
        raise ValueError(f"unknown settings section: {name}")
    with _lock:
        raw = _read()
        if raw.get(name) == value:
            return copy.deepcopy(value)
        _write({**{k: v for k, v in raw.items() if k in DEFAULTS or k in SECTIONS}, name: value})
    bus.emit(f"{name}.changed", {"section": name})
    return copy.deepcopy(value)
