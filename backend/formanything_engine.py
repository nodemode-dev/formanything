import importlib
import inspect
import json
import logging
import os
import sys
import threading
import time

if sys.stdin is None:
    sys.stdin = open(os.devnull, encoding="utf-8")
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

import engine_start

APP = "formanything"
PORT_NAME = "engine.port"
DEFAULT_PORT = "8269"
LIBRARIES = ("fastapi", "uvicorn", "starlette", "pydantic", "websockets", "keyring", "cryptography")


def selfcheck() -> int:
    info: dict = {"python": sys.version.split()[0], "frozen": bool(getattr(sys, "frozen", False))}
    for name in LIBRARIES:
        try:
            module = __import__(name)
            info[name] = getattr(module, "__version__", "ok")
        except Exception as exc:
            info[name] = f"missing: {exc}"
    try:
        from app import __version__
        import app.main as engine
        from app.services import paths

        info[APP] = __version__
        info["routers"] = engine.app.state.routers
        info["router_count"] = len(engine.app.state.routers)
        info["router_errors"] = engine.app.state.router_errors
        info["data_folder"] = str(paths.home())
        info["kit"] = paths.kit_dir().is_dir()
        info["frontend"] = str(paths.frontend_dist() or "")
        from app.services import kit_tool, manual

        info["manual"] = manual.location().is_file()
        info["terminal"] = importlib.import_module("app.services.terminal").PtyProcess is not None
        info["skills"] = (paths.resource_dir() / "skills" / "formanything-driving" / "SKILL.md").is_file()

        info["cli"] = hasattr(importlib.import_module("app.cli"), "main")
        from app import operations

        info["operations"] = len(operations.table())
        info["feature_errors"] = operations.load()
        info["mcp_tools"] = len(importlib.import_module("app.mcp").tools())
        try:
            info["kit_python"] = kit_tool.python()
        except Exception as exc:
            info["kit_python"] = f"missing: {exc}"
    except Exception as exc:
        info["app"] = f"failed: {exc!r}"
        print(json.dumps(info))
        return 1
    print(json.dumps(info))
    missing = [name for name in LIBRARIES if str(info[name]).startswith("missing")]
    if info["frozen"]:
        missing += [name for name in ("kit", "frontend", "terminal", "skills") if not info[name]]
    return 0 if not info["router_errors"] and not info["feature_errors"] and not missing and info["manual"] else 1


def watch_shell(data) -> None:
    from app.services import runtime, startup

    shell = startup.shell_pid()
    if not shell and os.name == "posix" and os.environ.get("FORMANYTHING_WATCH_PARENT", "1") != "0":
        shell = os.getppid()
    if shell <= 1:
        return

    def leave() -> None:
        logging.getLogger(APP).info("the app that started this engine is gone (process %s), stopping", shell)
        runtime.release(data)
        os._exit(0)

    startup.watch(shell, leave)


def announce_port(server, data, remember: bool = False) -> None:
    from app.services import startup, window_key

    def run() -> None:
        for _ in range(600):
            if server.started and server.servers:
                break
            time.sleep(0.1)
        else:
            return
        try:
            port = server.servers[0].sockets[0].getsockname()[1]
            if window_key.stdout_mode():
                print(f"{window_key.ADDRESS}http://127.0.0.1:{port}", flush=True)
            (data / PORT_NAME).write_text(json.dumps({"pid": os.getpid(), "port": port}), encoding="utf-8")
            if remember:
                startup.keep_port(data, port)
        except (OSError, IndexError):
            return

    threading.Thread(target=run, name=f"{APP}-port-file", daemon=True).start()


def passthrough(module_name: str, argv: list[str]) -> int:
    try:
        module = importlib.import_module(module_name)
    except ImportError as exc:
        print(f"{APP}: {module_name.rsplit('.', 1)[-1]} is not part of this build ({exc})", file=sys.stderr)
        return 2
    entry = getattr(module, "main", None)
    if entry is None:
        print(f"{APP}: {module_name} has no main()", file=sys.stderr)
        return 2
    sys.argv = [f"{APP} {module_name.rsplit('.', 1)[-1]}", *argv]
    result = entry(argv) if inspect.signature(entry).parameters else entry()
    return int(result or 0)


def serve() -> int:
    from pathlib import Path

    from app.services import paths, runtime, startup

    try:
        data = paths.home()
        logs = runtime.start_logging(data).parent
    except OSError as err:
        print(f"{APP} cannot use its data folder: {err}", file=sys.stderr)
        return 5
    startup.keep_errors(logs)
    starting = engine_start.watch_start(APP)
    log =logging.getLogger(APP)
    if startup.alone():
        beside = startup.app_beside(Path(sys.executable))
        if beside is not None and startup.open_app(beside):
            log.info("started without its app, so it opened %s and stopped", beside)
            return 0
        log.error("started without its app, and no app program was found near %s", sys.executable)
        print("formanything-engine is a part of FormAnything and serves nothing on its own. Open FormAnything instead.", file=sys.stderr)
        return 4
    try:
        runtime.claim(data)
    except startup.Busy as err:
        log.error("%s", err)
        print(err, file=sys.stderr)
        return 2
    watch_shell(data)
    import signal

    import uvicorn

    from app.main import app as fastapi_app
    from app.services import window_key

    def leave(_signum, _frame) -> None:
        runtime.release(data)
        os._exit(0)

    signal.signal(signal.SIGTERM, leave)

    port = int(os.environ.get("FORMANYTHING_PORT", DEFAULT_PORT) or 0)
    remember = port == 0
    if remember:
        port = startup.last_port(data)
    server = uvicorn.Server(uvicorn.Config(fastapi_app, host="127.0.0.1", port=port, log_level="info"))
    runtime.start_logging(data)
    window_key.announce()
    announce_port(server, data, remember)
    starting.set()
    try:
        server.run()
    finally:
        runtime.release(data)
    return 0 if server.started else 3


def main() -> int:
    engine_start.prepare()
    args = sys.argv[1:]
    if "--version" in args:
        from app import __version__

        print(f"{APP} {__version__}")
        return 0
    if "--selfcheck" in args:
        return selfcheck()
    if args and args[0] == "cli":
        return passthrough("app.cli", args[1:])
    if args and args[0] == "mcp":
        return passthrough("app.mcp", args[1:])
    try:
        return serve()
    except Exception:
        logging.getLogger(APP).exception("the engine stopped on an error")
        raise


if __name__ == "__main__":
    import multiprocessing

    multiprocessing.freeze_support()
    sys.exit(main())
