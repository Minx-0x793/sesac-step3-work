import streamlit as st

import api_client as api
from widgets import agenda, choose_idol

number = choose_idol("fan_idol")
idol = api.get(f"/idols/{number}")
name = idol["name"]
with st.container(key="cover"):
    portrait, profile = st.columns([1, 4], vertical_alignment="center")
    portrait.image(idol["image_url"], width=145)
    with profile:
        st.caption("FAN LOUNGE   /   " + "  ·  ".join(idol["likes"]))
        st.header(name)
        st.write(idol["world"])

chat, info = st.columns([1.8, 1], gap="medium")
with chat, st.container(key="thread"):
    st.subheader(f"{name} · 대화")
    turns = api.get(f"/chats/{number}")
    with st.container(height=350, autoscroll=True, border=False):
        if not turns:
            st.info("첫 메시지를 보내 보세요. 다음 라이브 일정을 물어봐도 좋아요.")
        for turn in turns:
            with st.chat_message("user"):
                st.text(turn["message"])
            with st.chat_message("assistant", avatar=idol["image_url"]):
                st.text(turn["reply"])
                if turn["photo_url"]:
                    st.image(turn["photo_url"], width=260)
    message = st.chat_input(f"{name}에게 메시지 보내기", key=f"message_{number}")
    if message:
        if not message.strip():
            st.warning("메시지를 입력해 주세요.")
        else:
            st.text(message)
            with st.spinner("답변을 기다리고 있어요. 사진은 1~3분 정도 걸릴 수 있어요.", show_time=True):
                api.post(f"/chats/{number}", message=message)
            st.rerun()
    st.caption("사진은 모든 아이돌을 합쳐 하루에 세 장까지 받을 수 있어요.")

with info, st.container(key="agenda"):
    agenda(number)
    st.divider()
    st.subheader("나에 대한 메모")
    memories = api.get("/memories", idol_number=number)
    if not memories:
        st.caption("아직 남긴 메모가 없어요.")
    for memory in memories:
        text, action = st.columns([2, 1], vertical_alignment="center")
        text.text(memory["content"])
        mid = memory["memory_number"]
        if action.button("삭제", key=f"delete_{mid}"):
            api.request("DELETE", f"/memories/{mid}")
            st.rerun()
    with st.expander("프로필 더 보기"):
        st.write(idol["personality"])
        st.write("“" + idol["catchphrase"] + "”")
