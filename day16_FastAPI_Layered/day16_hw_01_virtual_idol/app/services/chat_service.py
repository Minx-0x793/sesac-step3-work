from datetime import datetime, timedelta, timezone
import logging
import re

from app.agents.idol_agent import messages_for
from app.agents.tools import ChatContext
from app.db import chat_store, idol_store, memory_store

logger = logging.getLogger(__name__)
KST = timezone(timedelta(hours=9))


class ChatUnavailable(Exception):
    pass


def history(db, user, number, base):
    if not idol_store.find_idol(db, number):
        return None
    rows = chat_store.history(db, user, number)
    return [{"message": row["message"], "reply": row["reply"],
             "photo_url": base + row["photo"] if row["photo"] else None} for row in rows]


def send(db, user, number, message, base, agent):
    idol = idol_store.find_idol(db, number)
    if not idol:
        return None
    if agent is None:
        raise ChatUnavailable("대화 모델을 시작하지 못했습니다. 서버 로그와 API 키 설정을 확인해 주세요.")
    now = datetime.now(KST).isoformat(timespec="minutes")[:16]
    ctx = ChatContext(db, user, idol, now, message)
    memories = memory_store.list_memories(db, user, number)
    recent = chat_store.history(db, user, number, limit=5)
    messages = messages_for(ctx, memories, recent)
    try:
        result = agent.invoke({"messages": messages}, context=ctx)
        reply = result["messages"][-1].text.strip()
        reply = re.sub(r"https?://\S+", "", reply).strip()
        if not reply:
            raise ValueError("빈 응답")
    except Exception as exc:
        logger.warning("채팅 모델 오류: %s", type(exc).__name__)
        if not ctx.photo_status:
            raise ChatUnavailable("대화 서버에 연결할 수 없어요. 잠시 후 다시 시도해 주세요.") from None
        reply = "사진 보냈어." if ctx.photo else ctx.photo_status
    chat_store.save(db, user, number, message, reply, ctx.photo)
    return {"reply": reply, "photo_url": base + ctx.photo if ctx.photo else None}
