import asyncio
import atexit
import hmac
import os
import re
import secrets
import shutil
import threading
import time
import uuid
from collections import deque
from pathlib import Path

from app.services import paths, projects
from app.services.errors import OpError

try:
    if os.name == "nt":
        from winpty import PtyProcess
    else:
        from ptyprocess import PtyProcessUnicode as PtyProcess
except ImportError:
    PtyProcess = None

DOCK_CONTRACT = "2.3.1"
DEFAULT_PORT = 8269
SCROLLBACK = 256 * 1024
QUEUE_MAX = 4000
MIN_COLS, MAX_COLS = 10, 500
MIN_ROWS, MAX_ROWS = 4, 200
MAX_TABS = 16
KINDS = ("shell", "claude", "codex", "cursor", "antigravity", "grok", "opencode", "ollama", "agent")
AGENT_TITLE = "Agent calls"
SECRET_RE = re.compile(r"^FORMANYTHING_.*(KEY|TOKEN|SECRET|PASSWORD)")
DROPPED = ("FORMANYTHING_WINDOW_KEY_STDOUT", "FORMANYTHING_INPROCESS", "FORMANYTHING_WINDOW_CLAIM")

REFUSALS = {
    "bad_request": 400,
    "window_key": 403,
    "no_terminal": 404,
    "no_question": 404,
    "folder_missing": 404,
    "no_install": 404,
    "not_installed": 409,
    "not_running": 409,
    "busy": 429,
    "start_failed": 500,
    "no_pty": 501,
}


class Refusal(Exception):
    def __init__(self, code: str, message: str, field: str | None = None) -> None:
        super().__init__(message)
        self.code = code if code in REFUSALS else "bad_request"
        self.message = message
        self.field = field

    @property
    def status(self) -> int:
        return REFUSALS[self.code]

    def body(self) -> dict:
        return {"detail": self.message, "error": {"code": self.code, "message": self.message, "field": self.field}}


class Session:
    def __init__(self, sid: str, title: str, cwd: str, kind: str, argv: list[str] | None, env: dict | None) -> None:
        self.id = sid
        self.title = title
        self.cwd = cwd
        self.kind = kind
        self.argv = argv
        self.env = env
        self.proc = None
        self.alive = False
        self.chunks: deque[str] = deque()
        self.size = 0
        self.subscribers: set[asyncio.Queue] = set()
        self.lock = threading.Lock()
        self.gen = 0
        self.cols = 100
        self.rows = 30
        self.on_close: list = []
        self.code: int | None = None
        self.signal: int | None = None

    def describe(self) -> dict:
        out = {"id": self.id, "title": self.title, "alive": self.alive, "kind": self.kind, "tip": self.cwd}
        if not self.alive:
            out["code"], out["signal"] = self.code, self.signal
        return out

    def ended(self) -> dict:
        return {"type": "exit", "code": self.code, "signal": self.signal}

    def keep(self, text: str) -> None:
        with self.lock:
            self.chunks.append(text)
            self.size += len(text)
            while self.size > SCROLLBACK and len(self.chunks) > 1:
                self.size -= len(self.chunks.popleft())

    def scrollback(self) -> str:
        with self.lock:
            return "".join(self.chunks)

    def clear(self) -> None:
        with self.lock:
            self.chunks.clear()
            self.size = 0


SESSIONS: dict[str, Session] = {}
TOKENS: dict[str, str] = {}
_tokens_lock = threading.Lock()
_open_lock = threading.Lock()
_loop: asyncio.AbstractEventLoop | None = None


def available() -> bool:
    return PtyProcess is not None and not paths.android()


def bind(loop: asyncio.AbstractEventLoop) -> None:
    global _loop
    _loop = loop


def call_in_loop(fn, *args) -> None:
    if _loop is not None and not _loop.is_closed():
        _loop.call_soon_threadsafe(fn, *args)


