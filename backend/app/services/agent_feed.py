import secrets
import threading
import time
from collections import deque

from app import operations
from app.services.bus import bus
from app.services.errors import OpError

KEEP = 300
PREFIX = "formanything_"
_lock = threading.Lock()
_log: deque = deque(maxlen=KEEP)


def _publish(name: str, item: dict) -> None:
    with _lock:
        _log.append(item)
    bus.emit(name, item)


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
    _publish("agents.call", {"type": "call", "id": call, "agent": agent, "tool": name, "title": title, "project": project, "readOnly": bool(op and op.read_only), "approval": bool(op and op.approval), "at": time.time(), "line": line})
    return call


def ended(call: str, answer) -> None:
    result = answer.get("result") if isinstance(answer, dict) else None
    ok = isinstance(result, dict) and not result.get("isError")
    code = None
    if isinstance(result, dict) and result.get("isError"):
        body = result.get("structuredContent")
        if isinstance(body, dict) and isinstance(body.get("error"), dict):
            code = body["error"].get("code")
    _publish("agents.done", {"type": "done", "id": call, "ok": ok, "code": code, "at": time.time(), "line": "done" if ok else f"refused or failed ({code})" if code else "refused or failed"})
