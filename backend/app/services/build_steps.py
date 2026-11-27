import importlib.util
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path

from app.services import kit_tool, paths
from app.services.errors import OpError

ERRORS = {"not_offered": 422, "cannot_run_here": 422, "port_busy": 409}
VITE_NAMES = ("ts", "mts", "js", "mjs")
ENGINE_ENV_RE = re.compile(r"Number\(\s*process\.env\.([A-Z][A-Z0-9_]*)\s*\)\s*\|\|\s*([0-9]{2,5})")
LIB_PORT_RE = re.compile(r"^\s*([A-Z][A-Z0-9]*_PORT)=\"?(?:\$\{\1:-)?([0-9]{2,5})\}?\"?\s*$", re.MULTILINE)
USAGE_RE = re.compile(r"^ {2}(\(none\) \| )?([a-z][a-z-]*(?: \| [a-z][a-z-]*)*)((?: [a-z\[\]|<>.-]+)*)\s{2,}(\S.*)$")
PORT_WAIT = 0.3
PROBE_WAIT = 10
DROPPED = ("VIRTUAL_ENV", "PYTHONHOME", "PYTHONPATH", "PYTHONSTARTUP", "PYTHONSAFEPATH", "PYTHONNOUSERSITE", "CONDA_PREFIX")
SECRET_RE = re.compile(r"^(FORMANYTHING_|FORMMCP_)")
TEXT_MAX = 256 * 1024
_kit: dict = {"mod": None, "stamp": None}
_kit_lock = threading.Lock()


class BuildError(OpError):
    def __init__(self, code: str, message: str, field: str | None = None) -> None:
        super().__init__("bad_request", message, field)
        self.code = code

    @property
    def status(self) -> int:
        return ERRORS.get(self.code, 400)


@dataclass(frozen=True)
class Step:
    name: str
    title: str
    words: tuple[str, ...]
    needs: tuple[str, ...]
    serves: bool = False


STEPS = (
    Step("doctor", "Doctor", ("doctor",), ()),
    Step("install", "Install", ("install", "--lite"), ("node", "python")),
    Step("build", "Window build", ("build",), ("node",)),
    Step("install-desktop", "Desktop toolchain", ("install-desktop",), ("python", "rust", "webview")),
    Step("freeze", "Engine freeze", ("freeze",), ("python",)),
    Step("desktop-build", "Desktop build", ("desktop", "build"), ("node", "python", "rust", "webview")),
    Step("run", "Run", ("boot",), ("node", "python"), serves=True),
)
BY_NAME = {s.name: s for s in STEPS}
NAMES = [s.name for s in STEPS]
PIPELINE = tuple(s.name for s in STEPS if not s.serves)


def kit():
    tool = kit_tool.tool_path()
    stamp = tool.stat().st_mtime_ns
    with _kit_lock:
        if _kit["mod"] is None or _kit["stamp"] != stamp:
            spec = importlib.util.spec_from_file_location("formanything_kit_formapp", tool)
            if spec is None or spec.loader is None:
                raise OpError("kit_missing", f"the kit's checker could not be read: {tool}")
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            _kit["mod"], _kit["stamp"] = mod, stamp
        return _kit["mod"]


def _read(path: Path) -> str | None:
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > TEXT_MAX:
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def launcher_name(root: Path, pid: str) -> str | None:
    names = sorted(p.name[: -len("_oc_install")] for p in root.glob("*_oc_install") if p.is_file() and not p.is_symlink())
    return next((n for n in names if n.lower() == pid), names[0] if len(names) == 1 else None)


