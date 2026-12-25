import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from app.services import agent_programs, paths, runtime
from app.services.errors import OpError

WINDOWS = os.name == "nt"
FILE = "tools.json"
KINDS = ("node", "python")
NAMES = {"node": ("node",), "python": ("python3.14", "python3.13", "python3.12", "python3", "python")}
LEAST = {"node": (22, 12), "python": (3, 12)}
TITLES = {"node": "Node", "python": "Python"}
ASK = {"node": ["-v"], "python": ["-I", "-c", "import sys; print('%d.%d.%d' % sys.version_info[:3])"]}
WAIT = 10
SHOWN = 12


def _endings() -> tuple[str, ...]:
    return (".exe", ".cmd", ".bat", "") if WINDOWS else ("",)


def _newest(base: Path, pattern: str) -> list[Path]:
    try:
        found = [p for p in base.glob(pattern) if p.is_dir()]
    except OSError:
        return []
    return sorted(found, key=lambda d: tuple(int(x) for x in re.findall(r"\d+", d.name)) or (0,), reverse=True)


def known() -> list[Path]:
    home = Path.home()
    out = [f for kind in agent_programs.PROGRAMS for f in agent_programs.folders(kind)]
    out += [home / ".cargo" / "bin", home / ".pyenv" / "shims", home / ".asdf" / "shims", home / ".local" / "share" / "mise" / "shims"]
    if not WINDOWS:
        out.append(Path("/usr/local/go/bin"))
    if WINDOWS:
        local = Path(os.environ.get("LOCALAPPDATA") or home / "AppData" / "Local")
        programs = Path(os.environ.get("ProgramFiles") or "C:\\Program Files")
        out += _newest(local / "Programs" / "Python", "Python3*") + [programs / "nodejs", programs / "Go" / "bin"]
    elif sys.platform == "darwin":
        out += [Path("/opt/homebrew/bin"), Path("/usr/local/bin"), Path("/opt/local/bin")]
        out += [d / "bin" for d in _newest(Path("/Library/Frameworks/Python.framework/Versions"), "3.*")]
    return list(dict.fromkeys(out))


def _own() -> set[str]:
    sub = "Scripts" if WINDOWS else "bin"
    own = {str(Path(sys.prefix) / sub)}
    if os.environ.get("VIRTUAL_ENV"):
        own.add(str(Path(os.environ["VIRTUAL_ENV"]) / sub))
    return own


