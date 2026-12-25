import contextlib
import io
import json
import os
import runpy
import subprocess
import sys
import threading
from pathlib import Path

from app.services import paths, runtime
from app.services.errors import OpError

TOOL = Path("tools") / "formapp.py"
TIMEOUT = 300
OUTPUT_CAP = 8 * 1024 * 1024
PYTHON_ENV = "FORMANYTHING_PYTHON"
_inline_lock = threading.Lock()
_found: dict = {}


def tool_path() -> Path:
    tool = paths.kit_dir() / TOOL
    if not tool.is_file():
        raise OpError("kit_missing", f"the kit's checker is not here: {tool}")
    return tool


def python() -> str:
    chosen = os.environ.get(PYTHON_ENV)
    if chosen:
        return chosen
    if not paths.frozen():
        return sys.executable
    from app.services import tool_paths

    search = tool_paths.places()
    if _found.get("search") != search or not os.path.isfile(_found.get("path") or ""):
        _found.update(search=search, path=tool_paths.found("python", search)["path"])
    if _found["path"]:
        return _found["path"]
    raise OpError("python_missing", f"FormAnything's kit needs Python 3.12 or newer, and none was found ({tool_paths.looked(search, short=True)}): install it from https://www.python.org, or say where it is in Preferences, Where tools are.")


def _inline(args: list[str]) -> tuple[int, bytes, bytes]:
    tool = str(tool_path())
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with _inline_lock:
        argv = sys.argv
        sys.argv = [tool, *args]
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    runpy.run_path(tool, run_name="__main__")
                except SystemExit as exc:
                    code = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)
                except Exception as exc:
                    print(f"formapp: error: {exc}", file=sys.stderr)
                    code = 1
        finally:
            sys.argv = argv
    return code, out.getvalue().encode("utf-8"), err.getvalue().encode("utf-8")


def run(args: list[str], timeout: int = TIMEOUT) -> tuple[int, dict | None, str]:
    if paths.android():
        code, stdout, stderr = _inline(args)
        done = subprocess.CompletedProcess(args, code, stdout, stderr)
        return _read(done)
    command = [python(), "-I", str(tool_path()), *args]
    env = {k: v for k, v in runtime.outside_env().items() if not k.startswith("PYTHON")}
    env["PYTHONIOENCODING"] = "utf-8"
    try:
        done = subprocess.run(command, capture_output=True, timeout=timeout, env=env, stdin=subprocess.DEVNULL, shell=False, check=False)
    except subprocess.TimeoutExpired as exc:
        raise OpError("tool_timeout", f"the kit's tool did not finish in {timeout} s") from exc
    except OSError as exc:
        raise OpError("python_missing", f"the kit's tool could not start: {exc}") from exc
    return _read(done)


def _read(done: subprocess.CompletedProcess) -> tuple[int, dict | None, str]:
    out = done.stdout[:OUTPUT_CAP].decode("utf-8", "replace")
    err = done.stderr[:OUTPUT_CAP].decode("utf-8", "replace").strip()
    try:
        data = json.loads(out) if out.strip() else None
    except ValueError:
        data = None
    return done.returncode, data if isinstance(data, dict) else None, err


def last_line(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return ""
    line = lines[-1]
    if "error: " in line:
        return line.split("error: ", 1)[1]
    return line.split(": ", 1)[1] if line.startswith("formapp: ") else line
