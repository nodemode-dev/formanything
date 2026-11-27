import asyncio
import json
import time

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app import __version__
from app.services import consent, window_key
from app.services.bus import bus

router = APIRouter(tags=["live"])


def _event(name: str, data=None) -> dict:
    return {"name": name, "data": data, "at": time.time()}


@router.websocket("/api/live")
async def live(ws: WebSocket):
    await ws.accept()
    bus.attach(asyncio.get_running_loop())
    queue = bus.subscribe()
    window = {"on": False}
    await ws.send_json(_event("hello", {"app": "formanything", "version": __version__}))

    async def pump_out():
        while True:
            await ws.send_json(await queue.get())

    async def pump_in():
        while True:
            text = await ws.receive_text()
            if text.strip() in ("ping", '{"name":"ping"}'):
                await ws.send_json(_event("pong"))
                continue
            try:
                hello = json.loads(text)
            except ValueError:
                continue
            if not isinstance(hello, dict) or hello.get("type") != "window":
                continue
            admitted = window_key.valid(hello.get("key"))
            if admitted and not window["on"]:
                window["on"] = True
                consent.window_opened()
            await ws.send_json(_event("window.admitted" if admitted else "window.refused"))

    sender = asyncio.create_task(pump_out())
    receiver = asyncio.create_task(pump_in())
    try:
        await asyncio.wait({sender, receiver}, return_when=asyncio.FIRST_COMPLETED)
    except WebSocketDisconnect:
        pass
    finally:
        for task in (sender, receiver):
            task.cancel()
        bus.unsubscribe(queue)
        if window["on"]:
            consent.window_closed()
