import asyncio
import json
import secrets
import threading
from urllib.parse import unquote

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, Response
from starlette.concurrency import run_in_threadpool

from app.mcp import PROTOCOLS, SERVER, Server
from app.mcp import tools as mcp_tools
from app.services import agent_feed, agent_token, consent, window_key
from app.services.bus import bus

router = APIRouter(tags=["mcp"])
SESSIONS_KEPT = 200
BODY_MAX = 1024 * 1024
HANG_UP_POLL = 0.5
TOKEN_REFUSED = "FormAnything's /mcp needs the agent token: send it as Authorization: Bearer <token>. It is in the data folder's agent.token; ./formanything mcp sends it for you."
_server = Server()
_sessions: dict[str, str] = {}
_lock = threading.Lock()


def _refuse(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"detail": message, "error": {"code": code, "message": message, "field": None}}, status_code=status)


def _caller(request: Request, message) -> tuple[str, str | None]:
    given = request.headers.get("x-formanything-agent")
    if given:
        return consent.clean_name(unquote(given)), None
    if isinstance(message, dict) and message.get("method") == "initialize":
        params = message.get("params") if isinstance(message.get("params"), dict) else {}
        info = params.get("clientInfo") if isinstance(params.get("clientInfo"), dict) else {}
        name, session = consent.clean_name(info.get("name")), secrets.token_urlsafe(18)
        with _lock:
            _sessions[session] = name
            for old in list(_sessions)[:-SESSIONS_KEPT]:
                del _sessions[old]
        return name, session
    with _lock:
        return _sessions.get(request.headers.get("mcp-session-id") or "", ""), None


def _in_tab(request: Request) -> str | None:
    given = request.headers.get("x-formanything-tab") or agent_token.given(request.headers)
    if not given:
        return None
    try:
        from app.services import terminal
    except ImportError:
        return None
    return terminal.tab_of(given)


def _one(message, agent: str):
    watched = isinstance(message, dict) and message.get("method") == "tools/call" and message.get("id") is not None
    call = agent_feed.began(agent, message.get("params")) if watched else None
    answer = _server.handle(message, agent)
    if call:
        agent_feed.ended(call, answer)
    return answer


def _answer(message, agent: str, key: str, tab: str | None):
    consent.calling(key, tab)
    try:
        if isinstance(message, list):
            return [a for a in (_one(m, agent) for m in message) if a] or None
        return _one(message, agent)
    finally:
        consent.calling(None)


async def _watched(request: Request, message, agent: str, tab: str | None):
    key = secrets.token_urlsafe(12)
    work = asyncio.ensure_future(run_in_threadpool(_answer, message, agent, key, tab))
    while not work.done():
        await asyncio.wait({work}, timeout=HANG_UP_POLL)
        if not work.done() and await request.is_disconnected():
            consent.hang_up(key)
            break
    return await work


@router.post("/mcp", include_in_schema=False)
async def mcp(request: Request) -> Response:
    tab = _in_tab(request)
    in_tab = tab is not None
    if not in_tab and not agent_token.valid(agent_token.given(request.headers)):
        return _refuse(401, "agent_token", TOKEN_REFUSED)
    if (request.headers.get("content-type") or "").split(";")[0].strip().lower() != "application/json":
        return _refuse(415, "bad_request", "Send JSON-RPC as application/json.")
    raw = await request.body()
    if len(raw) > BODY_MAX:
        return _refuse(413, "bad_request", "The message is larger than 1 MB.")
    try:
        message = json.loads(raw)
    except ValueError:
        return JSONResponse({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
    agent, session = _caller(request, message)
    agent = agent or "An agent"
    if in_tab:
        agent = f"{agent} in a FormAnything dock tab"
    answer = await _watched(request, message, agent, tab)
    if not answer:
        return Response(status_code=202)
    return JSONResponse(answer, headers={"Mcp-Session-Id": session} if session else None)


@router.get("/mcp", include_in_schema=False)
def mcp_stream() -> Response:
    return Response(status_code=405, headers={"Allow": "POST"})


@router.get("/api/mcp")
def status() -> dict:
    listed = mcp_tools()
    with _lock:
        sessions = len(_sessions)
    return {
        "server": SERVER,
        "address": "/mcp",
        "protocols": PROTOCOLS,
        "tools": len(listed),
        "read_only": sum(1 for t in listed if t["annotations"]["readOnlyHint"]),
        "approval_gated": sum(1 for t in listed if t["_meta"]["formanything/approval"]),
        "token_file": str(agent_token.file()),
        "sessions": sessions,
        "windows": consent.windows(),
        "stdio": "./formanything mcp",
    }


@router.get("/api/mcp/calls")
def calls(request: Request) -> dict:
    window_key.require(request)
    return {"calls": agent_feed.backlog()}


@router.post("/api/mcp/token/rotate")
def rotate() -> dict:
    agent_token.rotate()
    with _lock:
        _sessions.clear()
    bus.emit("mcp.token_rotated", {"file": str(agent_token.file())})
    return {"rotated": True, "file": str(agent_token.file())}
