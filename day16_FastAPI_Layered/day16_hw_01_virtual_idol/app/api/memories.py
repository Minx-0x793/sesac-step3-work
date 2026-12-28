from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query

from app.api.deps import CurrentUser, Database
from app.api.schemas import Memory
from app.services import memory_service

router = APIRouter(prefix="/memories", tags=["메모"], responses={401: {"description": "로그인 필요"}})


@router.get("")
def list_mine(db: Database, user: CurrentUser,
              idol_number: Annotated[int | None, Query(gt=0, le=2**63-1)] = None) -> list[Memory]:
    return memory_service.list_mine(db, user, idol_number)


@router.delete("/{memory_number}", status_code=204, responses={404: {"description": "메모 없음"}})
def delete_mine(memory_number: Annotated[int, Path(gt=0, le=2**63-1)],
                db: Database, user: CurrentUser):
    if not memory_service.delete_mine(db, user, memory_number):
        raise HTTPException(404, "메모를 찾을 수 없습니다.")
