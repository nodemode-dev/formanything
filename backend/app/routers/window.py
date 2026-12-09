from fastapi import APIRouter, HTTPException

from app.services import window_key

router = APIRouter(prefix="/api/window", tags=["window"])


@router.post("/key")
def claim_window_key() -> dict:
    if window_key.stdout_mode():
        raise HTTPException(404, "Not Found")
    key = window_key.claim()
    if key is None:
        raise HTTPException(409, "FormAnything gave its window key to another window in this run; use that window, or restart FormAnything to open it here")
    return {"key": key, "header": window_key.HEADER, "hold": window_key.HOLD}


@router.post("/beat")
def beat() -> dict:
    window_key.touch()
    return {"ok": True, "hold": window_key.HOLD}


@router.get("")
def window_state() -> dict:
    return {
        "packaged": window_key.stdout_mode(),
        "claimed": window_key.STATE["claimed"],
        "secondClaim": window_key.STATE["secondClaim"],
        "present": window_key.present(),
        "live": window_key.STATE["live"],
        "holders": window_key.STATE["holders"],
        "hold": window_key.HOLD,
        "grace": window_key.GRACE,
        "header": window_key.HEADER,
        "open": list(window_key.OPEN),
    }