def chosen() -> dict[str, str]:
    try:
        data = json.loads((paths.sub("builds") / FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    data = data if isinstance(data, dict) else {}
    return {k: v for k, v in data.items() if k in KINDS and isinstance(v, str) and v}


def _folder_of(value: str) -> str:
    path = Path(value)
    return str(path if path.is_dir() else path.parent)


def places(choices: bool = True) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for kind, value in (chosen() if choices else {}).items():
        out.append((_folder_of(value), f"your choice for {TITLES[kind]}"))
    own = _own()
    for part in os.environ.get("PATH", "").split(os.pathsep):
        if part and part not in own:
            out.append((part, "FormAnything's own path"))
    for part in agent_programs.shell_path():
        out.append((part, "your shell's path"))
    for folder in known():
        if folder.is_dir():
            out.append((str(folder), "the usual install folders"))
    seen: set[str] = set()
    kept = []
    for folder, why in out:
        if folder not in seen:
            seen.add(folder)
            kept.append((folder, why))
    return kept


def path() -> str:
    return os.pathsep.join(folder for folder, _ in places())


def which(name: str, search: str | None = None) -> str | None:
    hit = shutil.which(name, path=path() if search is None else search)
    return os.path.abspath(hit) if hit else None


def where(found: str, search: list[tuple[str, str]] | None = None) -> str:
    folder = str(Path(found).parent)
    for place, why in search if search is not None else places():
        if place == folder:
            return why
    return "the search"


def looked(search: list[tuple[str, str]] | None = None, short: bool = False) -> str:
    rows = search if search is not None else places()
    groups = list(dict.fromkeys(why for _, why in rows))
    folders = [folder for folder, _ in rows]
    shown = ", ".join(folders[:SHOWN]) + (f" and {len(folders) - SHOWN} more" if len(folders) > SHOWN else "")
    groups = [("its own path" if why == "FormAnything's own path" else why) for why in groups]
    named = ", ".join(groups[:-1]) + (f" and {groups[-1]}" if len(groups) > 1 else (groups[0] if groups else "nowhere"))
    if short:
        return f"FormAnything looked in {named}, {len(folders)} {'folder' if len(folders) == 1 else 'folders'} that Doctor's log and Preferences list"
    return f"FormAnything looked in {named}: {shown or 'no folder'}"


def _numbers(text: str) -> tuple[int, ...]:
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text or "")
    return tuple(int(g) for g in m.groups() if g is not None) if m else ()


def version(kind: str, file: str) -> str | None:
    try:
        done = subprocess.run([file, *ASK[kind]], env=runtime.outside_env(), capture_output=True, timeout=WAIT, stdin=subprocess.DEVNULL, shell=False, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    if done.returncode != 0:
        return None
    text = (done.stdout or done.stderr).decode("utf-8", "replace").strip()
    return text.splitlines()[0] if text else None


def _in_folder(kind: str, folder: Path) -> list[Path]:
    return [folder / (name + end) for name in NAMES[kind] for end in _endings() if (folder / (name + end)).is_file() and (WINDOWS or os.access(folder / (name + end), os.X_OK))]


def _check(kind: str, value: str) -> str:
    title = TITLES[kind]
    example = {"node": "/usr/local/bin or /usr/local/bin/node", "python": "/usr/local/bin or /usr/local/bin/python3.12"}[kind]
    if "\x00" in value or not Path(value).expanduser().is_absolute():
        raise OpError("bad_request", f"Give where {title} is as a full path, such as {example}, or leave it empty for FormAnything to find it.", kind)
    target = Path(value).expanduser()
    if not target.exists():
        raise OpError("bad_request", f"{target} is not on this computer: choose the folder that holds {title}, or the {title} file itself, such as {example}.", kind)
    files = _in_folder(kind, target) if target.is_dir() else [target]
    if not files:
        raise OpError("bad_request", f"{target} holds no {' or '.join(NAMES[kind][:3] if kind == 'python' else NAMES[kind])}: choose the folder that holds {title}, or the {title} file itself, such as {example}.", kind)
    least = ".".join(str(n) for n in LEAST[kind])
    said = []
    for file in files:
        if not (WINDOWS or os.access(file, os.X_OK)):
            said.append(f"{file} cannot be run (it is not marked executable)")
            continue
        got = version(kind, str(file))
        if got is None:
            said.append(f"{file} did not answer when asked its version, so it is not {title}")
        elif _numbers(got) < LEAST[kind]:
            said.append(f"{file} is {title} {got.lstrip('v')}, older than {least}")
        else:
            return str(target)
    raise OpError("bad_request", f"{'; '.join(said)}. Choose {title} {least} or newer, or leave it empty for FormAnything to find it.", kind)


def found(kind: str, search: list[tuple[str, str]]) -> dict:
    joined = os.pathsep.join(folder for folder, _ in search)
    for name in NAMES[kind]:
        file = which(name, joined)
        got = version(kind, file) if file else None
        if got and _numbers(got) >= LEAST[kind]:
            return {"path": file, "version": got.lstrip("v"), "where": where(file, search)}
    return {"path": None, "version": None, "where": None}


def _note(kind: str, value: str, got: dict) -> str:
    if not value or Path(value).is_dir() or not got.get("path") or os.path.realpath(got["path"]) == os.path.realpath(value):
        return ""
    return f"You chose {value}, but the app's launcher looks by name, newest first, and takes {got['path']}. To use yours, choose a folder that holds only that {TITLES[kind]}"


def view() -> dict:
    kept = chosen()
    search = places()
    got = {k: found(k, search) for k in KINDS}
    for k in KINDS:
        got[k]["note"] = _note(k, kept.get(k, ""), got[k])
    return {"chosen": {k: kept.get(k, "") for k in KINDS}, "found": got, "folders": [{"folder": f, "why": w} for f, w in places(False)], "looked": looked(search)}


def choose(node: str | None = None, python: str | None = None) -> dict:
    kept = chosen()
    for kind, value in (("node", node), ("python", python)):
        if value is None:
            continue
        text = value.strip()
        if text:
            kept[kind] = _check(kind, text)
        else:
            kept.pop(kind, None)
    target = paths.sub("builds") / FILE
    tmp = target.with_name(f"tools.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(kept, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, target)
    return view()
