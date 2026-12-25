import json
import re
from pathlib import Path

from app.services import build, projects, project_files, spec, submit
from app.services.errors import OpError

TEMPLATES = Path(__file__).resolve().parents[1] / "templates" / "stages"
STAGES = ("specification", "build_item", "continue", "fault", "check_failed", "build_step_failed", "papers", "submit_blocked", "review", "kit_fixes")
ITEM_STATES = ("todo", "doing", "done", "stuck")
SHOWN_STATES = ITEM_STATES + ("proposed",)
AGENT_STATES = ("doing", "stuck")
STEP_TITLES = {"install": "Install", "build": "Window build", "install-desktop": "Desktop toolchain", "freeze": "Engine freeze", "cargo-check": "Cargo check", "desktop-build": "Desktop build"}
RUN_FOUND = ("install", "build")
DESKTOP_FOUND = ("install-desktop", "freeze", "cargo-check")
FIELD = re.compile(r"\{\{([A-Za-z_]+)\}\}")
RUN_STEPS = ("doctor", "install", "build", "run")
DESKTOP_STEPS = ("install-desktop", "freeze", "cargo-check", "desktop-build")
PAPERS = ("version", "entry", "products_row", "notice", "instead_of", "clean_room", "provenance", "licence", "names", "readme", "screenshot", "changelog")
PERSONS = ("repository", "pushed", "credit", "registry")
PROBLEMS_SHOWN = 40
TAIL_LINES = 30
NOT_SAID = "(not said)"
ITEM_SAID = {"todo": "", "doing": " (being built now)", "done": " (done: I have tried it)", "stuck": " (stuck)"}


def _template(name: str) -> str:
    try:
        return (TEMPLATES / f"{name}.txt").read_text(encoding="utf-8")
    except OSError as exc:
        raise OpError("kit_missing", f"the stage text {name} is not here: {TEMPLATES}") from exc


def fill(text: str, values: dict) -> str:
    def one(found: re.Match) -> str:
        key = found.group(1)
        if key.isupper():
            return str(values.get(key.lower(), "")).upper()
        return str(values.get(key, found.group(0)))

    return FIELD.sub(one, text)


def _brief(pid: str) -> dict | None:
    try:
        from app.services import brief
    except ImportError:
        return None
    try:
        return brief.read_brief(pid)
    except OpError:
        return None


def _summary(root: Path) -> str:
    try:
        row = json.loads(project_files.read_text(root, "apps/products-row.json")["text"])
    except (OpError, ValueError):
        return ""
    said = row.get("summary") if isinstance(row, dict) else None
    return said.strip() if isinstance(said, str) else ""


def _spec(pid: str) -> dict:
    try:
        data = spec.read(pid)
    except OpError:
        return {"state": "todo", "papers": False, "open": [], "said": "spec/SPEC.md cannot be read."}
    papers = data["spec"]["exists"] and data["provenance"]["exists"]
    left = [i for i in data.get("checklist") or [] if i.get("state") in ("todo", "fail")]
    if not papers:
        return {"state": "todo", "papers": False, "open": left, "said": "spec/SPEC.md does not exist yet."}
    if left:
        return {"state": "doing", "papers": True, "open": left, "said": f"Started; {len(left)} of its checklist still to do."}
    return {"state": "done", "papers": True, "open": [], "said": "Written, and its checklist is complete."}


def _items(found: dict | None) -> list[dict]:
    if not found:
        return []
    return [{"number": n + 1, "title": i["title"], "detail": i.get("detail") or "", "state": i["state"] if i.get("state") in SHOWN_STATES else "todo", "round": i.get("round") or 1, "evidence": i.get("evidence") or ""} for n, i in enumerate(found.get("items") or [])]


def _round(found: dict | None) -> int:
    return (found or {}).get("round") or 1


def _current(items: list[dict], current: int) -> list[dict]:
    return [i for i in items if i["round"] <= current and i["state"] != "proposed"]


def _next_item(items: list[dict], current: int = 1) -> dict | None:
    return next((i for i in _current(items, current) if i["state"] != "done"), None)


