import json
import os
import re
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from app.services import family, kit_tool, paths, projects
from app.services import submit_deps as deps
from app.services import submit_git as gitfacts
from app.services import submit_rules as rules
from app.services import submit_sources as sources
from app.services.bus import bus
from app.services.errors import OpError

FOLDER = "submit"
FAMILY_CHECKOUTS = ("formcompiler", "formadaptor", "formportal")
REGISTRY_FOLDER = "formanything-registry"
JUDGED = ("tools", "kit", "schema", "registry")
CREDIT = ("author", "contact", "login")
ITEMS = (
    "repository", "commit", "clean", "pushed", "tag", "version", "contract", "entry", "products_row", "notice",
    "instead_of", "clean_room", "provenance", "licence", "names", "readme", "screenshot", "icon", "changelog", "credit", "registry",
)
SHOWN_MAX = 6
_locks: dict[str, threading.Lock] = {}
_guard = threading.Lock()


def lock(pid: str) -> threading.Lock:
    with _guard:
        return _locks.setdefault(pid, threading.Lock())


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _state_file(pid: str) -> Path:
    return paths.sub(FOLDER) / f"{pid}.json"


def state(pid: str) -> dict:
    try:
        data = json.loads(_state_file(pid).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save_state(pid: str, data: dict) -> None:
    target = _state_file(pid)
    tmp = target.with_name(f"{pid}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, target)


def update_state(pid: str, **changes) -> dict:
    with _guard:
        data = state(pid)
        data.update(changes)
        save_state(pid, data)
        return data


def _shown(names: list[str]) -> str:
    more = len(names) - SHOWN_MAX
    return ", ".join(names[:SHOWN_MAX]) + (f" and {more} more" if more > 0 else "")


def _absolute(raw, field: str) -> Path:
    if not isinstance(raw, str) or not raw.strip() or re.search(r"[\x00-\x1f\x7f]", raw):
        raise OpError("invalid_folder", f"{field} must be a folder's path", field)
    path = Path(raw.strip()).expanduser()
    if not path.is_absolute():
        raise OpError("invalid_folder", f"{field} must be an absolute path", field)
    if path.is_symlink():
        raise OpError("symbolic_link", f"{field} is a symbolic link, which is not followed; give the folder it points to", field)
    return path.resolve()


def registry_info(raw: str | None) -> dict | None:
    if not raw:
        return None
    path = Path(raw)
    info: dict = {"path": str(path), "ok": False, "problem": "", "remotes": [], "family": {}, "licences": None, "blocked": None}
    if not path.is_dir():
        info["problem"] = f"there is no folder at {path}"
        return info
    for rel in ("tools/check.py", "tools/registry.py", "registry/licences.json", "kit/tools/formapp.py"):
        if not (path / rel).is_file() or (path / rel).is_symlink():
            info["problem"] = f"{path} has no {rel}, so it is not a clone of {rules.REGISTRY}"
            return info
    if (path / "submissions").is_symlink():
        info["problem"] = "its submissions folder is a symbolic link, which is not followed"
        return info
    info["ok"] = True
    licences = sources.read_json(path, "registry/licences.json")
    rows = licences.get("licences") if isinstance(licences, dict) else None
    info["licences"] = [r for r in rows if isinstance(r, dict) and isinstance(r.get("id"), str)] if isinstance(rows, list) else None
    blocked = sources.read_json(path, "registry/blocklist.json")
    info["blocked"] = blocked.get("blocked") if isinstance(blocked, dict) and isinstance(blocked.get("blocked"), list) else None
    info["upstream"] = None
    info["behind"] = None
    if gitfacts.git() and gitfacts.text(path, "rev-parse", "--git-dir") is not None:
        names = (gitfacts.text(path, "remote") or "").split()
        info["remotes"] = [{"name": n, "url": gitfacts.text(path, "remote", "get-url", n) or "", "repository": gitfacts.https_address(gitfacts.text(path, "remote", "get-url", n))} for n in names]
        info["branch"] = gitfacts.text(path, "symbolic-ref", "--quiet", "--short", "HEAD")
        upstream = next((r["name"] for r in info["remotes"] if (r["repository"] or "").lower() == rules.REGISTRY_URL.lower()), None)
        if upstream and gitfacts.text(path, "rev-parse", "--verify", "--quiet", f"{upstream}/main") is not None:
            info["upstream"] = upstream
            info["behind"] = gitfacts.run(path, "merge-base", "--is-ancestor", f"{upstream}/main", "HEAD").returncode != 0
            apart = gitfacts.run(path, "diff", "--name-only", "-z", f"{upstream}/main", "HEAD", "--", *JUDGED)
            info["differs"] = [n for n in apart.stdout.decode("utf-8", "replace").split("\0") if n] if apart.returncode == 0 else []
        done = gitfacts.run(path, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--", *JUDGED)
        info["changed"] = [e[3:] for e in done.stdout.decode("utf-8", "replace").split("\0") if len(e) > 3] if done.returncode == 0 else []
    marks = {"formcompiler": "scripts/registry.py", "formadaptor": "spec/agent-manifest.schema.json", "formportal": "catalog/products.json"}
    for name in FAMILY_CHECKOUTS:
        sibling = path.parent / name
        info["family"][name] = str(sibling) if (sibling / marks[name]).is_file() and not sibling.is_symlink() else None
    return info


def beside_registry(root: Path) -> str | None:
    candidate = root.parent / REGISTRY_FOLDER
    if candidate.is_symlink() or not candidate.is_dir():
        return None
    info = registry_info(str(candidate.resolve()))
    return info["path"] if info and info["ok"] else None


def choose(pid: str, registry: str | None = None, author: str | None = None, contact: str | None = None, login: str | None = None, repository: str | None = None, origin: str | None = None) -> dict:
    projects.folder(pid)
    changes: dict = {}
    if registry is not None:
        if registry.strip():
            path = _absolute(registry, "registry")
            info = registry_info(str(path))
            if not info or not info["ok"]:
                raise OpError("invalid_folder", (info or {}).get("problem") or "not a registry clone", "registry")
            changes["registry"] = str(path)
        else:
            changes["registry"] = None
    limits = {"author": 100, "contact": 200, "login": 39}
    for key, value in (("author", author), ("contact", contact), ("login", login)):
        if value is None:
            continue
        text = " ".join(value.split())
        if text and (len(text) > limits[key] or re.search(r"[\x00-\x1f\x7f]", text)):
            raise OpError("bad_request", f"{key} is one line of at most {limits[key]} characters", key)
        if key == "login":
            text = text.removeprefix("@")
        if key == "login" and text and not rules.LOGIN_RE.match(text):
            raise OpError("bad_request", "login is a GitHub login: letters, digits and hyphens, up to 39 characters", key)
        if key == "login" and text.lower() == rules.FORK_OWNER.lower():
            raise OpError("bad_request", f"login is a person's GitHub login: {rules.FORK_OWNER} is the family's organisation, which cannot be made a maintainer; give the login of the person who speaks for the app", key)
        if key == "contact" and text and len(text) < 3:
            raise OpError("bad_request", "contact is an email address or a URL of 3 to 200 characters", key)
        changes[key] = text or None
    for key, value in (("repository", repository), ("origin", origin)):
        if value is None:
            continue
        if re.search(r"[\x00-\x1f\x7f]", value):
            raise OpError("bad_request", f"{key} is one line", key)
        given = rules.address(value) if value.strip() else None
        if value.strip() and not given:
            raise OpError("bad_request", f"{key} is a GitHub repository's address, https://github.com/<owner>/<repo>", key)
        changes[key] = given
    update_state(pid, **changes)
    bus.emit("submit.changed", {"id": pid, "what": "chosen"})
    return status(pid)


def contract_at(pid: str, root: Path, commit: str | None) -> dict | None:
    if not commit:
        return None
    kept = state(pid).get("contract")
    if isinstance(kept, dict) and kept.get("commit") == commit and kept.get("path") == str(root) and isinstance(kept.get("report"), dict):
        return kept
    with tempfile.TemporaryDirectory(prefix="formanything-submit-") as tmp:
        tree = Path(tmp) / "tree"
        gitfacts.export(root, commit, tree)
        code, report, err = kit_tool.run(["validate", str(tree), "--json"])
    if report is None or code not in (0, 1):
        raise OpError("tool_failed", kit_tool.last_line(err) or f"the kit's checker stopped with exit code {code}")
    report["folder"] = f"{root} at {commit[:12]}"
    kept = {"commit": commit, "path": str(root), "checked_at": now(), "report": report}
    update_state(pid, contract=kept)
    return kept


def _taken(info: dict | None, app_id: str) -> tuple[list[dict], list[str]]:
    taken: list[dict] = []
    read_from: list[str] = []
    fc = (info or {}).get("family", {}).get("formcompiler")
    if fc:
        read_from.append("formcompiler apps/")
        for p in sorted((Path(fc) / "apps").glob("*.json")):
            doc = sources.read_json(Path(fc), f"apps/{p.name}")
            if not isinstance(doc, dict):
                continue
            cat = doc.get("catalog") if isinstance(doc.get("catalog"), dict) else {}
            if cat.get("id") == app_id or doc.get("app") == app_id:
                continue
            taken.append({"where": f"formcompiler apps/{p.name}", "ids": [doc.get("app"), cat.get("id")], "names": [doc.get("title"), cat.get("name")], "identifier": cat.get("identifier")})
    kept = family._read_cache()
    if kept:
        read_from.append("the kept family list")
        for row in kept["family"].get("apps") or []:
            if not isinstance(row, dict) or row.get("id") == app_id or row.get("app") == app_id:
                continue
            taken.append({"where": f"the family list ({row.get('id')})", "ids": [row.get("id"), row.get("app")], "names": [row.get("name")], "identifier": row.get("identifier")})
    return taken, read_from


NOREPLY = re.compile(r"^(?:[0-9]+\+)?([A-Za-z0-9-]{1,39})@users\.noreply\.github\.com\Z", re.I)
AUTHOR_LOGIN = "the author of the newest commit that is not a merge; make sure it is the GitHub login"


def commit_login(root: Path, head: str | None) -> str | None:
    if not head:
        return None
    said = gitfacts.text(root, "log", "-1", "--no-merges", "--format=%an%n%ae", head) or ""
    name, _, mail = said.partition("\n")
    m = NOREPLY.match(mail.strip())
    login = m.group(1) if m else name.strip()
    if not rules.LOGIN_RE.match(login) or login.lower() == rules.FORK_OWNER.lower():
        return None
    return login


def credit(pid: str, facts: dict) -> dict:
    kept = state(pid)
    out: dict = {}
    repository = facts.get("repository")
    owner = (rules.parse_repository(repository or "") or (None, None))[0]
    if rules.in_organisation(repository):
        owner = None
    root = Path(facts["path"])
    holder = sources.copyright_holder(root)
    author_login = None if owner or kept.get("login") else commit_login(root, facts.get("head"))
    derived = {
        "author": (holder["value"], f"{holder['file']} line {holder['line']}") if holder else (None, None),
        "login": (owner, "the repository's owner") if owner else ((author_login, AUTHOR_LOGIN) if author_login else (None, None)),
    }
    for key in ("author", "login", "contact"):
        value = kept.get(key)
        if value:
            out[key] = {"value": value, "source": "given in the Submit step"}
            continue
        if key == "contact":
            login = out.get("login", {}).get("value")
            out[key] = {"value": f"https://github.com/{login}", "source": "the login's GitHub page"} if login else {"value": None, "source": None}
            continue
        value, source = derived[key]
        out[key] = {"value": value, "source": source}
    given_origin = kept.get("origin")
    fork = rules.fork_of(repository or "")
    in_org = rules.in_organisation(repository)
    out["repository"] = {"value": repository, "source": "given in the Submit step" if facts.get("repository_given") else (f"the remote {facts.get('remote')}" if repository else None)}
    out["origin"] = {"value": given_origin or repository, "source": "given in the Submit step" if given_origin else ("the submitted repository" if repository else None)}
    out["fork"] = {"value": fork, "source": (f"the repository itself, already in {rules.FORK_OWNER}: no fork is made" if in_org else "named after the submitted repository") if fork else None}
    for entry in out.values():
        entry["given"] = entry["source"] == "given in the Submit step"
        entry["confirm"] = entry["source"] == AUTHOR_LOGIN
    return out


def submission(pid: str, root: Path, facts: dict, found: dict) -> tuple[dict, list[dict]]:
    entry_rel, entry = found["entry_rel"], found["entry"] or {}
    catalog = entry.get("catalog") if isinstance(entry.get("catalog"), dict) else {}
    conf = found["conf"]
    who = found["credit"]
    repository = facts.get("repository")
    alt = found["instead_of"]
    values: dict = {
        "format": ("formanything-submission", "the format"),
        "format_version": (1, "the format"),
        "id": (catalog.get("id"), f"{entry_rel} catalog.id"),
        "name": (catalog.get("name") or conf.get("productName"), f"{entry_rel} catalog.name"),
        "kind": (catalog.get("kind"), f"{entry_rel} catalog.kind"),
        "summary": (catalog.get("summary"), f"{entry_rel} catalog.summary"),
        "licence": (catalog.get("licence"), f"{entry_rel} catalog.licence"),
        "repository": (repository, "the git remote"),
        "commit": (facts.get("head"), "the git HEAD"),
        "version": (conf.get("version"), sources.CONF),
        "identifier": (conf.get("identifier") or catalog.get("identifier"), sources.CONF),
        "alt_of": ((alt or {}).get("value", ""), f"{alt['file']} line {alt['line']}" if alt else "no instead-of line, so empty"),
        "platforms": (entry.get("platforms") if isinstance(entry.get("platforms"), list) else None, f"{entry_rel} platforms"),
        "project_extensions": (catalog.get("project_extensions") if isinstance(catalog.get("project_extensions"), list) else None, f"{entry_rel} catalog.project_extensions"),
        "minimum_os": (None, f"{entry_rel} catalog.minimum_os"),
        "author": (who["author"]["value"], who["author"]["source"]),
        "contact": (who["contact"]["value"], who["contact"]["source"]),
    }
    if isinstance(values["platforms"][0], list):
        values["platforms"] = ([str(p).rstrip("?").partition("=")[0] for p in values["platforms"][0]], values["platforms"][1])
    mos = catalog.get("minimum_os")
    if isinstance(mos, dict):
        values["minimum_os"] = ({k: str(mos.get(k) or "") for k in ("macos", "windows", "linux")}, values["minimum_os"][1])
    fork = who["fork"]["value"]
    login = who["login"]["value"]
    credited = who["origin"]["value"]
    origin_ok = repository and credited and fork and login and who["author"]["value"]
    values["origin"] = ({"repository": credited, "author": who["author"]["value"], "login": login, "fork": fork} if origin_ok else None, "the repository and the credit")
    doc: dict = {}
    missing: list[dict] = []
    fixes = {"repository": None, "commit": None, "version": sources.CONF, "identifier": sources.CONF, "author": "NOTICE.md", "contact": None, "origin": None}
    for key, (value, source) in values.items():
        if value is None or value == "":
            if key == "alt_of":
                doc[key] = ""
                continue
            missing.append({"field": key, "source": source, "file": fixes.get(key, entry_rel)})
            continue
        doc[key] = value
    return doc, missing


def given(facts: dict, root: Path, repository: str | None) -> None:
    facts["remote_repository"] = facts.get("repository")
    facts["repository_given"] = bool(repository)
    facts["given_remote"] = None
    if not repository:
        return
    facts["repository"] = repository
    if not facts.get("repo"):
        return
    for name in (gitfacts.text(root, "remote") or "").split():
        url = gitfacts.text(root, "remote", "get-url", name)
        if (gitfacts.https_address(url) or "").lower() == repository.lower():
            facts.update(given_remote=name, remote=name, remote_url=url)
            break
    if facts["given_remote"]:
        facts["pushed_on"] = [b for b in facts.get("pushed_on") or [] if b.startswith(facts["given_remote"] + "/")]
        facts["pushed"] = bool(facts["pushed_on"]) if facts.get("head") else facts.get("pushed")
    else:
        facts["pushed"] = None


def gather(pid: str) -> dict:
    row = projects.find(pid)
    root = projects.folder(pid)
    facts = gitfacts.facts(root)
    facts["path"] = str(root)
    given(facts, root, state(pid).get("repository"))
    conf = sources.conf(root)
    entry_rel, entry = sources.entry(root, pid)
    found = {
        "row": row,
        "root": root,
        "facts": facts,
        "conf": conf,
        "entry_rel": entry_rel,
        "entry": entry,
        "products_row": sources.products_row(root),
        "instead_of": sources.instead_of(root),
        "readme": sources.readme_parts(root),
        "changelog": sources.changelog_entry(root, conf.get("version") if isinstance(conf.get("version"), str) else None),
        "provenance": sources.provenance(root),
        "notice_works": sources.notice_works(root),
        "screenshot": sources.screenshot(root),
        "licence_file": sources.licence_file(root),
        "credit": credit(pid, facts),
        "registry": registry_info(state(pid).get("registry")),
    }
    found["registry_found"] = beside_registry(root) if found["registry"] is None else None
    doc, missing = submission(pid, root, facts, found)
    found["submission"], found["missing"] = doc, missing
    return found


def target(found: dict) -> Path:
    info = found["registry"]
    app_id = found["submission"].get("id") or found["row"]["id"]
    if info and info["ok"]:
        return Path(info["path"]) / "submissions" / app_id
    return found["root"] / "dist" / "submission" / app_id


def item(key: str, state_: str, value: str, detail: str, pane: str | None = None, file: str | None = None, line: int | None = None) -> dict:
    return {"key": key, "state": state_, "value": value, "detail": detail, "fix": {"pane": pane, "file": file, "line": line}}


def status(pid: str) -> dict:
    from app.services.submit_status import dock_entries, items

    found = gather(pid)
    contract = None
    contract_error = ""
    try:
        contract = contract_at(pid, found["root"], found["facts"].get("head"))
    except OpError as err:
        contract_error = err.message
    found["contract"], found["contract_error"] = contract, contract_error
    found["deps"] = deps.survey(found["root"], (found["entry"] or {}).get("toolchain") if isinstance((found["entry"] or {}).get("toolchain"), dict) else {})
    found["taken"] = _taken(found["registry"], found["submission"].get("id") or pid)
    found["dock_entries"] = dock_entries(found)
    rows = items(found)
    kept = state(pid)
    blocking = [r["key"] for r in rows if r["state"] == "missing"]
    return {
        "id": pid,
        "name": found["row"].get("name"),
        "path": str(found["root"]),
        "ready": not blocking,
        "blocking": blocking,
        "items": rows,
        "submission": found["submission"],
        "missing_fields": found["missing"],
        "registry": found["registry"],
        "registry_found": found["registry_found"],
        "target": str(target(found)),
        "prepared": kept.get("prepared"),
        "check": kept.get("check"),
        "stale": {
            "prepared": bool(kept.get("prepared")) and (kept["prepared"].get("commit") != found["facts"].get("head") or kept["prepared"].get("folder") != str(target(found))),
            "check": bool(kept.get("check")) and kept["check"].get("commit") != found["facts"].get("head"),
        },
        "credit": found["credit"],
        "dock_entries": found["dock_entries"],
        "read_at": now(),
    }
