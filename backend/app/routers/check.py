from fastapi import APIRouter
from starlette.concurrency import run_in_threadpool

from app.services import projects
from app.services.bus import bus
from app.services.errors import OpError, answer

router = APIRouter(prefix="/api/projects", tags=["check"])


@router.post("/{pid}/check")
async def check_project(pid: str):
    try:
        report = await run_in_threadpool(projects.check, pid)
    except OpError as err:
        return answer(err)
    bus.emit("project.checked", {"id": pid, "ok": report.get("ok"), "counts": report.get("counts")})
    return report


@router.get("/{pid}/check")
async def last_check(pid: str):
    try:
        return await run_in_threadpool(projects.last_check, pid)
    except OpError as err:
        return answer(err)