def _evidence(pid: str) -> dict:
    from app.services import build_evidence

    try:
        return build_evidence.evidence(pid)
    except (OpError, OSError):
        return {}


def _kit_missing(pid: str) -> list[dict]:
    from app.services import kit_fixes

    try:
        return kit_fixes.missing(pid)
    except (OpError, OSError):
        return []


def _found(ev: dict, step: str) -> dict | None:
    row = ev.get(step)
    return row if isinstance(row, dict) and row.get("found") else None


def _check(pid: str, found: dict | None) -> dict:
    last = projects.last_check(pid)
    report = last.get("report")
    if not report:
        return {"state": "todo", "said": "Never checked.", "report": None, "at": None}
    counts = report.get("counts") or {}
    if not report.get("ok"):
        return {"state": "failed", "said": f"{counts.get('must_failed', 0)} MUST failed at the last check.", "report": report, "at": last.get("checked_at")}
    if found and str(found.get("updated_at") or "") > str(last.get("checked_at") or ""):
        return {"state": "todo", "said": "Passed, but before the brief last changed: check again.", "report": report, "at": last.get("checked_at")}
    return {"state": "done", "said": f"Passed: 0 MUST failed of {counts.get('checked', 0)} clauses checked.", "report": report, "at": last.get("checked_at")}


def _steps(pid: str) -> dict:
    try:
        rows = build.overview(pid)["steps"]
    except OpError:
        rows = []
    return {r["step"]: r for r in rows}


def _failed(rows: dict, names: tuple[str, ...]) -> dict | None:
    return next((rows[n] for n in names if n in rows and rows[n].get("state") == "failed"), None)


def _run(rows: dict) -> dict:
    bad = _failed(rows, RUN_STEPS)
    if bad:
        return {"state": "failed", "step": bad["step"], "said": f"{bad.get('title') or bad['step']} failed."}
    run = rows.get("run") or {}
    if run.get("state") == "running":
        return {"state": "doing", "step": None, "said": "Running now from Build."}
    if run.get("state") == "passed":
        return {"state": "done", "step": None, "said": "The app has run from Build."}
    return {"state": "todo", "step": None, "said": "Not run from Build yet."}


def _desktop(rows: dict, ev: dict | None = None) -> dict:
    made = rows.get("desktop-build") or {}
    since = str(made.get("started_at") or "") if made.get("state") == "passed" else ""
    bad = _failed({n: r for n, r in rows.items() if str(r.get("started_at") or "") >= since}, DESKTOP_STEPS)
    if bad:
        return {"state": "failed", "step": bad["step"], "said": f"{bad.get('title') or bad['step']} failed."}
    if made.get("state") == "passed":
        return {"state": "done", "step": None, "said": "The desktop app was built."}
    if made.get("state") == "running":
        return {"state": "doing", "step": None, "said": "Building now."}
    seen = _found(ev or {}, "desktop-build")
    if seen:
        return {"state": "done", "step": None, "said": "Found on this computer, made outside FormAnything" + (f": {seen.get('what')}" if seen.get("what") else "") + "."}
    if made.get("blocked"):
        return {"state": "blocked", "step": None, "said": f"This computer cannot build it: {made['blocked']}."}
    return {"state": "todo", "step": None, "said": "Not built yet."}


def _submit(pid: str) -> dict:
    found = submit.status(pid)
    rows = found.get("items") or []
    papers = [r for r in rows if r["key"] in PAPERS and r["state"] == "missing"]
    yours = [r for r in rows if r["key"] not in PAPERS and r["key"] not in PERSONS and r["state"] == "missing"]
    mine = [r for r in rows if r["key"] in PERSONS and r["state"] == "missing"]
    kept = found.get("check") or {}
    checked = bool(kept) and not found.get("stale", {}).get("check") and kept.get("passed") is True
    return {"status": found, "papers": papers, "yours": yours, "mine": mine, "checked": checked}


def facts(pid: str) -> dict:
    row = projects.find(pid)
    root = projects.folder(pid)
    found = _brief(pid)
    return {"id": pid, "name": row.get("name") or pid, "root": root, "brief": found, "items": _items(found), "round": _round(found), "spec": _spec(pid), "check": _check(pid, found), "steps": _steps(pid), "evidence": _evidence(pid)}


