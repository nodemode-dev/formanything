import json
import os
import posixpath
import re
import threading
from pathlib import Path

from app.services import submit, submit_body
from app.services import submit_rules as rules
from app.services import submit_sources as sources
from app.services.bus import bus
from app.services.errors import OpError

ORDER = ("format", "format_version", "id", "name", "kind", "summary", "licence", "repository", "commit", "version", "identifier", "alt_of", "platforms", "project_extensions", "minimum_os", "author", "contact", "origin")


def submission_json(doc: dict) -> str:
    ordered = {k: doc[k] for k in ORDER if k in doc}
    return json.dumps(ordered, indent=2, ensure_ascii=False) + "\n"


LINK = re.compile(r"(?<!!)\[([^\]]+)\]\(\s*<?([^)\s>]+)>?\s*\)")


def absolute_links(text: str, repository: str | None, commit: str | None, base: str = "") -> str:
    if not repository or not commit:
        return text

    def fix(m: re.Match) -> str:
        target = m.group(2)
        if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith(("#", "/", "//")):
            return m.group(0)
        clean = posixpath.normpath(posixpath.join(base, target))
        if clean.startswith(".."):
            return m.group(0)
        return f"[{m.group(1)}]({repository}/blob/{commit}/{'' if clean == '.' else clean})"

    return LINK.sub(fix, text)


def readme(found: dict, shot: str | None) -> tuple[str | None, list[dict]]:
    missing: list[dict] = []
    parts = found["readme"]
    sub = found["submission"]
    name = sub.get("name") or found["row"].get("name") or found["row"]["id"]
    if not parts["exists"] or not parts["about"]:
        missing.append({"file": "README.md", "what": "a ## section of README.md that says what the app does", "fix": "README.md"})
        return None, missing
    lines = [f"# {name}", ""]
    if sub.get("summary"):
        lines += [str(sub["summary"]), ""]
    if shot:
        lines += [f"![{name}]({shot})", ""]
    else:
        missing.append({"file": "README.md", "what": "a screenshot in docs/ or assets/ named with \"screenshot\"", "fix": None})
    if sub.get("repository") and sub.get("commit"):
        lines += [f"Repository: {sub['repository']} at commit `{sub['commit']}`, version {sub.get('version', '')}, licence {sub.get('licence', '')}.", ""]
    here = lambda text: absolute_links(text, sub.get("repository"), sub.get("commit"))
    lines += [f"## {parts['about']['title']}", "", here(parts["about"]["text"]), ""]
    for drawn in parts["drawn"]:
        lines += [f"## {drawn['title']}", "", here(drawn["text"]), ""]
    if not any("network" in d["title"].lower() for d in parts["drawn"]):
        missing.append({"file": "README.md", "what": "a ## section of README.md whose heading names the network", "fix": "README.md"})
    return "\n".join(lines).rstrip() + "\n", missing


def provenance(found: dict) -> tuple[str | None, list[dict]]:
    p = found["provenance"]
    missing: list[dict] = []
    if not p["exists"] or not p["text"]:
        missing.append({"file": "PROVENANCE.md", "what": "spec/PROVENANCE.md, the clean-room statement and the public sources", "fix": "spec/PROVENANCE.md"})
        return None, missing
    if not p["statement"]:
        missing.append({"file": "PROVENANCE.md", "what": "the sentence in spec/PROVENANCE.md that no other product's code, binary, help text, artwork or data was opened, copied or used", "fix": "spec/PROVENANCE.md"})
    sub = found["submission"]
    here = lambda text, base: absolute_links(text, sub.get("repository"), sub.get("commit"), base)
    text = here(p["text"].rstrip(), "spec") + "\n"
    if found["notice_works"]:
        text += "\n## Third-party code\n\nAs listed in the app's `NOTICE.md`:\n\n" + here(found["notice_works"].rstrip(), "") + "\n"
    else:
        missing.append({"file": "PROVENANCE.md", "what": "a third-party section in NOTICE.md listing the code the app uses", "fix": "NOTICE.md"})
    return text, missing


def changelog(found: dict) -> tuple[str | None, list[dict]]:
    entry = found["changelog"]
    if not entry:
        version = found["conf"].get("version") or "the version"
        return None, [{"file": "CHANGELOG.md", "what": f"a CHANGELOG.md heading for {version}", "fix": "CHANGELOG.md"}]
    return "# Changelog\n\n" + entry["text"].rstrip() + "\n", []


