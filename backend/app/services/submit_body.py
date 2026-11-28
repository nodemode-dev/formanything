import os
import re
import threading
from pathlib import Path

from app.services import paths
from app.services import submit_rules as rules
from app.services import submit_sources as sources

TEMPLATE = ".github/pull_request_template.md"
STOP = "## For a change to the registry"
OWN_NOTE = "Read from "
GUIDE = "<!-- Filled in by FormAnything's Submit step from the prepared files and the last check. Before creating the pull request: add after Licence why you chose it, and tick the boxes on PROVENANCE.md and POLICY.md only if they hold; they are yours to tick. This line is not shown. -->"
NOTE_MAX = 12
NOTE_CHARS = 600


def path(pid: str) -> Path:
    return paths.sub("submit") / f"{pid}.pull-request.md"


def first_paragraph(text: str) -> str:
    for block in text.split("\n\n"):
        plain = " ".join(block.split())
        if plain and not plain.startswith(("```", "|", ">", "-", "*")):
            return plain
    return ""


def answers(found: dict) -> dict:
    from app.services.submit_prepare import absolute_links

    sub = found["submission"]
    here = lambda text: absolute_links(text, sub.get("repository"), sub.get("commit"))
    parts = found["readme"]
    about = first_paragraph(here(parts["about"]["text"])) if parts.get("about") else ""
    network = next((d for d in parts.get("drawn") or [] if "network" in d["title"].lower()), None)
    return {
        "what": about or sub.get("summary") or "",
        "where": f"{sub.get('repository')} at `{sub.get('commit')}`, version {sub.get('version')}" if sub.get("repository") and sub.get("commit") else "",
        "network": first_paragraph(here(network["text"])) if network else "",
        "licence": f"{sub['licence']}." if sub.get("licence") else "",
    }


def is_change(found: dict) -> bool:
    info = found["registry"]
    if not info or not info.get("ok"):
        return False
    doc = sources.read_json(Path(info["path"]), "registry/approved.json")
    rows = doc.get("approved") if isinstance(doc, dict) else None
    app_id = found["submission"].get("id")
    return isinstance(rows, list) and any(isinstance(r, dict) and r.get("id") == app_id for r in rows)


def local(text: str, found: dict) -> str:
    info = found["registry"] or {}
    known = [(str(found["root"]), "the app's local checkout")] + [(str(p), name) for name, p in (info.get("family") or {}).items() if p]
    if info.get("path"):
        known.append((info["path"], "the registry clone"))
    text = re.sub(r"\s*\((?:/|[A-Za-z]:[\\/]|~)[^)]*\)", "", text)
    text = text.replace(f" {found['root']},", "")
    for p, label in sorted(known, key=lambda k: -len(k[0])):
        text = text.replace(p, label)
    return text


def report(found: dict, check: dict | None) -> list[str]:
    sub = found["submission"]
    commit = sub.get("commit")
    if not check or check.get("commit") != commit:
        return []
    by = "the registry's own `tools/check.py` from a clone, reading the app from a clean local checkout with `--source`" if check.get("by") == "registry" else "FormAnything's own checks, without a registry clone"
    head = "## The registry's checks, run before this pull request" if check.get("by") == "registry" else "## The checks run before this pull request"
    lines = [head, "", f"Run by FormAnything's Submit step with {by}, at `{commit}`:", ""]
    for c in check.get("checks") or []:
        why = f": {local(c['reason'], found)}" if c.get("status") != "PASS" and c.get("reason") else ""
        lines.append(f"- {c.get('number')} {c.get('name')}: {c.get('status')}{why}")
    if check.get("report_md"):
        lines += ["", "The registry's checker wrote its whole report too; it follows as a comment on this pull request."]
    else:
        notes = [local(" ".join(str(n).split()), found)[:NOTE_CHARS] for n in check.get("notes") or [] if not str(n).startswith(f"{OWN_NOTE}{found['root']} with --source")][:NOTE_MAX]
        lines += [""] + [f"- {n}" for n in notes] if notes else []
    if check.get("by") == "registry" and rules.in_organisation(sub.get("repository")):
        repo = rules.fork_of(sub["repository"])
        lines += ["", f"{repo} is already in {rules.FORK_OWNER} and may be private until its release. While it is, `verify` cannot fetch it with the registry's own token, so its check 2 fails on this pull request and the checks that read the app do not run; the report above was made from a local checkout at the same commit, with nothing fetched. "
                      "Until it is public the owners choose: approve on this report with the reviewing owner's own run beside it, or wait and run `verify` again once it is public."]
    return lines + [""]


def own_template() -> list[str]:
    return [
        "## What this pull request is", "",
        "- [ ] A new app: adds `submissions/<id>/`",
        "- [ ] A change to an approved app's submission (name, kind, summary, identifier or licence)", "",
        "## For an app", "",
        "**What it does**, in two or three sentences:", "",
        "**Repository and commit**: the same as `repository` and `commit` in `submission.json`.", "",
        "**What it sends over the network**, where, and when (or \"nothing\"):", "",
        "**Licence**, and why you chose it:", "",
    ]


def text(found: dict, check: dict | None) -> str:
    info = found["registry"]
    template = sources.read(Path(info["path"]), TEMPLATE) if info and info.get("ok") else None
    lines = template.splitlines() if template else own_template()
    said = answers(found)
    passed = bool(check and check.get("passed") and check.get("by") == "registry" and check.get("commit") == found["submission"].get("commit") and all((check.get("family") or {}).values()) and not check.get("changed"))
    change = is_change(found)
    app_id = found["submission"].get("id") or found["row"]["id"]
    out: list[str] = [GUIDE, ""]
    for line in lines:
        if line.startswith(STOP):
            break
        bare = line.strip()
        if bare.startswith("- [ ] A new app") and not change:
            line = line.replace("- [ ]", "- [x]", 1).replace("<id>", app_id)
        elif bare.startswith("- [ ] A change to an approved app") and change:
            line = line.replace("- [ ]", "- [x]", 1)
        elif bare.startswith("**What it does**") and said["what"]:
            line = f"{line.rstrip()} {said['what']}"
        elif bare.startswith("**Repository and commit**") and said["where"]:
            line = f"{line.split(':', 1)[0]}: {said['where']}."
        elif bare.startswith("**What it sends over the network**") and said["network"]:
            line = f"{line.rstrip()} {said['network']}"
        elif bare.startswith("**Licence**") and said["licence"]:
            line = f"{line.rstrip()} {said['licence']}"
        elif bare.startswith("- [ ] `tools/check.py`") and passed:
            line = line.replace("- [ ]", "- [x]", 1)
        elif bare.startswith("- [ ] This pull request changes only my app's folder"):
            line = line.replace("- [ ]", "- [x]", 1)
        out.append(line)
    while out and not out[-1].strip():
        out.pop()
    out += [""] + report(found, check)
    return "\n".join(out).rstrip() + "\n"


def report_path(pid: str) -> Path:
    return paths.sub("submit") / f"{pid}.pull-request-report.md"


def _put(target: Path, data: str) -> None:
    tmp = target.with_name(f".{target.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(data, encoding="utf-8")
    os.replace(tmp, target)


def write(pid: str, found: dict, check: dict | None) -> str:
    body = text(found, check)
    _put(path(pid), body)
    report_path(pid).unlink(missing_ok=True)
    if check and check.get("report_md") and check.get("commit") == found["submission"].get("commit"):
        _put(report_path(pid), local(check["report_md"].strip(), found) + "\n")
    return body


def read(pid: str) -> str | None:
    try:
        return path(pid).read_text(encoding="utf-8")
    except OSError:
        return None
