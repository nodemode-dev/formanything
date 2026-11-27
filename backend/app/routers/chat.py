import asyncio
import json

from fastapi import APIRouter, Request, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field

from app.routers.terminal import WINDOW, admit, refusals, release_socket, server_port
from app.services import chat

router = APIRouter(prefix="/api/chat", tags=["chat"])


class StartBody(BaseModel):
    mode: str = Field("ask", max_length=20)
    fresh: bool = False
    project: str | None = Field(None, max_length=80)


class SendBody(BaseModel):
    text: str = Field(min_length=1, max_length=100_000)


class AnswerBody(BaseModel):
    id: str = Field(max_length=200)
    allow: bool


@router.get("/status", dependencies=WINDOW)
def status(project: str | None = None) -> dict:
    return chat.status(project)


@router.post("/start", dependencies=WINDOW)
@refusals
def start(body: StartBody, request: Request):
    return chat.start(body.mode, body.fresh, server_port(request), body.project)


@router.post("/send", dependencies=WINDOW)
@refusals
def send(body: SendBody):
    return chat.send(body.text)


@router.post("/stop", dependencies=WINDOW)
def stop() -> dict:
    return chat.stop()


@router.post("/permission", dependencies=WINDOW)
@refusals
def permission(body: AnswerBody):
    chat.answer(body.id, body.allow)
    return {"ok": True}


@router.websocket("/stream")
async def stream(ws: WebSocket) -> None:
    if not await admit(ws):
        return
    queue: asyncio.Queue = asyncio.Queue()
    chat.AGENT.subscribers.add(queue)

    async def outbound() -> None:
        for msg in chat.backlog():
            await ws.send_text(json.dumps(msg))
        await ws.send_text(json.dumps({"type": "state", **chat.AGENT.describe()}))
        while True:
            await ws.send_text(json.dumps(await queue.get()))

    sender = asyncio.create_task(outbound())
    try:
        while True:
            await ws.receive_text()
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        release_socket()
        sender.cancel()
        chat.AGENT.subscribers.discard(queue)
