import importlib
import json
import logging
import os
import socket
import threading
import time
from pathlib import Path

START_LIMIT = 90.0
COOKIE = "formanything-window"
_HELD: dict = {}


class OwnWindowOnly:
    """Every app on the device can reach 127.0.0.1, so what is under /api/ answers only the app's own window here:
    the window key comes in its header, or for a read or a socket in the cookie the shell sets before the page loads."""

    def __init__(self, app, window_key) -> None:
        from starlette.requests import cookie_parser

        self.app, self.window_key, self.cookies = app, window_key, cookie_parser

    def admits(self, scope) -> bool:
        path = "/" + str(scope.get("path", "")).lstrip("/")
        if not path.startswith("/api/"):
            return True
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope.get("headers", [])}
        if self.window_key.valid(headers.get(self.window_key.HEADER)):
            return True
        return (scope["type"] == "websocket" or scope.get("method") in ("GET", "HEAD")) and self.window_key.valid(self.cookies(headers.get("cookie", "")).get(COOKIE))

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] == "lifespan" or self.admits(scope):
            await self.app(scope, receive, send)
            return
        if scope["type"] == "websocket":
            await send({"type": "websocket.close", "code": 4403})
            return
        said = "Only the FormAnything window can do this"
        body = json.dumps({"detail": said, "error": {"code": "window_key", "message": said, "field": None}}).encode("utf-8")
        await send({"type": "http.response.start", "status": 403, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
        await send({"type": "http.response.body", "body": body})


def _free_port(port: int = 0) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        if port:
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        probe.bind(("127.0.0.1", port))
        return probe.getsockname()[1]


def _runnable(folder: Path) -> None:
    for path in folder.rglob("*"):
        if path.suffix in (".pyc", ".rs") or not path.is_file() or os.access(path, os.X_OK):
            continue
        with open(path, "rb") as file:
            script = file.read(2) == b"#!"
        if script:
            path.chmod(0o755)


def _steady_port(folder: Path) -> int:
    folder.mkdir(parents=True, exist_ok=True)
    kept = folder / "window-port.txt"
    try:
        port = int(kept.read_text(encoding="utf-8"))
        if 1024 <= port <= 65535:
            return _free_port(port)
    except (OSError, ValueError):
        pass
    port = _free_port()
    try:
        kept.write_text(str(port), encoding="utf-8")
    except OSError:
        pass
    return port


def _environment(home: str, port: int) -> Path:
    data = Path(home) / "FormAnything"
    data.mkdir(parents=True, exist_ok=True)
    os.environ["HOME"] = home
    os.environ["FORMANYTHING_HOME"] = str(data)
    os.environ["FORMANYTHING_PORT"] = str(port)
    os.environ["FORMANYTHING_PLATFORM"] = "android"
    resources = Path(importlib.import_module("formanything_res").__file__).resolve().parent
    os.environ["FORMANYTHING_RESOURCES"] = str(resources)
    _runnable(resources / "kit")
    dist = resources / "frontend_dist"
    if not (dist / "index.html").is_file():
        raise RuntimeError("the window's files are not in this build")
    os.environ["FORMANYTHING_DIST"] = str(dist)
    return data


def _noting(app, failure: list[BaseException]):
    async def noted(scope, receive, send):
        try:
            await app(scope, receive, send)
        except BaseException as err:
            if scope["type"] == "lifespan":
                failure.append(err)
            raise

    return noted


def _reason(failure: list[BaseException], port: int) -> str:
    if not failure:
        return "no reason given"
    if isinstance(failure[0], SystemExit):
        return f"exit code {failure[0].code}, most likely because port {port} could not be opened"
    return f"{type(failure[0]).__name__}: {failure[0]}"


def start(home: str, secrets_key) -> str:
    if alive():
        return _HELD["address"]
    if _HELD.get("thread"):
        _HELD["thread"].join(10)
    _HELD.clear()
    port = _steady_port(Path(home) / "FormAnything")
    data = _environment(home, port)

    import uvicorn

    log = logging.getLogger("formanything")
    from app.main import app
    from app.services import provider_keys, window_key

    provider_keys.start(bytes(secrets_key))
    failure: list[BaseException] = []
    server = uvicorn.Server(uvicorn.Config(OwnWindowOnly(_noting(app, failure), window_key), host="127.0.0.1", port=port, loop="asyncio", http="h11", ws="wsproto",
                                           lifespan="on", log_level="info", access_log=False, timeout_graceful_shutdown=3))

    def serve() -> None:
        try:
            server.run()
        except BaseException as err:
            failure.append(err)
            log.exception("the engine stopped on an error")

    thread = threading.Thread(target=serve, name="formanything-engine", daemon=True)
    thread.start()
    deadline = time.monotonic() + START_LIMIT
    while not server.started:
        if failure or not thread.is_alive():
            thread.join(5)
            raise RuntimeError(f"the engine stopped before it served: {_reason(failure, port)}")
        if time.monotonic() > deadline:
            server.should_exit = True
            raise RuntimeError(f"the engine did not start within {int(START_LIMIT)} seconds")
        time.sleep(0.05)
    log.info("android engine serving on 127.0.0.1:%s with data in %s", port, data)
    _HELD.update(server=server, thread=thread, data=data, address=f"http://127.0.0.1:{port}\n{window_key.KEY}")
    return _HELD["address"]


def window_script() -> str:
    if not _HELD.get("address"):
        return ""
    from app.services import window_store

    return window_store.script(_HELD["data"], _HELD["address"].split("\n", 1)[0])


def alive() -> bool:
    thread = _HELD.get("thread")
    server = _HELD.get("server")
    return bool(thread and thread.is_alive() and server and not server.should_exit)


def stop() -> None:
    server = _HELD.get("server")
    if server is not None:
        server.should_exit = True
    _HELD.pop("address", None)
