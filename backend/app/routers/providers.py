import asyncio
import secrets
import threading
import time

from fastapi import APIRouter, Body, Depends, HTTPException, Request

from app.services import provider_keys, providers, settings, window_key

STEPS = 12
KEEP = 8
IDLE = 1800.0
COMMANDS_MAX = 200
TOOL = "run_command"
SYSTEM = ("You are the assistant inside FormAnything, the Form family's app studio, where a person starts a Form app from a "
          "template, writes its brief and spec, checks it against the Form App Contract, builds it and submits it. You act "
          f"only through the tool {TOOL}, which runs one of the window's own commands, the same ones its menus, keys and "
          "command palette run. A command that is blocked answers why; say so instead of trying again. Answer in short, plain "
          "sentences and say which commands you ran.")


async def _window(request: Request) -> None:
    window_key.require(request)


router = APIRouter(tags=["providers"], dependencies=[Depends(_window)])
_talks: dict[str, dict] = {}
_lock = threading.Lock()


def _stored() -> tuple[dict, dict]:
    data = providers.normalised(settings.section("providers"))
    raw = settings.section("assistant")
    return data, {"enabled": bool(raw.get("enabled")) if isinstance(raw, dict) else False}


def _view(data: dict, assistant: dict) -> dict:
    return {"providers": data, "assistant": assistant, "keys": providers.key_views(data), "store": provider_keys.store(),
            "presets": [{"id": p.id, "name": p.name, "base_url": p.base_url, "local": p.local} for p in providers.PRESETS]}


@router.get("/api/providers")
def read() -> dict:
    data, assistant = _stored()
    return _view(data, assistant)


@router.put("/api/providers")
def write(body: dict = Body(...)) -> dict:
    data, assistant = _stored()
    if "providers" in body:
        data = providers.normalised(body["providers"])
        try:
            providers.check(data)
        except providers.ProviderError as exc:
            raise HTTPException(400, str(exc)) from None
        settings.set_section("providers", data)
    if isinstance(body.get("assistant"), dict):
        assistant = {"enabled": bool(body["assistant"].get("enabled"))}
        settings.set_section("assistant", assistant)
    return _view(data, assistant)


@router.post("/api/providers/key")
def set_key(body: dict = Body(...)) -> dict:
    data, assistant = _stored()
    pid = str(body.get("id") or "")
    if not providers.find(data, pid):
        raise HTTPException(404, "There is no such provider.")
    try:
        if body.get("key"):
            providers.key_set(pid, str(body["key"]))
        else:
            providers.key_clear(pid)
    except providers.ProviderError as exc:
        raise HTTPException(400, str(exc)) from None
    return _view(data, assistant)


@router.post("/api/providers/models")
async def list_models(body: dict = Body(...)) -> dict:
    data, _ = _stored()
    p = providers.find(data, str(body.get("id") or ""))
    if p is None:
        raise HTTPException(404, "There is no such provider.")
    try:
        return {"models": await asyncio.to_thread(providers.models, p)}
    except providers.ProviderError as exc:
        raise HTTPException(502, str(exc)) from None


def _tool(commands: list[dict]) -> dict:
    ids = [c["id"] for c in commands]
    lines = "\n".join(f"- {c['id']}: {c['title']}{' (' + c['detail'] + ')' if c['detail'] else ''}{' [blocked: ' + c['blocked'] + ']' if c['blocked'] else ''}" for c in commands)
    return {"name": TOOL, "description": f"Run one of FormAnything's commands by its id. The commands:\n{lines}"[:16000],
            "schema": {"type": "object", "properties": {"id": {"type": "string", "enum": ids, "description": "The command's id."}}, "required": ["id"]}}


def _commands(raw: object) -> list[dict]:
    out = []
    for c in raw if isinstance(raw, list) else []:
        if isinstance(c, dict) and isinstance(c.get("id"), str) and c["id"]:
            out.append({"id": c["id"][:80], "title": str(c.get("title") or "")[:200], "detail": str(c.get("detail") or "")[:200], "blocked": str(c.get("blocked") or "")[:200]})
    return out[:COMMANDS_MAX]


def _tidy() -> None:
    now = time.monotonic()
    for key in [k for k, v in _talks.items() if now - v["at"] > IDLE]:
        _talks.pop(key, None)
    while len(_talks) > KEEP:
        _talks.pop(min(_talks, key=lambda k: _talks[k]["at"]), None)


async def _turn(key: str, held: dict) -> dict:
    p = held["provider"]
    if held["steps"] >= STEPS:
        with _lock:
            _talks.pop(key, None)
        return {"conversation": None, "text": "Stopped after the most steps one question may take; ask again to go on.", "calls": [], "provider": p["name"], "model": p["model"]}
    held["steps"] += 1
    try:
        text, calls = await asyncio.to_thread(held["talk"].step)
    except providers.ProviderError as exc:
        with _lock:
            _talks.pop(key, None)
        raise HTTPException(502, str(exc)) from None
    held["calls"] = {c["id"]: c for c in calls}
    held["at"] = time.monotonic()
    if not calls:
        with _lock:
            _talks.pop(key, None)
    return {"conversation": key if calls else None, "text": text, "calls": [{"id": c["id"], "command": str(c["args"].get("id") or "")} for c in calls],
            "provider": p["name"], "model": p["model"]}


@router.post("/api/assistant/ask")
async def ask(body: dict = Body(...)) -> dict:
    question = str(body.get("question") or "").strip()[:8000]
    if not question:
        raise HTTPException(400, "Ask a question.")
    data, assistant = _stored()
    if not assistant["enabled"]:
        raise HTTPException(409, "The assistant is off. Turn it on in Preferences, Providers.")
    commands = _commands(body.get("commands"))
    if not commands:
        raise HTTPException(400, "The window sent no commands.")
    p = providers.find(data)
    try:
        talk = providers.Conversation(p, SYSTEM, question, [_tool(commands)])
    except providers.ProviderError as exc:
        raise HTTPException(400, str(exc)) from None
    key = secrets.token_urlsafe(12)
    held = {"talk": talk, "provider": p, "steps": 0, "calls": {}, "at": time.monotonic()}
    with _lock:
        _tidy()
        _talks[key] = held
    return await _turn(key, held)


@router.post("/api/assistant/answer")
async def answer(body: dict = Body(...)) -> dict:
    key = str(body.get("conversation") or "")
    with _lock:
        held = _talks.get(key)
    if held is None:
        raise HTTPException(404, "That conversation has ended; ask again.")
    given = {str(r.get("id")): str(r.get("text") or "")[:4000] for r in body.get("results") or [] if isinstance(r, dict)}
    results = [(call, given.get(cid, "The window did not run this command.")) for cid, call in held["calls"].items()]
    held["talk"].answer(results)
    return await _turn(key, held)
