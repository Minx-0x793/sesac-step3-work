from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Request
from pydantic import BaseModel

from app.api.deps import CurrentUser, Database
from app.api.schemas import Text
from app.core.deps import AgentDep
from app.services import chat_service

router = APIRouter(prefix="/chats", tags=["대화"], responses={
    401: {"description": "로그인 필요"}, 404: {"description": "해당 아이돌이 없음"}
})
IdolNumber = Annotated[int, Path(gt=0, le=2**63-1)]


class Message(BaseModel):
    message: Text


class Reply(BaseModel):
    reply: str
    photo_url: str | None


class Turn(Reply):
    message: str


@router.post("/{idol_number}", summary="메시지 보내기")
def send(idol_number: IdolNumber, data: Message, request: Request,
         db: Database, user: CurrentUser, agent: AgentDep) -> Reply:
    try:
        result = chat_service.send(db, user["user_number"], idol_number, data.message,
                                   str(request.url_for("photos", path="")), agent)
    except chat_service.ChatUnavailable as exc:
        raise HTTPException(503, str(exc)) from None
    if result is None:
        raise HTTPException(404, "아이돌을 찾을 수 없습니다.")
    return result


@router.get("/{idol_number}", summary="이전 대화와 사진 보기")
def history(idol_number: IdolNumber, request: Request, db: Database, user: CurrentUser) -> list[Turn]:
    rows = chat_service.history(db, user["user_number"], idol_number,
                                str(request.url_for("photos", path="")))
    if rows is None:
        raise HTTPException(404, "아이돌을 찾을 수 없습니다.")
    return rows
