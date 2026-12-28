import json
import os
import secrets
import shutil
import stat
import subprocess
import tarfile
import threading
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from app import __version__
from app.services import family, licences, paths, runtime
from app.services.bus import bus
from app.services.errors import OpError

INDEX = "index.json"
CLONE_WAIT = 900
ARCHIVE_WAIT = 120
ARCHIVE_MAX = 512 * 1024 * 1024
CLONES_ENV = "FORMANYTHING_SOURCES_FROM"
VIEWED = ("name", "repository", "version", "tag", "release_tag", "commit", "by", "origin", "files", "bytes", "fetched_at", "skills_folder", "licence", "licences")
LICENCE_NAMES = frozenset({"LICENSE", "LICENSE.MD", "LICENSE.TXT", "LICENCE", "LICENCE.MD", "COPYING"})
LICENCE_SKIPPED = frozenset({"node_modules", "venv", "target", "dist", "build", "__pycache__"})
LICENCE_DEPTH = 4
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
    if paths.android():
        raise OpError("not_on_android", paths.ON_ANDROID.format(what="Source pulls"))
    found = shutil.which("git")
    if not found:
        raise OpError("git_missing", "pulling a family app's source needs git on this computer, and none was found on the path")
    return found


def _run(args: list[str], cwd: Path | None = None, timeout: int = CLONE_WAIT) -> subprocess.CompletedProcess:
    env = {k: v for k, v in runtime.outside_env().items() if not k.startswith("GIT_")}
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
    return {"app": key, **{k: entry.get(k) for k in VIEWED}, "path": str(folder), "present": folder.is_dir()}


def _measure(folder: Path) -> tuple[int, int]:
    files = size = 0
    for current, _dirs, names in os.walk(folder, followlinks=False):
        for name in names:
            try:
                info = os.lstat(os.path.join(current, name))
            except OSError:
                continue
            if stat.S_ISREG(info.st_mode):
                files += 1
                size += info.st_size
    return files, size


def _licence_files(folder: Path) -> list[dict]:
    found = []
    for current, dirs, names in os.walk(folder, followlinks=False):
        here = Path(current)
        rel = here.relative_to(folder)
        dirs[:] = sorted(d for d in dirs if d not in LICENCE_SKIPPED and not d.startswith(".") and len(rel.parts) < LICENCE_DEPTH)
        for name in sorted(names):
            if name.upper() not in LICENCE_NAMES:
                continue
            full = here / name
            if full.is_symlink() or not full.is_file():
                continue
            try:
                with open(full, "rb") as handle:
                    text = handle.read(65536).decode("utf-8", "replace")
            except OSError:
                continue
            found.append({"path": rel.as_posix() if rel.parts else "", "file": (rel / name).as_posix(), "licence": licences.identify(text)})
            break
    return found


def listing() -> dict:
    with _lock:
        index = _index()
    local = clones()
    return {"root": str(root()), "clones": str(local) if local else None, "sources": [_view(k, v) for k, v in sorted(index.items())]}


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


def _clone(row: dict, tag: str, incoming: Path) -> str | None:
    url = f"https://github.com/{row['repository']}.git"
    done = _run(["-c", "advice.detachedHead=false", "clone", "--quiet", "--depth", "1", "--single-branch", "--no-tags", "--branch", tag, "--", url, str(incoming)])
    if done.returncode != 0:
        raise OpError("source_failed", f"git could not pull {row['repository']} at {tag}: {_last(done.stderr) or f'exit {done.returncode}'}", "app")
    head = _run(["rev-parse", "HEAD"], cwd=incoming, timeout=60)
    _remove(incoming / ".git")
    return head.stdout.decode("ascii", "replace").strip() if head.returncode == 0 else None