def _stage(key: str, title: str, state: str, said: str, **more) -> dict:
    return {"key": key, "title": title, "state": state, "said": said, **more}


def _hand(stage: str, sentence: str, key: str, **more) -> dict:
    return {"key": key, "action": "hand", "stage": stage, "pane": None, "sentence": sentence, "item": None, "step": None, "also": None, **more}


def _pane(pane: str, sentence: str, key: str, **more) -> dict:
    return {"key": key, "action": "pane", "stage": None, "pane": pane, "sentence": sentence, "item": None, "step": None, "also": None, **more}


def listing(pid: str) -> dict:
    f = facts(pid)
    found, items, sp, chk = f["brief"], f["items"], f["spec"], f["check"]
    rows = f["steps"]
    run, desk = _run(rows), _desktop(rows, f["evidence"])
    stages = []
    if found is None:
        stages.append(_stage("idea", "Idea", "none", "No brief yet: this project was made without one."))
    else:
        stages.append(_stage("idea", "Idea", "done" if found.get("state") == "settled" else "doing", "Settled." if found.get("state") == "settled" else "A draft, not settled yet."))
    stages.append(_stage("made", "Made", "done", f"Made in {f['root']}."))
    stages.append(_stage("specification", "Specification", sp["state"], sp["said"]))
    if found is not None:
        stages.extend(_stage("item", i["title"], i["state"], i["detail"], number=i["number"], round=i["round"]) for i in _current(items, f["round"]))
        said = found.get("rounds") or {}
        if said.get("all_done"):
            stages.append(_stage("review", f"Review round {f['round']}", "done" if said.get("reviewed") else "todo", "Reviewed: the agent's notes are in Brief." if said.get("reviewed") else "Every item of this round is ticked: an agent uses the app as a first-time person and proposes the next round."))
    else:
        stages.append(_stage("build", "Build from the specification", "unknown", "With no brief, FormAnything cannot tell which part of the specification works."))
    stages.append(_stage("check", "Check", chk["state"], chk["said"]))
    stages.append(_stage("run", "Build and run", run["state"], run["said"], step=run["step"]))
    stages.append(_stage("desktop", "Desktop app", desk["state"], desk["said"], step=desk["step"]))
    nxt = _decide(f, run, desk)
    late = None
    if nxt is None:
        late = _submit(pid)
        nxt = _late(late)
    stages.append(_stage("papers", "Papers", "todo" if late is None or late["papers"] else "done", "Comes after the desktop app." if late is None else _missing_said(late["papers"]) or "Every paper Submit reads is there."))
    stages.append(_stage("submit", "Submit", "todo" if late is None or not late["checked"] else "done", "Comes after the papers." if late is None else "Prepared and checked at this commit." if late["checked"] else _missing_said(late["yours"] + late["mine"]) or "Ready to prepare and check in Submit."))
    fixes = _kit_missing(pid)
    kit = {"count": len(fixes), "sentence": f"The kit has {len(fixes)} {'fix' if len(fixes) == 1 else 'fixes'} this app does not have yet: faults of the starter that were fixed after the app was made. Hand {'it' if len(fixes) == 1 else 'them'} to the agent when it suits you.", "stage": "kit_fixes"} if fixes else None
    return {"id": pid, "name": f["name"], "brief": None if found is None else {"idea": found.get("idea"), "state": found.get("state"), "missing": found.get("missing") or [], "round": f["round"], "rounds": found.get("rounds")}, "stages": stages, "items": items, "next": nxt, "kit_fixes": kit}