def clamp(cols, rows) -> tuple[int, int]:
    def whole(value, low, high, fallback):
        try:
            return min(max(int(value), low), high)
        except (TypeError, ValueError):
            return fallback

    return whole(cols, MIN_COLS, MAX_COLS, 100), whole(rows, MIN_ROWS, MAX_ROWS, 30)


def engine_port(port: int | None = None) -> int:
    if port:
        return int(port)
    try:
        return int(os.environ.get("FORMANYTHING_PORT") or DEFAULT_PORT)
    except ValueError:
        return DEFAULT_PORT


def engine_url(port: int | None = None) -> str:
    return f"http://127.0.0.1:{engine_port(port)}"


def mcp_url(port: int | None = None) -> str:
    return engine_url(port) + "/mcp"


def folder_for(project: str | None) -> str:
    if project:
        try:
            return str(projects.folder(project))
        except OpError as err:
            raise Refusal("folder_missing", err.message, "project")
    return str(Path.home())


def login_shell() -> list[str]:
    if os.name == "nt":
        comspec = os.environ.get("COMSPEC", "")
        if os.path.isfile(comspec):
            return [comspec]
        powershell = shutil.which("powershell.exe")
        return [powershell, "-NoLogo"] if powershell else ["cmd.exe"]
    shell = os.environ.get("SHELL") or shutil.which("bash") or "/bin/sh"
    return [shell, "-l"]


def base_env(port: int | None = None) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in DROPPED and not SECRET_RE.match(k)}
    env["TERM"] = "xterm-256color"
    env["COLORTERM"] = "truecolor"
    env["FORMANYTHING_TERMINAL"] = "1"
    env["FORMANYTHING_URL"] = engine_url(port)
    return env


def issue_token(sid: str) -> str:
    token = secrets.token_urlsafe(32)
    with _tokens_lock:
        TOKENS[token] = sid
    return token


def revoke_token(token: str | None) -> None:
    if not token:
        return
    with _tokens_lock:
        TOKENS.pop(token, None)


def tab_of(value) -> str | None:
    if not isinstance(value, str) or not value:
        return None
    with _tokens_lock:
        live = list(TOKENS.items())
    for token, sid in live:
        if hmac.compare_digest(value.encode("utf-8"), token.encode("utf-8")):
            return sid
    return None


def _deliver(session: Session, text: str | None) -> None:
    for q in list(session.subscribers):
        if q.qsize() < QUEUE_MAX:
            q.put_nowait(text)


def _send(session: Session, text: str | None) -> None:
    call_in_loop(_deliver, session, text)


def _pump(session: Session, proc, gen: int) -> None:
    while True:
        try:
            text = proc.read(65536)
        except (EOFError, OSError):
            break
        if not text:
            continue
        if session.gen != gen:
            return
        session.keep(text)
        _send(session, text)
    if session.gen != gen:
        return
    session.code, session.signal = _ended(proc)
    session.alive = False
    _send(session, None)


def _ended(proc) -> tuple[int | None, int | None]:
    try:
        proc.wait()
    except Exception:
        pass
    code = getattr(proc, "exitstatus", None)
    signal = getattr(proc, "signalstatus", None)
    return (code if isinstance(code, int) else None, signal if isinstance(signal, int) else None)


def _start(session: Session) -> None:
    if paths.android():
        raise Refusal("no_pty", paths.ON_ANDROID.format(what="Terminal tabs"))
    if PtyProcess is None:
        raise Refusal("no_pty", "This computer has no pseudo-terminal support for the engine, so terminal tabs cannot open here.")
    where = session.cwd if os.path.isdir(session.cwd) else str(Path.home())
    try:
        proc = PtyProcess.spawn(session.argv or login_shell(), cwd=where, env=session.env or base_env(), dimensions=(session.rows, session.cols))
    except OSError as exc:
        raise Refusal("start_failed", f"The program could not start: {exc.strerror or exc}.")
    session.proc = proc
    session.code = session.signal = None
    session.alive = True
    threading.Thread(target=_pump, args=(session, proc, session.gen), name=f"pty-{session.id}-{session.gen}", daemon=True).start()


