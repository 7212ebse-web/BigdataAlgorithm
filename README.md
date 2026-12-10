# BigdataAlgorithm - 빅데이터 알고리즘 실습

수업 실습 자료(`20262BD-mini-v01`, `20262BD-mini-hermes-vibe`)에 나온 바이브코딩 과제를 따라 만든 결과물입니다. 모든 프로젝트는 `uv` + Python 3.12 기준이며, 각 폴더를 `~/prj/` 아래에 두고 실행하면 됩니다.

| 폴더 | 실습 | 내용 | 실행 |
|---|---|---|---|
| [`setup/`](setup) | 환경 준비 · 1주차 과제 | WSL 개발 환경 자동 설정 스크립트, GitHub 백업·복원 정리 | `bash setup/setup_wsl_env.sh` |
| [`site01/`](site01) | 바이브코딩 1: 홈페이지 | 로컬 AI 대여 기업 소개 페이지 (HTML + style.css) | `uv run python main.py` |
| [`tetris/`](tetris) | 바이브코딩 2: 게임 | SPA 웹 테트리스 + Python 로컬 서버 | `uv run tetris --port 8000` |
| [`montyhall/`](montyhall) | 바이브코딩 2: 게임 | 몬티홀 문제 게임 + 누적 확률 통계 | `uv run streamlit run app.py --server.port 8500` |
| [`wslmon/`](wslmon) | Hermes 실습 | WSL 리소스 모니터 + LLM(gpt-6-luna) 부하 진단 | `uv run streamlit run app.py` |
| [`grading/`](grading) | 바이브코딩 3: 도구 호출 · 성적 처리 및 SQLite | 등급 계산 → stat2030.db → 조회 시스템 | `uv run streamlit run app.py` |
| [`prompts/`](prompts) | 프롬프트 | Hermes에 넣은 프롬프트 모음 | - |

## 공통 실행 순서

```bash
cd ~/prj/<프로젝트>
uv sync                 # pyproject.toml 기준으로 .venv와 패키지 설치
uv run pytest -q        # 테스트 (wslmon, montyhall, grading)
```

각 프로젝트에는 `.python-version`(3.12), `pyproject.toml`, `.gitignore`, 테스트가 들어 있습니다. `uv.lock`은 tetris만 포함되어 있고(의존성 없음), 나머지는 처음 `uv sync`를 실행할 때 만들어지므로 생성된 `uv.lock`을 커밋하면 이후 `uv sync --locked`로 같은 환경을 복원할 수 있습니다.

LLM을 쓰는 프로젝트(wslmon, grading)는 `.env.example`을 `.env`로 복사한 뒤 `FACTCHAT_API_KEY`를 넣으세요. `.env`는 `.gitignore`로 제외되어 GitHub에 올라가지 않습니다.

## 검증 결과

| 프로젝트 | 검증 | 결과 |
|---|---|---|
| tetris | `node tests/core_test.js` (충돌·회전·라인 클리어·상태 전환 9개 점검), 서버 HTTP 200, 헤드리스 브라우저 플레이 | 통과, 콘솔 오류 없음 |
| site01 | 데스크톱(1200px)·모바일(390px) 렌더링 | 정상, 콘솔 오류 없음 |
| wslmon | pytest 7개 (수집, payload, 키 없음·401·403·네트워크 오류 모킹) | 통과 |
| montyhall | pytest 3개 (사회자 규칙, 20,000판 시뮬레이션: 유지 ≈ 1/3, 변경 ≈ 2/3) | 통과 |
| grading | pytest 13개 (출석 점수, 등급 비율 상한, 예외 F, DB 저장·조회, 격려 메시지) | 통과 |

Streamlit 화면 테스트(`streamlit.testing`)는 각 테스트 파일에 들어 있으며, `uv sync`로 streamlit을 설치한 환경에서 함께 실행됩니다. 실제 API 키로 LLM을 호출하는 부분은 키를 넣은 뒤 직접 확인해야 합니다.

## 화면

| tetris | site01 |
|---|---|
| ![tetris](docs/screenshots/tetris.jpg) | ![site01](docs/screenshots/site01.jpg) |