PLAIN = {
    "instead_of": "the product this app replaces, if any", "statement": "your word that nothing was copied", "borrowed": "code taken from other Form apps",
    "sources": "the public pages the app was worked out from", "goal": "what the app is for", "non_goals": "what it will not do", "audience": "who will use it",
    "features": "what a person can do with it", "version": "the app's version number", "entry": "the app's card for the family's list", "products_row": "its line in the family's catalogue",
    "notice": "the list of other people's code it uses", "clean_room": "your word that nothing was copied", "provenance": "where every idea came from", "licence": "the terms others may use it under",
    "names": "its name and id", "readme": "the page a stranger reads first", "screenshot": "a picture of its window", "changelog": "what changed in this version",
    "commit": "a saved version in git", "clean": "no unsaved changes", "contract": "the family's rules at that saved version", "tag": "a named version in git",
    "repository": "where the code is published", "pushed": "the saved version sent to GitHub", "credit": "who made it", "registry": "your copy of the family's list",
}


def _plain(key: str, term: str) -> str:
    said = PLAIN.get(key)
    return f"{term} ({said})" if said else term


def _missing_said(rows: list[dict]) -> str:
    return f"Missing: {', '.join(_plain(r['key'], r['key'].replace('_', ' ')) for r in rows)}." if rows else ""


def _decide(f: dict, run: dict, desk: dict) -> dict | None:
    found, items, sp, chk = f["brief"], f["items"], f["spec"], f["check"]
    if found is not None and found.get("state") != "settled":
        return _pane("idea", "The brief is a draft. Read it in Brief, change what is wrong, and settle it.", "idea")
    if sp["state"] != "done":
        if not sp["papers"]:
            return _hand("specification", "Next is the specification: the agent reads public sources and writes spec/SPEC.md, with no code yet.", "specification", offer_brief=found is None)
        names = [_plain(i.get("key", ""), i["label"][:1].lower() + i["label"][1:]) for i in sp["open"]]
        left = ", ".join(names[:3]) + (f" and {len(names) - 3} more" if len(names) > 3 else "")
        return _hand("specification", f"The specification is started but not complete. Still to do: {left}.", "specification", offer_brief=found is None)
    if found is None:
        if chk["state"] == "failed":
            return _hand("check_failed", "The last check failed. Hand the failed clauses to the agent.", "check")
        return _hand("build_item", "There is no brief, so FormAnything cannot lead you item by item. Write one in Brief, or hand the next part of the specification to the agent.", "build", offer_brief=True, also="continue")
    current = f["round"]
    item = _next_item(items, current)
    if item is not None:
        built = len(_current(items, current))
        n, total, title = item["number"], built if item["number"] <= built else len(items), item["title"]
        if item["state"] == "todo":
            return _hand("build_item", f"Next is item {n} of {total}, {title}. The agent builds it and stops; then you run the app from Build and try it.", "item", item=item["number"])
        if item["state"] == "doing":
            return {**_hand("fault", f"Item {n} of {total}, {title}, is being built. When the agent stops, open Build and press Start on Run: it starts the app and gives its address to open. Try the item there, then tick it when it works, or say what went wrong.", "item", item=item["number"]), "action": "fault", "also": "open_build"}
        return {**_hand("fault", f"The agent marked item {n} of {total}, {title}, as stuck. Read why in its tab, then say what went wrong, or hand it the item again.", "item", item=item["number"]), "action": "fault", "also": "build_item"}
    said = found.get("rounds") or {}
    if said.get("all_done") and not said.get("reviewed"):
        return _hand("review", f"Every item of round {current} is ticked. Next is the review: the agent uses the app as someone who has never seen it and proposes what round {current + 1} should add. You choose what goes in.", "review", also=None if chk["state"] == "done" else "open_check")
    if said.get("proposed"):
        count = said["proposed"]
        return _pane("idea", f"The agent proposed {count} {'item' if count == 1 else 'items'} for the next round. In Brief, accept what you want, drop the rest, and put them in order.", "accept")
    if said.get("can_start"):
        return _pane("idea", f"Round {current} is done and reviewed, and round {current + 1} has {said.get('next_ready')} {'item' if said.get('next_ready') == 1 else 'items'}. Press Start round {current + 1} in Brief.", "round")
    if chk["state"] == "failed":
        return _hand("check_failed", "Every item is ticked, but the last contract check (the family's rules every app keeps) failed. Hand the failed rules to the agent.", "check")
    if chk["state"] != "done":
        return _pane("check", "Every item is ticked. Run the contract check (the family's rules every app keeps) in Check.", "check")
    if run["state"] == "failed":
        return _hand("build_step_failed", "A build step failed. Hand the step and its log to the agent, then run it again from Build.", "run", step=run["step"])
    if run["state"] == "doing":
        return {**_hand("fault", "The app is running from Build. Use it, and say what went wrong if anything does not work.", "run"), "action": "fault"}
    if run["state"] != "done":
        left, seen = _split(f, RUN_FOUND)
        return _pane("build", f"The check passes. {seen}Run the app from Build (Doctor, {left}Run) and use it.", "run")
    if desk["state"] == "failed":
        return _hand("build_step_failed", "A desktop step failed. Hand the step and its log to the agent, then run it again from Build.", "desktop", step=desk["step"])
    if desk["state"] in ("todo", "doing"):
        left, seen = _split(f, DESKTOP_FOUND)
        return _pane("build", f"The app runs. {seen}Make the desktop app from Build ({left}Desktop build), then open it and use it.", "desktop")
    return None


