import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api import auth, chats, idols, manager, memories, schedules
from app.services.auth_service import initialize_members
from app.core.config import DATA_DIR, PHOTO_DIR
from app.db import chat_store
from app.db.init_db import initialize_db

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_db()
    initialize_members()
    chat_store.initialize()
    PHOTO_DIR.mkdir(exist_ok=True)
    yield


app = FastAPI(title="버추얼 아이돌 챗봇", lifespan=lifespan)
app.include_router(chats.router)
app.include_router(idols.router)
app.include_router(schedules.router)
app.include_router(auth.router)
app.include_router(manager.router)
app.include_router(memories.router)
app.mount("/photos", StaticFiles(directory=PHOTO_DIR, check_dir=False), name="photos")
app.mount("/profiles", StaticFiles(directory=DATA_DIR / "profiles"), name="profiles")


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # 검증 오류에 입력한 비밀번호 등이 포함되지 않도록 입력값을 제외한다.
    details = [{k: e[k] for k in ("loc", "msg", "type")} for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": details})
