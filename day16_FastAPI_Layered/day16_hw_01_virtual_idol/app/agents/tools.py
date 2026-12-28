from dataclasses import dataclass, field
import logging
import secrets
import sqlite3
from _thread import LockType
from threading import Lock

from langchain.tools import ToolRuntime, tool

from app.agents import photos
from app.db import chat_store

logger = logging.getLogger(__name__)


@dataclass
class ChatContext:
    db: sqlite3.Connection
    user: int
    idol: dict
    now: str
    message: str
    photo: str | None = None
    photo_status: str = ""
    lock: LockType = field(default_factory=Lock)

    @property
    def number(self):
        return self.idol["idol_number"]


@tool
def find_schedule(runtime: ToolRuntime[ChatContext], live_only: bool = False) -> str:
    """일정 질문에는 답하기 전에 반드시 호출한다. 다음 라이브 질문은 live_only=true."""
    ctx = runtime.context
    logger.info("find_schedule idol=%s live_only=%s", ctx.number, live_only)
    with ctx.lock:
        rows = chat_store.upcoming(ctx.db, ctx.number, ctx.now, live_only)
    return str(rows) if rows else "예정된 일정 없음"


@tool
def remember(content: str, runtime: ToolRuntime[ChatContext]) -> str:
    """팬이 새 근황이나 취향을 말하면 부탁이 없어도 답하기 전에 짧은 사실을 저장한다."""
    ctx = runtime.context
    logger.info("remember idol=%s", ctx.number)
    if not content.strip():
        return "저장할 내용 없음"
    with ctx.lock:
        chat_store.remember(ctx.db, ctx.user, ctx.number, content.strip())
    return "메모 저장 완료"


@tool
def send_photo(scene: str, runtime: ToolRuntime[ChatContext]) -> str:
    """팬이 직접 요청한 안전한 아이돌 사진만 한 장 만든다. 장면만 한국어로 전달한다."""
    ctx = runtime.context
    logger.info("send_photo idol=%s", ctx.number)
    with ctx.lock:
        if ctx.photo_status:
            return ctx.photo_status
        if any(word in ctx.message + scene for word in ("실존 인물", "노출", "나체", "알몸", "누드")):
            return "금지된 사진이라 거절할 것"
        filename = secrets.token_hex(24) + ".png"
        if not chat_store.reserve(ctx.db, ctx.user, ctx.now[:10], filename):
            ctx.photo_status = "오늘 사진 세 장을 모두 보냈어. 내일 다시 부탁해 줘."
            return ctx.photo_status
        try:
            photos.generate(ctx.idol, scene, filename)
        except Exception as exc:
            chat_store.release(ctx.db, filename)
            logger.warning("사진 생성 실패: %s", type(exc).__name__)
            ctx.photo_status = "지금은 사진을 못 만들었어. 잠시 후에 다시 부탁해 줘."
        else:
            ctx.photo = filename
            ctx.photo_status = "사진 생성 성공. 링크 없이 답할 것."
        return ctx.photo_status