def _archive(row: dict, tag: str, incoming: Path) -> None:
    url = f"https://codeload.github.com/{row['repository']}/tar.gz/refs/tags/{urllib.parse.quote(tag, safe='')}"
    packed = incoming.with_name(incoming.name + ".tar.gz")
    request = urllib.request.Request(url, headers={"User-Agent": f"formanything/{__version__}"})
    try:
        with urllib.request.urlopen(request, timeout=ARCHIVE_WAIT) as res, open(packed, "wb") as out:
            total = 0
            while chunk := res.read(1 << 20):
                total += len(chunk)
                if total > ARCHIVE_MAX:
                    raise OpError("source_failed", f"the archive of {row['repository']} at {tag} is larger than 512 MB", "app")
                out.write(chunk)
        incoming.mkdir()
        with tarfile.open(packed, "r:gz") as tar:
            members = []
            for member in tar.getmembers():
                _top, _sep, rest = member.name.partition("/")
                if not rest:
                    continue
                member.name = rest
                if member.islnk():
                    member.linkname = member.linkname.partition("/")[2]
                members.append(member)
            tar.extractall(incoming, members=members, filter="data")
    except (OSError, urllib.error.URLError, tarfile.TarError) as exc:
        raise OpError("source_failed", f"the archive of {row['repository']} at {tag} could not be fetched or unpacked: {exc}", "app") from exc
    finally:
        packed.unlink(missing_ok=True)


def clones() -> Path | None:
    raw = os.environ.get(CLONES_ENV)
    if not raw:
        return None
    folder = Path(raw).expanduser()
    return folder if folder.is_absolute() and folder.is_dir() else None


def _local_clone(row: dict) -> Path | None:
    base = clones()
    if base is None:
        return None
    name = row["repository"].split("/", 1)[1]
    found = base / name
    if found.is_symlink() or not (found / ".git").exists():
        return None
    return found


def _local(row: dict, tag: str, clone: Path, incoming: Path) -> dict:
    tagged = _run(["rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}"], cwd=clone, timeout=60)
    ref = tag if tagged.returncode == 0 else "HEAD"
    head = tagged if tagged.returncode == 0 else _run(["rev-parse", "--verify", "--quiet", "HEAD^{commit}"], cwd=clone, timeout=60)
    commit = head.stdout.decode("ascii", "replace").strip()
    if head.returncode != 0 or not commit:
        raise OpError("source_failed", f"the local clone {clone} has no commit to read", "app")
    done = _run(["clone", "--quiet", "--no-checkout", "--no-hardlinks", "--", str(clone), str(incoming)])
    if done.returncode != 0:
        raise OpError("source_failed", f"git could not copy the local clone {clone}: {_last(done.stderr) or f'exit {done.returncode}'}", "app")
    out = _run(["-c", "advice.detachedHead=false", "checkout", "--quiet", "--detach", commit], cwd=incoming)
    if out.returncode != 0:
        raise OpError("source_failed", f"git could not check out {commit[:12]} from {clone}: {_last(out.stderr) or f'exit {out.returncode}'}", "app")
    _remove(incoming / ".git")
    return {"commit": commit, "by": "local", "origin": str(clone), "ref": ref}


def _fetch(row: dict, tag: str, incoming: Path) -> dict:
    clone = _local_clone(row)
    if clone is not None:
        return _local(row, tag, clone, incoming)
    if shutil.which("git"):
        return {"commit": _clone(row, tag, incoming), "by": "git", "origin": f"https://github.com/{row['repository']}.git", "ref": tag}
    _archive(row, tag, incoming)
    return {"commit": None, "by": "archive", "origin": f"https://codeload.github.com/{row['repository']}", "ref": tag}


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
        for left in root().glob(f".incoming-{key}-*"):
            if left.is_dir() and not left.is_symlink():
                _remove(left)
            elif left.is_file():
                left.unlink(missing_ok=True)
        got = _fetch(row, tag, incoming)
        commit, how = got["commit"], got["by"]
        if got["ref"] != tag:
            folder_name = f"{key}@{commit[:12]}"
        files, size = _measure(incoming)
        found_licences = _licence_files(incoming)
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
                "tag": got["ref"],
                "release_tag": tag,
                "commit": commit,
                "by": how,
                "origin": got["origin"],
                "files": files,
                "bytes": size,
                "licence": row.get("licence"),
                "licences": found_licences,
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
    return {"source": _view(key, entry), "fetched": True, "by": how}


def remove(app: str) -> dict:
    key, entry, folder = find(app)
    with _lock:
        _remove(folder)
        index = _index()
        index.pop(key, None)
        _save(index)
    bus.emit("source.removed", {"app": key})
    return {"removed": key, "path": str(folder)}
