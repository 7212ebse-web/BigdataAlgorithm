# tetris - SPA 웹 테트리스

HTML·CSS·JS가 `src/tetris/static/index.html` 한 파일에 들어 있는 SPA 테트리스와, 이를 서빙하는 Python 3.12 로컬 서버입니다.

## 실행

```bash
cd ~/prj/tetris
uv sync
uv run tetris --host 127.0.0.1 --port 8000
# 브라우저: http://127.0.0.1:8000
```

## 구조

| 파일 | 역할 |
|---|---|
| `pyproject.toml` | uv 프로젝트 설정, `tetris` 실행 명령 등록 |
| `src/tetris/__init__.py` | 표준 라이브러리 HTTP 서버 (모든 경로를 index.html로) |
| `src/tetris/static/index.html` | 게임 전체 (상태 머신, 충돌, 회전, 라인 클리어, 렌더링) |
| `tests/core_test.js` | 코어 로직 자체 점검 (`node tests/core_test.js`) |

## 조작

← → / A D 이동 · ↑ / W / X 회전 · ↓ / S 소프트 드롭 · Space 하드 드롭 · P / Esc 일시정지

## 구현 내용

- 상태 머신: 시작 → 플레이 ⇄ 일시정지 → 게임 오버 → 재시작 (새로고침 없음)
- 10x20 보드, 7가지 테트로미노, 7-bag 랜덤, wall kick 회전, 고스트 블록
- 점수: 1/2/3/4줄 = 100/300/500/800 × 레벨, 소프트 드롭 +1, 하드 드롭 +2/칸
- 10줄마다 레벨 상승, 낙하 간격 800ms에서 레벨당 70ms씩 감소 (최소 80ms)
- `requestAnimationFrame` 루프, 모바일 반응형 레이아웃
