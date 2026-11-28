import base64
import json
import os
import re
import secrets
import shutil
import signal
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

WINDOWS = sys.platform.startswith("win")
PROGRAMS: dict = {
    "claude": {"title": "Claude Code", "names": ("claude",),
               "install": "curl -fsSL https://claude.ai/install.sh | bash", "install_windows": "irm https://claude.ai/install.ps1 | iex",
               "home": (".claude/local", ".claude/bin")},
    "codex": {"title": "Codex", "names": ("codex",), "install": "npm install -g @openai/codex"},
    "cursor": {"title": "Cursor", "names": ("cursor-agent",), "install": "curl https://cursor.com/install -fsS | bash",
               "home": (".local/share/cursor-agent/versions/*",)},
    "antigravity": {"title": "Antigravity", "names": ("agy",),
                    "install": "curl -fsSL https://antigravity.google/cli/install.sh | bash",
                    "install_windows": "irm https://antigravity.google/cli/install.ps1 | iex"},
}
KINDS = tuple(PROGRAMS)
STATUS_SIGNED = ("claude", "codex")
KEEP_CLAUDE = frozenset({"CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CONFIG_DIR"})
ENDINGS = (".exe", ".cmd", ".bat") if WINDOWS else ("",)
MARK = "__FORMANYTHING_PATH__"
SHELL_WAIT = 10.0
CHECK_WAIT = 15.0
STATUS_KEEP = 60.0
RETRY = 60.0

_lock = threading.RLock()
_shell: dict = {}
_checked: dict = {}
_status: dict = {"at": 0.0, "value": None, "warming": False}


@dataclass
class Found:
    kind: str
    title: str
    path: str | None = None
    state: str = "missing"
    version: str | None = None
    error: str = ""
    looked: list[str] = field(default_factory=list)


def install(kind: str) -> str:
    spec = PROGRAMS[kind]
    return (spec.get("install_windows") if WINDOWS else "") or spec.get("install", "")


def override(kind: str) -> str:
    return f"FORMANYTHING_{kind.upper()}_BIN"


def _runnable(path: Path) -> bool:
    return path.is_file() and (WINDOWS or os.access(path, os.X_OK))


def _newest(base: Path) -> list[Path]:
    try:
        dirs = [d for d in base.iterdir() if d.is_dir()]
    except OSError:
        return []
    return sorted(dirs, key=lambda d: tuple(int(x) for x in re.findall(r"\d+", d.name)) or (0,), reverse=True)


def folders(kind: str) -> list[Path]:
    home = Path.home()
    out: list[Path] = []
    for key in ("NPM_CONFIG_PREFIX", "npm_config_prefix"):
        if os.environ.get(key):
            out.append(Path(os.environ[key]) if WINDOWS else Path(os.environ[key]) / "bin")
    if WINDOWS:
        roaming = Path(os.environ.get("APPDATA") or home / "AppData" / "Roaming")
        local = Path(os.environ.get("LOCALAPPDATA") or home / "AppData" / "Local")
        out += [home / ".local" / "bin", roaming / "npm", local / "npm", local / "pnpm", home / ".bun" / "bin", home / ".volta" / "bin",
                home / ".claude" / "local", home / ".claude" / "bin", local / "Programs" / "claude"]
        return list(dict.fromkeys(out))
    out += [home / ".local" / "bin", home / ".npm-global" / "bin", home / ".bun" / "bin", home / ".volta" / "bin", home / ".local" / "share" / "pnpm"]
    out += [d / "bin" for d in _newest(home / ".nvm" / "versions" / "node")]
    out += [d / "bin" for d in _newest(home / ".asdf" / "installs" / "nodejs")]
    for place in PROGRAMS[kind].get("home", ()):
        base, star, _ = place.partition("*")
        out += _newest(home / base.strip("/")) if star else [home / place]
    if sys.platform == "darwin":
        out += [Path("/opt/homebrew/bin"), Path("/usr/local/bin"), Path("/opt/local/bin")]
    else:
        out += [Path("/usr/local/bin"), Path("/usr/bin"), Path("/snap/bin"), Path("/home/linuxbrew/.linuxbrew/bin")]
    return list(dict.fromkeys(out))


