from datetime import datetime, timedelta

import streamlit as st

import api_client as api
from widgets import KST, agenda, choose_idol

if st.session_state.get("role") != "manager":
    st.error("매니저만 접근할 수 있어요.")
    st.stop()

with st.container(key="cover"):
    st.caption("AFTER HOURS   /   MANAGER")
    st.header("일정 관리")
    st.write("등록한 일정은 팬 라운지에 바로 표시돼요.")
number = choose_idol("manager_idol")
left, right = st.columns([1.15, 1])
with left, st.container(key="registerbox"):
    st.subheader("새 일정")
    if "saved" in st.session_state:
        st.success(st.session_state.pop("saved"))
    with st.form(f"schedule_{number}"):
        title = st.text_input("일정 이름", placeholder="예: 퇴근길 라이브")
        kind = st.selectbox("일정 종류", ["라이브 방송", "온라인 팬미팅", "팬미팅", "신곡 공개", "기타"],
                            accept_new_options=True)
        a, b = st.columns(2)
        date = a.date_input("날짜", datetime.now(KST).date() + timedelta(days=1))
        time = b.time_input("시작 시각 (한국 시간)", value="20:00", step=60)
        if st.form_submit_button("일정 등록", type="primary", width="stretch"):
            if not title.strip() or not date or not time:
                st.warning("일정 이름과 날짜, 시각을 확인해 주세요.")
            else:
                stamp = datetime.combine(date, time).isoformat(timespec="minutes")
                try:
                    api.post("/manager/schedules", idol_number=number, title=title,
                             kind=kind, starts_at=stamp)
                except api.ApiError as exc:
                    st.error(str(exc))
                else:
                    st.session_state.saved = "일정을 등록했어요."
                    st.rerun()
with right, st.container(key="agenda"):
    agenda(number)
