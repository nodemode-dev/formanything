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

from app.services import app_icon, kit_tool, paths, runtime, tool_paths
from app.services.errors import OpError

VITE_NAMES = ("ts", "mts", "js", "mjs")
ENGINE_ENV_RE = re.compile(r"Number\(\s*process\.env\.([A-Z][A-Z0-9_]*)\s*\)\s*\|\|\s*([0-9]{2,5})")
LIB_PORT_RE = re.compile(r"^\s*([A-Z][A-Z0-9]*_PORT)=\"?(?:\$\{\1:-)?([0-9]{2,5})\}?\"?\s*$", re.MULTILINE)
USAGE_RE = re.compile(r"^ {2}(\(none\) \| )?([a-z][a-z-]*(?: \| [a-z][a-z-]*)*)((?: [a-z\[\]|<>.-]+)*)\s{2,}(\S.*)$")
PORT_WAIT = 0.3
PROBE_WAIT = 10
DROPPED = ("VIRTUAL_ENV", "PYTHONHOME", "PYTHONPATH", "PYTHONSTARTUP", "PYTHONSAFEPATH", "PYTHONNOUSERSITE", "CONDA_PREFIX")
SECRET_RE = re.compile(r"^(FORMANYTHING_|FORMMCP_)")
SIGNING_RE = re.compile(r"_SIGNING_|SIGNING_IDENTITY|_CERTIFICATE|CERT_THUMBPRINT|NOTARY|NOTARI[SZ]|_TEAM_ID$|_API_ISSUER$|_API_KEY_PATH$|_CLIENT_SECRET$|_TENANT_ID$|_PASSWORD$")
PREFIX_RE = re.compile(r"\$\{?([A-Z][A-Z0-9_]*)_CARGO_TARGET_DIR\b")
RUST_FILE = "rust.json"
JOBS_MAX = 256
ENGINE_GLOBS = ("src-tauri/engine/*-engine", "src-tauri/engine/*-engine.exe", "src-tauri/binaries/*-engine-*")
BUNDLE_KINDS = {".deb": "deb", ".rpm": "rpm", ".appimage": "AppImage", ".dmg": "dmg", ".app": "app", ".msi": "msi", ".exe": "installer"}
TEXT_MAX = 256 * 1024
WEBVIEW_MISSING = "pkg-config does not find webkit2gtk-4.1, the web view a desktop build on Linux compiles against: install WebKitGTK 4.1 and its development files (libwebkit2gtk-4.1-dev) with the system's package manager"
NO_PKG_CONFIG = "pkg-config is not on this computer's path, so the desktop build cannot find WebKitGTK 4.1, the web view it needs on Linux: install pkg-config with the system's package manager"
RUST_MISSING = "cargo (Rust) was not found ({}): install Rust from https://rustup.rs"
RUST_UNSET = "cargo at {} did not answer cargo --version, so Rust is not set up for this user: run rustup default stable, or install Rust from https://rustup.rs"
NODE_MISSING = "Node 22.12 or newer was not found ({}): install it from https://nodejs.org, or say where it is in Preferences, Where tools are"
PYTHON_MISSING = "Python 3.12 or newer was not found ({}): install it from https://www.python.org, or say where it is in Preferences, Where tools are"
GO_MISSING = "Go 1.26 or newer was not found ({}), and this app's engine is written in it: install Go from https://go.dev/dl"
GO_LEAST = (1, 26)
STACK_NEEDS = {"go": "go", "rust": "rust"}
_kit: dict = {"mod": None, "stamp": None}
_kit_lock = threading.Lock()


@dataclass(frozen=True)
class Step:
    name: str
    title: str
    words: tuple[str, ...]
    needs: tuple[str, ...]
    serves: bool = False
    runs: str = "launcher"


