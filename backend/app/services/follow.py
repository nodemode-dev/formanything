PANES = (
    ("idea_", "idea"),
    ("projects_new", "new"),
    ("projects_", "project"),
    ("family", "family"),
    ("source_", "family"),
    ("spec_", "spec"),
    ("check", "check"),
    ("contract", "check"),
    ("build_", "build"),
    ("submit_", "submit"),
)
ANY_PROJECT = ("projects_new", "projects_open", "projects_list", "projects_ports", "projects_licences")
VERBS = {
    "add": "adding", "build": "building", "cancel": "cancelling", "change": "changing", "check": "checking", "choose": "choosing", "draft": "drafting",
    "edit": "editing", "fill": "filling", "find": "finding", "forget": "forgetting", "get": "getting", "give": "giving",
    "hand": "handing", "list": "listing", "make": "making", "mark": "marking", "open": "opening", "prepare": "preparing",
    "pull": "pulling", "read": "reading", "record": "recording", "remove": "removing", "save": "saving", "search": "searching",
    "set": "setting", "settle": "settling", "show": "showing", "start": "starting", "tie": "tying", "undo": "undoing",
    "update": "updating", "write": "writing",
}
NOUNS_TOO = ("build", "pull", "list", "show", "set")
ARTICLES = ("a", "an", "the", "all", "every")
PROPER = "Form"
WHO = (
    ("claude", "Claude Code"),
    ("codex", "Codex"),
    ("cursor", "Cursor"),
    ("antigravity", "Antigravity"),
    ("agy", "Antigravity"),
    ("gemini", "Antigravity"),
    ("grok", "Grok Build"),
    ("opencode", "OpenCode"),
)
IN_TAB = " in a FormAnything dock tab"
AGENT = "An agent"


def pane(operation: str) -> str:
    name = operation or ""
    for prefix, target in PANES:
        if name == prefix.rstrip("_") or name.startswith(prefix):
            return target
    return ""


def binds_project(operation: str) -> bool:
    return pane(operation) != "" and operation not in ANY_PROJECT


def doing(title: str) -> str:
    words = (title or "").split()
    if not words:
        return ""
    first = words[0].lower()
    rest = " ".join(words[1:])
    verb = first in VERBS and (first not in NOUNS_TOO or len(words) == 1 or words[1].lower() in ARTICLES)
    if verb:
        return f"{VERBS[first]} {rest}".strip()
    if first == "new" and rest:
        return f"making a new {rest}"
    lowered = words[0] if words[0].startswith(PROPER) else words[0][:1].lower() + words[0][1:]
    return "looking at " + " ".join([lowered, *words[1:]])


def who(agent: str) -> str:
    text = (agent or "").removesuffix(IN_TAB).strip()
    lowered = text.lower()
    for part, name in WHO:
        if part in lowered:
            return name
    return text or AGENT


def describe(operation: str, title: str, agent: str, project: str) -> dict:
    return {
        "operation": operation,
        "pane": pane(operation),
        "doing": doing(title),
        "who": who(agent),
        "inTab": (agent or "").endswith(IN_TAB),
        "bindsProject": bool(project) and binds_project(operation),
    }
