import os

import httpx
import streamlit as st

BASE = os.getenv("IDOL_API_URL", "http://127.0.0.1:8000").rstrip("/")


class ApiError(Exception):
    pass


def sign_out():
    st.session_state.clear()


def request(method, path, *, data=None, params=None):
    headers = {}
    token = st.session_state.get("token")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    timeout = 420 if method == "POST" and path.startswith("/chats/") else 15
    try:
        response = httpx.request(method, BASE + path, json=data, params=params,
                                 headers=headers, timeout=timeout, trust_env=False)
    except httpx.TimeoutException:
        raise ApiError("응답이 늦어지고 있어요. 다시 보내기 전에 대화 기록을 확인해 주세요.") from None
    except httpx.HTTPError:
        raise ApiError("API 서버에 연결하지 못했어요. 서버가 실행 중인지 확인해 주세요.") from None
    if response.status_code == 401 and token:
        sign_out()
        st.session_state.notice = "로그인이 만료됐어요. 다시 로그인해 주세요."
        st.rerun()
    if response.is_error:
        try:
            detail = response.json().get("detail")
        except (ValueError, AttributeError):
            detail = None
        if not isinstance(detail, str):
            detail = "입력한 값을 확인해 주세요." if response.status_code == 422 else "요청을 처리하지 못했어요."
        raise ApiError(detail)
    return None if response.status_code == 204 else response.json()


def get(path, **params):
    return request("GET", path, params=params)


def post(path, **data):
    return request("POST", path, data=data)
