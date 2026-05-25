from fastapi import APIRouter

from app.schemas.text_schema import CheckResponse, CorrectResponse, TextRequest
from app.services.text_checker_service import check_text, correct_text


router = APIRouter(prefix="/api", tags=["text-checker"])


@router.post("/check", response_model=CheckResponse)
def check_text_route(payload: TextRequest) -> CheckResponse:
    return check_text(payload.text)


@router.post("/correct", response_model=CorrectResponse)
def correct_text_route(payload: TextRequest) -> CorrectResponse:
    return correct_text(payload.text)