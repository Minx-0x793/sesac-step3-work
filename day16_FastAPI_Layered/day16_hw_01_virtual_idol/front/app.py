import streamlit as st

import api_client as api

st.set_page_config(page_title="퇴근 전 라이브", page_icon="🎙️", layout="wide")
st.html("""
<style>
.stApp {background:color-mix(in srgb,var(--st-background-color,white) 95%,#28784d)}
[data-testid="stHeader"] {background:transparent}
[data-testid="stMainBlockContainer"] {max-width:1240px;padding-top:3.6rem}
[data-testid="stSidebar"] {background:color-mix(in srgb,var(--st-background-color,white) 89%,#28784d)}
.stApp h1,.stApp h2,.stApp h3 {letter-spacing:-.045em}
.st-key-cover {background:linear-gradient(120deg,#11372f,#225647);color:#fff;
 border-radius:21px;padding:20px 24px;overflow:hidden}
.st-key-cover h1,.st-key-cover h2,.st-key-cover h3,.st-key-cover p {color:#fff}
.st-key-cover [data-testid="stCaptionContainer"] p {color:#bce7ce;letter-spacing:.08em}
.st-key-thread,.st-key-loginbox,.st-key-registerbox,.st-key-agenda {
 background:var(--st-background-color);border:1px solid #71908355;border-radius:18px;padding:20px}
.st-key-thread [data-testid="stChatMessage"] {border-radius:16px}
.st-key-thread [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
 background:#65ac8526}
.stApp button[kind="primary"],.stApp button[kind="primaryFormSubmit"] {
 background:#17604d;border-color:#17604d;color:white}
.stApp button {border-radius:10px}
</style>
""")


def welcome():
    left, right = st.columns([1, 1], gap="large")
    with left, st.container(key="cover"):
        st.caption("AFTER HOURS   /   FAN CLUB")
        st.title("퇴근 전 라이브")
        st.write("오늘은 누구랑 얘기할까?")
        idols = api.get("/idols")
        if idols:
            featured = next((i for i in idols if i["idol_number"] == 4), idols[0])
            st.image(featured["image_url"], width=310)
            st.caption("오늘의 아이돌  ·  " + featured["name"])
    with right, st.container(key="loginbox"):
        st.subheader("팬 라운지")
        if "notice" in st.session_state:
            st.info(st.session_state.pop("notice"))
        login, signup = st.tabs(["로그인", "회원가입"])
        with login, st.form("login"):
            uid = st.text_input("아이디", key="login_id")
            pw = st.text_input("비밀번호", type="password", key="login_pw")
            if st.form_submit_button("로그인", type="primary", width="stretch"):
                token = api.post("/auth/login", login_id=uid, password=pw)
                st.session_state.token = token["access_token"]
                st.rerun()
        with signup, st.form("signup", clear_on_submit=True):
            name = st.text_input("닉네임", key="nickname")
            uid = st.text_input("가입 아이디", key="new_id")
            pw = st.text_input("가입 비밀번호", type="password", key="new_pw")
            if st.form_submit_button("팬으로 가입하기", type="primary", width="stretch"):
                api.post("/auth/signup", login_id=uid, password=pw, nickname=name)
                st.session_state.notice = "가입했어요. 새 계정으로 로그인해 주세요."
                st.rerun()


def run():
    if not st.session_state.get("token"):
        st.navigation([st.Page(welcome, title="로그인")], position="hidden").run()
        return
    me = api.get("/auth/me")
    st.session_state.role = me["role"]
    pages = [st.Page("fan.py", title="팬 라운지", icon=":material/forum:", default=True)]
    if me["role"] == "manager":
        pages.append(st.Page("manager.py", title="매니저", icon=":material/calendar_month:"))
    page = st.navigation(pages)
    with st.sidebar:
        st.caption("AFTER HOURS")
        st.subheader("퇴근 전 라이브")
        st.text(me["nickname"] + "  ·  " + ("매니저" if me["role"] == "manager" else "팬"))
        st.button("로그아웃", on_click=api.sign_out, width="stretch")
    page.run()


try:
    run()
except api.ApiError as exc:
    st.error(str(exc))
    if st.button("다시 불러오기"):
        st.rerun()
