import base64
import json
import os
import re
import secrets
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from app.services import agent_lookup, providers, settings

WINDOWS = sys.platform.startswith("win")
PROGRAMS: dict = agent_lookup.PROGRAMS
KINDS = ("claude", "codex", "cursor", "antigravity", "grok", "opencode", "ollama")
agent_lookup.register("opencode", "OpenCode", ("opencode",), setting="opencodeBin", install="curl -fsSL https://opencode.ai/install | bash",
                      install_windows="npm install -g opencode-ai", home=(".opencode/bin",), windows=("home:.opencode/bin",))
agent_lookup.register("ollama", "Ollama", ("ollama",), setting="ollamaBin", install="curl -fsSL https://ollama.com/install.sh | sh",
                      install_windows="irm https://ollama.com/install.ps1 | iex", windows=("local:Programs/Ollama",), mac_files=("Ollama.app/Contents/Resources/ollama",))
agent_lookup.PROGRAMS["grok"]["title"] = "Grok Build"
STATUS_SIGNED = ("claude", "codex")
SHELL_WAIT = 10.0
CHECK_WAIT = 15.0
STATUS_KEEP = 60.0

_lock = threading.RLock()
_status: dict = {"at": 0.0, "value": None, "warming": False}

Found = agent_lookup.Found
Unsafe = agent_lookup.CommandLineRefused


def install(kind: str) -> str:
    return agent_lookup.install(kind)


def install_argv(kind: str, env: dict | None = None) -> list[str]:
    return agent_lookup.install_argv(kind, env)


def override(kind: str) -> str:
    return f"FORMANYTHING_{kind.upper()}_BIN"


def folders(kind: str) -> list[Path]:
    return agent_lookup.folders(kind)


def shell_path(fresh: bool = False) -> list[str]:
    return agent_lookup.shell_path(None, SHELL_WAIT, fresh)[0]


def find(kind: str, fresh: bool = False) -> Found:
    return agent_lookup.find(kind, override_vars=(override(kind),), shell_timeout=SHELL_WAIT, fresh=fresh)


def child_env(path: str | None = None, base: dict | None = None, extra: dict | None = None) -> dict:
    return agent_lookup.child_env(path, base, extra, shell_timeout=SHELL_WAIT)


def windows_argv(words: list[str], env: dict | None = None) -> list[str]:
    return agent_lookup.start_argv(words, env, "win32")


def start_argv(cmd: list, env: dict | None = None) -> list[str]:
    return agent_lookup.start_argv(cmd, env)


def run(cmd: list, env: dict, timeout: float = CHECK_WAIT) -> subprocess.CompletedProcess:
    return agent_lookup.run(cmd, env, timeout)


def check(found: Found, fresh: bool = False) -> Found:
    return agent_lookup.check(found, child_env(found.path) if found.path else None, CHECK_WAIT, fresh)


def located(kind: str, fresh: bool = False) -> Found:
    return check(find(kind, fresh), fresh)


def usable(kind: str) -> Found:
    found = located(kind)
    return found if found.state == "runs" else located(kind, fresh=True)


def sentence(found: Found) -> str:
    return agent_lookup.sentence(found, install(found.program))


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
    out = {"installed": found.state == "runs", "version": found.version, "install": install(found.program), "signedIn": signed_in, "label": found.title}
    if found.state == "broken":
        out["note"] = sentence(found)
    return out


def install_tab(kind: str, cols: int, rows: int) -> dict:
    from app.services import terminal

    if kind not in KINDS:
        raise terminal.Refusal("bad_request", f"There is no agent program called {kind}.", "kind")
    env = terminal.base_env()
    argv = install_argv(kind, env)
    if not argv:
        raise terminal.Refusal("no_install", f"FormAnything has no install command for {PROGRAMS[kind]['title']} on this computer.", "kind")
    title = f"Install {PROGRAMS[kind]['title']}"
    running = next((s for s in terminal.SESSIONS.values() if s.kind == "shell" and s.alive and s.title == title), None)
    if running is not None:
        return running.describe()
    session = terminal.open_session(str(Path.home()), cols, rows, title, argv, env, "shell")

    def forget() -> None:
        agent_lookup.forget()
        with _lock:
            _status["value"] = None

    session.on_close.append(forget)
    threading.Thread(target=_forget_after, args=(session, forget), name=f"install-{session.id}", daemon=True).start()
    return session.describe() | {"install": install(kind)}


def _forget_after(session, forget) -> None:
    while session.alive:
        time.sleep(1.0)
    forget()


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
    if not out["ollama"]["installed"]:
        address = ollama_address()
        if providers.answers(address):
            out["ollama"]["note"] = f"An Ollama server answers at {address}. Choose Ollama in Preferences, Providers to use its models in the Assistant tab."
    with _lock:
        _status["value"], _status["at"] = out, time.time()
    return out


TABS = ("codex", "cursor", "antigravity", "grok", "opencode", "ollama")
OPENCODE_VAR = "OPENCODE_CONFIG"
OLLAMA_WAIT = 15.0
SERVERS_FILES = {"cursor": (".cursor", "mcp.json"), "antigravity": (".gemini", "config", "mcp_config.json"), "grok": (".mcp.json",)}
TYPED_FIRST = ("grok", "opencode")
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
    if kind in ("antigravity", "grok"):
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