CARGO_SAID = "type-checks the desktop shell's Rust code against its lock file, as the family's workflow does, without building a bundle"
STEPS = (
    Step("doctor", "Doctor", ("doctor",), ()),
    Step("install", "Install", ("install", "--lite"), ("node", "python")),
    Step("install-desktop", "Desktop toolchain", ("install-desktop",), ("python", "rust", "webview")),
    Step("build", "Window build", ("build",), ("node",)),
    Step("freeze", "Engine freeze", ("freeze",), ("python",)),
    Step("cargo-check", "Cargo check", ("cargo", "check", "--locked"), ("rust", "webview"), runs="cargo"),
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
                raise OpError("kit_missing", f"The kit's checker could not be read at {tool}: install FormAnything again, or start the engine from a whole copy of the repository.")
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            _kit["mod"], _kit["stamp"] = mod, stamp
        return _kit["mod"]


def stack(root: Path) -> str:
    return kit().App(root).stack()


def needs(step: str, root: Path | None) -> list[str]:
    own = list(BY_NAME[step].needs)
    extra = STACK_NEEDS.get(stack(root)) if root is not None and "python" in own else None
    return own if extra is None or extra in own else [*own, extra]


def machine_for(found: dict, root: Path) -> dict:
    if stack(root) == "go":
        return found
    return {**found, "needs": {k: v for k, v in found["needs"].items() if k != "go"}}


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


def _cargo_row(root: Path, step: Step) -> dict:
    manifest = root / "src-tauri" / "Cargo.toml"
    offered = manifest.is_file() and not manifest.is_symlink()
    return {
        "step": step.name,
        "title": step.title,
        "args": list(step.words),
        "command": f"{' '.join(step.words)} (in src-tauri)",
        "described": CARGO_SAID,
        "clause": "3.3",
        "level": "MUST",
        "offered": offered,
        "line": None,
        "reason": None if offered else "the app has no src-tauri/Cargo.toml, so it has no desktop shell to check (contract clause 3.3, a MUST): add src-tauri as the kit's template has it",
        "needs": list(step.needs),
        "serves": step.serves,
    }


def catalogue(root: Path, pid: str) -> dict:
    mod = kit()
    name = launcher_name(root, pid)
    text = _read(root / name) if name else None
    bat = _read(root / f"{name}.bat") if name else None
    usage = _usage(text or "")
    windows = os.name == "nt"
    rows = []
    for step in STEPS:
        if step.runs == "cargo":
            rows.append(_cargo_row(root, step))
            continue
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
            reason = "no launcher was found at the root (a file <app> beside <app>_oc_install, contract clause 1.1): add it as the kit's template has it"
        elif not offered:
            reason = f"the launcher {name}{'.bat' if windows else ''} has no {' '.join(w for w in step.words if not w.startswith('-'))} command (contract clause {clause[0]}, a {clause[1]}): add it as the kit's template's launcher has it"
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
            "needs": needs(step.name, root),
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


def child_env() -> dict:
    env = {k: v for k, v in runtime.outside_env().items() if not SECRET_RE.match(k) and k not in DROPPED and not SIGNING_RE.search(k)}
    env["PATH"] = tool_paths.path()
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


def _at(row: dict, file: str | None, search: list) -> dict:
    if file:
        row.update(path=file, where=tool_paths.where(file, search))
    return row


def probe() -> dict:
    env = child_env()
    path = env["PATH"]
    search = tool_paths.places()
    looked = tool_paths.looked(search, short=True)
    found: dict[str, dict] = {}
    node = shutil.which("node", path=path)
    nv = _version([node, "-v"], env) if node else None
    found["node"] = _at({"ok": bool(nv) and _numbers(nv) >= (22, 12), "found": nv, "reason": NODE_MISSING.format(looked) if not nv else f"Node {nv} at {node} is older than 22.12, which the window's packages and build need: install a newer one from https://nodejs.org, or say where a newer one is in Preferences, Where tools are"}, node if nv else None, search)
    if found["node"]["ok"] and not shutil.which("npm", path=path):
        found["node"] = _at({"ok": False, "found": nv, "reason": f"npm was not found beside Node ({looked}), and the window's packages are installed with it: it comes with Node from https://nodejs.org"}, node, search)
    py = None
    for name in tool_paths.NAMES["python"]:
        cmd = shutil.which(name, path=path)
        pv = _version([cmd, "-I", "-c", "import sys; print('%d.%d.%d' % sys.version_info[:3])"], env) if cmd else None
        if pv and _numbers(pv) >= (3, 12):
            py = (pv, cmd)
            break
    found["python"] = _at({"ok": bool(py), "found": py[0] if py else None, "reason": PYTHON_MISSING.format(looked)}, py[1] if py else None, search)
    cargo = shutil.which("cargo", path=path)
    rv = _version([cargo, "--version"], env) if cargo else None
    found["rust"] = _at({"ok": bool(rv), "found": rv, "reason": RUST_UNSET.format(cargo) if cargo and not rv else RUST_MISSING.format(looked)}, cargo if rv else None, search)
    go = shutil.which("go", path=path)
    gv = _version([go, "version"], env) if go else None
    found["go"] = _at({"ok": bool(gv) and _numbers(gv) >= GO_LEAST, "found": gv, "reason": GO_MISSING.format(looked)}, go if gv else None, search)
    if sys.platform.startswith("linux"):
        pkg =shutil.which("pkg-config", path=path)
        wv = _version([pkg, "--modversion", "webkit2gtk-4.1"], env) if pkg else None
        why = WEBVIEW_MISSING if pkg else NO_PKG_CONFIG
        found["webview"] = {"ok": bool(wv), "found": f"webkit2gtk-4.1 {wv}" if wv else None, "reason": why}
    else:
        found["webview"] = {"ok": True, "found": "WebKit" if sys.platform == "darwin" else "WebView2", "reason": ""}
    for row in found.values():
        if row["ok"]:
            row["reason"] = ""
    return {"probed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "platform": sys.platform, "needs": found, "search": path, "chosen": tool_paths.chosen()}


def _machine_file() -> Path:
    return paths.sub("builds") / "machine.json"


def machine() -> dict | None:
    data = None
    try:
        data = json.loads(_machine_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and isinstance(data.get("needs"), dict) else None


def facts() -> dict:
    found = machine()
    if found is None or "go" not in found["needs"] or found.get("search") != tool_paths.path() or found.get("chosen", {}) != tool_paths.chosen():
        found = probe()
        remember(found)
    return found


def remember(found: dict) -> None:
    target = _machine_file()
    tmp = target.with_name(f"machine.{os.getpid()}.{os.urandom(6).hex()}.tmp")
    tmp.write_text(json.dumps(found, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, target)


def _venv(root: Path) -> Path | None:
    venv = root / "backend" / "venv"
    return venv if venv.is_dir() and not venv.is_symlink() else None


def _has_pyinstaller(venv: Path) -> bool:
    return any(p.is_dir() for p in [*venv.glob("lib/python3*/site-packages/PyInstaller"), venv / "Lib" / "site-packages" / "PyInstaller"])


def unready(root: Path, step: str) -> str | None:
    python = stack(root) == "python"
    if step == "run":
        missing = [what for what, there in (("the engine's environment (backend/venv)", _venv(root) or not python), ("the window's packages (frontend/node_modules)", (root / "frontend" / "node_modules").is_dir())) if not there]
        return f"{' and '.join(missing)} {'is' if len(missing) == 1 else 'are'} not installed; run Install first" if missing else None
    if step == "freeze" and python:
        venv = _venv(root)
        if venv is None:
            return "the engine's environment (backend/venv) is not installed; run Install first"
        if not _has_pyinstaller(venv):
            return "PyInstaller is not in the engine's environment; the Desktop toolchain step installs it"
        return None
    if step == "cargo-check":
        return shell_missing(root, True)
    if step == "desktop-build":
        return shell_missing(root, False)
    return None


def _shell_conf(root: Path) -> dict:
    text = _read(root / "src-tauri" / "tauri.conf.json")
    try:
        data = json.loads(text) if text else {}
    except ValueError:
        data = {}
    return data if isinstance(data, dict) else {}


def shell_missing(root: Path, inputs: bool) -> str | None:
    shell = root / "src-tauri"
    conf = _shell_conf(root)
    bundle = conf.get("bundle") if isinstance(conf.get("bundle"), dict) else {}
    icon = app_icon.state(root)
    if not icon["set"]:
        said = icon["said"].rstrip(". ")
        return said[:1].lower() + said[1:]
    if not inputs:
        return None
    build = conf.get("build") if isinstance(conf.get("build"), dict) else {}
    dist = build.get("frontendDist")
    if isinstance(dist, str) and not dist.startswith(("http:", "https:")) and not (shell / dist / "index.html").is_file():
        return "the window is not built yet (frontend/dist), and the shell's build step reads it; run Window build first"
    res = bundle.get("resources")
    wanted = list(res) if isinstance(res, (dict, list)) else []
    gone = [p for p in wanted if isinstance(p, str) and not any(shell.glob(p))]
    if gone:
        return f"src-tauri/{gone[0].rstrip('/*')} is not there yet, and the shell's build step reads it; run Engine freeze first"
    return None


def _jobs(value) -> int | None:
    try:
        n = int(value)
    except (TypeError, ValueError):
        return None
    return n if 1 <= n <= JOBS_MAX else None


def rust_options() -> dict:
    try:
        kept = json.loads((paths.sub("builds") / RUST_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        kept = {}
    kept = kept if isinstance(kept, dict) else {}
    out = {"target_dir": None, "target_from": "app", "jobs": None, "jobs_from": "cargo"}
    chosen = kept.get("target_dir")
    if isinstance(chosen, str) and chosen:
        out["target_dir"], out["target_from"] = chosen, "chosen"
    elif os.environ.get("CARGO_TARGET_DIR"):
        out["target_dir"], out["target_from"] = os.environ["CARGO_TARGET_DIR"], "environment"
    if _jobs(kept.get("jobs")):
        out["jobs"], out["jobs_from"] = _jobs(kept.get("jobs")), "chosen"
    elif _jobs(os.environ.get("CARGO_BUILD_JOBS")):
        out["jobs"], out["jobs_from"] = _jobs(os.environ.get("CARGO_BUILD_JOBS")), "environment"
    return out


def set_rust(target_dir: str | None, jobs: int | None) -> dict:
    try:
        kept = json.loads((paths.sub("builds") / RUST_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        kept = {}
    kept = kept if isinstance(kept, dict) else {}
    if target_dir is not None:
        text = target_dir.strip()
        if text:
            folder = Path(text).expanduser()
            if not folder.is_absolute() or "\x00" in text:
                raise OpError("bad_request", "Give the Rust build folder as a full path, such as /home/you/rust-target, or leave it empty for each app's own.", "target_dir")
            if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
                raise OpError("bad_request", f"{folder} is a file or a link, not a folder: choose a folder, or a new name in one.", "target_dir")
            if not folder.parent.is_dir():
                raise OpError("bad_request", f"{folder.parent} does not exist, so the build could not make {folder.name} in it: make {folder.parent} first, or choose a folder that is there.", "target_dir")
            kept["target_dir"] = str(folder)
        else:
            kept.pop("target_dir", None)
    if jobs is not None:
        if jobs == 0:
            kept.pop("jobs", None)
        elif _jobs(jobs) is None:
            raise OpError("bad_request", f"Give jobs as a number from 1 to {JOBS_MAX}, or 0 for cargo's own choice.", "jobs")
        else:
            kept["jobs"] = jobs
    target = paths.sub("builds") / RUST_FILE
    tmp = target.with_name(f"rust.{os.getpid()}.{os.urandom(6).hex()}.tmp")
    tmp.write_text(json.dumps(kept, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, target)
    return rust_options()


def env_prefix(root: Path) -> str | None:
    for rel in ("setup/lib.sh", "setup/desktop_build", "setup/lib.bat", "setup/desktop_build.bat"):
        m = PREFIX_RE.search(_read(root / rel) or "")
        if m:
            return m.group(1)
    return None


def build_env(root: Path) -> tuple[dict, list[str]]:
    env = child_env()
    opts = rust_options()
    notes = []
    if opts["target_dir"]:
        env["CARGO_TARGET_DIR"] = opts["target_dir"]
        prefix = env_prefix(root)
        if prefix:
            env[f"{prefix}_CARGO_TARGET_DIR"] = opts["target_dir"]
        else:
            notes.append(f"the app's setup names no <APP>_CARGO_TARGET_DIR, so its own scripts may build Rust in src-tauri/target instead of {opts['target_dir']}")
    if opts["jobs"]:
        env["CARGO_BUILD_JOBS"] = str(opts["jobs"])
    return env, notes


def bundle_roots(root: Path) -> list[Path]:
    opts = rust_options()
    found = [Path(opts["target_dir"])] if opts["target_dir"] else []
    own = root / "src-tauri" / "target"
    return [*found, own] if own not in found else found


def frozen_engine(root: Path) -> Path | None:
    hits = [p for g in ENGINE_GLOBS for p in root.glob(g) if p.is_file() and not p.is_symlink() and os.access(p, os.X_OK)]
    return max(hits, key=lambda p: p.stat().st_mtime) if hits else None


def _size(path: Path) -> int:
    if path.is_file():
        return path.stat().st_size
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file() and not p.is_symlink())


def bundles(root: Path, since: float) -> list[dict]:
    out = []
    for base in bundle_roots(root):
        folder = base / "release" / "bundle"
        if not folder.is_dir():
            continue
        for kind in sorted(folder.iterdir()):
            if not kind.is_dir() or kind.is_symlink():
                continue
            for made in sorted(kind.iterdir()):
                label = BUNDLE_KINDS.get(made.suffix.lower())
                if label is None or made.is_symlink() or made.stat().st_mtime < since:
                    continue
                out.append({"name": made.name, "kind": label, "bytes": _size(made), "path": str(made)})
    return out


def limits() -> list[str]:
    here = {"linux": "Linux", "darwin": "macOS", "win32": "Windows"}.get(sys.platform, sys.platform)
    makes = {"linux": "a deb, an rpm and an AppImage", "darwin": "an app and a disk image", "win32": "an installer"}.get(sys.platform, "this system's bundles")
    others = [name for key, name in (("darwin", "macOS"), ("win32", "Windows"), ("linux", "Linux")) if key != sys.platform]
    return [
        f"The desktop build here makes {makes} for {here} only. {' and '.join(others)} bundles are made on those systems, and cannot be made on this one.",
        "Nothing is signed or notarised here: the bundles are unsigned, and the updater's files are not made.",
        "A release for every system, signed and notarised, is made by formai-build. FormAnything does not push, sign or start a release build.",
    ]


def desktop_config(folder: Path) -> Path:
    patch: dict = {"bundle": {"createUpdaterArtifacts": False}}
    if sys.platform == "darwin":
        patch["bundle"]["macOS"] = {"signingIdentity": None}
    elif os.name == "nt":
        patch["bundle"]["windows"] = {"certificateThumbprint": None, "signCommand": None}
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "desktop.tauri.json"
    target.write_text(json.dumps(patch, indent=2) + "\n", encoding="utf-8")
    return target


def takes_config(root: Path, launcher: str) -> bool:
    return any("--config" in (_read(root / rel) or "") for rel in (launcher, "setup/desktop_build", f"{launcher}.bat"))


def blocked(step: str, found: dict | None, root: Path | None = None) -> str | None:
    if paths.android():
        return "Android has no Node, Python or Rust for the build to run: build the app on a computer"
    if not found:
        return None
    missing = [found["needs"][n]["reason"] for n in needs(step, root) if n in found["needs"] and not found["needs"][n].get("ok")]
    return "; ".join(missing) or None
