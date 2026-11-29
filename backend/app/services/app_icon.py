import base64
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import threading
import time
import zlib
from pathlib import Path

from app.services import agent_programs, paths, projects
from app.services.bus import bus
from app.services.errors import OpError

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


LEAST = 1024
LARGEST = 64 * 1024 * 1024
SIGNATURE = b"\x89PNG\r\n\x1a\n"
SQUARE = 1024
FALLBACK = "#808080"
WAIT = 180
SMALL = ("128x128.png", "32x32.png", "icon.png")
CLI = Path("frontend") / "node_modules" / "@tauri-apps" / "cli" / "tauri.js"
NO_PACKAGES = "The icon is made by the app's own Tauri icon tool, which comes with the app's window packages, and they are not installed yet. Run Build's Install step first (or ./{id} install in the app's folder), then try again."
NO_NODE = "The app's Tauri icon tool runs on Node, and FormAnything did not find Node. {looked}. Install Node, or say where it is in Preferences, then try again."
TOOL_FAILED = "The app's Tauri icon tool did not finish (it answered {code}): {tail}"
AGENT_SAYS = "An agent never sets an app's icon. Ask the person to choose an image of their own in Project, in the Icon card, or to use the plain square for now. Never take, draw or download art for it."
_locks: dict[str, threading.Lock] = {}
_guard = threading.Lock()


def _lock(pid: str) -> threading.Lock:
    with _guard:
        return _locks.setdefault(pid, threading.Lock())


def accent(root: Path) -> str:
    try:
        text = (root / "frontend" / "src" / "styles" / "tokens.css").read_text(encoding="utf-8")
    except OSError:
        return FALLBACK
    m = re.search(r"--accent-color:\s*(#[0-9a-fA-F]{6})\s*;", text)
    return m.group(1).lower() if m else FALLBACK


def size_of(path: Path) -> tuple[int, int]:
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != SIGNATURE or head[12:16] != b"IHDR":
        raise OpError("bad_request", f"{path.name} is not a PNG image. Choose a PNG file, square and at least {LEAST} pixels on each side.", "path")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def _chosen(value: str) -> Path:
    text = value.strip() if isinstance(value, str) else ""
    if not text or "\x00" in text or not Path(text).expanduser().is_absolute():
        raise OpError("bad_request", "Give the image as a full path, such as /Users/you/Pictures/formdemo-icon.png.", "path")
    path = Path(text).expanduser()
    if not path.is_file():
        raise OpError("bad_request", f"There is no file at {path}. Choose a PNG file that is on this computer.", "path")
    if path.stat().st_size > LARGEST:
        raise OpError("bad_request", f"{path.name} is larger than 64 MB. Choose a smaller PNG, square and at least {LEAST} pixels on each side.", "path")
    width, height = size_of(path)
    if width != height:
        raise OpError("bad_request", f"{path.name} is {width} by {height} pixels. The icon must be square: choose a PNG as wide as it is tall, at least {LEAST} pixels.", "path")
    if width < LEAST:
        raise OpError("bad_request", f"{path.name} is {width} pixels square. The icon must be at least {LEAST} pixels square, so it stays sharp on every screen.", "path")
    return path


def plain_png(colour: str, side: int = SQUARE) -> bytes:
    rgb = bytes.fromhex(colour.lstrip("#"))
    row = b"\x00" + rgb * side
    raw = zlib.compress(row * side, 9)

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    return SIGNATURE + chunk(b"IHDR", struct.pack(">IIBBBBB", side, side, 8, 2, 0, 0, 0)) + chunk(b"IDAT", raw) + chunk(b"IEND", b"")


def _search() -> tuple[str, str]:
    try:
        from app.services import tool_paths

        return tool_paths.path(), tool_paths.looked(short=True)
    except ImportError:
        known = [str(f) for kind in agent_programs.PROGRAMS for f in agent_programs.folders(kind) if f.is_dir()]
        parts = os.environ.get("PATH", "").split(os.pathsep) + agent_programs.shell_path() + known
        return os.pathsep.join(dict.fromkeys(p for p in parts if p)), "FormAnything looked in its own path, your shell's path and the usual install folders"


