from app.services import kit_tool
from app.services.errors import OpError

BASE = "python"
IDS = ("python", "go", "rust", "web")


def _ask(*words: str) -> dict:
    code, said, err = kit_tool.run(["stacks", "--json", *words])
    if code != 0 or said is None or not isinstance(said.get("stacks"), list):
        told = said.get("error") if isinstance(said, dict) and isinstance(said.get("error"), str) else kit_tool.last_line(err)
        raise OpError("tool_failed", told or "The starter kits could not be read: install FormAnything again, or start the engine from a whole copy of the repository.")
    return said


def listing() -> dict:
    said = _ask()
    return {"stacks": said["stacks"], "default": said.get("default") or BASE}


def suggest(text: str | None = None, kind: str | None = None) -> dict:
    words = [f"--for={text.strip()}"] if text and text.strip() else []
    words += [f"--kind={kind.strip()}"] if kind and kind.strip() else []
    if not words:
        raise OpError("bad_request", "Say in a few words what the app is meant to do, or give its kind.", "text")
    said = _ask(*words).get("suggested")
    if not isinstance(said, dict):
        raise OpError("tool_failed", "The kit gave no suggestion: choose a starter kit yourself.")
    return {"id": said["id"], "why": said["why"]}
