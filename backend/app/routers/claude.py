from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from app.routers.terminal import WINDOW, refusals, server_port
from app.services import claude_code, terminal

router = APIRouter(prefix="/api/claude", tags=["claude"])


class TabBody(BaseModel):
    cols: int = 100
    rows: int = 30
    project: str | None = Field(None, max_length=80)
    prompt: str | None = Field(None, max_length=100_000)
    resume: str | None = Field(None, max_length=200, pattern=r"^[A-Za-z0-9-]+$")


@router.post("/tab", dependencies=WINDOW)
@refusals
def open_tab(body: TabBody, request: Request):
    cols, rows = terminal.clamp(body.cols, body.rows)
    return claude_code.open_tab(server_port(request), body.project, cols, rows, body.prompt or None, body.resume or None)