def _run_tool(pid: str, root: Path, source: Path) -> dict:
    cli = root / CLI
    if not cli.is_file():
        raise OpError("not_offered", NO_PACKAGES.format(id=pid))
    search, looked = _search()
    node = shutil.which("node", path=search)
    if not node:
        raise OpError("not_offered", NO_NODE.format(looked=looked))
    out = root / ICONS
    command = [node, str(cli), "icon", str(source), "--output", str(out)]
    env = agent_programs.child_env(node)
    env["PATH"] = os.pathsep.join(dict.fromkeys([str(Path(node).parent), *search.split(os.pathsep), *env.get("PATH", "").split(os.pathsep)]))
    try:
        done = subprocess.run(command, cwd=str(root / "frontend"), env=env, capture_output=True, timeout=WAIT, stdin=subprocess.DEVNULL, shell=False, check=False)
    except subprocess.TimeoutExpired as exc:
        raise OpError("tool_timeout", f"The app's Tauri icon tool did not finish within {WAIT // 60} minutes, so the icon set may be partly written. Try again.") from exc
    except OSError as exc:
        raise OpError("tool_failed", f"The app's Tauri icon tool could not start: {exc}.") from exc
    said = (done.stdout + done.stderr).decode("utf-8", "replace").strip().splitlines()
    if done.returncode != 0:
        raise OpError("tool_failed", TOOL_FAILED.format(code=done.returncode, tail=" ".join(said[-3:])[:600] or "nothing"))
    return {"ran": [Path(node).name, str(CLI.as_posix()), "icon", str(source), "--output", str(ICONS.as_posix())], "node": node, "said": said[-6:]}


def _small(root: Path) -> str:
    for name in SMALL:
        path = root / ICONS / name
        try:
            if path.is_file() and path.stat().st_size <= 512 * 1024 and size_of(path)[0] > 0:
                return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")
        except (OSError, OpError):
            continue
    return ""


def view(pid: str) -> dict:
    root = projects.folder(pid)
    now = state(root)
    mark = marker(root) if now["stand_in"] else None
    return {
        "id": pid, **now, "accent": accent(root), "small": _small(root) if now["set"] else "", "folder": str(ICONS.as_posix()),
        "made": mark.get("made", "") if mark else "", "packages": (root / CLI).is_file(), "least": LEAST, "agent": AGENT_SAYS,
    }


def choose(pid: str, path: str) -> dict:
    root = projects.folder(pid)
    source = _chosen(path)
    with _lock(pid):
        ran = _run_tool(pid, root, source)
        try:
            (root / ICONS / MARKER).unlink()
        except FileNotFoundError:
            pass
    bus.emit("icon.changed", {"id": pid, "stand_in": False})
    return {**view(pid), "ran": ran["ran"], "tool": ran["said"]}


def stand_in(pid: str) -> dict:
    root = projects.folder(pid)
    colour = accent(root)
    work = paths.sub("icons")
    source = work / f"{pid}-plain-square.png"
    source.write_bytes(plain_png(colour))
    with _lock(pid):
        ran = _run_tool(pid, root, source)
        made = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        note = {
            "format": MARKER_FORMAT, "format_version": 1, "colour": colour, "made": made, "source": digest(root / ICONS / "icon.png"),
            "says": "A plain square in the app's accent colour, made by FormAnything as a stand-in until the person chooses the app's own image.",
        }
        (root / ICONS / MARKER).write_text(json.dumps(note, indent=2) + "\n", encoding="utf-8")
    bus.emit("icon.changed", {"id": pid, "stand_in": True})
    return {**view(pid), "ran": ran["ran"], "tool": ran["said"]}
