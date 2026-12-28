import json
import logging
import traceback

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool

from app import operations
from app.services.errors import OpError, answer

BODY_MAX = 256 * 1024
log = logging.getLogger("formanything")


async def body_of(request: Request) -> dict:
    raw = await request.body()
    if len(raw) > BODY_MAX:
        raise OpError("bad_request", "the body is too large")
    try:
        data = json.loads(raw or b"{}")
    except ValueError as exc:
        raise OpError("bad_request", "the body must be JSON") from exc
    if not isinstance(data, dict):
        raise OpError("bad_request", "the body must be one JSON object")
    return data


def _endpoint(op: operations.Op):
    method = op.route[0]

    async def handle(request: Request):
        try:
            raw: dict = {}
            text = method in ("GET", "DELETE")
            if text:
                raw.update({p.name: request.query_params[p.name] for p in op.params if op.where(p) == "query" and p.name in request.query_params})
            elif any(op.where(p) == "body" for p in op.params):
                raw.update(await body_of(request))
            raw.update({k: v for k, v in request.path_params.items()})
            args = operations.arguments(op, raw, text)
            data = await run_in_threadpool(op.run, **args)
        except OpError as err:
            return answer(err)
        except Exception as exc:
            log.error("the operation %s failed\n%s", op.name, traceback.format_exc())
            return answer(OpError("failed", f"{op.title} failed inside the engine ({type(exc).__name__}); the engine's log has the details"))
        return JSONResponse(data)

    handle.__name__ = f"op_{op.name}"
    return handle


def router_for(feature: str) -> APIRouter:
    router = APIRouter(tags=[feature])
    for op in operations.of(feature):
        if not op.route:
            continue
        method, path = op.route
        router.add_api_route(path, _endpoint(op), methods=[method], name=op.name, summary=op.title, description=op.summary)
    return router
