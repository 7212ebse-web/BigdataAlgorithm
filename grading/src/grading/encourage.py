"""등급별 격려 메시지. FACTCHAT_API_KEY가 있으면 LLM(gpt-6-luna)으로 다채롭게, 없으면 기본 문구."""

from __future__ import annotations

import os
import random

from dotenv import load_dotenv

BASE_URL = "https://factchat-cloud.mindlogic.ai/v1/gateway"
MODEL = "gpt-6-luna"

FALLBACK_MESSAGES = {
    "A": ["최고의 결과예요! 꾸준함이 만든 성과입니다. 🎉", "훌륭합니다. 지금의 학습 습관을 그대로 이어가세요!"],
    "B": ["좋은 성적이에요. 조금만 더 하면 A도 충분히 가능합니다! 💪", "안정적인 실력이 보여요. 약한 단원만 보완해 봐요."],
    "C": ["여기서부터가 진짜 성장 구간이에요. 다음 학기 함께 올라가 봐요! 🌱", "기본기는 갖췄어요. 복습 루틴을 하나만 만들어 보세요."],
    "F": ["이번 결과가 전부는 아니에요. 다시 도전하면 분명 달라집니다. 🤝", "힘든 학기였죠. 출석과 과제부터 하나씩 다시 시작해 봐요."],
}

SYSTEM_PROMPT = (
    "당신은 대학 학습자를 응원하는 따뜻하고 현실적인 한국어 코치입니다. "
    "등급에 맞춰 매번 다른 표현의 짧은 격려 메시지 1~2문장을 작성하세요. "
    "F에는 위로와 재도전 응원을, 다른 등급에는 구체적인 칭찬과 성장 응원을 담으세요. "
    "학생의 이름, 학번, 점수 등 개인정보는 언급하거나 추측하지 마세요."
)


def create_encouragement(grade: str, *, client=None) -> tuple[str, str]:
    """(메시지, 출처) 반환. 출처는 'llm' 또는 'fallback'."""
    g = grade.upper().strip()
    fallback = random.choice(FALLBACK_MESSAGES.get(g, FALLBACK_MESSAGES["C"]))
    if client is None:
        load_dotenv()
        key = os.getenv("FACTCHAT_API_KEY", "").strip()
        if not key:
            return fallback, "fallback"
        try:
            from openai import OpenAI

            client = OpenAI(api_key=key, base_url=BASE_URL, timeout=20)
        except Exception:  # noqa: BLE001
            return fallback, "fallback"
    try:
        resp = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": SYSTEM_PROMPT},
                      {"role": "user", "content": f"학생의 등급은 {g}입니다. 격려 메시지를 작성해 주세요."}],
            temperature=0.9,
            max_tokens=120,
        )
        msg = (resp.choices[0].message.content or "").strip()
        if msg:
            return msg, "llm"
    except Exception:  # noqa: BLE001
        pass
    return fallback, "fallback"
