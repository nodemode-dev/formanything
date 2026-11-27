from fastapi import APIRouter

from app.services import data_folder

router = APIRouter(prefix="/api/prefs", tags=["prefs"])


@router.get("/data")
def get_data() -> dict:
    return data_folder.usage()
