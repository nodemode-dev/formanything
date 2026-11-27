import asyncio
import functools
import json

from fastapi import APIRouter, Depends, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.services import agent_programs, terminal, window_key

MAX_SOCKETS = 24
CLOSE_REFUSED = 4403
CLOSE_GONE = 4404
CLOSE_BUSY = 4429
_sockets = {"open": 0}


async def window(request: Request) -> None:
    if request.scope.get(window_key.INPROCESS) is True or window_key.valid(request.headers.get(window_key.HEADER)):
        terminal.bind(asyncio.get_running_loop())
        return
    raise HTTPException(403, window_key.REFUSED)


WINDOW = [Depends(window)]


def refusals(fn):
    @functools.wraps(fn)
    def run(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except terminal.Refusal as err:
            return JSONResponse(err.body(), status_code=err.status)

    return run


def server_port(request: Request) -> int:
    server = request.scope.get("server")
    return server[1] if server and server[1] else terminal.engine_port()


def take_socket() -> bool:
    if _sockets["open"] >= MAX_SOCKETS:
        return False
    _sockets["open"] += 1
    return True


def release_socket() -> None:
    _sockets["open"] = max(0, _sockets["open"] - 1)


async def admit(ws: WebSocket) -> bool:
    if not take_socket():
        await ws.close(code=CLOSE_BUSY)
        return False
    terminal.bind(asyncio.get_running_loop())
    await ws.accept()
    if not await window_key.admit(ws):
        release_socket()
        await ws.close(code=CLOSE_REFUSED)
        return False
    return True


router = APIRouter(prefix="/api/terminal", tags=["terminal"])


class OpenBody(BaseModel):
    cols: int = 100
    rows: int = 30
    title: str | None = Field(None, max_length=60)
    project: str | None = Field(None, max_length=80)


class SizeBody(BaseModel):
    cols: int
    rows: int


@router.get("", dependencies=WINDOW)
def list_terminals() -> dict:
    agent_programs.warm()
    return {"terminals": terminal.listing(), "contract": terminal.DOCK_CONTRACT, "pty": terminal.available()}


@router.post("", dependencies=WINDOW)
@refusals
def open_terminal(body: OpenBody, request: Request):
    folder = terminal.folder_for(body.project)
    cols, rows = terminal.clamp(body.cols, body.rows)
    title = body.title.strip() if body.title and body.title.strip() else None
    return terminal.open_session(folder, cols, rows, title, None, terminal.base_env(server_port(request)), "shell").describe()


@router.post("/{sid}/resize", dependencies=WINDOW)
@refusals
def resize_terminal(sid: str, body: SizeBody):
    terminal.resize(sid, body.cols, body.rows)
    return {"ok": True}


@router.post("/{sid}/restart", dependencies=WINDOW)
@refusals
def restart_terminal(sid: str):
    return terminal.restart(sid).describe()


@router.delete("/{sid}", dependencies=WINDOW)
def close_terminal(sid: str) -> dict:
    terminal.close(sid)
    return {"ok": True}


def _control(message: dict) -> bytes:
    return json.dumps(message).encode("utf-8")


@router.websocket("/{sid}/stream")
async def attach(ws: WebSocket, sid: str) -> None:
    if not await admit(ws):
        return
    session = terminal.SESSIONS.get(sid)
    if session is None:
        release_socket()
        await ws.close(code=CLOSE_GONE)
        return
    queue: asyncio.Queue = asyncio.Queue()
    session.subscribers.add(queue)

    async def outbound() -> None:
        await ws.send_text(session.scrollback())
        if not session.alive:
            await ws.send_bytes(_control(session.ended()))
        while True:
            text = await queue.get()
            if text is None:
                await ws.send_bytes(_control(session.ended()))
                continue
            await ws.send_text(text)

    sender = asyncio.create_task(outbound())
    try:
        while True:
            try:
                msg = json.loads(await ws.receive_text())
            except ValueError:
                continue
            if not isinstance(msg, dict):
                continue
            try:
                if msg.get("type") == "input":
                    terminal.write(sid, str(msg.get("data", "")))
                elif msg.get("type") == "resize":
                    terminal.resize(sid, msg.get("cols"), msg.get("rows"))
            except terminal.Refusal:
                break
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        release_socket()
        sender.cancel()
        session.subscribers.discard(queue)
