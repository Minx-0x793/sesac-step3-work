import hashlib
import secrets
from contextlib import closing

from app.db import user_store
from app.db.connection import open_connection


def password_hash(password, salt):
    value = hashlib.scrypt(password.encode(), salt=salt, n=32768, r=8, p=3, maxmem=67108864)
    return salt.hex() + "$" + value.hex()


def initialize_members():
    with closing(open_connection()) as db:
        user_store.initialize(db)
        if not user_store.find(db, "manager"):
            # 로컬 실습용 계정
            signup(db, "manager", "manager1234", "매니저", role="manager")


def signup(db, login_id, password, nickname, *, role="fan"):
    saved = password_hash(password, secrets.token_bytes(16))
    return user_store.insert(db, login_id, saved, nickname, role)


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def login(db, login_id, password):
    user = user_store.find(db, login_id)
    if not user:
        return None
    saved = user["password_hash"]
    salt = bytes.fromhex(saved.split("$")[0])
    if not secrets.compare_digest(saved, password_hash(password, salt)):
        return None
    token = secrets.token_urlsafe(32)
    user_store.save_session(db, digest(token), user["user_number"])
    return token


def current_user(db, token):
    return user_store.session_user(db, digest(token))
