import secrets
import threading
import time
from collections import deque

from app import operations
from app.services import follow
from app.services.bus import bus
from app.services.errors import OpError

KEEP = 300
PREFIX = "formanything_"
_lock = threading.Lock()
_log: deque = deque(maxlen=KEEP)
_titles: dict[str, str] = {}
_open: dict[str, dict] = {}
DIM, PLAIN, GOOD, BAD = "\x1b[2m", "\x1b[0m", "\x1b[32m", "\x1b[33m"


def _publish(name: str, item: dict) -> None:
    with _lock:
        _log.append(item)
        if item["type"] == "call":
            _titles[item["id"]] = item["line"]
            while len(_titles) > KEEP:
                _titles.pop(next(iter(_titles)))
            shown = f"{DIM}{_clock(item['at'])}{PLAIN}  {item['line']}\n"
        else:
            began = _titles.pop(item["id"], "")
            mark = GOOD if item["ok"] else BAD
            shown = f"{DIM}{_clock(item['at'])}{PLAIN}  {mark}{item['line']}{PLAIN}{DIM}{' · ' + began if began else ''}{PLAIN}\n"
    try:
        from app.services import terminal

        terminal.agent_write(shown)
    except Exception:
        pass
    bus.emit(name, item)


def _clock(at: float) -> str:
    return time.strftime("%H:%M:%S", time.localtime(at))


def backlog() -> list[dict]:
    with _lock:
        return list(_log)


def began(agent: str, params) -> str:
    params = params if isinstance(params, dict) else {}
    name = "".join(c for c in str(params.get("name") or "") if c.isprintable())[:80]
    try:
        op = operations.find(name[len(PREFIX):]) if name.startswith(PREFIX) else None
    except OpError:
        op = None
    args = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
    project = "".join(c for c in str(args.get("id") or "") if c.isprintable())[:80] if op else ""
    call = secrets.token_urlsafe(9)
    title = op.title if op else ""
    line = f"{agent or 'An agent'}: {title or name}" + (f" in {project}" if project else "")
    shown = follow.describe(op.name if op else "", title, agent, project)
    with _lock:
        _open[call] = {"project": project, **shown}
        while len(_open) > KEEP:
            _open.pop(next(iter(_open)))
    _publish("agents.call", {"type": "call", "id": call, "agent": agent, "tool": name, "title": title, "project": project, "readOnly": bool(op and op.read_only), "approval": bool(op and op.approval), "at": time.time(), "line": line, **shown})
    return call


def ended(call: str, answer) -> None:
    with _lock:
        shown = _open.pop(call, {})
    result = answer.get("result") if isinstance(answer, dict) else None
    ok = isinstance(result, dict) and not result.get("isError")
    code = None
    if isinstance(result, dict) and result.get("isError"):
        body = result.get("structuredContent")
        if isinstance(body, dict) and isinstance(body.get("error"), dict):
            code = body["error"].get("code")
    from app.services import consent

    trusted = consent.by_trust()
    line = ("done, allowed by trust" if trusted else "done") if ok else f"refused or failed ({code})" if code else "refused or failed"
    _publish("agents.done", {"type": "done", "id": call, "ok": ok, "code": code, "at": time.time(), "line": line, "trusted": trusted, **shown})
