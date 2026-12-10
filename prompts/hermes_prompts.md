# Hermes 프롬프트 모음

실습에서 LLM으로 다듬어 Hermes CLI에 넣은 프롬프트입니다. 경로는 수업 환경(`/home/kilroy/prj`) 기준이라 본인 계정 경로로 바꿔 쓰면 됩니다.

## 1. tetris (SPA 웹 테트리스)

```
/home/kilroy/prj 아래에 uv를 사용해 Python 3.12 기반 tetris 프로젝트를 만들고,
SPA(Single Page Application) 방식의 웹 테트리스 게임을 구현해줘.
### 1. 프로젝트 및 Python 3.12 환경 구성
- uv로 tetris 프로젝트를 생성하고 Python 3.12 환경 및 .venv를 구성
- uv run 기준으로 로컬 서버가 바로 구동되도록 구성하고 실행 명령을 안내
### 2. SPA 웹 테트리스 요구사항
- 상태 머신(시작 화면, 플레이 중, 일시정지, 게임 오버)으로 새로고침 없이 화면 전환
- 10x20 보드, 7가지 테트로미노(I,O,T,S,Z,J,L), 회전 및 벽/바닥/블록 충돌 판정
- 조작: 좌/우(방향키, A/D), 회전(위, W/X), 소프트 드롭(아래, S), 하드 드롭(Space), 일시정지(P, Esc)
- 라인 클리어 점수, 레벨별 낙하 속도 증가, Next 미리보기, 점수/레벨/라인 표시, 즉시 재시작
- requestAnimationFrame 게임 루프와 반응형 레이아웃
### 3. 작업 및 검증 절차
- 디렉터리 구조와 파일 역할 설명, 상태 전환·충돌·라인 클리어 로직 자체 점검
- uv run 기반 서버 실행 방법과 로컬 접속 테스트 결과 보고
```

## 2. site01 (기업 소개 웹페이지)

```
클라우드 전문가로서 일반 IT 관계자나 학생들을 대상으로 로컬 AI를 대여해주는 기업용 웹페이지를 제작해줘.
대상은 사이트 방문자, 분위기는 깔끔하고 단정한,
섹션은 로고, 회사 소개, 시스템 소개, 구축 안내, 사용법, 계정 신청, 질의 응답, 오시는 길.
연락처: kilroy@nowhere.org, 서울특별시 종로구 사직로 161, 123-4567
HTML 한 파일로 만들고, 디자인 가이드에 맞춰 css는 style.css로 분리해줘.
개선: 여백을 넉넉하게, 파란색 포인트 색, 제목을 더 크게, 휴대폰에서도 잘 보이게, 맨 위에 메뉴 추가.
```

## 3. wslmon (WSL 리소스 모니터)

```
WSL 내부에서 현재 WSL이 사용 중인 시스템 리소스(CPU, 메모리, 스왑, 디스크, 상위 프로세스 등)를
수집하고 보여주는 Streamlit 웹 대시보드 애플리케이션을 만들어줘.
1. /home/kilroy/prj 아래 uv로 wslmon 프로젝트 생성, Python 3.12, 패키지는 uv add
2. uv run streamlit run app.py로 실행. CPU/메모리/스왑/디스크/상위 프로세스 표, 수동·자동 갱신
   리소스 지표로 부하 상태를 진단하는 외부 LLM 연동 버튼. 수집·LLM 로직은 UI와 별도 모듈로 분리
3. OpenAI Python SDK, base_url=https://factchat-cloud.mindlogic.ai/v1/gateway, model=gpt-6-luna
   API 키는 load_dotenv() 후 os.getenv("FACTCHAT_API_KEY")로만 읽기. .env.example, .gitignore 생성
4. 보안: .env는 절대 읽거나 출력하거나 생성·수정하지 말 것. 키를 추측하거나 하드코딩하지 말 것
5. 테스트: FACTCHAT_API_KEY="dummy-key" 주입 또는 API 호출 모킹으로
   수집 함수·대시보드 구조, payload(base_url, model), 401/403·네트워크 오류 처리를 검증
```

## 4. montyhall (몬티홀 게임)

```
# 역할
너는 인터랙티브 웹 애플리케이션과 확률 시뮬레이션 구현에 능숙한 풀스택 웹 개발자야.
# 프로젝트 환경 및 조건
- WSL2 우분투, 경로 /home/kilroy/prj/montyhall, uv로 초기화 및 의존성 관리
# 목표
몬티홀 문제를 게임처럼 플레이하고 누적 통계(확률 변화)를 실시간으로 확인하는 웹 앱.
3개의 문과 보상(자동차, 염소)을 시각적으로 표현.
# 필수 기능
1. 문 선택 → 사회자가 염소 문 하나 공개 → 유지(Stay)/변경(Switch) → 결과 공개
2. 전체 횟수, 유지 승률, 변경 승률 누적 집계와 그래프 (이론: 변경 시 약 66.7%)
3. 100번 / 1000번 자동 플레이
```

## 5. grading (성적 처리 + SQLite + 조회)

```
# 역할
너는 Pandas 데이터 분석, SQLite 연동, Streamlit 대시보드 구축에 능숙한 파이썬 풀스택 엔지니어야.
# 환경: WSL2, /home/kilroy/prj/grading, 데이터 data/scr.csv, uv, Streamlit, SQLite(stat2030.db), Pandas
# 요구사항
- 컬럼: sid, name, dept, mid(40), fin(40), absent, hw(10)
- att: 결석 ≤1 → 10, 2~3 → 8, 4~5 → 6, ≥6 → 0 / total = mid+fin+att+hw / rank: 총점 1등부터
- grade: 상위 30% A, 70% B, 95% C, 나머지 F. 출석 0점 또는 과제 0점이면 무조건 F
- 전체 결과를 stat2030.db에 저장
- 초기 화면: 등급별 분포 막대그래프, 총점 히스토그램, 학번·이름 입력창
- 조회: 학번, 이름, 중간, 기말, 출석, 과제, 총점, 순위, 등급 + 등급별 격려 메시지
- [조회 완료] 클릭 시 초기 화면으로
# 추가 요청
- 등급별 인원과 비율 표시, 학번 또는 이름만으로도 조회
- 개별 성적을 한 줄 표로 출력
- 격려 메시지를 LLM으로 다채롭게 (솜솜AI gateway, gpt-6-luna, FACTCHAT_API_KEY)
```
