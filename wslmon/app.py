"""WSL 리소스 모니터 대시보드: uv run streamlit run app.py"""

from __future__ import annotations

import time

import pandas as pd
import streamlit as st

import llm_client
import monitor

GB = 1024**3

st.set_page_config(page_title="wslmon", page_icon="🖥️", layout="wide")
st.title("🖥️ WSL 리소스 모니터")

with st.sidebar:
    st.header("갱신 설정")
    auto = st.toggle("자동 갱신", value=False)
    interval = st.slider("갱신 주기(초)", 2, 30, 5)
    top_n = st.slider("상위 프로세스 수", 5, 30, 10)
    disk_path = st.text_input("디스크 경로", "/")
    st.button("🔄 지금 새로고침")

snap = monitor.collect(disk_path=disk_path, top_n=top_n)
level = monitor.load_level(snap)
st.caption(f"호스트 {snap.hostname} · 커널 {snap.kernel} · WSL 여부 {snap.is_wsl} · "
           f"수집 {time.strftime('%H:%M:%S', time.localtime(snap.timestamp))} · 부하 상태 **{level}**")

c1, c2, c3, c4 = st.columns(4)
c1.metric("CPU", f"{snap.cpu_percent:.1f}%", f"{snap.cpu_count} cores")
c2.metric("메모리", f"{snap.mem_percent:.0f}%", f"{snap.mem_used/GB:.1f}/{snap.mem_total/GB:.1f} GB", delta_color="off")
c3.metric("스왑", f"{snap.swap_percent:.0f}%", f"{snap.swap_used/GB:.1f}/{snap.swap_total/GB:.1f} GB", delta_color="off")
c4.metric("디스크", f"{snap.disk_percent:.0f}%", f"여유 {snap.disk_free/GB:.1f} GB", delta_color="off")

left, right = st.columns(2)
with left:
    st.subheader("코어별 CPU 사용률")
    st.bar_chart(pd.DataFrame({"사용률(%)": snap.per_cpu}, index=[f"cpu{i}" for i in range(len(snap.per_cpu))]))
with right:
    st.subheader("메모리 구성")
    st.bar_chart(pd.DataFrame({"GB": [snap.mem_used/GB, snap.mem_available/GB, snap.swap_used/GB]},
                              index=["사용", "가용", "스왑 사용"]))

st.subheader("리소스 점유 상위 프로세스")
st.dataframe(pd.DataFrame(snap.top_processes), use_container_width=True, hide_index=True)

st.subheader("🤖 LLM 부하 진단")
st.code(monitor.summarize(snap), language="text")
if st.button("진단 요청"):
    with st.spinner("gpt-6-luna에 요청 중..."):
        result = llm_client.diagnose(monitor.summarize(snap))
    (st.success if result.ok else st.warning)(result.text)

if auto:
    time.sleep(interval)
    st.rerun()
