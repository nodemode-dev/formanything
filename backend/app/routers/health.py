import os
import sys
import time

from fastapi import APIRouter, Request

from app import __version__, operations
from app.services import consent, paths
from app.services.bus import bus

router = APIRouter(tags=["health"])
STARTED = time.time()


@router.get("/api/health")
def health(request: Request):
    state = request.app.state
    return {
        "ok": True,
        "app": "formanything",
        "version": __version__,
        "api": "1",
        "pid": os.getpid(),
        "python": sys.version.split()[0],
        "frozen": paths.frozen(),
        "home": str(paths.home()),
        "kit": str(paths.kit_dir()),
        "uptime": round(time.time() - STARTED, 1),
        "live_clients": bus.clients(),
        "routers": getattr(state, "routers", []),
        "router_errors": getattr(state, "router_errors", {}),
        "operations": len(operations.table()),
        "feature_errors": operations.load(),
        "windows": consent.windows(),
        "frontend": str(paths.frontend_dist() or ""),
    }
