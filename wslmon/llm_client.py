"""외부 LLM 진단 모듈 (OpenAI Python SDK 규격).

- base_url: https://factchat-cloud.mindlogic.ai/v1/gateway
- model:    gpt-6-luna
- API 키는 코드에 넣지 않고 load_dotenv() 후 os.getenv("FACTCHAT_API_KEY")로만 읽는다.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

BASE_URL = "https://factchat-cloud.mindlogic.ai/v1/gateway"
MODEL = "gpt-6-luna"

SYSTEM_PROMPT = (
    "너는 리눅스/WSL 시스템 관리자야. 주어진 리소스 지표를 보고 현재 부하 상태를 "
    "한국어로 3~5문장으로 요약하고, 병목 원인과 바로 해볼 수 있는 조치를 제안해."
)


@dataclass
class DiagnosisResult:
    ok: bool
    text: str


def get_api_key() -> str | None:
    load_dotenv()
    return os.getenv("FACTCHAT_API_KEY")


def build_request(summary: str) -> dict:
    """요청 payload (테스트에서 구조 검증용)."""
    return {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"현재 WSL 리소스 지표:\n{summary}"},
        ],
        "temperature": 0.3,
    }


def make_client(api_key: str):
    from openai import OpenAI  # 지연 import: openai 미설치 환경에서도 모듈 import는 가능

    return OpenAI(api_key=api_key, base_url=BASE_URL, timeout=30)


def diagnose(summary: str) -> DiagnosisResult:
    """LLM 진단. 실패해도 예외를 올리지 않고 안내 메시지를 돌려준다(앱 크래시 방지)."""
    api_key = get_api_key()
    if not api_key:
        return DiagnosisResult(False, "FACTCHAT_API_KEY가 설정되지 않았습니다. .env.example을 .env로 복사한 뒤 키를 입력하세요.")
    try:
        client = make_client(api_key)
        resp = client.chat.completions.create(**build_request(summary))
        text = (resp.choices[0].message.content or "").strip()
        return DiagnosisResult(True, text or "(빈 응답)")
    except Exception as e:  # noqa: BLE001
        status = getattr(e, "status_code", None)
        if status in (401, 403):
            return DiagnosisResult(False, f"인증 오류({status}): API 키를 확인하세요.")
        return DiagnosisResult(False, f"LLM 호출 실패: {type(e).__name__}: {e}")
