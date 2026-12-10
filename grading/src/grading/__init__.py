"""성적 처리: Pandas 전처리 → 출석·총점·순위·등급 계산 → SQLite(stat2030.db) 저장/조회."""

from __future__ import annotations

import math
import sqlite3
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_DIR / "data"
DB_PATH = PROJECT_DIR / "stat2030.db"
TABLE = "students"
REQUIRED = ["sid", "name", "dept", "mid", "fin", "absent", "hw"]
GRADE_ORDER = ["A", "B", "C", "F"]


def find_input(data_dir: Path = DATA_DIR) -> Path | None:
    """data/scr.csv → scr.xlsx → scr.xls 순서로 입력 파일을 찾는다."""
    for name in ("scr.csv", "scr.xlsx", "scr.xls"):
        p = data_dir / name
        if p.exists():
            return p
    return None


def load_scores(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path) if path.suffix.lower() == ".csv" else pd.read_excel(path)
    df.columns = [c.strip().lower() for c in df.columns]
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"입력 파일에 필요한 컬럼이 없습니다: {missing}")
    df["sid"] = df["sid"].astype(str).str.strip()
    df["name"] = df["name"].astype(str).str.strip()
    for c in ("mid", "fin", "absent", "hw"):
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    return df


def attendance_score(absent: float) -> int:
    if absent <= 1:
        return 10
    if absent <= 3:
        return 8
    if absent <= 5:
        return 6
    return 0


def assign_grades(df: pd.DataFrame) -> pd.DataFrame:
    """출석·총점·순위·등급 계산.

    - att: 결석 ≤1 → 10, 2~3 → 8, 4~5 → 6, ≥6 → 0
    - total = mid + fin + att + hw
    - rank: 총점 내림차순 1등부터 (동점은 같은 순위, method='min')
    - grade: 총점 순서상 상위 30% 이내 A, 70% 이내 B, 95% 이내 C, 나머지 F.
      인원 상한은 floor(n×비율)로 계산해 A ≤ 30%, A+B ≤ 70%를 넘지 않게 한다.
      동점자는 원본 파일에서 먼저 나온 학생을 우선한다(안정 정렬).
      예외: 출석점수 0점 또는 과제점수 0점이면 무조건 F.
    """
    out = df.copy()
    out["att"] = out["absent"].apply(attendance_score)
    out["total"] = out["mid"] + out["fin"] + out["att"] + out["hw"]
    out["rank"] = out["total"].rank(ascending=False, method="min").astype(int)

    n = len(out)
    cut_a, cut_b, cut_c = (math.floor(n * p) for p in (0.30, 0.70, 0.95))
    order = out.sort_values("total", ascending=False, kind="stable").index
    grades = pd.Series("F", index=out.index)
    for pos, idx in enumerate(order):
        grades[idx] = "A" if pos < cut_a else "B" if pos < cut_b else "C" if pos < cut_c else "F"
    forced_f = (out["att"] == 0) | (out["hw"] == 0)
    grades[forced_f] = "F"
    out["grade"] = grades
    return out[["sid", "name", "dept", "mid", "fin", "absent", "att", "hw", "total", "rank", "grade"]]


def grade_distribution(df: pd.DataFrame) -> pd.DataFrame:
    counts = df["grade"].value_counts().reindex(GRADE_ORDER, fill_value=0)
    return pd.DataFrame({"인원": counts, "비율(%)": (counts / max(len(df), 1) * 100).round(1)})


def save_db(df: pd.DataFrame, db_path: Path = DB_PATH) -> None:
    with sqlite3.connect(db_path) as con:
        df.to_sql(TABLE, con, if_exists="replace", index=False)


def ensure_db(db_path: Path = DB_PATH, data_dir: Path = DATA_DIR) -> int:
    """입력 파일이 있으면 계산해서 DB를 다시 만든다. 없으면 빈 테이블만 만든다. 저장된 행 수 반환."""
    src = find_input(data_dir)
    if src is not None:
        df = assign_grades(load_scores(src))
        save_db(df, db_path)
        return len(df)
    with sqlite3.connect(db_path) as con:
        con.execute(
            f"CREATE TABLE IF NOT EXISTS {TABLE} (sid TEXT, name TEXT, dept TEXT, mid REAL, fin REAL, absent REAL,"
            " att INTEGER, hw REAL, total REAL, rank INTEGER, grade TEXT)"
        )
    return 0


def load_db(db_path: Path = DB_PATH) -> pd.DataFrame:
    with sqlite3.connect(db_path) as con:
        return pd.read_sql(f"SELECT * FROM {TABLE}", con)


def lookup(sid: str = "", name: str = "", db_path: Path = DB_PATH) -> pd.DataFrame:
    """학번 또는 이름 하나만 입력해도 조회. 둘 다 주면 둘 다 일치해야 한다."""
    sid, name = sid.strip(), name.strip()
    if not sid and not name:
        return pd.DataFrame()
    conds, params = [], []
    if sid:
        conds.append("sid = ?"); params.append(sid)
    if name:
        conds.append("name = ?"); params.append(name)
    with sqlite3.connect(db_path) as con:
        return pd.read_sql(f"SELECT * FROM {TABLE} WHERE {' AND '.join(conds)}", con, params=params)
