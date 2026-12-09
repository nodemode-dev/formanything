from fastapi import APIRouter, Request

from app.op_routes import body_of
from app.services import consent, window_key
from app.services.errors import OpError, answer

router = APIRouter(prefix="/api/consent", tags=["consent"])


@router.get("/pending")
def pending(request: Request):
    window_key.require(request)
    return consent.pending()


@router.post("/answer")
async def answered(request: Request):
    try:
        body = await body_of(request)
        return consent.answer(body.get("id"), body.get("answer"))
    except OpError as err:
        return answer(err)
