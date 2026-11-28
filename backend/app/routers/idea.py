from fastapi import Request
from pydantic import BaseModel, Field

from app.op_routes import router_for
from app.routers.terminal import WINDOW, refusals, server_port
from app.services import idea_tab, terminal

router = router_for("idea")


class TabBody(BaseModel):
    cols: int = 100
    rows: int = 30
    idea: str = Field(..., max_length=16, pattern=r"^i[a-z0-9]{6,15}$")
    kind: str = Field("claude", max_length=16)


@router.post("/api/idea/tab", dependencies=WINDOW)
@refusals
def open_tab(body: TabBody, request: Request):
    cols, rows = terminal.clamp(body.cols, body.rows)
    return idea_tab.open_tab(body.kind, server_port(request), body.idea, cols, rows)