def login_shell() -> str:
    chosen = os.environ.get("SHELL")
    if chosen:
        return chosen
    if sys.platform == "darwin" and os.path.exists("/bin/zsh"):
        return "/bin/zsh"
    return shutil.which("bash") or "/bin/sh"


def _ask_shell(shell: str, flags: list[str]) -> list[str] | None:
    script = f'printf "%s%s%s" {MARK} "$PATH" {MARK}'
    try:
        proc = subprocess.Popen([shell, *flags, "-c", script], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                text=True, errors="replace", start_new_session=True)
    except OSError:
        return None
    try:
        out, _ = proc.communicate(timeout=SHELL_WAIT)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except (OSError, AttributeError):
            proc.kill()
        return None
    hit = re.search(re.escape(MARK) + "(.*?)" + re.escape(MARK), out or "", re.S)
    parts = [p for p in hit.group(1).split(os.pathsep) if p] if hit else []
    return parts or None


def shell_path(fresh: bool = False) -> list[str]:
    if WINDOWS:
        return []
    with _lock:
        if _shell and not fresh and (_shell["path"] or time.monotonic() - _shell["at"] < RETRY):
            return list(_shell["path"])
        shell = login_shell()
        path = _ask_shell(shell, ["-l", "-i"]) or _ask_shell(shell, ["-l"]) or []
        _shell.update(path=list(path), at=time.monotonic())
        return list(path)


def _on_path(kind: str, path: str) -> str | None:
    for name in PROGRAMS[kind]["names"]:
        hit = shutil.which(name, path=path) if path else None
        if hit:
            return os.path.abspath(hit)
    return None


def find(kind: str, fresh: bool = False) -> Found:
    spec = PROGRAMS[kind]
    found = Found(kind, spec["title"])
    chosen = (os.environ.get(override(kind)) or "").strip()
    if chosen and _runnable(Path(chosen).expanduser()):
        found.path, found.state = str(Path(chosen).expanduser()), "found"
        return found
    hit = _on_path(kind, os.environ.get("PATH", ""))
    if hit:
        found.path, found.state = hit, "found"
        return found
    found.looked.append("the engine's PATH")
    for folder in folders(kind):
        for name in spec["names"]:
            for ending in ENDINGS:
                place = folder / (name + ending)
                if _runnable(place):
                    found.path, found.state = str(place), "found"
                    return found
    found.looked.append("the usual install folders")
    hit = _on_path(kind, os.pathsep.join(shell_path(fresh)))
    if hit:
        found.path, found.state = hit, "found"
        return found
    found.looked.append("your shell's PATH")
    return found


def child_env(path: str | None = None, base: dict | None = None, extra: dict | None = None) -> dict:
    base = dict(os.environ if base is None else base)
    env = {k: v for k, v in base.items() if not k.startswith("CLAUDE") or k in KEEP_CLAUDE}
    for name in ("LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH"):
        original = base.get(name + "_ORIG")
        if original is not None:
            env[name] = original
        elif getattr(sys, "frozen", False):
            env.pop(name, None)
    known = [str(f) for kind in PROGRAMS for f in folders(kind) if f.is_dir()]
    parts = ([str(Path(path).parent)] if path else []) + shell_path() + known + base.get("PATH", "").split(os.pathsep)
    env["PATH"] = os.pathsep.join(dict.fromkeys(p for p in parts if p))
    env.update(extra or {})
    return env


BATCH = (".cmd", ".bat")
SHIM_TARGET = re.compile(r'"%~?dp0%?\\?([^"%\r\n]+)"[ \t]*%\*')
NEVER_TO_CMD = frozenset('"%^!\r\n\0')
QUOTED_ONLY = frozenset("&|<>()")
POSIX_SHELLS = ("sh", "bash", "zsh", "dash", "ksh", "mksh", "ash", "yash")
EXEC_WORDS = 'exec "$0" "$@"'


class Unsafe(ValueError):
    pass


def shim(path: str, env: dict | None = None) -> list[str] | None:
    try:
        with open(path, "rb") as f:
            text = f.read(16384).decode("utf-8", "replace")
    except OSError:
        return None
    hits = [h for h in SHIM_TARGET.findall(text) if not h.lower().endswith("node.exe")]
    if not hits:
        return None
    folder = Path(path).parent
    target = (folder / hits[-1].replace("\\", os.sep)).resolve()
    if not target.is_file():
        return None
    if target.suffix.lower() == ".exe":
        return [str(target)]
    beside = folder / "node.exe"
    node = str(beside) if beside.is_file() else shutil.which("node", path=(env or os.environ).get("PATH"))
    return [node, str(target)] if node else None