def codex_args(note: str | None) -> list[str]:
    from app.services import claude_code

    own = claude_code.own_command()
    key = f"mcp_servers.{claude_code.TAB_SERVER}"
    return ["-c", f"{key}.command={json.dumps(own[0])}", "-c", f"{key}.args={json.dumps(own[1:])}",
            "-c", f"{key}.env_vars={json.dumps(list(claude_code.TAB_VARS))}", "-c", f"{key}.startup_timeout_sec=90",
            "-c", f"{key}.tool_timeout_sec=600", *(["-c", f"developer_instructions={json.dumps(note)}"] if note else [])]


def with_message(kind: str, args: list[str], message: str | None) -> list[str]:
    if not message or kind in TYPED_FIRST:
        return args
    if kind == "cursor":
        return ["agent", *args, "--", message]
    if kind == "antigravity":
        return [f"--prompt-interactive={message}", *args]
    return [*args, "--", message]


def ollama_address() -> str:
    found = providers.find(providers.normalised(settings.section("providers")), "ollama")
    return (found or {}).get("base_url") or providers.preset("ollama").base_url


def ollama_model(path: str, env: dict) -> str | None:
    chosen = (providers.find(providers.normalised(settings.section("providers")), "ollama") or {}).get("model")
    if chosen:
        return chosen
    try:
        out = run([path, "list"], env, OLLAMA_WAIT)
    except (OSError, subprocess.SubprocessError, Unsafe):
        return None
    rows = [line.split()[0] for line in (out.stdout or "").splitlines()[1:] if line.strip()]
    return rows[0] if rows else None


def open_ollama(path: str, port: int, folder: str, cols: int, rows: int, title: str | None, sid: str) -> dict:
    from app.services import terminal

    env = child_env(path, base=terminal.base_env(port))
    model = ollama_model(path, env)
    try:
        argv = start_argv([path, "run", model] if model else [path, "list"], env)
        session = terminal.open_session(folder, cols, rows, title or PROGRAMS["ollama"]["title"], argv, env, "ollama", sid)
    except (OSError, Unsafe) as exc:
        raise terminal.Refusal("start_failed", f"Ollama could not start: {exc}")
    return session.describe()


def opencode_file() -> Path:
    from app.services import claude_code, paths

    own = claude_code.own_command()
    entry = {"type": "local", "command": own, "environment": {name: "{env:" + name + "}" for name in claude_code.TAB_VARS}}
    folder = paths.home() / LEDGER_FOLDER
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    made = folder / f"opencode-{secrets.token_hex(8)}.json"
    _replace(made, {"$schema": "https://opencode.ai/config.json", "mcp": {"servers": {claude_code.TAB_SERVER: entry}}})
    return made


def drop_opencode(made: Path | None) -> None:
    if made is None:
        return
    try:
        made.unlink()
    except OSError:
        return


def open_tab(kind: str, port: int, project: str | None, cols: int, rows: int, prompt: str | None = None,
             folder: str | None = None, title: str | None = None) -> dict:
    from app.services import claude_code, terminal

    if kind not in TABS:
        raise terminal.Refusal("bad_request", f"There is no agent program called {kind}.", "kind")
    path = claude_code.found_or_refuse(kind)
    folder = folder or terminal.folder_for(project)
    sid = terminal.new_id()
    if kind == "ollama":
        return open_ollama(path, port, folder, cols, rows, title, sid)
    token = terminal.issue_token(sid)
    env = child_env(path, base=terminal.base_env(port), extra=claude_code.tab_env(port, token))
    made = opencode_file() if kind == "opencode" else None
    if made:
        env[OPENCODE_VAR] = str(made)
    extra = codex_args(claude_code.note(folder, project, PROGRAMS[kind]["title"])) if kind == "codex" else []
    lent = servers_file(kind, Path.home() if kind in USER_LENT else Path(folder)) if kind in SERVERS_FILES else None
    entry = tab_entry(kind, port, token)
    typed = prompt if prompt and kind in TYPED_FIRST else None
    try:
        try:
            argv = start_argv([path, *with_message(kind, extra, prompt)], env)
        except Unsafe:
            if kind == "codex":
                extra = codex_args(None)
            try:
                argv = start_argv([path, *with_message(kind, extra, prompt)], env)
            except Unsafe:
                if not prompt:
                    raise
                argv, typed = start_argv([path, *extra], env), prompt
    except Unsafe as exc:
        terminal.revoke_token(token)
        drop_opencode(made)
        raise terminal.Refusal("start_failed", f"{PROGRAMS[kind]['title']} was not started: {exc}.")
    try:
        if lent:
            lend(lent, claude_code.TAB_SERVER, entry)
        session = terminal.open_session(folder, cols, rows, title or PROGRAMS[kind]["title"], argv, env, kind, sid)
    except BaseException as exc:
        terminal.revoke_token(token)
        drop_opencode(made)
        if lent:
            give_back(lent, claude_code.TAB_SERVER, entry)
        if isinstance(exc, OSError):
            raise terminal.Refusal("start_failed", f"{PROGRAMS[kind]['title']} could not start: {exc}")
        raise
    session.on_close.append(lambda: terminal.revoke_token(token))
    if made:
        session.on_close.append(lambda: drop_opencode(made))
    if lent:
        session.on_close.append(lambda: give_back(lent, claude_code.TAB_SERVER, entry))
    if typed:
        terminal.type_when_ready(session, typed.replace("\r\n", "\n").replace("\r", "\n") + "\r")
    return session.describe()