def _split(f: dict, names: tuple[str, ...]) -> tuple[str, str]:
    rows, ev = f["steps"], f["evidence"]
    seen = [n for n in names if (rows.get(n) or {}).get("state") != "passed" and _found(ev, n)]
    left = "".join(f"{STEP_TITLES[n]}, " for n in names if n not in seen)
    if not seen:
        return left, ""
    titles = [STEP_TITLES[n] for n in seen]
    joined = titles[0] if len(titles) == 1 else ", ".join(titles[:-1]) + " and " + titles[-1]
    return left, f"{joined} {'was' if len(titles) == 1 else 'were'} found done on this computer, outside FormAnything. "


def _late(late: dict) -> dict:
    if late["papers"]:
        return _hand("papers", "The app is built. Next are the papers, so someone who has never seen the app can review it: " + _missing_said(late["papers"]), "papers")
    if late["yours"]:
        return _hand("submit_blocked", "Submit lists items the agent can fix: " + _missing_said(late["yours"]), "submit")
    if not late["checked"]:
        return _pane("submit", "Prepare and check the submission in Submit" + (f"; still yours to do: {', '.join(_plain(r['key'], r['key']) for r in late['mine'])}." if late["mine"] else "."), "submit")
    return _pane("submit", "The submission is prepared and checked. What is left is yours: run the commands Submit gives you to push it and open the pull request.", "submit", action="done")


def _block(name: str, values: dict) -> str:
    return fill(_template(name), values).rstrip("\n") + "\n"


def _sentence(text: str) -> str:
    text = text.strip()
    return text if not text or text.endswith((".", "?", "!")) else text + "."


def _item_lines(items: list[dict], current: int = 1) -> str:
    out = []
    for i in items:
        if i["state"] == "proposed":
            continue
        detail = f" {i['detail']}" if i["detail"] else ""
        title = i["title"] if i["title"].endswith((".", "?", "!")) else i["title"] + "."
        later = f" (round {i['round']}, later: not to be built yet)" if i["round"] > current else ""
        out.append(f"{i['number']}. {title}{detail}{ITEM_SAID[i['state']]}{later}")
    return "\n".join(out)


def _common(f: dict) -> dict:
    found = f["brief"]
    base = {"name": f["name"], "id": f["id"]}
    base["opening"] = _block("_opening", base)
    if found is not None:
        alt = (found.get("instead_of") or "").strip()
        about = {
            **base,
            "summary": _sentence(found.get("summary") or "") or NOT_SAID,
            "who_for": _sentence(found.get("who_for") or "") or NOT_SAID,
            "instead_of": _block("_instead", {"instead_of": alt}) if alt else _block("_original", {}),
            "words": _block("_words", {"words": found["words"].strip()}) if (found.get("words") or "").strip() else "",
        }
        base["about"] = _block("_about_brief", about)
        shown = [i for i in f["items"] if i["state"] != "proposed"]
        base["items"] = _block("_items_brief", {"items": _item_lines(shown, f["round"]), "round": _round_said(f)}) if shown else _block("_items_nobrief", {})
        rules = (found.get("rules") or "").strip()
        base["rules"] = _block("_rules", {"rules": rules}) + "\n" if rules else ""
        base["instead_line"] = "as said above"
        marking = _block("_marking", {}) if f["items"] else ""
    else:
        summary = _summary(f["root"])
        base["about"] = _block("_about_nobrief", {**base, "summary": f"Its one-line summary: {summary}\n\n" if summary else ""})
        base["items"] = _block("_items_nobrief", {})
        base["rules"] = ""
        base["instead_line"] = "with the product the README says the app stands in for, or empty for an original app"
        marking = ""
    base["icon"] = _block("_icon", {})
    base["session"] = _block("_session", {"marking": marking, "icon": base["icon"]})
    base["spec_now"] = _spec_now(f["spec"])
    base["basics"] = _block("_basics", {})
    return base


