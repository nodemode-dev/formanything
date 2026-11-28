import asyncio
import hmac
import json
import os
import secrets
import threading
import time

from fastapi import HTTPException, Request

HEADER = "x-formanything-window-key"
STDOUT_ENV = "FORMANYTHING_WINDOW_KEY_STDOUT"
LINE = "formanything-window-key: "
ADDRESS = "formanything-engine: "
INPROCESS = "formanything.inprocess"
REFUSED = "Another FormAnything window holds the engine. Use that one, or close it to work here"
HELLO_WAIT = 10.0
READS = ("GET", "HEAD", "OPTIONS")
OPEN = ("/mcp", "/api/window/key")
HOLD = 15.0
GRACE = 2.5
KEY = secrets.token_urlsafe(32)
STATE = {"claimed": False, "secondClaim": False, "live": 0, "seen": 0.0, "holders": 0}
_lock = threading.Lock()


def stdout_mode() -> bool:
    return os.environ.get(STDOUT_ENV) == "1"


def announce() -> None:
    if stdout_mode():
        print(LINE + KEY, flush=True)


def valid(value) -> bool:
    if not (isinstance(value, str) and value and hmac.compare_digest(value.encode("utf-8"), KEY.encode("utf-8"))):
        return False
    touch()
    return True


def touch() -> None:
    STATE["seen"] = time.monotonic()


def _present(now: float) -> bool:
    return STATE["live"] > 0 or now - STATE["seen"] < HOLD


def present() -> bool:
    with _lock:
        return _present(time.monotonic())


def opened() -> None:
    with _lock:
        STATE["live"] += 1
        STATE["seen"] = time.monotonic()


def closed() -> None:
    with _lock:
        STATE["live"] = max(0, STATE["live"] - 1)
        if STATE["live"] == 0:
            STATE["seen"] = min(STATE["seen"], time.monotonic() - HOLD + GRACE)


def require(request: Request) -> None:
    if not (request.scope.get(INPROCESS) is True or valid(request.headers.get(HEADER))):
        raise HTTPException(403, REFUSED)


def claim() -> str | None:
    global KEY
    with _lock:
        now = time.monotonic()
        if STATE["claimed"] and _present(now):
            STATE["secondClaim"] = True
            return None
        if STATE["claimed"]:
            KEY = secrets.token_urlsafe(32)
        STATE["claimed"] = True
        STATE["holders"] += 1
        STATE["seen"] = now
        return KEY


async def admit(ws) -> bool:
    try:
        first = json.loads(await asyncio.wait_for(ws.receive_text(), HELLO_WAIT))
    except Exception:
        return False
    return isinstance(first, dict) and first.get("type") == "window" and valid(first.get("key"))


def _refuse_body() -> bytes:
    return json.dumps({"detail": REFUSED, "error": {"code": "window_key", "message": REFUSED, "field": None}}).encode("utf-8")


class WindowKeyGuard:
    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http" or scope.get("method") in READS or str(scope.get("path", "")) in OPEN or scope.get(INPROCESS) is True:
            await self.app(scope, receive, send)
            return
        given = next((v.decode("latin-1") for k, v in scope.get("headers", []) if k.decode("latin-1").lower() == HEADER), None)
        if valid(given):
            await self.app(scope, receive, send)
            return
        body = _refuse_body()
        await send({"type": "http.response.start", "status": 403, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
        await send({"type": "http.response.body", "body": body})
