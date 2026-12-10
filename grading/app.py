"""성적 조회 시스템: uv run streamlit run app.py --server.port 8501"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))
import grading as gr  # noqa: E402
from grading.encourage import create_encouragement  # noqa: E402

st.set_page_config(page_title="성적 조회 시스템", page_icon="🎓", layout="wide")
plt.rcParams["font.family"] = ["NanumGothic", "Noto Sans CJK KR", "Malgun Gothic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


@st.cache_data
def prepare() -> int:
    return gr.ensure_db()


rows = prepare()
df = gr.load_db()
ss = st.session_state
ss.setdefault("result", None)
ss.setdefault("form_id", 0)

st.title("🎓 STAT2030 성적 조회 시스템")
if rows == 0:
    st.warning("data/scr.csv(또는 scr.xlsx/scr.xls)가 없어 DB에 학생 데이터가 없습니다. 파일을 넣고 앱을 다시 실행하세요.")

# ① 초기 대시보드
c1, c2 = st.columns(2)
with c1:
    st.subheader("등급별 분포")
    dist = gr.grade_distribution(df)
    fig, ax = plt.subplots(figsize=(5, 3.2))
    bars = ax.bar(dist.index, dist["인원"], color=["#2563eb", "#22c55e", "#f59e0b", "#ef4444"])
    for b, (cnt, pct) in zip(bars, dist.itertuples(index=False)):
        ax.annotate(f"{cnt}명 ({pct}%)", (b.get_x() + b.get_width() / 2, b.get_height()), ha="center", va="bottom", fontsize=9)
    ax.set_ylabel("Students")
    ax.margins(y=0.2)
    st.pyplot(fig)
    st.dataframe(dist.T, use_container_width=True)
with c2:
    st.subheader("총점 히스토그램")
    fig, ax = plt.subplots(figsize=(5, 3.2))
    ax.hist(df["total"], bins=10, range=(0, 100), color="#6366f1", edgecolor="white")
    ax.set_xlabel("Total"); ax.set_ylabel("Students")
    st.pyplot(fig)

# ② 개별 성적 조회 (학번 또는 이름 하나만 입력해도 조회)
st.subheader("🔍 개별 성적 조회")
with st.form(key=f"lookup{ss.form_id}"):
    a, b = st.columns(2)
    sid = a.text_input("학번")
    name = b.text_input("이름")
    if st.form_submit_button("조회"):
        found = gr.lookup(sid, name)
        ss.result = found if not found.empty else "notfound"

if isinstance(ss.result, str):
    st.error("일치하는 학생이 없습니다. 학번이나 이름을 확인하세요.")
elif ss.result is not None:
    for _, row in ss.result.iterrows():
        view = row[["sid", "name", "mid", "fin", "att", "hw", "total", "rank", "grade"]].to_frame().T
        view.columns = ["학번", "이름", "중간", "기말", "출석", "과제", "총점", "순위", "등급"]
        st.dataframe(view, hide_index=True, use_container_width=True)   # 한 줄 표 형식
        msg, src = create_encouragement(row["grade"])
        st.info(f"💬 {msg}" + (" (LLM)" if src == "llm" else ""))

if ss.result is not None and st.button("조회 완료"):
    ss.result = None
    ss.form_id += 1          # 폼 key를 바꿔 입력칸 초기화
    st.rerun()
