from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import Database, require_manager
from app.api.schemas import NewSchedule, Schedule
from app.services import schedule_service

router = APIRouter(
    prefix="/manager", tags=["매니저"], dependencies=[Depends(require_manager)],
    responses={401: {"description": "로그인 필요"}, 403: {"description": "매니저 권한 필요"}},
)


@router.post("/schedules", status_code=201, responses={
    404: {"description": "아이돌 없음"}, 409: {"description": "일정 중복"}
})
def register_schedule(data: NewSchedule, db: Database) -> Schedule:
    try:
        return schedule_service.register(db, data.model_dump())
    except schedule_service.UnknownIdol:
        raise HTTPException(404, "아이돌을 찾을 수 없습니다.")
    except schedule_service.DuplicateSchedule:
        raise HTTPException(409, "같은 시각에 이미 일정이 있습니다.")