def _usage(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        m = USAGE_RE.match(line)
        if not m:
            continue
        for word in m.group(2).split(" | "):
            out.setdefault(f"{word}{m.group(3)}".strip(), m.group(4).strip())
            out.setdefault(word, m.group(4).strip())
    return out


def _offers(mod, text: str, step: Step) -> tuple[bool, int | None]:
    arms = mod.launcher_arms(text)
    word = step.words[0]
    if word not in arms:
        return False, None
    if len(step.words) > 1 and not step.words[1].startswith("-"):
        found = mod.arm_line(text, step.words[1], arms[word] - 1)
        if not found or found[0] > arms[word] + 12:
            return False, None
    return True, arms[word]


def _clause(mod, word: str) -> tuple[str, str] | None:
    if word in mod.LAUNCHER_MUST:
        return "2.2", "MUST"
    if word in mod.LAUNCHER_SHOULD:
        return "2.3", "SHOULD"
    if word == "boot":
        return "2.2", "MUST"
    return None


def catalogue(root: Path, pid: str) -> dict:
    mod = kit()
    name = launcher_name(root, pid)
    text = _read(root / name) if name else None
    bat = _read(root / f"{name}.bat") if name else None
    usage = _usage(text or "")
    windows = os.name == "nt"
    rows = []
    for step in STEPS:
        clause = _clause(mod, step.words[0])
        if clause is None:
            continue
        line = None
        if windows:
            offered = bat is not None and step.words[0] in mod.bat_commands(bat)
        elif text is None:
            offered = False
        else:
            offered, line = _offers(mod, text, step)
        said = usage.get(" ".join(step.words)) or usage.get(step.words[0]) or ""
        reason = None
        if not name:
            reason = f"no launcher was found at the root (a file <app> beside <app>_oc_install, contract clause 1.1)"
        elif not offered:
            reason = f"the launcher {name}{'.bat' if windows else ''} has no {' '.join(w for w in step.words if not w.startswith('-'))} command (contract clause {clause[0]}, a {clause[1]})"
        rows.append({
            "step": step.name,
            "title": step.title,
            "args": list(step.words),
            "command": f"./{name} {' '.join(step.words)}" if name else None,
            "described": said,
            "clause": clause[0],
            "level": clause[1],
            "offered": offered,
            "line": line,
            "reason": reason,
            "needs": list(step.needs),
            "serves": step.serves,
        })
    return {"launcher": name, "steps": rows}


def _vite(root: Path) -> tuple[str | None, str | None]:
    for ext in VITE_NAMES:
        rel = f"frontend/vite.config.{ext}"
        text = _read(root / rel)
        if text is not None:
            return rel, text
    return None, None


def ports(root: Path) -> dict:
    out: dict = {"window": None, "preview": None, "engine": None, "engine_env": None, "from": []}
    rel, vite = _vite(root)
    if vite is not None:
        mod = kit()
        for block, key in (("server", "window"), ("preview", "preview")):
            found = mod.top_level_block(vite, block)
            m = re.search(r"\bport\s*:\s*([^,\n}]+)", found[0]) if found else None
            if m:
                out[key] = mod.port_number(vite, m.group(1).strip())
        env = ENGINE_ENV_RE.search(vite)
        if env:
            out["engine_env"], out["engine"] = env.group(1), int(env.group(2))
        out["from"].append(rel)
    if out["engine"] is None:
        lib = _read(root / "setup" / "lib.sh") or ""
        for m in LIB_PORT_RE.finditer(lib):
            if "WINDOW" in m.group(1) or "PREVIEW" in m.group(1):
                continue
            out["engine_env"], out["engine"] = m.group(1), int(m.group(2))
            out["from"].append("setup/lib.sh")
            break
    for key in ("window", "preview", "engine"):
        if out[key] is not None and not 1 <= out[key] <= 65535:
            out[key] = None
    return out


def listening(port: int) -> bool:
    for family, host in ((socket.AF_INET, "127.0.0.1"), (socket.AF_INET6, "::1")):
        try:
            with socket.socket(family, socket.SOCK_STREAM) as s:
                s.settimeout(PORT_WAIT)
                if s.connect_ex((host, port)) == 0:
                    return True
        except OSError:
            continue
    return False


def clashes(found: dict) -> list[dict]:
    out = []
    for key in ("engine", "window"):
        port = found.get(key)
        if port and listening(port):
            out.append({"port": port, "role": key})
    return out


def clean_path(raw: str) -> str:
    venv = os.environ.get("VIRTUAL_ENV")
    own = {str(Path(sys.prefix) / ("Scripts" if os.name == "nt" else "bin"))}
    if venv:
        own.add(str(Path(venv) / ("Scripts" if os.name == "nt" else "bin")))
    parts = [p for p in raw.split(os.pathsep) if p and p not in own]
    cargo = Path.home() / ".cargo" / "bin"
    if cargo.is_dir() and str(cargo) not in parts:
        parts.append(str(cargo))
    return os.pathsep.join(parts)


def child_env() -> dict:
    env = {k: v for k, v in os.environ.items() if not SECRET_RE.match(k) and k not in DROPPED}
    env["PATH"] = clean_path(env.get("PATH", ""))
    env["PYTHONUNBUFFERED"] = "1"
    env.setdefault("NO_COLOR", "1")
    return env


def _version(argv: list[str], env: dict) -> str | None:
    try:
        done = subprocess.run(argv, capture_output=True, timeout=PROBE_WAIT, env=env, stdin=subprocess.DEVNULL, shell=False, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    if done.returncode != 0:
        return None
    text = (done.stdout or done.stderr).decode("utf-8", "replace").strip()
    return text.splitlines()[0] if text else ""


def _numbers(text: str) -> tuple[int, ...]:
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text or "")
    return tuple(int(g) for g in m.groups() if g is not None) if m else ()


def probe() -> dict:
    env = child_env()
    path = env["PATH"]
    found: dict[str, dict] = {}
    node = shutil.which("node", path=path)
    nv = _version([node, "-v"], env) if node else None
    found["node"] = {"ok": bool(nv) and _numbers(nv) >= (22, 12), "found": nv, "reason": "Node 22.12 or newer is not on this computer's path; the window's packages and build need it (nodejs.org)" if not nv else f"Node {nv} is older than 22.12, which the window's packages and build need"}
    if found["node"]["ok"] and not shutil.which("npm", path=path):
        found["node"] = {"ok": False, "found": nv, "reason": "npm is not on this computer's path; the window's packages are installed with it"}
    py = None
    for name in ("python3.14", "python3.13", "python3.12", "python3", "python"):
        cmd = shutil.which(name, path=path)
        pv = _version([cmd, "-I", "-c", "import sys; print('%d.%d.%d' % sys.version_info[:3])"], env) if cmd else None
        if pv and _numbers(pv) >= (3, 12):
            py = pv
            break
    found["python"] = {"ok": bool(py), "found": py, "reason": "Python 3.12 or newer is not on this computer's path; the engine's environment and its freeze need it (python.org)"}
    cargo = shutil.which("cargo", path=path)
    rv = _version([cargo, "--version"], env) if cargo else None
    found["rust"] = {"ok": bool(rv), "found": rv, "reason": "Rust is not installed; a desktop build compiles the app's shell with it (rustup.rs)"}
    if sys.platform.startswith("linux"):
        pkg = shutil.which("pkg-config", path=path)
        wv = _version([pkg, "--modversion", "webkit2gtk-4.1"], env) if pkg else None
        found["webview"] = {"ok": bool(wv), "found": f"webkit2gtk-4.1 {wv}" if wv else None, "reason": "the platform's web view is missing: a desktop build on Linux needs WebKitGTK 4.1 and its development files (libwebkit2gtk-4.1-dev), and pkg-config does not find webkit2gtk-4.1" if pkg else "pkg-config is not installed, so the desktop build cannot find WebKitGTK 4.1, the web view it needs on Linux"}
    else:
        found["webview"] = {"ok": True, "found": "WebKit" if sys.platform == "darwin" else "WebView2", "reason": ""}
    for row in found.values():
        if row["ok"]:
            row["reason"] = ""
    return {"probed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "platform": sys.platform, "needs": found}


def _machine_file() -> Path:
    return paths.sub("builds") / "machine.json"


def machine() -> dict | None:
    data = None
    try:
        data = json.loads(_machine_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and isinstance(data.get("needs"), dict) else None


def remember(found: dict) -> None:
    target = _machine_file()
    tmp = target.with_name(f"machine.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(found, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, target)


def _venv(root: Path) -> Path | None:
    venv = root / "backend" / "venv"
    return venv if venv.is_dir() and not venv.is_symlink() else None


def _has_pyinstaller(venv: Path) -> bool:
    return any(p.is_dir() for p in [*venv.glob("lib/python3*/site-packages/PyInstaller"), venv / "Lib" / "site-packages" / "PyInstaller"])


def unready(root: Path, step: str) -> str | None:
    if step == "run":
        missing = [what for what, there in (("the engine's environment (backend/venv)", _venv(root)), ("the window's packages (frontend/node_modules)", (root / "frontend" / "node_modules").is_dir())) if not there]
        return f"{' and '.join(missing)} {'is' if len(missing) == 1 else 'are'} not installed; run Install first" if missing else None
    if step == "freeze":
        venv = _venv(root)
        if venv is None:
            return "the engine's environment (backend/venv) is not installed; run Install first"
        if not _has_pyinstaller(venv):
            return "PyInstaller is not in the engine's environment; the Desktop toolchain step installs it"
        return None
    if step != "desktop-build":
        return None
    icons = root / "src-tauri" / "icons"
    if icons.is_symlink() or not icons.is_dir() or not any(p.is_file() for p in icons.iterdir()):
        return "the app has no icons in src-tauri/icons, and the desktop bundle is made from them; add the app's own icon art first"
    return None


def blocked(step: str, found: dict | None) -> str | None:
    if not found:
        return None
    missing = [found["needs"][n]["reason"] for n in BY_NAME[step].needs if n in found["needs"] and not found["needs"][n].get("ok")]
    return "; ".join(missing) or None
