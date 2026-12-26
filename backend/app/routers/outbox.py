from fastapi import APIRouter, HTTPException

from app.routers.terminal import WINDOW
from app.services import outbox, paths
from app.services.errors import OpError, answer

router = APIRouter(prefix="/api/android/outbox", tags=["android"])


@router.post("/projects/{pid}", dependencies=WINDOW)
def put_project(pid: str):
    if not paths.android():
        raise HTTPException(404, "Not Found")
    try:
        return outbox.put_project(pid)
    except OpError as err:
        return answer(err)
