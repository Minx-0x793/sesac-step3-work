from fastapi import APIRouter, HTTPException

from app.api.deps import CurrentUser, Database
from app.api.schemas import Credentials, Member, Signup, Token
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["회원"])


@router.post("/signup", status_code=201, responses={409: {"description": "중복 아이디"}})
def signup(data: Signup, db: Database) -> Member:
    if not auth_service.signup(db, data.login_id, data.password.get_secret_value(), data.nickname):
        raise HTTPException(409, "이미 사용 중인 아이디입니다.")
    return Member(nickname=data.nickname, role="fan")


@router.post("/login", responses={401: {"description": "로그인 실패"}})
def login(data: Credentials, db: Database) -> Token:
    token = auth_service.login(db, data.login_id, data.password.get_secret_value())
    if not token:
        raise HTTPException(401, "아이디 또는 비밀번호가 틀렸습니다.")
    return Token(access_token=token)


@router.get("/me", responses={401: {"description": "로그인 필요"}})
def me(user: CurrentUser) -> Member:
    return Member.model_validate(user)
