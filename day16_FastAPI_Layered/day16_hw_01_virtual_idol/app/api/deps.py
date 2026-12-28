from contextlib import closing
from sqlite3 import Connection
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.services import auth_service

from app.db.connection import open_connection


def get_db():
    with closing(open_connection()) as db:
        yield db


Database = Annotated[Connection, Depends(get_db)]
bearer = HTTPBearer(auto_error=False)


def get_user(db: Database, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]):
    user = auth_service.current_user(db, credentials.credentials) if credentials else None
    if not user:
        raise HTTPException(401, "다시 로그인해 주세요.", headers={"WWW-Authenticate": "Bearer"})
    return user


CurrentUser = Annotated[dict, Depends(get_user)]


def require_manager(user: CurrentUser):
    if user["role"] != "manager":
        raise HTTPException(403, "매니저만 등록할 수 있습니다.")
