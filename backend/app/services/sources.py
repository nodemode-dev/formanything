import json
import os
import secrets
import shutil
import stat
import subprocess
import threading
from datetime import datetime, timezone
from pathlib import Path

from app.services import family, paths
from app.services.bus import bus
from app.services.errors import OpError

INDEX = "index.json"
CLONE_WAIT = 900
_lock = threading.RLock()
_busy: set[str] = set()


def root() -> Path:
    return paths.sub("sources")


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _index() -> dict:
    try:
        data = json.loads((root() / INDEX).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in data.items() if isinstance(v, dict) and isinstance(v.get("folder"), str)} if isinstance(data, dict) else {}


def _save(index: dict) -> None:
    target = root() / INDEX
    tmp = target.with_name(f"{INDEX}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, target)


def _git() -> str:
    found = shutil.which("git")
    if not found:
        raise OpError("git_missing", "pulling a family app's source needs git on this computer, and none was found on the path")
    return found


def _run(args: list[str], cwd: Path | None = None, timeout: int = CLONE_WAIT) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "", "GCM_INTERACTIVE": "never", "LC_ALL": "C"})
    try:
        return subprocess.run([_git(), *args], cwd=cwd, env=env, capture_output=True, timeout=timeout, stdin=subprocess.DEVNULL, shell=False, check=False)
    except subprocess.TimeoutExpired as exc:
        raise OpError("source_failed", f"git did not finish in {timeout} s") from exc
    except OSError as exc:
        raise OpError("git_missing", f"git could not start: {exc}") from exc


def _last(stderr: bytes) -> str:
    lines = [line.strip() for line in stderr.decode("utf-8", "replace").splitlines() if line.strip()]
    return lines[-1] if lines else ""


def _writable(folder: Path) -> None:
    for current, dirs, names in os.walk(folder, followlinks=False):
        here = Path(current)
        try:
            os.chmod(here, 0o755)
        except OSError:
            pass
        for name in names:
            full = here / name
            if not full.is_symlink():
                try:
                    os.chmod(full, 0o644)
                except OSError:
                    pass


def _read_only(folder: Path) -> None:
    for current, dirs, names in os.walk(folder, topdown=False, followlinks=False):
        here = Path(current)
        for name in names:
            full = here / name
            if full.is_symlink():
                continue
            try:
                mode = full.stat().st_mode
                os.chmod(full, stat.S_IMODE(mode) & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
            except OSError:
                pass
        try:
            os.chmod(here, 0o555)
        except OSError:
            pass


def _remove(folder: Path) -> None:
    if not folder.exists() and not folder.is_symlink():
        return
    if root().resolve() not in folder.resolve().parents:
        raise OpError("bad_request", f"{folder} is not inside the sources folder")
    _writable(folder)
    shutil.rmtree(folder, ignore_errors=True)


def _view(key: str, entry: dict) -> dict:
    folder = root() / entry["folder"]
    return {"app": key, **{k: entry.get(k) for k in ("name", "repository", "version", "tag", "commit", "fetched_at", "skills_folder", "licence")}, "path": str(folder), "present": folder.is_dir()}


def listing() -> dict:
    with _lock:
        index = _index()
    return {"root": str(root()), "sources": [_view(k, v) for k, v in sorted(index.items())]}


def find(app: str) -> tuple[str, dict, Path]:
    if not isinstance(app, str) or not app.strip():
        raise OpError("bad_request", "name the app (family lists them)", "app")
    wanted = app.strip().lower()
    with _lock:
        index = _index()
    for key, entry in index.items():
        names = {key, *(str(n).lower() for n in entry.get("names") or [])}
        if wanted in names:
            folder = root() / entry["folder"]
            if folder.is_dir():
                return key, entry, folder
    raise OpError("no_source", f"the source of {app} is not on this computer yet; source_get pulls it at its released tag", "app")


def get(app: str) -> dict:
    row = family.app(app)
    key = row["id"]
    release = row.get("release")
    if not release:
        raise OpError("no_release", f"{row['name']} has no published release yet, so there is no released tag to read", "app")
    tag = release["tag"]
    folder_name = f"{key}@{tag}"
    with _lock:
        index = _index()
        held = index.get(key)
        if held and held.get("tag") == tag and (root() / held["folder"]).is_dir():
            return {"source": _view(key, held), "fetched": False}
        if key in _busy:
            raise OpError("source_busy", f"the source of {row['name']} is being pulled already; ask again in a moment", "app")
        _busy.add(key)
    bus.emit("source.pulling", {"app": key, "tag": tag})
    incoming = root() / f".incoming-{key}-{secrets.token_hex(4)}"
    try:
        url = f"https://github.com/{row['repository']}.git"
        done = _run(["-c", "advice.detachedHead=false", "clone", "--quiet", "--depth", "1", "--single-branch", "--no-tags", "--branch", tag, "--", url, str(incoming)])
        if done.returncode != 0:
            raise OpError("source_failed", f"git could not pull {row['repository']} at {tag}: {_last(done.stderr) or f'exit {done.returncode}'}", "app")
        head = _run(["rev-parse", "HEAD"], cwd=incoming, timeout=60)
        commit = head.stdout.decode("ascii", "replace").strip() if head.returncode == 0 else None
        _remove(incoming / ".git")
        _read_only(incoming)
        target = root() / folder_name
        with _lock:
            if target.exists():
                _remove(target)
            os.replace(incoming, target)
            index = _index()
            old = index.get(key)
            entry = {
                "folder": folder_name,
                "names": sorted(({str(row.get(k) or "").lower() for k in ("id", "app", "repo", "launcher")} | {row["repository"].split("/")[-1].lower()}) - {""}),
                "name": row.get("name"),
                "repository": row["repository"],
                "version": release.get("version"),
                "tag": tag,
                "commit": commit,
                "licence": row.get("licence"),
                "skills_folder": (row.get("agents") or {}).get("skills") or "",
                "release_skills": release.get("skills") or [],
                "fetched_at": _now(),
            }
            index[key] = entry
            _save(index)
            if old and old.get("folder") != folder_name:
                _remove(root() / old["folder"])
    finally:
        if incoming.exists():
            _remove(incoming)
        with _lock:
            _busy.discard(key)
    bus.emit("source.pulled", {"app": key, "tag": tag})
    return {"source": _view(key, entry), "fetched": True}


def remove(app: str) -> dict:
    key, entry, folder = find(app)
    with _lock:
        _remove(folder)
        index = _index()
        index.pop(key, None)
        _save(index)
    bus.emit("source.removed", {"app": key})
    return {"removed": key, "path": str(folder)}