def cmd_reads_literally(word: str) -> bool:
    if any(ch in NEVER_TO_CMD for ch in word):
        return False
    return not any(ch in QUOTED_ONLY for ch in word) or any(ch in " \t" for ch in word)


def windows_argv(words: list[str], env: dict | None = None) -> list[str]:
    if not words[0].lower().endswith(BATCH):
        return words
    direct = shim(words[0], env)
    if direct:
        return [*direct, *words[1:]]
    bad = [w for w in words if not cmd_reads_literally(w)]
    if bad:
        raise Unsafe(f"{Path(words[0]).name} is a batch file, and the command interpreter would read part of {bad[0][:60]!r} as its own syntax, so it was not started with it")
    return [(env or os.environ).get("COMSPEC") or "cmd.exe", "/d", "/v:off", "/c", "call", *words]


def start_argv(cmd: list, env: dict | None = None) -> list[str]:
    words = [str(c) for c in cmd]
    if WINDOWS:
        return windows_argv(words, env)
    shell = login_shell()
    if Path(shell).name in POSIX_SHELLS:
        return [shell, "-l", "-c", EXEC_WORDS, *words]
    return ["/bin/sh", "-c", EXEC_WORDS, *words]


def run(cmd: list, env: dict, timeout: float = CHECK_WAIT) -> subprocess.CompletedProcess:
    return subprocess.run(start_argv(cmd, env), capture_output=True, text=True, errors="replace", timeout=timeout, env=env, stdin=subprocess.DEVNULL)


def _last_line(text: str) -> str:
    lines = [line.strip() for line in (text or "").splitlines() if line.strip()]
    return lines[-1][:300] if lines else ""


def _version(text: str) -> str | None:
    words = (text or "").split()
    return next((w for w in words if any(ch.isdigit() for ch in w)), words[0] if words else None)


def check(found: Found, fresh: bool = False) -> Found:
    if not found.path:
        return found
    try:
        st = os.stat(found.path)
        key = (found.path, st.st_mtime_ns, st.st_size)
    except OSError:
        key = (found.path, 0, 0)
    with _lock:
        kept = None if fresh else _checked.get(key)
    if kept is not None and kept[0] != "runs" and time.monotonic() - kept[3] >= RETRY:
        kept = None
    if kept is None:
        try:
            out = run([found.path, "--version"], child_env(found.path))
            if out.returncode == 0:
                kept = ("runs", _version(out.stdout), "", time.monotonic())
            else:
                kept = ("broken", None, _last_line(out.stderr) or _last_line(out.stdout) or f"it ended with code {out.returncode}", time.monotonic())
        except subprocess.TimeoutExpired:
            kept = ("broken", None, f"it gave no answer to --version in {CHECK_WAIT:g} seconds", time.monotonic())
        except OSError as exc:
            kept = ("broken", None, exc.strerror or str(exc), time.monotonic())
        except Unsafe as exc:
            kept = ("broken", None, str(exc), time.monotonic())
        with _lock:
            _checked[key] = kept
    found.state, found.version, found.error = kept[0], kept[1], kept[2]
    return found


def located(kind: str, fresh: bool = False) -> Found:
    return check(find(kind, fresh), fresh)


def usable(kind: str) -> Found:
    found = located(kind)
    return found if found.state == "runs" else located(kind, fresh=True)


def sentence(found: Found) -> str:
    if found.state == "missing":
        return f"{found.title} was not found. Looked in {', '.join(found.looked)}. Install it with: {install(found.kind)}"
    if found.state == "broken":
        return f"{found.title} was found at {found.path} but does not start: {found.error}."
    return f"{found.title} is at {found.path}."


def claude_signed_in(path: str) -> bool | None:
    if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        return True
    try:
        out = run([path, "auth", "status"], child_env(path))
    except (OSError, subprocess.SubprocessError):
        return None
    try:
        data = json.loads(out.stdout)
    except ValueError:
        return None
    return bool(data.get("loggedIn")) if isinstance(data, dict) and "loggedIn" in data else None


