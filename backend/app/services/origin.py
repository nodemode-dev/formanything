import base64
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlparse

ORIGINS = (
    "http://localhost:6269",
    "http://127.0.0.1:6269",
    "http://localhost:6270",
    "http://127.0.0.1:6270",
    "tauri://localhost",
    "http://tauri.localhost",
    "https://tauri.localhost",
)
LOOPBACK = {"localhost", "127.0.0.1", "::1"}
REFUSED = "Only a FormAnything window on this computer can reach this engine"
CLOSE_REFUSED = 4403


def _hostname(netloc: str) -> str:
    try:
        return urlparse(f"//{netloc}").hostname or ""
    except ValueError:
        return ""


def host_ok(host: str | None) -> bool:
    return bool(host) and _hostname(host) in LOOPBACK


def origin_ok(origin: str | None, host: str | None) -> bool:
    if not host_ok(host):
        return False
    if not origin:
        return True
    origin = origin.rstrip("/")
    if origin in ORIGINS:
        return True
    return origin in (f"http://{host}", f"https://{host}")


def _header(scope, name: bytes) -> str | None:
    for key, value in scope.get("headers", []):
        if key.lower() == name:
            return value.decode("latin-1")
    return None


class OriginGuard:
    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        kind = scope["type"]
        if kind not in ("http", "websocket") or origin_ok(_header(scope, b"origin"), _header(scope, b"host")):
            await self.app(scope, receive, send)
            return
        if kind == "websocket":
            await send({"type": "websocket.close", "code": CLOSE_REFUSED})
            return
        body = json.dumps({"detail": REFUSED, "error": {"code": "origin", "message": REFUSED, "field": None}}).encode("utf-8")
        await send({"type": "http.response.start", "status": 403, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
        await send({"type": "http.response.body", "body": body})


INLINE_SCRIPT = re.compile(rb"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", re.S | re.I)


def window_policy(dist: Path) -> str:
    hashes = sorted({f"'sha256-{base64.b64encode(hashlib.sha256(body).digest()).decode()}'" for page in dist.glob("*.html") for body in INLINE_SCRIPT.findall(page.read_bytes())})
    return "; ".join((
        "default-src 'self'",
        " ".join(("script-src 'self'", *hashes)),
        "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data: blob:",
        "font-src 'self' data:",
        "connect-src 'self' ipc: http://ipc.localhost",
        "worker-src 'self' blob:",
        "object-src 'none'",
        "frame-src 'none'",
        "base-uri 'none'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    ))
