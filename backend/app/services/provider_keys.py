import json
import logging
import threading

from app.services import form_secrets, key_index, paths

APP_ID = "formanything"
PLAIN_FILE = "provider-keys.json"
NO_ANDROID_KEY = "FormAnything for Android was started without the key that opens its saved keys, so no key can be read or saved."
_lock = threading.RLock()
_state = {"ready": False}
log = logging.getLogger("formanything")


def _plain() -> dict[str, str]:
    try:
        data = json.loads((paths.home() / PLAIN_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in data.items() if isinstance(k, str) and isinstance(v, str) and v} if isinstance(data, dict) else {}


def _move_plain() -> None:
    old = paths.home() / PLAIN_FILE
    if not old.exists():
        return
    try:
        for name, value in _plain().items():
            if not key_index.summary(name)[0]:
                key_index.put(name, value)
        old.unlink(missing_ok=True)
    except (form_secrets.SecretsError, OSError) as exc:
        log.error("the provider keys of an earlier version could not be moved into the key store and stay where they are (%s)", type(exc).__name__)


def start(android_key: bytes | None = None) -> None:
    with _lock:
        if _state["ready"]:
            return
        if paths.android() and android_key is None:
            raise form_secrets.SecretsError(NO_ANDROID_KEY)
        form_secrets.configure(APP_ID, paths.home(), android_key=android_key)
        _state["ready"] = True
        _move_plain()


def put(name: str, value: str) -> None:
    start()
    key_index.put(name, value)


def get(name: str) -> str | None:
    start()
    return key_index.get(name) if key_index.summary(name)[0] else None


def delete(name: str) -> None:
    start()
    key_index.delete(name)


def summary(name: str) -> tuple[bool, str]:
    try:
        start()
    except form_secrets.SecretsError:
        return False, ""
    return key_index.summary(name)


def store() -> str:
    return key_index.store()
