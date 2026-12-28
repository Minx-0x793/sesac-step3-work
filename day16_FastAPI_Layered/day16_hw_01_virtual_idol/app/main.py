import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import idols, schedules
from app.core.config import DATA_DIR
from app.db.init_db import initialize_db

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_db()
    yield


app = FastAPI(title="버추얼 아이돌 챗봇", lifespan=lifespan)
app.include_router(idols.router)
app.include_router(schedules.router)
app.mount("/profiles", StaticFiles(directory=DATA_DIR / "profiles"), name="profiles")
