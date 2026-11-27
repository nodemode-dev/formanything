import os
import re
import shutil
from pathlib import Path

BATCH_ENDINGS = (".cmd", ".bat")
INTERPRETER_SIGNS = re.compile(r'[&|<>^()%!"\x00-\x1f]')
SHIM_SCRIPT = re.compile(r'"%~?dp0%?\\?([^"%]+\.[cm]?js)"\s+%\*')


class Unsafe(Exception):
    pass


def shim_target(path: str, env: dict | None = None) -> list[str] | None:
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    found = SHIM_SCRIPT.search(text)
    if not found:
        return None
    folder = Path(path).parent
    script = folder / found.group(1).replace("\\", os.sep)
    if not script.is_file():
        return None
    beside = folder / "node.exe"
    node = str(beside) if beside.is_file() else shutil.which("node", path=(env if env is not None else os.environ).get("PATH"))
    return [node, str(script)] if node else None


def windows_words(words: list[str], env: dict | None = None) -> list[str]:
    if not words or not str(words[0]).lower().endswith(BATCH_ENDINGS):
        return words
    direct = shim_target(str(words[0]), env)
    if direct:
        return [*direct, *words[1:]]
    for word in words[1:]:
        if INTERPRETER_SIGNS.search(str(word)):
            raise Unsafe(f"{Path(str(words[0])).name} is a batch file, and the command interpreter would read part of {str(word)[:60]!r} as its own syntax, so it was not started; install the program so that it is not a batch file, or start it from its own folder")
    return words