def _round_said(f: dict) -> str:
    current = f["round"]
    if current == 1 and all(i["round"] == 1 for i in f["items"]):
        return ""
    return f"This is round {current}. Items of earlier rounds are built and ticked; build only the items of round {current}, and leave those of later rounds alone.\n\n"


def _spec_now(sp: dict) -> str:
    if not sp["papers"]:
        return "Where it stands: spec/SPEC.md and spec/PROVENANCE.md do not exist yet."
    if sp["open"]:
        left = "\n".join(f"- {i['label']}: {i['detail']}" for i in sp["open"])
        return f"Where it stands: spec/SPEC.md and spec/PROVENANCE.md exist. FormAnything's checklist for them still has these to do:\n{left}"
    return "Where it stands: spec/SPEC.md and spec/PROVENANCE.md exist and FormAnything's checklist for them is complete. Bring them up to date where the build has gone beyond them."


def _pick(items: list[dict], index: int | None, current: int = 1) -> dict | None:
    if index is None:
        return _next_item(items, current)
    if not 0 <= index < len(items):
        raise OpError("bad_request", f"item is the place of an item, from 1 to {len(items)}." if items else "This project's brief has no items.", "item")
    if items[index]["state"] == "proposed":
        raise OpError("bad_request", f"Item {index + 1} is only proposed: the person accepts it in Brief before it is built.", "item")
    return items[index]


def _item_now(f: dict, item: dict | None, when: str) -> str:
    if f["brief"] is None:
        if when == "fault":
            return ""
        return "The item: the next part of spec/SPEC.md that does not work yet, decided by you from the specification and the code."
    if item is None:
        return "" if when == "fault" else f"Every item of round {f['round']} is ticked done. Build nothing new: tell me so, and wait."
    detail = f" {item['detail']}" if item["detail"] else ""
    if when == "fault":
        return f"\nIt was while I tried item {item['number']}, {item['title']}.\n"
    return f"The item: {item['number']} of {len(f['items'])}, {item['title']}.{detail}"


def _progress(f: dict) -> str:
    items = _current(f["items"], f["round"])
    if f["brief"] is None:
        return "This project has no brief, so the next part comes from spec/SPEC.md and what already works."
    if not items:
        return "The brief has no items yet."
    done = [str(i["number"]) for i in items if i["state"] == "done"]
    doing = [i for i in items if i["state"] in ("doing", "stuck")]
    nxt = next((i for i in items if i["state"] == "todo"), None)
    lines = [f"Done and tried by me: {', '.join(done)}." if done else "No item is ticked done yet."]
    lines += [f"{'Being built' if i['state'] == 'doing' else 'Marked stuck'}: {i['number']}, {i['title']}." for i in doing]
    lines.append(f"Next not started: {nxt['number']}, {nxt['title']}." if nxt else "No item is left unstarted.")
    return "\n".join(lines)


def _problems(report: dict) -> str:
    rows = report.get("problems") or []
    out = []
    for p in rows[:PROBLEMS_SHOWN]:
        where = f" ({p['file']}{':' + str(p['line']) if p.get('line') else ''})" if p.get("file") else ""
        out.append(f"- {p.get('level', '')} {p.get('clause', '')}{where}: {p.get('message', '')}")
    if len(rows) > PROBLEMS_SHOWN:
        out.append(f"- and {len(rows) - PROBLEMS_SHOWN} more, in formanything_check_last.")
    return "\n".join(out)


