from datetime import datetime, timedelta, timezone

import streamlit as st

import api_client as api

KST = timezone(timedelta(hours=9))


def choose_idol(key):
    idols = api.get("/idols")
    if not idols:
        st.info("등록된 아이돌이 없어요.")
        st.stop()
    names = {row["idol_number"]: row["name"] for row in idols}
    numbers = list(names)
    return st.selectbox("아이돌 선택", numbers, index=numbers.index(4) if 4 in names else 0,
                        format_func=names.get, key=key)


def agenda(number):
    rows = api.get("/schedules", idol_number=number)
    now = datetime.now(KST).strftime("%Y-%m-%dT%H:%M")
    upcoming = [row for row in rows if row["starts_at"] >= now]
    st.subheader("다가오는 일정")
    if not upcoming:
        st.caption("예정된 일정이 없어요.")
    for row in upcoming:
        show_schedule(row)
    if len(rows) > len(upcoming):
        with st.expander("지난 일정"):
            for row in reversed(rows[:len(rows) - len(upcoming)]):
                show_schedule(row)


def show_schedule(row):
    when = datetime.fromisoformat(row["starts_at"])
    st.caption(when.strftime("%Y-%m-%d   %H:%M") + "  ·  " + row["kind"])
    st.text(row["title"])
