import json
import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path

from app.services import paths, startup

LIBRARY_VARS = ("LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH")
LOG_NAME = "formanything-engine.log"
LOG_FOLDER = "Logs"
HANDLER = "formanything-file"
PORT_NAME = "engine.port"
LOG_BYTES = 1_048_576
LOG_KEEP = 3
LOGGERS = ("formanything", "uvicorn", "uvicorn.access")
FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"
_hooks: list = []


def start_logging(data: Path) -> Path:
    folder = data / LOG_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / LOG_NAME
    for held in logging.getLogger("formanything").handlers:
        if held.get_name() == HANDLER and getattr(held, "baseFilename", "") == os.path.abspath(path):
            for name in LOGGERS:
                if held not in logging.getLogger(name).handlers:
                    logging.getLogger(name).addHandler(held)
            return path
    stop_logging()
    handler = RotatingFileHandler(path, maxBytes=LOG_BYTES, backupCount=LOG_KEEP, encoding="utf-8")
    handler.setFormatter(logging.Formatter(FORMAT))
    handler.set_name(HANDLER)
    for name in LOGGERS:
        logger = logging.getLogger(name)
        logger.addHandler(handler)
        if name == "formanything":
            logger.setLevel(logging.INFO)
    logging.getLogger("formanything").info("engine started, pid %s, data folder %s", os.getpid(), data)
    return path


def stop_logging() -> None:
    for name in LOGGERS:
        logger = logging.getLogger(name)
        for handler in list(logger.handlers):
            if handler.get_name() == HANDLER:
                logger.removeHandler(handler)
                handler.close()


def outside_env() -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith("_PYI_")}
    bundle = env.get("APPDIR", "").rstrip("/")
    for name in LIBRARY_VARS:
        original = env.pop(f"{name}_ORIG", None)
        if original is None and not paths.frozen():
            continue
        kept = [p for p in (original or "").split(os.pathsep) if p and not (bundle and f"{p}/".startswith(f"{bundle}/"))]
        env.pop(name, None)
        if kept:
            env[name] = os.pathsep.join(kept)
    return env


def claim(data: Path) -> Path:
    lock, replaced = startup.claim(data, startup.shell_pid())
    if replaced:
        logging.getLogger("formanything").warning("an engine left running without its app was stopped (process %s)", replaced)
    return lock


def on_release(fn) -> None:
    if fn not in _hooks:
        _hooks.append(fn)


def stop_work() -> None:
    while _hooks:
        fn = _hooks.pop(0)
        try:
            fn()
        except Exception:
            logging.getLogger("formanything").exception("a stop hook failed")


def release(data: Path) -> None:
    stop_work()
    for name in (startup.LOCK_NAME, PORT_NAME):
        path = data / name
        try:
            if int(json.loads(path.read_text(encoding="utf-8")).get("pid", 0)) == os.getpid():
                path.unlink()
        except (OSError, ValueError, TypeError, AttributeError):
            pass
