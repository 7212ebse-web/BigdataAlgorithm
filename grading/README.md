# grading - 성적 처리 및 조회 시스템

CSV/엑셀 성적 파일을 Pandas로 계산해 SQLite(`stat2030.db`)에 저장하고, Streamlit으로 조회하는 시스템입니다.

## 실행

```bash
cd ~/prj/grading
uv venv --prompt grading .venv --python 3.12   # 가상환경 이름(프롬프트)을 grading으로
uv sync
cp .env.example .env && chmod 600 .env        # (선택) LLM 격려 메시지용 FACTCHAT_API_KEY 입력
uv run streamlit run app.py --server.address 0.0.0.0 --server.port 8501
# 브라우저: http://localhost:8501
```

`data/scr.csv`(또는 `scr.xlsx`, `scr.xls`)가 있으면 앱 시작 시 자동으로 계산해 DB를 만듭니다. 저장소의 `data/scr.csv`는 테스트용으로 만든 **가상의 샘플 40명**입니다. 실제 성적 파일로 바꿔 넣으세요.

## 계산 규칙

| 변수 | 규칙 |
|---|---|
| att | 결석 ≤1 → 10, 2~3 → 8, 4~5 → 6, ≥6 → 0 |
| total | mid + fin + att + hw (100점 만점) |
| rank | 총점 높은 순 1등부터 (동점은 같은 순위) |
| grade | 총점 순서 상위 30% 이내 A, 70% 이내 B, 95% 이내 C, 나머지 F. 출석 0점 또는 과제 0점이면 무조건 F |

인원 상한은 내림(floor)으로 계산해 A ≤ 30%, A+B ≤ 70%를 넘지 않게 했습니다. 동점자는 파일에서 먼저 나온 학생을 우선합니다. 예외 F 학생이 있으면 F 비율은 5%를 넘을 수 있습니다.

## 화면

- 초기: 등급별 분포 막대그래프(인원·비율 표시), 총점 히스토그램, 학번·이름 입력창
- 조회: 학번 **또는** 이름만 입력해도 조회. 결과는 한 줄 표, 등급별 격려 메시지 출력
- [조회 완료]: 결과와 입력칸 초기화
- 격려 메시지: `.env`에 `FACTCHAT_API_KEY`가 있으면 gpt-6-luna가 매번 다르게 작성, 없으면 기본 문구

## SQLite 내용 보기

```bash
sqlite3 stat2030.db ".headers on" ".mode column" "SELECT * FROM students ORDER BY rank LIMIT 10;"
# 또는
uv run python -c "import sqlite3,pandas as pd; print(pd.read_sql('SELECT * FROM students', sqlite3.connect('stat2030.db')))"
```

VS Code에서는 SQLite Viewer 확장으로 `stat2030.db`를 열어도 됩니다.

## 테스트

```bash
uv run pytest -q
```
