from typing import Literal

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from app.routers.terminal import WINDOW, refusals, server_port
from app.services import agent_programs, terminal

router = APIRouter(prefix="/api/agents", tags=["agents"])
agent_programs.sweep_once()


class TabBody(BaseModel):
    kind: Literal["codex", "cursor", "antigravity", "grok", "opencode", "ollama"]
    cols: int = 100
    rows: int = 30
    project: str | None = Field(None, max_length=80)
    prompt: str | None = Field(None, max_length=100_000)


@router.get("/status", dependencies=WINDOW)
def programs(fresh: bool = False) -> dict:
    return {"contract": terminal.DOCK_CONTRACT, "programs": agent_programs.status(fresh=fresh)}


@router.post("/tab", dependencies=WINDOW)
@refusals
def open_tab(body: TabBody, request: Request):
    cols, rows = terminal.clamp(body.cols, body.rows)
    return agent_programs.open_tab(body.kind, server_port(request), body.project, cols, rows, body.prompt or None)


class InstallBody(BaseModel):
    kind: Literal["claude", "codex", "cursor", "antigravity", "grok", "opencode", "ollama"]
    cols: int = 100
    rows: int = 30


@router.post("/install", dependencies=WINDOW)
@refusals
def install_program(body: InstallBody):
    cols, rows = terminal.clamp(body.cols, body.rows)
    return agent_programs.install_tab(body.kind, cols, rows)
