# wslmon - WSL 리소스 모니터

WSL이 쓰는 CPU·메모리·스왑·디스크·상위 프로세스를 보여 주고, 버튼을 누르면 외부 LLM(gpt-6-luna)이 부하 상태를 진단하는 Streamlit 대시보드입니다.

## 실행

```bash
cd ~/prj/wslmon
uv sync
cp .env.example .env      # .env에 FACTCHAT_API_KEY 입력
chmod 600 .env
uv run python -c 'import os; from dotenv import load_dotenv; load_dotenv(); k=os.getenv("FACTCHAT_API_KEY",""); print("KEY_LOADED:", bool(k), "LEN:", len(k))'
uv run streamlit run app.py   # http://localhost:8501
```

## 파일

| 파일 | 역할 |
|---|---|
| `app.py` | Streamlit 대시보드 (자동·수동 갱신, 지표, 프로세스 표, LLM 진단 버튼) |
| `monitor.py` | psutil로 리소스 수집, 로컬 부하 요약(정상/주의/위험) |
| `llm_client.py` | OpenAI SDK 호출 (`base_url`=솜솜AI gateway, `model`=gpt-6-luna) |
| `.env.example` | API 키 템플릿 (`.env`는 git에서 제외) |
| `tests/test_monitor.py` | 수집, payload, 키 없음·401/403·네트워크 오류 처리 테스트 (API 모킹) |

## 테스트

```bash
uv run pytest -q
```

API 키는 코드에 없고 `os.getenv("FACTCHAT_API_KEY")`로만 읽습니다. 오류가 나도 앱이 멈추지 않고 화면에 안내 메시지를 띄웁니다.