def codex_signed_in(path: str) -> bool | None:
    try:
        out = run([path, "login", "status"], child_env(path))
    except (OSError, subprocess.SubprocessError):
        return None
    said = (out.stdout + "\n" + out.stderr).lower()
    if out.returncode == 0 and "logged in" in said and "not logged in" not in said:
        return True
    return False if "not logged in" in said else None


def cursor_signed_in(path: str) -> bool | None:
    if os.environ.get("CURSOR_API_KEY"):
        return True
    try:
        out = run([path, "status"], child_env(path))
    except (OSError, subprocess.SubprocessError, Unsafe):
        return None
    said = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", out.stdout + "\n" + out.stderr).lower()
    if "not logged in" in said or "not authenticated" in said:
        return False
    return True if out.returncode == 0 and "logged in" in said else None


def signed_in(kind: str, path: str) -> bool | None:
    if kind == "claude":
        return claude_signed_in(path)
    if kind == "codex":
        return codex_signed_in(path)
    if kind == "cursor":
        return cursor_signed_in(path)
    return None


def describe(found: Found, signed_in: bool | None = None) -> dict:
    out = {"installed": found.state == "runs", "version": found.version, "install": install(found.kind), "signedIn": signed_in, "label": found.title}
    if found.state == "broken":
        out["note"] = sentence(found)
    return out


def warm() -> None:
    with _lock:
        if _status["warming"]:
            return
        _status["warming"] = True
    threading.Thread(target=status, name="agent-programs-warm", daemon=True).start()


def status(fresh: bool = False) -> dict:
    with _lock:
        if not fresh and _status["value"] is not None and time.time() - _status["at"] < STATUS_KEEP:
            return _status["value"]
    def one(kind: str) -> tuple[str, dict]:
        found = located(kind, fresh)
        signed = signed_in(kind, found.path) if kind in STATUS_SIGNED and found.state == "runs" and found.path else None
        return kind, describe(found, signed)

    with ThreadPoolExecutor(max_workers=len(KINDS), thread_name_prefix="agent-status") as pool:
        out = dict(pool.map(one, KINDS))
    with _lock:
        _status["value"], _status["at"] = out, time.time()
    return out


TABS = ("codex", "cursor", "antigravity")
SERVERS_FILES = {"cursor": (".cursor", "mcp.json"), "antigravity": (".gemini", "config", "mcp_config.json")}
USER_LENT = ("cursor", "antigravity")
LEDGER_FOLDER = "AgentTokens"
LEASE_VAR = "FORMANYTHING_DOCK_LEASE"
_files_lock = threading.Lock()
_lent: dict[str, dict] = {}
_swept = {"done": False}


def lent_in(root: Path) -> list[dict]:
    from app.services import claude_code

    with _files_lock:
        held = {k: json.loads(json.dumps({"data": v["data"], "made": [str(p) for p in v["made"]]})) for k, v in _lent.items()}
    out = []
    for key, h in held.items():
        path = Path(key)
        try:
            rel = path.resolve().relative_to(root.resolve()).as_posix()
            data = _read_servers(path)
        except (OSError, ValueError):
            continue
        before = json.loads(json.dumps(h["data"]))
        now = json.loads(json.dumps(data))
        for side in (before, now):
            side.setdefault("mcpServers", {}).pop(claude_code.TAB_SERVER, None)
        if before != now:
            continue
        kind = next((k for k, parts in SERVERS_FILES.items() if rel.endswith("/".join(parts))), "")
        made = [Path(m).resolve().relative_to(root.resolve()).as_posix() + "/" for m in h["made"] if Path(m).resolve().is_relative_to(root.resolve())]
        out.append({"file": rel, "folders": made, "server": claude_code.TAB_SERVER, "program": PROGRAMS.get(kind, {}).get("title", kind)})
    return out


def servers_file(kind: str, folder: Path) -> Path:
    parts = SERVERS_FILES[kind]
    return folder.joinpath(*parts)