def _counts(report: dict) -> str:
    c = report.get("counts") or {}
    must, should = c.get("must_failed", 0), c.get("should_failed", 0)
    return f"{must} MUST {'clause' if must == 1 else 'clauses'} failed and {should} SHOULD not held, of {c.get('checked', 0)} clauses checked"


def _failed_step(f: dict, step: str | None) -> dict:
    rows = f["steps"]
    if step is not None:
        if step not in rows:
            raise OpError("bad_request", f"step is one of {', '.join(build.build_steps.NAMES)}.", "step")
        return rows[step]
    bad = _failed(rows, RUN_STEPS + DESKTOP_STEPS)
    if bad is None:
        raise OpError("not_found", f"No build step of {f['name']} has failed: there is no failed step to hand on. Give step to name one.", "step")
    return bad


def _step_values(f: dict, row: dict) -> dict:
    total = build.status(f["id"], row["step"], 0, 1).get("total") or 0
    tail = build.status(f["id"], row["step"], max(0, total - TAIL_LINES), TAIL_LINES).get("lines") or [] if total else []
    command = (build.records(f["id"]).get(row["step"]) or {}).get("command")
    return {
        "step": row["step"],
        "step_title": row.get("title") or row["step"],
        "command": f", which ran: {command}" if command else "",
        "summary": row.get("summary") or f"It ended as {row.get('state')}.",
        "log_file": str(build.log_file(f["id"], row["step"])),
        "tail": "\n".join(tail) if tail else "(the log is empty)",
    }


def _rows_said(rows: list[dict]) -> str:
    return "\n".join(f"- {r['key'].replace('_', ' ')} ({r['state']}): {r['detail']}" for r in rows) if rows else "- nothing"


def prompt(pid: str, stage: str, did: str | None = None, saw: str | None = None, expected: str | None = None, step: str | None = None, item: int | None = None) -> dict:
    if stage not in STAGES:
        raise OpError("bad_request", f"stage is one of {', '.join(STAGES)}.", "stage")
    f = facts(pid)
    values = _common(f)
    index = None if item is None else item - 1
    chosen = _pick(f["items"], index, f["round"]) if f["brief"] is not None and stage in ("build_item", "fault") else None
    out: dict = {"id": pid, "stage": stage, "item": chosen["number"] if chosen is not None and stage in ("build_item", "fault") else None, "step": None}
    if stage == "build_item":
        values["item_now"] = _item_now(f, chosen, "build")
        values["mark"] = f"Mark item {chosen['number']} as doing with formanything_stage_item." if chosen else "Name that part in the first line of your answer."
        values["stuck"] = f"mark item {chosen['number']} stuck with formanything_stage_item, " if chosen else ""
    elif stage == "continue":
        values["progress"] = _progress(f)
    elif stage == "fault":
        trying = item is not None or (chosen is not None and chosen["state"] in ("doing", "stuck"))
        values["item_now"] = _item_now(f, chosen if trying else None, "fault")
        values["did"] = (did or "").strip() or NOT_SAID
        values["saw"] = (saw or "").strip() or NOT_SAID
        values["expected"] = (expected or "").strip() or NOT_SAID
    elif stage == "check_failed":
        report = f["check"]["report"]
        if not report or report.get("ok"):
            raise OpError("not_found", f"The last check of {f['name']} {'passes' if report else 'is not there'}: there is nothing failed to hand on. Run the check in Check first.", "stage")
        values.update(checked_at=f["check"]["at"] or "the last run", counts=_counts(report), problems=_problems(report))
    elif stage == "build_step_failed":
        row = _failed_step(f, step)
        values.update(_step_values(f, row))
        out["step"] = row["step"]
    elif stage in ("papers", "submit_blocked"):
        late = _submit(pid)
        if stage == "papers":
            values["papers_now"] = _rows_said(late["papers"]) if late["papers"] else "- every paper it reads is there; read each one again for truth all the same."
        else:
            if not late["yours"] and not late["mine"]:
                raise OpError("not_found", f"Submit lists nothing missing for {f['name']}: there is nothing to hand on. Prepare and check the submission in Submit.", "stage")
            values["yours"] = _rows_said(late["yours"] + late["papers"])
            values["mine"] = _rows_said(late["mine"])
    elif stage == "review":
        values.update(_review_values(f))
    elif stage == "kit_fixes":
        fixes = _kit_missing(pid)
        if not fixes:
            raise OpError("not_found", f"{f['name']} lacks none of the kit's fixes FormAnything knows of: there is nothing to hand on.", "stage")
        values["fixes"] = _fixes_said(fixes)
        values["count"] = f"{len(fixes)} {'fix' if len(fixes) == 1 else 'fixes'}"
    out["text"] = fill(_template(stage), values).rstrip() + "\n"
    return out


