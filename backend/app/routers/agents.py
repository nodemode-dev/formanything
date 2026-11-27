from fastapi import APIRouter

from app.routers.terminal import WINDOW
from app.services import agent_programs, terminal

router = APIRouter(prefix="/api/agents", tags=["agents"])


@router.get("/status", dependencies=WINDOW)
def programs(fresh: bool = False) -> dict:
    return {"contract": terminal.DOCK_CONTRACT, "programs": agent_programs.status(fresh=fresh)}