def _read_servers(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8") or "{}") if path.exists() else {}
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers", {}), dict):
        raise OSError(f"{path} is not an MCP servers file FormAnything can read, so it was left alone")
    return data


def _replace(path: Path, data: dict, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + f".part-{os.getpid()}")
    with os.fdopen(os.open(part, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode), "w", encoding="utf-8") as f:
        f.write(json.dumps(data, indent=2) + "\n")
    os.chmod(part, mode)
    os.replace(part, path)


def tab_entry(kind: str, port: int, token: str) -> dict:
    from app.services import claude_code

    own = claude_code.own_command()
    if kind == "antigravity":
        env = {}
    else:
        env = {name: "${env:" + name + "}" for name in claude_code.TAB_VARS}
    return {"command": own[0], "args": own[1:], "env": env}


def _alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if pid == os.getpid():
        return True
    if WINDOWS:
        import ctypes

        kernel = ctypes.windll.kernel32
        handle = kernel.OpenProcess(0x1000, False, pid)
        if not handle:
            return False
        code = ctypes.c_ulong()
        ok = kernel.GetExitCodeProcess(handle, ctypes.byref(code))
        kernel.CloseHandle(handle)
        return bool(ok) and code.value == 259
    try:
        os.kill(pid, 0)
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def _ledger() -> Path:
    from app.services import paths

    return paths.home() / LEDGER_FOLDER


def _note_lent(path: Path, name: str, held: dict) -> None:
    folder = _ledger()
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    record = {"file": str(path), "name": name, "lease": held["lease"], "pid": os.getpid(), "made_file": held["before"] is None,
              "made": [str(p) for p in held["made"]], "mode": held["mode"], "prior": held["data"].get("mcpServers", {}).get(name),
              "before": base64.b64encode(held["before"]).decode("ascii") if held["before"] is not None else None}
    with os.fdopen(os.open(folder / f"lent-{held['lease']}.json", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        f.write(json.dumps(record))


def _forget_lent(held: dict) -> None:
    try:
        (_ledger() / f"lent-{held['lease']}.json").unlink()
    except OSError:
        return


def sweep_lent() -> list[str]:
    cleaned: list[str] = []
    try:
        records = sorted(_ledger().glob("lent-*.json"))
    except OSError:
        return cleaned
    for note in records:
        try:
            rec = json.loads(note.read_text(encoding="utf-8"))
            pid, path, name, lease = int(rec.get("pid") or 0), Path(rec["file"]), str(rec["name"]), str(rec["lease"])
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if _alive(pid):
            continue
        with _files_lock:
            try:
                data = _read_servers(path) if path.is_file() else None
                servers = data.get("mcpServers", {}) if data else {}
                mine = servers.get(name)
                if data is not None and isinstance(mine, dict) and isinstance(mine.get("env"), dict) and mine["env"].get(LEASE_VAR) == lease:
                    if isinstance(rec.get("prior"), dict):
                        servers[name] = rec["prior"]
                    else:
                        del servers[name]
                    if rec.get("made_file") and not servers and set(data) <= {"mcpServers"}:
                        path.unlink()
                        for folder in rec.get("made") or []:
                            try:
                                Path(folder).rmdir()
                            except OSError:
                                pass
                    else:
                        original = base64.b64decode(rec["before"]) if rec.get("before") else None
                        if original is not None and json.loads(original or b"{}") == data:
                            part = path.with_name(path.name + f".part-{os.getpid()}")
                            part.write_bytes(original)
                            os.chmod(part, rec.get("mode") or 0o644)
                            os.replace(part, path)
                        else:
                            _replace(path, data, rec.get("mode") or 0o600)
                    cleaned.append(str(path))
            except (OSError, ValueError):
                pass
        try:
            note.unlink()
        except OSError:
            pass
    return cleaned


def sweep_once() -> None:
    if not _swept["done"]:
        _swept["done"] = True
        sweep_lent()


def lend(path: Path, name: str, entry: dict) -> None:
    sweep_once()
    with _files_lock:
        data = _read_servers(path)
        held = _lent.get(str(path))
        if held is None:
            before = path.read_bytes() if path.exists() else None
            held = {"before": before, "data": json.loads(json.dumps(data)), "mode": path.stat().st_mode & 0o777 if before is not None else None,
                    "made": [p for p in (path.parent,) if not p.exists()], "users": 0, "lease": secrets.token_hex(8)}
            _note_lent(path, name, held)
            _lent[str(path)] = held
        entry.setdefault("env", {})[LEASE_VAR] = held["lease"]
        data.setdefault("mcpServers", {})[name] = entry
        _replace(path, data)
        held["users"] += 1


def give_back(path: Path, name: str, entry: dict) -> None:
    with _files_lock:
        held = _lent.get(str(path))
        if held is not None:
            held["users"] -= 1
            if held["users"] > 0:
                return
            _lent.pop(str(path), None)
            _forget_lent(held)
        try:
            data = _read_servers(path)
        except (OSError, ValueError):
            return
        servers = data.get("mcpServers", {})
        if name not in servers or (held is None and servers.get(name) != entry):
            return
        prior = (held["data"].get("mcpServers", {}) if held else {}).get(name)
        expected = json.loads(json.dumps(held["data"])) if held else None
        if expected is not None:
            expected.setdefault("mcpServers", {})[name] = servers[name]
        try:
            if held is not None and data == expected and held["before"] is None:
                path.unlink()
                for folder in held["made"]:
                    folder.rmdir()
            elif held is not None and data == expected:
                part = path.with_name(path.name + f".part-{os.getpid()}")
                part.write_bytes(held["before"])
                os.chmod(part, held["mode"] or 0o644)
                os.replace(part, path)
            else:
                if prior is None:
                    del servers[name]
                else:
                    servers[name] = prior
                _replace(path, data)
        except (OSError, ValueError):
            return


def codex_args(note: str) -> list[str]:
    from app.services import claude_code

    own = claude_code.own_command()
    key = f"mcp_servers.{claude_code.TAB_SERVER}"
    return ["-c", f"{key}.command={json.dumps(own[0])}", "-c", f"{key}.args={json.dumps(own[1:])}",
            "-c", f"{key}.env_vars={json.dumps(list(claude_code.TAB_VARS))}", "-c", f"{key}.startup_timeout_sec=90",
            "-c", f"{key}.tool_timeout_sec=600", "-c", f"developer_instructions={json.dumps(note)}"]


def with_message(kind: str, args: list[str], message: str | None) -> list[str]:
    if not message:
        return args
    if kind == "cursor":
        return ["agent", *args, "--", message]
    if kind == "antigravity":
        return [f"--prompt-interactive={message}", *args]
    return [*args, "--", message]


def open_tab(kind: str, port: int, project: str | None, cols: int, rows: int, prompt: str | None = None,
             folder: str | None = None, title: str | None = None) -> dict:
    from app.services import claude_code, terminal

    if kind not in TABS:
        raise terminal.Refusal("bad_request", f"There is no agent program called {kind}.", "kind")
    path = claude_code.found_or_refuse(kind)
    folder = folder or terminal.folder_for(project)
    sid = terminal.new_id()
    token = terminal.issue_token(sid)
    env = child_env(path, base=terminal.base_env(port), extra=claude_code.tab_env(port, token))
    extra = codex_args(claude_code.note(folder, project, PROGRAMS[kind]["title"])) if kind == "codex" else []
    lent = servers_file(kind, Path.home() if kind in USER_LENT else Path(folder)) if kind in SERVERS_FILES else None
    entry = tab_entry(kind, port, token)
    typed = None
    try:
        try:
            argv = start_argv([path, *with_message(kind, extra, prompt)], env)
        except Unsafe:
            if not prompt:
                raise
            argv, typed = start_argv([path, *extra], env), prompt
    except Unsafe as exc:
        terminal.revoke_token(token)
        raise terminal.Refusal("start_failed", f"{PROGRAMS[kind]['title']} was not started: {exc}.")
    try:
        if lent:
            lend(lent, claude_code.TAB_SERVER, entry)
        session = terminal.open_session(folder, cols, rows, title or PROGRAMS[kind]["title"], argv, env, kind, sid)
    except BaseException as exc:
        terminal.revoke_token(token)
        if lent:
            give_back(lent, claude_code.TAB_SERVER, entry)
        if isinstance(exc, OSError):
            raise terminal.Refusal("start_failed", f"{PROGRAMS[kind]['title']} could not start: {exc}")
        raise
    session.on_close.append(lambda: terminal.revoke_token(token))
    if lent:
        session.on_close.append(lambda: give_back(lent, claude_code.TAB_SERVER, entry))
    if typed:
        terminal.type_when_ready(session, typed.replace("\r\n", "\n").replace("\r", "\n") + "\r")
    return session.describe()
