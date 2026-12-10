import sys
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import grading as gr  # noqa: E402
from grading.encourage import create_encouragement  # noqa: E402


def make_df(n=20):
    return pd.DataFrame({
        "sid": [f"2026{i:04d}" for i in range(n)], "name": [f"학생{i}" for i in range(n)], "dept": "통계",
        "mid": [40 - i for i in range(n)], "fin": [40 - i for i in range(n)], "absent": 0, "hw": 10,
    })


@pytest.mark.parametrize("absent,att", [(0, 10), (1, 10), (2, 8), (3, 8), (4, 6), (5, 6), (6, 0), (9, 0)])
def test_attendance(absent, att):
    assert gr.attendance_score(absent) == att


def test_total_rank_and_ratio_caps():
    out = gr.assign_grades(make_df(20))
    assert out.loc[0, "total"] == 100 and out.loc[0, "rank"] == 1
    counts = out["grade"].value_counts()
    assert counts["A"] == 6 and counts["B"] == 8 and counts["C"] == 5 and counts["F"] == 1
    assert counts["A"] / 20 <= 0.30 and (counts["A"] + counts["B"]) / 20 <= 0.70


def test_forced_f_for_zero_att_or_hw():
    df = make_df(10)
    df.loc[0, "absent"] = 7     # 1등이지만 출석 0점
    df.loc[1, "hw"] = 0         # 과제 0점
    out = gr.assign_grades(df)
    assert out.loc[0, "grade"] == "F" and out.loc[1, "grade"] == "F"


def test_db_roundtrip_and_lookup(tmp_path):
    data = tmp_path / "data"; data.mkdir()
    make_df(10).to_csv(data / "scr.csv", index=False)
    db = tmp_path / "stat2030.db"
    assert gr.ensure_db(db, data) == 10
    assert len(gr.load_db(db)) == 10
    assert gr.lookup(sid="20260003", db_path=db).iloc[0]["name"] == "학생3"
    assert gr.lookup(name="학생3", db_path=db).iloc[0]["sid"] == "20260003"
    assert gr.lookup("20260003", "학생4", db_path=db).empty
    assert gr.lookup(db_path=db).empty


def test_sample_data_file_processes():
    out = gr.assign_grades(gr.load_scores(ROOT / "data" / "scr.csv"))
    assert set(out["grade"]) <= {"A", "B", "C", "F"}
    assert out["total"].between(0, 100).all()


def test_encouragement_llm_and_fallback(monkeypatch):
    monkeypatch.delenv("FACTCHAT_API_KEY", raising=False)
    monkeypatch.setattr("grading.encourage.load_dotenv", lambda: None)
    msg, src = create_encouragement("A")
    assert src == "fallback" and msg
    fake = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(
        create=lambda **kw: SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="멋져요!"))]))))
    assert create_encouragement("B", client=fake) == ("멋져요!", "llm")


def test_streamlit_app_flow():
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    assert not at.exception