def _write(path: Path, data: bytes) -> None:
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise OpError("path_taken", f"{path} is a link or a folder, so it is not written over", "registry")
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def _folder(dest: Path, stop: Path) -> None:
    current = dest
    chain = []
    while current != stop and current != current.parent:
        chain.append(current)
        current = current.parent
    for p in reversed(chain):
        if p.is_symlink():
            raise OpError("symbolic_link", f"{p} is a symbolic link, which is not followed", "registry")
        if p.exists() and not p.is_dir():
            raise OpError("path_taken", f"{p} is a file where the submission's folder belongs", "registry")
        p.mkdir(exist_ok=True)


READS = ("README.md", "CHANGELOG.md", "NOTICE.md", sources.CONF, "spec/PROVENANCE.md", "spec/SPEC.md", "spec/README.md", *rules.LICENCE_FILES)


def unread(found: dict) -> list[str]:
    loose = set(found["facts"].get("untracked") or [])
    shot = found["screenshot"]
    return [d for d in found["facts"].get("dirty") or [] if d not in loose and (d in READS or d.startswith("apps/") or d == shot)]


def prepare(pid: str) -> dict:
    with submit.lock(pid):
        found = submit.gather(pid)
        info = found["registry"]
        if info and not info["ok"]:
            raise OpError("invalid_folder", f"the chosen registry clone cannot be used: {info['problem']}; choose it again or clear it", "registry")
        changed = unread(found)
        if changed:
            head = (found["facts"].get("head") or "")[:7]
            raise OpError("invalid_folder", f"{submit._shown(changed)} {'is' if len(changed) == 1 else 'are'} changed in the app's folder but not in the commit {head}, and Prepare takes the submission's words from {'it' if len(changed) == 1 else 'them'}: the files would say what the commit does not. Commit and push the change, or set it aside, then Prepare.", "id")
        sub = found["submission"]
        if not sub.get("id"):
            raise OpError("not_a_project", f"{found['entry_rel']} gives no catalog.id, so the submission has no folder name", "id")
        dest = submit.target(found)
        stop = Path(info["path"]) if info else found["root"]
        _folder(dest, stop)
        shot_rel = found["screenshot"]
        shot_name = Path(shot_rel).name if shot_rel else None
        texts: dict[str, str | None] = {"submission.json": submission_json(sub)}
        missing: list[dict] = [{"file": "submission.json", "what": f"{m['field']} (from {m['source']})" if m["source"] else m["field"], "fix": m["file"]} for m in found["missing"]]
        for name, make in (("README.md", lambda: readme(found, shot_name)), ("PROVENANCE.md", lambda: provenance(found)), ("CHANGELOG.md", lambda: changelog(found))):
            text, gaps = make()
            texts[name] = text
            missing += gaps
        written = []
        for name in rules.FILES:
            text = texts.get(name)
            if text is None:
                continue
            _write(dest / name, text.encode("utf-8"))
            written.append(name)
        if shot_rel:
            src = found["root"] / shot_rel
            if not src.is_symlink() and src.is_file():
                _write(dest / shot_name, src.read_bytes())
                written.append(shot_name)
        before = submit.state(pid).get("prepared")
        removed = []
        if isinstance(before, dict) and before.get("folder") == str(dest):
            for name in before.get("written") or []:
                old = dest / str(name)
                if name not in written and Path(str(name)).name == name and old.is_file() and not old.is_symlink():
                    old.unlink()
                    removed.append(name)
        extra = sorted(p.name for p in dest.iterdir() if p.name not in written and not p.name.startswith("."))
        prepared = {"folder": str(dest), "commit": sub.get("commit"), "at": submit.now(), "written": written, "removed": removed, "missing": missing, "extra": extra, "in_registry": bool(info)}
        submit.update_state(pid, prepared=prepared, check=None)
        submit_body.write(pid, found, None)
    bus.emit("submit.changed", {"id": pid, "what": "prepared"})
    return {**prepared, "files": {name: texts.get(name) for name in rules.FILES}}


def preview(pid: str) -> dict:
    kept = submit.state(pid).get("prepared")
    if not isinstance(kept, dict) or not kept.get("folder"):
        return {"id": pid, "prepared": None, "files": {name: None for name in rules.FILES}, "body": None, "body_file": None}
    folder = Path(kept["folder"])
    files: dict = {}
    for name in rules.FILES:
        path = folder / name
        try:
            files[name] = path.read_text(encoding="utf-8")[:sources.TEXT_MAX] if path.is_file() and not path.is_symlink() else None
        except OSError:
            files[name] = None
    body = submit_body.read(pid)
    return {"id": pid, "prepared": kept, "files": files, "body": body, "body_file": str(submit_body.path(pid)) if body is not None else None}
