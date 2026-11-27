from fastapi import APIRouter, Body

from app.services import licences, paths, settings

router = APIRouter(prefix="/api/settings", tags=["settings"])
SHOWN_ONLY = ("home", "licence_note")


def _shown(values: dict) -> dict:
    return {**values, "home": str(paths.home()), "licence_note": licences.note(values.get("licence") or licences.DEFAULT)}


@router.get("")
def get_settings() -> dict:
    return _shown(settings.get())


@router.put("")
def put_settings(body: dict = Body(...)) -> dict:
    return _shown(settings.update({k: v for k, v in body.items() if k not in SHOWN_ONLY}))
