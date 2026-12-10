"""몬티홀 게임 + 누적 통계: uv run streamlit run app.py --server.port 8500"""

import pandas as pd
import streamlit as st

import montyhall as mh

st.set_page_config(page_title="Monty Hall", page_icon="🚪", layout="wide")
ss = st.session_state
ss.setdefault("stats", mh.Stats())
ss.setdefault("round", mh.new_round())

st.title("🚪 몬티홀 문제 게임")
st.caption("문 하나를 고르면 사회자가 염소 문 하나를 엽니다. 선택을 유지할까요, 바꿀까요?")

game, dash = st.columns([3, 2])

with game:
    r: mh.Round = ss.round
    cols = st.columns(3)
    for d, col in zip(mh.DOORS, cols):
        with col:
            revealed = r.final is not None or d == r.opened
            face = r.prizes[d] if revealed else "🚪"
            tag = " (내 선택)" if d == (r.final if r.final is not None else r.pick) else ""
            st.markdown(f"<div style='font-size:72px;text-align:center'>{face}</div>"
                        f"<p style='text-align:center'><b>Door {d + 1}</b>{tag}</p>", unsafe_allow_html=True)
            if r.pick is None and st.button(f"Door {d + 1} 선택", key=f"pick{d}", use_container_width=True):
                mh.choose(r, d)
                st.rerun()

    if r.pick is not None and r.final is None:
        st.info(f"사회자가 Door {r.opened + 1}을 열었습니다: 🐐. 선택을 유지할까요, 바꿀까요?")
        a, b = st.columns(2)
        if a.button("✋ 유지 (Stay)", use_container_width=True):
            mh.decide(r, switch=False); ss.stats.record(r); st.rerun()
        if b.button("🔁 변경 (Switch)", use_container_width=True):
            mh.decide(r, switch=True); ss.stats.record(r); st.rerun()
    elif r.final is not None:
        (st.success if r.won else st.error)(
            f"{'🎉 자동차를 찾았습니다!' if r.won else '😢 염소입니다.'} ({'바꿈' if r.switched else '유지'})")
        if st.button("다음 게임 ▶", type="primary"):
            ss.round = mh.new_round(); st.rerun()

with dash:
    s: mh.Stats = ss.stats
    st.subheader("📊 누적 통계")
    m1, m2, m3 = st.columns(3)
    m1.metric("전체 플레이", s.total)
    m2.metric("유지 승률", f"{s.stay_rate:.1%}", f"{s.stay_wins}/{s.stay_games}", delta_color="off")
    m3.metric("변경 승률", f"{s.switch_rate:.1%}", f"{s.switch_wins}/{s.switch_games}", delta_color="off")
    st.caption("이론값: 유지 1/3 ≈ 33.3%, 변경 2/3 ≈ 66.7%")
    if s.history:
        df = pd.DataFrame(s.history).set_index("게임 수")
        df["이론(유지)"], df["이론(변경)"] = 1 / 3, 2 / 3
        st.line_chart(df)
    st.subheader("⚡ 자동 시뮬레이션")
    c1, c2, c3 = st.columns(3)
    for n, c in ((100, c1), (1000, c2)):
        if c.button(f"{n}번 자동 플레이", use_container_width=True):
            mh.simulate(s, n); st.rerun()
    if c3.button("통계 초기화", use_container_width=True):
        ss.stats = mh.Stats(); ss.round = mh.new_round(); st.rerun()
