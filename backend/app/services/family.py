import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

from app import __version__
from app.services import paths
from app.services.errors import OpError

URL = "https://raw.githubusercontent.com/nodemode-dev/formadaptor/spec/family.json"
URL_ENV = "FORMANYTHING_FAMILY_URL"
FORMAT = "formai-family"
FRESH = 600
TIMEOUT = 15
SIZE_MAX = 4 * 1024 * 1024
REPOSITORY = re.compile(r"^nodemode-dev/[A-Za-z0-9._-]+\Z")
TAG = re.compile(r"^[A-Za-z0-9._+-]{1,64}\Z")
ID = re.compile(r"^[a-z][a-z0-9-]{1,63}\Z")
KEPT = ("id", "app", "repo", "repository", "site", "name", "kind", "summary", "licence", "state", "launcher")
_lock = threading.Lock()


def url() -> str:
    return os.environ.get(URL_ENV) or URL


def _cache():
    return paths.sub("family") / "family.json"


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _fetch() -> dict:
    opener = urllib.request.build_opener()
    req = urllib.request.Request(url(), headers={"Accept": "application/json", "User-Agent": f"formanything/{__version__}"})
    with opener.open(req, timeout=TIMEOUT) as res:
        raw = res.read(SIZE_MAX + 1)
    if len(raw) > SIZE_MAX:
        raise ValueError("the file is larger than 4 MB")
    data = json.loads(raw)
    if not isinstance(data, dict) or data.get("format") != FORMAT or data.get("format_version") != 1 or not isinstance(data.get("apps"), list):
        raise ValueError(f"the file is not {FORMAT} version 1")
    return data


def _read_cache() -> dict | None:
    try:
        kept = json.loads(_cache().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if isinstance(kept, dict) and isinstance(kept.get("family"), dict) and isinstance(kept["family"].get("apps"), list):
        return kept
    return None


def _write_cache(data: dict, at: str) -> None:
    target = _cache()
    tmp = target.with_name(f"family.{os.getpid()}.tmp")
    tmp.write_text(json.dumps({"fetched_at": at, "fetched_epoch": time.time(), "url": url(), "family": data}, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, target)


def _release(value) -> dict | None:
    if not isinstance(value, dict):
        return None
    tag = value.get("tag")
    if not isinstance(tag, str) or not TAG.match(tag):
        return None
    out = {k: value.get(k) for k in ("version", "tag", "published", "url")}
    skills = value.get("skills")
    out["skills"] = [s for s in skills if isinstance(s, str)] if isinstance(skills, list) else []
    return out


def _app(entry: dict) -> dict | None:
    if not isinstance(entry, dict) or entry.get("public") is not True or not isinstance(entry.get("id"), str) or not ID.match(entry["id"]):
        return None
    repository = entry.get("repository")
    if not isinstance(repository, str) or not REPOSITORY.match(repository):
        return None
    out = {k: entry.get(k) for k in KEPT}
    agents = entry.get("agents") if isinstance(entry.get("agents"), dict) else {}
    out["agents"] = {"mcp": agents.get("mcp") is True, "skills": agents.get("skills") if isinstance(agents.get("skills"), str) else ""}
    out["release"] = _release(entry.get("release"))
    if isinstance(entry.get("manifest"), dict):
        out["manifest"] = entry["manifest"]
    out["github"] = f"https://github.com/{repository}"
    return out


def _view(kept: dict, origin: str, message: str, reachable: bool | None) -> dict:
    data = kept["family"]
    rows = [a for a in (_app(e) for e in data["apps"]) if a]
    private = sum(1 for e in data["apps"] if isinstance(e, dict) and e.get("public") is False)
    return {
        "url": kept.get("url") or url(),
        "reachable": reachable,
        "from": origin,
        "message": message,
        "fetched_at": kept.get("fetched_at"),
        "generated": data.get("generated"),
        "registry_version": (data.get("source") or {}).get("registry_version") if isinstance(data.get("source"), dict) else None,
        "content_sha256": data.get("content_sha256"),
        "count": len(rows),
        "private": private,
        "apps": rows,
    }


def family(refresh: bool = False) -> dict:
    with _lock:
        kept = _read_cache()
        if kept and not refresh and time.time() - float(kept.get("fetched_epoch") or 0) < FRESH:
            return _view(kept, "cache", "the copy fetched less than ten minutes ago", None)
        try:
            data = _fetch()
        except (OSError, ValueError, urllib.error.URLError) as exc:
            reason = str(getattr(exc, "reason", "") or exc)
            if kept:
                return _view(kept, "cache", f"family.json could not be reached ({reason}), so this is the copy fetched {kept.get('fetched_at')}", False)
            return {
                "url": url(),
                "reachable": False,
                "from": "none",
                "message": f"family.json could not be reached ({reason}) and FormAnything has no copy of it yet, so no app is listed. Try again when this computer is online.",
                "fetched_at": None,
                "generated": None,
                "registry_version": None,
                "content_sha256": None,
                "count": 0,
                "private": 0,
                "apps": [],
            }
        at = _now()
        kept = {"fetched_at": at, "fetched_epoch": time.time(), "url": url(), "family": data}
        try:
            _write_cache(data, at)
        except OSError:
            pass
        return _view(kept, "network", "fetched now", True)


def app(name: str) -> dict:
    if not isinstance(name, str) or not name.strip():
        raise OpError("bad_request", "name the app (family lists them)", "app")
    wanted = name.strip().lower()
    listed = family()
    for row in listed["apps"]:
        names = {str(row.get(k) or "").lower() for k in ("id", "app", "repo", "launcher")}
        names.add(str(row.get("repository") or "").lower().split("/")[-1])
        if wanted in names:
            return row
    if not listed["apps"]:
        raise OpError("family_unreachable", listed["message"], "app")
    raise OpError("not_found", f"{name} is not a public Form app in family.json; family lists them", "app")
