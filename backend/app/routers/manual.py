from fastapi import APIRouter

from app.services import manual

router = APIRouter(prefix="/api/manual", tags=["manual"])


@router.get("")
def get_manual() -> dict:
    return manual.read()
