from typing import Annotated

from fastapi import APIRouter, Query

from app.api.deps import Database
from app.api.schemas import Schedule
from app.services import schedule_service

router = APIRouter(prefix="/schedules", tags=["일정"])


@router.get("", summary="일정 목록 보기")
def list_schedules(
    db: Database,
    idol_number: Annotated[int | None, Query(gt=0, le=2**63-1)] = None,
    month: Annotated[str | None, Query(pattern=r"^[0-9]{4}-(0[1-9]|1[0-2])$")] = None,
) -> list[Schedule]:
    return schedule_service.list_schedules(db, idol_number, month)
