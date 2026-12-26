from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

from app.services import paths, window_store

router = APIRouter(tags=["window"])


class StoreBody(BaseModel):
    entries: dict[str, str]
    page: str = Field(min_length=1, max_length=64)
    n: int = Field(ge=1)


@router.put(window_store.ROUTE)
async def keep(body: StoreBody) -> dict:
    if not paths.android():
        raise HTTPException(404, "Not Found")
    try:
        kept = await run_in_threadpool(window_store.write, paths.home(), body.entries, body.page, body.n)
    except window_store.TooLarge as err:
        raise HTTPException(413, str(err)) from err
    return {"kept": kept}
