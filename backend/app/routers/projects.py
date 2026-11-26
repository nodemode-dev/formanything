import json

from fastapi import APIRouter, Request
from starlette.concurrency import run_in_threadpool

from app.services import projects
from app.services.errors import OpError, answer

router = APIRouter(prefix="/api/projects", tags=["projects"])
BODY_MAX = 64 * 1024
LIMIT_MAX = 1000


async def _body(request: Request) -> dict:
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


@router.get("")
def list_projects(limit: str = ""):
    if limit and (not limit.isdigit() or not 0 < int(limit) <= LIMIT_MAX):
        return answer(OpError("bad_request", f"limit is a whole number from 1 to {LIMIT_MAX}", "limit"))
    return {"projects": projects.listing(int(limit) if limit else None)}


@router.post("/new")
async def new_project(request: Request):
    try:
        return await run_in_threadpool(projects.create, await _body(request))
    except OpError as err:
        return answer(err)


@router.post("/open")
async def open_project(request: Request):
    try:
        body = await _body(request)
        return {"project": await run_in_threadpool(projects.open_folder, body.get("path"))}
    except OpError as err:
        return answer(err)


@router.get("/{pid}")
def get_project(pid: str):
    try:
        return {"project": projects.find(pid)}
    except OpError as err:
        return answer(err)


@router.delete("/{pid}")
def forget_project(pid: str):
    try:
        return projects.forget(pid)
    except OpError as err:
        return answer(err)
