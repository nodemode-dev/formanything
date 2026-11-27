import hmac
import os
import secrets
import threading

from app.services import paths

NAME = "agent.token"
HEADER = "x-formanything-agent-token"
ENV = "FORMANYTHING_AGENT_TOKEN"
_lock = threading.Lock()
_cache: dict = {"value": None}


def file():
    return paths.home() / NAME


def _read() -> str | None:
    try:
        value = file().read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return value if len(value) >= 32 else None


def token() -> str:
    with _lock:
        if _cache["value"]:
            return _cache["value"]
        value = _read()
        if value is None:
            fresh = secrets.token_urlsafe(32)
            try:
                fd = os.open(file(), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            except FileExistsError:
                value = _read()
            else:
                with os.fdopen(fd, "w", encoding="utf-8") as handle:
                    handle.write(fresh + "\n")
                value = fresh
        if value is None:
            raise OSError(f"the agent token at {file()} could not be read or made")
        _cache["value"] = value
        return value


def rotate() -> None:
    fresh = secrets.token_urlsafe(32)
    target = file()
    tmp = target.with_name(f"{NAME}.{os.getpid()}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(fresh + "\n")
    os.chmod(tmp, 0o600)
    with _lock:
        os.replace(tmp, target)
        _cache["value"] = fresh


def given(headers) -> str | None:
    value = headers.get(HEADER)
    if value:
        return value.strip()
    kind, _, rest = (headers.get("authorization") or "").partition(" ")
    return rest.strip() if kind.lower() == "bearer" and rest.strip() else None


def valid(value) -> bool:
    if not isinstance(value, str) or not value:
        return False
    try:
        mine = token()
    except OSError:
        return False
    return hmac.compare_digest(value.encode("utf-8"), mine.encode("utf-8"))


def for_client() -> str | None:
    if os.environ.get(ENV):
        return os.environ[ENV]
    try:
        return _read() or token()
    except OSError:
        return None