def open_session(cwd: str, cols: int, rows: int, title: str | None = None, argv: list[str] | None = None,
                 env: dict | None = None, kind: str = "shell", sid: str | None = None) -> Session:
    if not os.path.isdir(cwd):
        raise Refusal("folder_missing", f"There is no folder {cwd}.", "project")
    if len(SESSIONS) >= MAX_TABS:
        raise Refusal("busy", f"{MAX_TABS} terminal tabs are open, the most the engine keeps: close one, then open another.")
    with _open_lock:
        sid = sid or uuid.uuid4().hex[:12]
        shells = sum(1 for s in SESSIONS.values() if s.kind == "shell")
        session = Session(sid, title or f"Terminal {shells + 1}", cwd, kind, argv, env)
        session.cols, session.rows = clamp(cols, rows)
        _start(session)
        SESSIONS[sid] = session
    return session


def new_id() -> str:
    return uuid.uuid4().hex[:12]


def get(sid: str) -> Session:
    session = SESSIONS.get(sid)
    if session is None:
        raise Refusal("no_terminal", "There is no such terminal tab: it was closed or the engine restarted.")
    return session


def _stop(proc) -> None:
    if proc is None:
        return
    try:
        proc.terminate(force=True)
    except Exception:
        pass


def agent_session() -> Session:
    with _open_lock:
        session = next((s for s in SESSIONS.values() if s.kind == "agent"), None)
        if session is None:
            session = Session(new_id(), AGENT_TITLE, "", "agent", None, None)
            session.alive = True
            SESSIONS[session.id] = session
        return session


def agent_write(text: str) -> None:
    session = agent_session()
    text = text.replace("\r\n", "\n").replace("\n", "\r\n")
    session.keep(text)
    _send(session, text)


def restart(sid: str) -> Session:
    session = get(sid)
    if session.kind == "agent":
        raise Refusal("bad_request", "The agent calls tab shows what agents asked FormAnything to do; it runs no program to restart.")
    session.gen += 1
    _stop(session.proc)
    session.proc = None
    session.alive = False
    session.clear()
    _send(session, "\x1bc")
    _start(session)
    return session


def write(sid: str, data: str) -> None:
    session = get(sid)
    if session.proc is not None and session.alive:
        try:
            session.proc.write(data)
        except (OSError, EOFError):
            return


def type_when_ready(session: Session, text: str, wait: float = 30.0, settle: float = 1.5) -> None:
    gen = session.gen

    def later() -> None:
        end = time.monotonic() + wait
        while time.monotonic() < end and session.gen == gen and session.alive and session.size == 0:
            time.sleep(0.1)
        seen = -1
        while time.monotonic() < end and session.gen == gen and session.alive and seen != session.size:
            seen = session.size
            time.sleep(settle)
        if session.gen == gen and session.alive and session.proc is not None:
            try:
                session.proc.write(text)
            except (OSError, EOFError):
                return

    threading.Thread(target=later, name=f"pty-{session.id}-type", daemon=True).start()


def resize(sid: str, cols, rows) -> None:
    session = get(sid)
    session.cols, session.rows = clamp(cols, rows)
    if session.alive and session.proc is not None:
        try:
            session.proc.setwinsize(session.rows, session.cols)
        except OSError:
            return


def close(sid: str) -> None:
    session = SESSIONS.pop(sid, None)
    if session is None:
        return
    session.gen += 1
    _stop(session.proc)
    session.alive = False
    for done in session.on_close:
        try:
            done()
        except Exception:
            pass
    _send(session, None)


def listing() -> list[dict]:
    return [s.describe() for s in SESSIONS.values()]


def close_all() -> None:
    for sid in list(SESSIONS):
        close(sid)


atexit.register(close_all)
