from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Request

from app.api.deps import Database
from app.api.schemas import IdolProfile, IdolSummary
from app.services import idol_service

router = APIRouter(prefix="/idols", tags=["아이돌"])


@router.get("", summary="아이돌 목록 보기")
def list_idols(request: Request, db: Database) -> list[IdolSummary]:
    return idol_service.list_idols(db, str(request.url_for("profiles", path="")))


@router.get("/{idol_number}", summary="프로필과 사진 주소 보기",
            responses={404: {"description": "해당 아이돌이 없음"}})
def get_idol(idol_number: Annotated[int, Path(gt=0, le=2**63-1)],
             request: Request, db: Database) -> IdolProfile:
    profile = idol_service.get_idol(db, idol_number, str(request.url_for("profiles", path="")))
    if profile is None:
        raise HTTPException(404, "아이돌을 찾을 수 없습니다.")
    return profile
