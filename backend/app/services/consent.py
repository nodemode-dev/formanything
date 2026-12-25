import json
import re
import secrets
import threading
import time

from app.services import missed, trust, window_key
from app.services.bus import bus
from app.services.errors import OpError

WAIT = 90.0
MAX_WAITING = 4
SHOW_MAX = 2000
BLANK = frozenset((0x115F, 0x1160, 0x2800, 0x3164, 0xFFA0))
GAP = re.compile(r"\n(?:[^\S\n]*\n){2,}")
TOO_LONG = "An argument of this call is too long to show the person in full, so it was not asked and nothing was run. Send shorter arguments."
BUSY = "{count} questions are already waiting for the person in the FormAnything window, so {title} was not asked. Wait for an answer, then try again."
ANSWERS = ("allow", "deny", "always")
SHOWN = ("id", "tool", "operation", "title", "target", "summary", "agent", "project", "arguments", "at", "expires",
         "who", "program", "project_name", "ask", "why", "offers", "fixed")
CLI_AGENT = "the formanything command line"
VALUE_MAX = 200
TARGET_PART_MAX = 80
NO_WINDOW = "FormAnything asks the person before an agent runs {title}, and no FormAnything window is open to ask. Ask them to open FormAnything, then try again."
DENIED = "The person did not allow {title} in the FormAnything window, so it was not run. Do not try again unless they ask you to."
CLOSED = "The FormAnything window closed before the person answered, so {title} was not run. Ask them to open FormAnything, then try again."
UNANSWERED = ("Nobody answered in the FormAnything window within 90 seconds, so {title} was not run: the person did not answer. "
              "They can see what you asked under missed questions in the window's status bar. Ask again once, with the same call, and tell them you did; "
              "do not work around it with another tool, file or command.")

_lock = threading.Lock()
_pending: dict[str, dict] = {}
_windows = {"count": 0}
_caller = threading.local()
GONE = "The agent hung up before the person answered, so {title} was not run."


def calling(key: str | None, tab: str | None = None) -> None:
    _caller.key = key
    _caller.tab = tab
    _caller.trusted = False


def by_trust() -> bool:
    was = getattr(_caller, "trusted", False)
    _caller.trusted = False
    return was


def ran(op, args: dict, data) -> None:
    trust.ran(op, args, getattr(_caller, "tab", None), data)


def hang_up(key: str) -> int:
    with _lock:
        left = [r for r in _pending.values() if r["answer"] is None and r["caller"] == key]
        for item in left:
            item["answer"] = "gone"
    for item in left:
        item["done"].set()
        bus.emit("consent.answered", {"id": item["id"], "answer": None, "reason": "gone"})
    return len(left)


def window_opened() -> None:
    with _lock:
        _windows["count"] += 1
    window_key.opened()
    bus.emit("consent.windows", {"windows": windows()})


def window_closed() -> None:
    with _lock:
        _windows["count"] = max(0, _windows["count"] - 1)
    window_key.closed()
    timer = threading.Timer(window_key.GRACE + 0.2, _sweep)
    timer.daemon = True
    timer.start()
    bus.emit("consent.windows", {"windows": windows()})


def _sweep() -> None:
    if windows():
        return
    with _lock:
        left = [r for r in _pending.values() if r["answer"] is None]
        for item in left:
            item["answer"] = "closed"
    for item in left:
        item["done"].set()
        bus.emit("consent.answered", {"id": item["id"], "answer": None, "reason": "closed"})
    bus.emit("consent.windows", {"windows": 0})


def windows() -> int:
    with _lock:
        live = _windows["count"]
    return live or (1 if window_key.present() else 0)


def clean_name(value) -> str:
    text = " ".join(value.split()) if isinstance(value, str) else ""
    return "".join(c for c in text if c.isprintable())[:80]


def _shown(value, long: int | None = None):
    if isinstance(value, (int, float, bool)) or value is None:
        return value
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)
    if len(text) > (long or SHOW_MAX):
        raise OpError("bad_request", TOO_LONG)
    keep = "\n" if long else ""
    if long:
        text = GAP.sub(lambda m: m.group(0).replace("\n", "\\u000a"), text)
    return "".join(c if c in keep or (c.isprintable() and ord(c) not in BLANK) else "\\u%04x" % ord(c) for c in text)


def target(op, args: dict) -> str:
    if op.target is not None:
        return clean_name(op.target(**args))[:VALUE_MAX]
    parts = []
    for name, value in args.items():
        if name == "id" or isinstance(value, bool) or not isinstance(value, (str, int, float)):
            continue
        text = clean_name(str(value))
        if text and len(text) <= TARGET_PART_MAX:
            parts.append(f"{name.replace('_', ' ')} {text}")
    return ", ".join(parts)[:VALUE_MAX]


def pending() -> dict:
    with _lock:
        items = sorted((r for r in _pending.values() if r["answer"] is None), key=lambda r: r["at"])
        shown = [{k: r[k] for k in SHOWN} for r in items]
    return {"windows": windows(), "pending": shown}