def _review_values(f: dict) -> dict:
    found = f["brief"]
    if found is None:
        raise OpError("not_found", f"{f['name']} has no brief, so there is no round to review: write one in Brief first.", "stage")
    if found.get("state") != "settled":
        raise OpError("bad_request", f"The brief of {f['name']} is a draft: settle it in Brief before a round is reviewed.", "stage")
    current = f["round"]
    built = [i for i in _current(f["items"], current) if i["state"] == "done"]
    waiting = [i for i in _current(f["items"], current) if i["state"] != "done"]
    later = [i for i in f["items"] if i["round"] > current or i["state"] == "proposed"]
    alt = (found.get("instead_of") or "").strip()
    notes = [r for r in found.get("reviews") or [] if r.get("notes")]
    return {
        "round": str(current),
        "next_round": str(current + 1),
        "done_items": "\n".join(f"{i['number']}. {_sentence(i['title'])}" + (f" {i['detail']}" if i["detail"] else "") for i in built) or "- none is ticked done yet",
        "not_done": ("These items of the round are not ticked done yet, so say what you see of them too:\n" + "\n".join(f"{i['number']}. {i['title']} ({i['state']})" for i in waiting) + "\n\n") if waiting else "",
        "later": "\n".join(f"- {i['title']} ({'proposed, not accepted yet' if i['state'] == 'proposed' else 'round ' + str(i['round'])})" for i in later) or "- nothing yet",
        "compare": _block("_compare", {"instead_of": alt}) if alt else _block("_compare_none", {}),
        "earlier": ("What earlier reviews said, so you do not propose the same thing twice:\n" + "\n".join(f"- round {r['round']}: {r['notes'][:600]}" for r in notes[-3:]) + "\n\n") if notes else "",
    }


def _fixes_said(fixes: list[dict]) -> str:
    out = []
    for n, fix in enumerate(fixes, 1):
        files = fix.get("files")
        files = ", ".join(str(x) for x in files) if isinstance(files, list) else str(files or "")
        out.append(f"{n}. {fix.get('title') or fix.get('id')} (fix {fix.get('id')}, in the kit since {fix.get('since') or 'an earlier version'})")
        out.append(f"   What a person sees: {fix.get('sees') or NOT_SAID}")
        if files:
            out.append(f"   Files: {files}")
        out.append(f"   How: {fix.get('how') or NOT_SAID}")
    return "\n".join(out)


def mark(pid: str, index: int, state: str, by_agent: bool) -> dict:
    allowed = AGENT_STATES if by_agent else ITEM_STATES
    if state not in allowed:
        raise OpError("bad_request", "An agent marks an item doing or stuck; only the person marks it done, in the window." if by_agent else f"state is one of {', '.join(ITEM_STATES)}.", "state")
    projects.find(pid)
    try:
        from app.services import brief
    except ImportError as exc:
        raise OpError("not_found", "This engine keeps no briefs.", "id") from exc
    found = brief.read_brief(pid)
    if found is None:
        raise OpError("not_found", f"The project {pid} has no brief yet: write one in Brief.", "id")
    count = len(found.get("items") or [])
    if not 1 <= index <= count:
        raise OpError("bad_request", f"item is the place of an item, from 1 to {count}." if count else "The brief has no items yet.", "item")
    view = brief.set_item_state(pid, index - 1, state)
    return {"id": pid, "item": index, "state": state, "items": _items(view)}
