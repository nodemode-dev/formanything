from fastapi import APIRouter

from app.services import data_folder, settings

router = APIRouter(prefix="/api/prefs", tags=["prefs"])


@router.get("/choices")
def get_choices() -> dict:
    return settings.choices()


@router.get("/data")
def get_data() -> dict:
    return data_folder.usage()