def answer(request_id, choice) -> dict:
    if choice not in ANSWERS:
        raise OpError("bad_request", "answer is allow, deny or always", "answer")
    with _lock:
        item = _pending.get(request_id) if isinstance(request_id, str) else None
        if item is None or item["answer"] is not None:
            raise OpError("not_found", "no question with that id is waiting; it was answered or it expired", "id")
        if choice == "always" and item["trust"] is None:
            raise OpError("bad_request", "Always allow is not offered for this question: answer allow or deny", "answer")
    if choice == "always":
        trust.grant(*item["trust"])
    with _lock:
        if item["answer"] is not None:
            raise OpError("not_found", "no question with that id is waiting; it was answered or it expired", "id")
        item["answer"] = "allow" if choice == "always" else choice
        also = [r for r in _pending.values() if r is not item and r["answer"] is None and r["trust"] is not None and r["trust"] == item["trust"]] if choice == "always" else []
        for other in also:
            other["answer"] = "allow"
            other["by_trust"] = True
    item["done"].set()
    bus.emit("consent.answered", {"id": request_id, "answer": item["answer"], "reason": "answered"})
    for other in also:
        other["done"].set()
        bus.emit("consent.answered", {"id": other["id"], "answer": "allow", "reason": "trusted"})
    return {"id": request_id, "answer": choice, "also": [o["id"] for o in also]}


def _who(agent: str, tab: dict | None) -> str:
    if tab:
        return f"{tab['title']} in the dock"
    if agent == CLI_AGENT:
        return "The FormAnything command line"
    name = clean_name(agent).removesuffix(" in a FormAnything dock tab")
    return f"An agent outside FormAnything that calls itself {name}" if name and name != "An agent" else "An agent outside FormAnything"


def _project_name(pid: str) -> str:
    if not pid:
        return ""
    try:
        from app.services import projects

        return projects.find(pid).get("name") or pid
    except OpError:
        return pid


def ask(op, args: dict, agent: str) -> None:
    title = op.title
    tab = trust.tab_info(getattr(_caller, "tab", None))
    fixed = trust.always_asks(op, args, tab["tab"] if tab else None)
    always = fixed is not None
    about = trust.concerns(op, args, tab)
    if fixed is None:
        fixed = trust.OUTSIDE if tab is None else trust.NO_PROJECT if not tab["project"] else trust.OTHER_PROJECT if about != tab["project"] else None
    key = (tab["project"], tab["program"]) if tab and fixed is None else None
    if key is not None and trust.holds(*key):
        _caller.trusted = True
        bus.emit("trust.used", {"project": key[0], "program": key[1], "operation": op.name})
        return
    asker, place = missed.caller(tab, clean_name(agent) or "An agent"), str(about or (tab or {}).get("project") or "")
    if not always and missed.take(place, asker, op.name, args) is not None:
        _caller.trusted = False
        return
    if windows() < 1:
        raise OpError("no_window", NO_WINDOW.format(title=title))
    now = time.time()
    shown_target = target(op, args)
    ask_text, why = trust.ask_words(op, args, shown_target, fixed)
    long = {p.name: p.shown_max for p in op.params if p.shown_max}
    item = {
        "id": secrets.token_urlsafe(12),
        "tool": f"formanything_{op.name}",
        "operation": op.name,
        "title": title,
        "target": shown_target,
        "summary": op.summary,
        "agent": clean_name(agent) or "An agent",
        "project": str(args.get("id") or ""),
        "arguments": {k: _shown(v, long.get(k)) for k, v in args.items()},
        "at": now,
        "expires": now + WAIT,
        "who": _who(agent, tab),
        "program": tab["program"] if tab else "",
        "project_name": _project_name(about or "") if op.name != "projects_new" else "",
        "ask": ask_text,
        "why": why,
        "offers": ["deny", "once", "always"] if key is not None else ["deny", "once"],
        "fixed": fixed or "",
        "always": always,
        "trust": key,
        "by_trust": False,
        "answer": None,
        "caller": getattr(_caller, "key", None),
        "done": threading.Event(),
    }
    with _lock:
        if len(_pending) >= MAX_WAITING:
            raise OpError("no_window", BUSY.format(title=title, count=MAX_WAITING))
        _pending[item["id"]] = item
    bus.emit("consent.asked", {k: item[k] for k in SHOWN})
    try:
        item["done"].wait(WAIT)
    finally:
        with _lock:
            _pending.pop(item["id"], None)
        if item["answer"] is None:
            missed.keep(item, args, asker, place)
            bus.emit("consent.answered", {"id": item["id"], "answer": None, "reason": "expired"})
        elif item["answer"] in ("allow", "deny"):
            missed.answered(place, asker, op.name, args)
    if item["answer"] == "allow":
        _caller.trusted = item["by_trust"]
        return
    if item["answer"] == "deny":
        raise OpError("declined", DENIED.format(title=title))
    if item["answer"] == "closed":
        raise OpError("no_window", CLOSED.format(title=title))
    if item["answer"] == "gone":
        raise OpError("unanswered", GONE.format(title=title))
    raise OpError("unanswered", UNANSWERED.format(title=title))
