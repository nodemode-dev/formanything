import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from app.services import kit_tool, licences, paths, runtime, submit, submit_body, submit_handoff, tool_paths
from app.services import submit_deps as deps
from app.services import submit_git as gitfacts
from app.services import submit_rules as rules
from app.services import submit_sources as sources
from app.services.bus import bus
from app.services.errors import OpError

NAMES = {1: "Shape", 2: "Repository", 3: "The Form App Contract", 4: "The proposed registry entry", 5: "Dependencies", 6: "Refusals", 7: "Names", 8: "Block list"}
PASS, FAIL, NOT_RUN = "PASS", "FAIL", "NOT RUN"
CHECK_WAIT = 900
PROBE_WAIT = 20
OUTPUT_CAP = 16 * 1024 * 1024


def _probe(python: str) -> bool:
    try:
        done = subprocess.run([python, "-I", "-c", "import jsonschema, tomllib"], env=runtime.outside_env(), capture_output=True, timeout=PROBE_WAIT, stdin=subprocess.DEVNULL, shell=False, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return done.returncode == 0


def checker_python(clone: Path) -> str | None:
    tried: list[str] = []
    chosen = os.environ.get(kit_tool.PYTHON_ENV)
    if chosen:
        tried.append(chosen)
    for venv in (".venv", "venv"):
        for rel in ("bin/python", "Scripts/python.exe"):
            if (clone / venv / rel).is_file():
                tried.append(str(clone / venv / rel))
    if not paths.frozen():
        import sys

        tried.append(sys.executable)
    search = tool_paths.path()
    tried += [found for name in tool_paths.NAMES["python"] if (found := tool_paths.which(name, search))]
    seen = set()
    for python in tried:
        if python in seen:
            continue
        seen.add(python)
        if _probe(python):
            return python
    return None


def _outcome(number: int, status: str, errors: list[dict] | None = None, notes: list[str] | None = None, reason: str = "") -> dict:
    return {"number": number, "name": NAMES[number], "status": status, "reason": reason, "errors": errors or [], "notes": notes or []}


def run_registry(found: dict, folder: Path) -> dict:
    info = found["registry"]
    clone = Path(info["path"])
    python = checker_python(clone)
    if python is None:
        raise OpError("python_missing", f"the registry's checker needs Python 3.12 or newer with jsonschema 4.26.0, and no Python here has it; run pip install -r {clone / 'tools' / 'requirements.txt'} for the Python on your path, or set {kit_tool.PYTHON_ENV}")
    command = [python, "-I", str(clone / "tools" / "check.py"), "--json", "--source", str(found["root"])]
    for name, path in info["family"].items():
        if path:
            command += [f"--{name}", path]
    markdown = paths.sub("submit") / f"{found['row']['id']}.report.md"
    markdown.unlink(missing_ok=True)
    if '"--markdown"' in (sources.read(clone, "tools/check.py") or ""):
        command += ["--markdown", str(markdown)]
    command.append(str(folder))
    env = {k: v for k, v in runtime.outside_env().items() if not k.startswith("PYTHON") and k != "GH_TOKEN"}
    env["PYTHONIOENCODING"] = "utf-8"
    try:
        done = subprocess.run(command, cwd=clone, env=env, capture_output=True, timeout=CHECK_WAIT, stdin=subprocess.DEVNULL, shell=False, check=False)
    except subprocess.TimeoutExpired as exc:
        raise OpError("tool_timeout", f"the registry's checker did not finish in {CHECK_WAIT // 60} minutes") from exc
    except OSError as exc:
        raise OpError("python_missing", f"the registry's checker could not start: {exc}") from exc
    out = done.stdout[:OUTPUT_CAP].decode("utf-8", "replace")
    try:
        report = json.loads(out)
    except ValueError:
        said = kit_tool.last_line(done.stderr.decode("utf-8", "replace"))
        raise OpError("tool_failed", f"the registry's checker exited {done.returncode} without a report: {said or 'no output'}")
    subs = report.get("submissions") if isinstance(report, dict) else None
    if not isinstance(subs, list) or not subs or not isinstance(subs[0].get("checks"), list):
        raise OpError("tool_failed", "the registry's checker gave a report without the submission's checks")
    first = subs[0]
    checks = [{k: c.get(k) for k in ("number", "name", "status", "reason", "errors", "notes")} for c in first["checks"]]
    return {
        "by": "registry",
        "checker": str(clone / "tools" / "check.py"),
        "python": python,
        "passed": bool(report.get("passed")),
        "checks": checks,
        "notes": list(report.get("notes") or []) + [f"registry: {p}" for p in report.get("registry_problems") or []],
        "family": info["family"],
        "changed": list(info.get("changed") or []),
        "report_md": sources.read(markdown.parent, markdown.name),
    }


def _schema() -> dict | None:
    try:
        return json.loads((paths.kit_dir() / "schema" / "submission.schema.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def schema_errors(value, schema: dict, root: dict, where: str = "") -> list[str]:
    if "$ref" in schema:
        ref = schema["$ref"].rsplit("/", 1)[-1]
        schema = {**root.get("$defs", {}).get(ref, {}), **{k: v for k, v in schema.items() if k != "$ref"}}
    out: list[str] = []
    label = where or "submission.json"
    if "const" in schema and value != schema["const"]:
        return [f"{label} must be {json.dumps(schema['const'])}"]
    if "enum" in schema and value not in schema["enum"]:
        return [f"{label} must be one of {', '.join(map(str, schema['enum']))}"]
    kind = schema.get("type")
    if kind == "object":
        if not isinstance(value, dict):
            return [f"{label} must be an object"]
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                out.append(f"{key if not where else where + '.' + key} is missing")
        if schema.get("additionalProperties") is False:
            out += [f"{key} is not a field the schema lists" for key in value if key not in props]
        for key, sub in props.items():
            if key in value:
                out += schema_errors(value[key], sub, root, f"{where + '.' if where else ''}{key}")
    elif kind == "array":
        if not isinstance(value, list):
            return [f"{label} must be a list"]
        if len(value) < schema.get("minItems", 0):
            out.append(f"{label} needs at least {schema['minItems']} item")
        if schema.get("uniqueItems") and len({json.dumps(v) for v in value}) != len(value):
            out.append(f"{label} repeats an item")
        for i, v in enumerate(value):
            out += schema_errors(v, schema.get("items", {}), root, f"{label}[{i}]")
    elif kind == "string":
        if not isinstance(value, str):
            return [f"{label} must be text"]
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", 1 << 30):
            out.append(f"{label} must be {schema.get('minLength', 0)} to {schema.get('maxLength', 'any number of')} characters")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            out.append(f"{label} {value!r} does not match {schema['pattern']}")
    elif kind == "integer" and (not isinstance(value, int) or isinstance(value, bool)):
        out.append(f"{label} must be a whole number")
    return out


def _shape(folder: Path, doc: dict | None, text: str) -> dict:
    errors: list[dict] = []
    err = lambda rule, message, file="", line=0: errors.append({"rule": rule, "message": message, "file": file, "line": line})
    for name in rules.FILES:
        if not (folder / name).is_file():
            err("shape.files", f"{name} is missing; a submission folder holds {', '.join(rules.FILES)}", name)
    for p in sorted(folder.rglob("*")):
        rel = p.relative_to(folder).as_posix()
        if p.is_symlink():
            err("shape.files", "a symbolic link does not belong in a submission folder", rel)
        elif p.is_file() and rel not in rules.FILES and p.suffix.lower() not in rules.IMAGE_EXT:
            err("shape.files", "only the four files and one screenshot belong in a submission folder; the app's code stays in its repository", rel)
    images = [p for p in sorted(folder.iterdir()) if p.is_file() and not p.is_symlink() and p.suffix.lower() in rules.IMAGE_EXT]
    if len(images) > 1:
        err("shape.files", f"one screenshot belongs in a submission folder, and there are {len(images)}: {', '.join(p.name for p in images)}", images[1].name)
    for p in images:
        with p.open("rb") as f:
            kind = rules.image_type(f.read(16))
        if p.stat().st_size > rules.SCREENSHOT_MAX:
            err("shape.screenshot", f"{p.name} is larger than {rules.SCREENSHOT_MAX >> 20} MiB", p.name)
        if not kind or p.suffix.lower() not in rules.SCREENSHOT_TYPES[kind]:
            err("shape.screenshot", f"{p.name} is not a PNG, JPEG or WebP image whose name ends as its bytes say", p.name)
    if doc is None:
        if (folder / "submission.json").is_file():
            err("shape.json", "submission.json is not a JSON object", "submission.json", 1)
        return _outcome(1, FAIL if errors else PASS, errors)
    schema = _schema()
    if schema is None:
        return _outcome(1, NOT_RUN, errors, reason="the kit's submission schema is not here")
    for message in schema_errors(doc, schema, schema):
        err("shape.schema", message, "submission.json", 0)
    if not errors or all(e["rule"] == "shape.files" for e in errors):
        if doc.get("id") != folder.name:
            err("shape.folder", f"the folder is named {folder.name} but the id is {doc.get('id')}; they must be the same", "submission.json")
        if not rules.VERSION_RE.match(str(doc.get("version", ""))):
            err("shape.version", f"version {doc.get('version')!r} is not a released version, x.yy.z with no suffix", "submission.json")
        fork = rules.fork_of(doc.get("repository", ""))
        origin = doc.get("origin") or {}
        if origin.get("fork") != fork:
            if rules.in_organisation(doc.get("repository")):
                err("shape.origin", f"origin.fork must be {fork}: the repository is already in {rules.FORK_OWNER}, so no fork is made and origin.fork names the repository itself", "submission.json")
            else:
                err("shape.origin", f"origin.fork must be {fork}, the fork kept under the original repository's name", "submission.json")
        for problem in rules.origin_problems(doc.get("repository"), origin.get("repository")):
            err("shape.origin", problem, "submission.json")
    readme = sources.read(folder, "README.md") or ""
    if readme:
        body = re.sub(r"^#.*$", "", readme, flags=re.M).strip()
        if len(body) < 200:
            err("shape.readme", "README.md must say what the app does", "README.md", 1)
        shots = re.findall(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)", readme)
        local = [s for s in shots if not re.match(r"^[a-z]+:", s) and (folder / s).is_file() and Path(s).suffix.lower() in rules.IMAGE_EXT]
        if not local:
            err("shape.readme", "README.md must show one screenshot kept in the folder, for example ![FormBlocks](screenshot.png)", "README.md", 1)
        if not re.search(r"^#{1,4}\s+.*\bnetwork\b", readme, flags=re.M | re.I):
            err("shape.readme", "README.md needs a section whose heading names the network, saying what the app sends over it, or that it sends nothing", "README.md", 1)
    changelog = sources.read(folder, "CHANGELOG.md")
    version = str(doc.get("version", ""))
    if changelog is not None and not any(re.search(sources.VERSION_AT % re.escape(version), title) for _i, _lv, title in sources.md_headings(changelog)):
        err("shape.changelog", f"CHANGELOG.md has no heading for the submitted version {version}: write a line such as `## {version}` or `## v{version}` and its date above that version's entry", "CHANGELOG.md", 1)
    provenance = sources.read(folder, "PROVENANCE.md")
    if provenance is not None and len(re.sub(r"^#.*$", "", provenance, flags=re.M).strip()) < 100:
        err("shape.provenance", "PROVENANCE.md must state which public sources the behaviour was specified from and that no other product's code, binary, text, artwork or data was used", "PROVENANCE.md", 1)
    return _outcome(1, FAIL if errors else PASS, errors)


def _repository(found: dict, doc: dict, tree: Path | None, tree_error: str) -> dict:
    errors, notes = [], ["read from the local checkout; nothing was fetched, and whether the repository is public was not asked"]
    spdx = doc.get("licence")
    row = rules.licence_row(rules.ACCEPTED, spdx)
    if row is None:
        notes.append(f"{spdx} is not on the registry's licence list; it is not refused, and it is marked for the owners' decision at review")
    if row is not None and row["copyleft"] or row is None and licences.copyleft(spdx):
        notes.append(f"{spdx} is copyleft: if approved, the app cannot share code with the Apache-2.0 apps, and the review says so")
    if rules.in_organisation(doc.get("repository")):
        notes.append(f"{rules.fork_of(doc.get('repository', ''))} is already in {rules.FORK_OWNER}: no fork is made, the repository is its own origin, and it may stay private until its release")
    if tree is None:
        errors.append({"rule": "repository.commit", "message": tree_error or "the commit could not be read", "file": "submission.json", "line": 0})
        return _outcome(2, FAIL, errors, notes)
    lf = sources.licence_file(tree)
    text = sources.read(tree, lf["file"]) or "" if lf["file"] else ""
    if not lf["file"]:
        errors.append({"rule": "repository.licence-file", "message": "no LICENSE at the root of the repository", "file": "LICENSE", "line": 0})
    elif text.lstrip().startswith(rules.LICENCE_PLACEHOLDER):
        errors.append({"rule": "repository.licence-file", "message": f"LICENSE is still the kit's placeholder: replace it with the full text of {spdx}", "file": lf["file"], "line": 1})
    elif not lf["matches"] and row is not None:
        errors.append({"rule": "repository.licence-file", "message": "the text does not read as any licence on the registry's list", "file": lf["file"], "line": 1})
    elif lf["matches"] and spdx not in lf["matches"]:
        errors.append({"rule": "repository.licence-match", "message": f"the text reads as {' or '.join(lf['matches'])} but submission.json declares {spdx}", "file": lf["file"], "line": 1})
    return _outcome(2, FAIL if errors else PASS, errors, notes)


def _contract(found: dict) -> dict:
    kept = found.get("contract")
    if not kept:
        return _outcome(3, NOT_RUN, reason=found.get("contract_error") or "there is no commit to check")
    report = kept["report"]
    errors = [{"rule": f"contract.{p['clause']}", "message": f"{p['rule']}: {p['message']}", "file": p.get("file") or "", "line": p.get("line") or 0} for p in report.get("problems") or [] if p.get("level") == "MUST"]
    c = report.get("counts") or {}
    notes = [f"Form App Contract {report.get('contract')} on {report.get('app')} {report.get('version') or ''}: {c.get('checked')} clauses checked, {c.get('must_failed')} MUST failed, {c.get('should_failed')} SHOULD not held, {c.get('review')} left to the owners' review", "agents/manifest.json was not checked against formadaptor's schema: no registry clone with formadaptor beside it"]
    notes += [f"SHOULD {p['clause']} {p['rule']}: {p['message']}" for p in report.get("problems") or [] if p.get("level") == "SHOULD"]
    return _outcome(3, FAIL if errors else PASS, errors, notes)


def _entry(found: dict, doc: dict, tree: Path) -> dict:
    errors, notes = [], []
    rel, entry = sources.entry(tree, doc.get("id", ""))
    if entry is None:
        return _outcome(4, FAIL, [{"rule": "entry.missing", "message": f"{rel} is missing or not JSON", "file": rel, "line": 0}])
    catalog = entry.get("catalog") if isinstance(entry.get("catalog"), dict) else {}
    for key in ("id", "kind", "identifier", "licence"):
        if catalog.get(key) != doc.get(key):
            errors.append({"rule": "entry.matches", "message": f"catalog.{key} is {catalog.get(key)!r} but submission.json says {doc.get(key)!r}", "file": rel, "line": 0})
    if "project_extensions" in catalog and sorted(catalog.get("project_extensions") or []) != sorted(doc.get("project_extensions") or []):
        errors.append({"rule": "entry.matches", "message": "catalog.project_extensions differs from submission.json", "file": rel, "line": 0})
    if isinstance(entry.get("platforms"), list) and {str(p).rstrip("?").partition("=")[0] for p in entry["platforms"]} != set(doc.get("platforms") or []):
        errors.append({"rule": "entry.matches", "message": "platforms differs from submission.json", "file": rel, "line": 0})
    spec = entry.get("version")
    if isinstance(spec, dict) and spec.get("file"):
        conf = sources.read_json(tree, str(spec["file"])) if str(spec["file"]).endswith(".json") else None
        got = conf.get("version") if isinstance(conf, dict) else None
        if got and got != doc.get("version"):
            errors.append({"rule": "entry.version", "message": f"{spec['file']} gives {got} at the commit but submission.json says {doc.get('version')}", "file": str(spec["file"]), "line": 1})
    row = sources.products_row(tree)
    if row is None:
        errors.append({"rule": "entry.products-row", "message": "apps/products-row.json is missing; it is the app's row for FormPortal's catalog/products.json", "file": "apps/products-row.json", "line": 0})
    else:
        for key in ("id", "kind", "identifier", "licence"):
            if row.get(key) != doc.get(key):
                errors.append({"rule": "entry.products-row", "message": f"{key} is {row.get(key)!r} but submission.json says {doc.get(key)!r}", "file": "apps/products-row.json", "line": 0})
    notes.append("FormPortal's products schema and formcompiler's own registry check need their checkouts beside a registry clone")
    return _outcome(4, FAIL if errors else NOT_RUN, errors, notes, reason="" if errors else "no formcompiler checkout, so its own registry check was not run")


def _deps(found: dict, tree: Path) -> dict:
    entry = sources.entry(tree, found["submission"].get("id", ""))[1] or {}
    toolchain = entry.get("toolchain") if isinstance(entry.get("toolchain"), dict) else {}
    d = deps.survey(tree, toolchain)
    errors = [{"rule": "deps.lockfile" if "lock" in p["message"] else "deps.pinned", "message": p["message"], "file": p["file"], "line": p["line"]} for p in d["problems"]]
    if not d["notice"]:
        errors.append({"rule": "deps.notice", "message": "NOTICE.md is missing; it has a row for every direct dependency", "file": "NOTICE.md", "line": 0})
    else:
        errors += [{"rule": "deps.notice", "message": f"{m['name']} has no row in NOTICE.md", "file": m["file"], "line": m["line"]} for m in d["missing"]]
    m = d["manifests"]
    notes = [f"{d['dependencies']} direct dependencies in {m['package.json']} package.json, {m['requirements']} requirements and {m['Cargo.toml']} Cargo.toml files"]
    return _outcome(5, FAIL if errors else PASS, errors, notes)


def run_own(found: dict, folder: Path) -> dict:
    text = sources.read(folder, "submission.json") or ""
    try:
        doc = json.loads(text) if text else None
    except ValueError:
        doc = None
    doc = doc if isinstance(doc, dict) else None
    checks = [_shape(folder, doc, text)]
    shaped = checks[0]["status"] == PASS or all(e["rule"] == "shape.files" for e in checks[0]["errors"])
    if not shaped or doc is None:
        checks += [_outcome(n, NOT_RUN, reason="submission.json must pass Shape first") for n in range(2, 9)]
    else:
        commit = str(doc.get("commit") or "")
        with tempfile.TemporaryDirectory(prefix="formanything-submit-") as tmp:
            tree: Path | None = None
            tree_error = ""
            if not rules.COMMIT_RE.match(commit) or gitfacts.run(found["root"], "cat-file", "-e", f"{commit}^{{commit}}").returncode != 0:
                tree_error = f"commit {commit} is not in the local checkout {found['root']}"
            else:
                tree = Path(tmp) / "tree"
                gitfacts.export(found["root"], commit, tree)
            checks.append(_repository(found, doc, tree, tree_error))
            if tree is None:
                checks += [_outcome(n, NOT_RUN, reason="the repository was not read at the commit (see Repository)") for n in range(3, 6)]
            else:
                if commit != (found.get("contract") or {}).get("commit"):
                    try:
                        found["contract"] = submit.contract_at(found["row"]["id"], found["root"], commit)
                    except OpError as err:
                        found["contract"], found["contract_error"] = None, err.message
                checks += [_contract(found), _entry(found, doc, tree), _deps(found, tree)]
        checks.append(_outcome(6, NOT_RUN, reason="the scan for secrets, prebuilt binaries, long lines and encoded blobs is the registry's; choose a registry clone to run it"))
        checks.append(_outcome(7, NOT_RUN, reason="whether the names are taken is answered by the registry's checker with a formcompiler checkout"))
        checks.append(_outcome(8, NOT_RUN, reason="the block list is the registry's registry/blocklist.json; choose a registry clone to read it"))
    return {"by": "formanything", "checker": "FormAnything's own checks", "python": None, "passed": False, "checks": checks, "notes": ["No registry clone is chosen, so FormAnything ran what it can itself; checks it cannot run are not run, and a NOT RUN does not pass."], "family": {}}


def check(pid: str) -> dict:
    with submit.lock(pid):
        found = submit.gather(pid)
        kept = submit.state(pid).get("prepared")
        folder = submit.target(found)
        if not isinstance(kept, dict) or kept.get("folder") != str(folder) or not folder.is_dir():
            raise OpError("not_found", f"there is no prepared submission at {folder}; run Prepare first", "id")
        info = found["registry"]
        if info and not info["ok"]:
            raise OpError("invalid_folder", f"the chosen registry clone cannot be used: {info['problem']}", "registry")
        if info:
            result = run_registry(found, folder)
            if result["changed"]:
                result["notes"].insert(0, f"The registry clone has local changes in {submit._shown(result['changed'])}, so this report is not the registry's judgement and the pull request's box for tools/check.py is left for you; set them aside and Check again.")
            loose = set(found["facts"].get("untracked") or [])
            changed = [d for d in found["facts"].get("dirty") or [] if d not in loose]
            if changed:
                said = (f"Your app's folder has changes that are not in the commit {(found['submission'].get('commit') or '')[:7]}: {submit._shown(changed)}. "
                        "The registry's checker reads the folder with --source and refuses a checkout that differs from its commit, so Repository fails until these are committed and pushed, or set aside.")
                result["notes"].insert(0, said)
                for row in result["checks"]:
                    if row.get("number") == 2:
                        row["notes"] = [said, *row.get("notes", [])]
            shaped = bool(result["checks"]) and result["checks"][0].get("status") == PASS
            result["handoff"] = submit_handoff.preview(found, folder, result["python"]) if shaped else {"ran": False, "ok": False, "problem": "what approval writes is shown once Shape passes", "said": [], "files": {}, "entry": None}
            if rules.in_organisation(found["submission"].get("repository")):
                from app.services.submit_status import PRIVATE

                result["notes"].append(f"Read from {found['root']} with --source, so nothing was fetched. {PRIVATE.format(repo=rules.fork_of(found['submission']['repository']))}")
        else:
            try:
                found["contract"] = submit.contract_at(pid, found["root"], found["facts"].get("head"))
                found["contract_error"] = ""
            except OpError as err:
                found["contract"], found["contract_error"] = None, err.message
            result = run_own(found, folder)
        result.update({"id": pid, "folder": str(folder), "commit": found["submission"].get("commit"), "checked_at": submit.now(), "counts": {s: sum(1 for c in result["checks"] if c["status"] == s) for s in (PASS, FAIL, NOT_RUN)}})
        submit.update_state(pid, check=result)
        submit_body.write(pid, found, result)
    bus.emit("submit.changed", {"id": pid, "what": "checked", "passed": result["passed"]})
    return result
