"""wslmon 검증: 리소스 수집, LLM 요청 구성, 오류 처리 (실제 API 호출 없음)."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import llm_client  # noqa: E402
import monitor  # noqa: E402


def test_collect_returns_sane_values():
    s = monitor.collect(interval=0.05, top_n=5)
    assert 0 <= s.cpu_percent <= 100
    assert s.mem_total > 0 and 0 <= s.mem_percent <= 100
    assert s.disk_total > 0
    assert len(s.top_processes) <= 5
    assert {"pid", "name", "rss_mb"} <= set(s.top_processes[0])
    assert monitor.load_level(s) in {"정상", "주의", "위험"}
    assert "CPU" in monitor.summarize(s)


def test_request_payload_uses_gateway_and_model():
    req = llm_client.build_request("CPU 10%")
    assert req["model"] == "gpt-6-luna"
    assert req["messages"][-1]["content"].endswith("CPU 10%")
    assert llm_client.BASE_URL == "https://factchat-cloud.mindlogic.ai/v1/gateway"


def test_missing_key_is_handled(monkeypatch):
    monkeypatch.setattr(llm_client, "get_api_key", lambda: None)
    r = llm_client.diagnose("x")
    assert not r.ok and "FACTCHAT_API_KEY" in r.text


def test_mocked_success(monkeypatch):
    monkeypatch.setenv("FACTCHAT_API_KEY", "dummy-key")
    captured = {}

    class FakeCompletions:
        def create(self, **kw):
            captured.update(kw)
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="정상 부하입니다."))])

    def fake_client(api_key):
        captured["api_key"] = api_key
        return SimpleNamespace(chat=SimpleNamespace(completions=FakeCompletions()))

    monkeypatch.setattr(llm_client, "make_client", fake_client)
    r = llm_client.diagnose("CPU 5%")
    assert r.ok and r.text == "정상 부하입니다."
    assert captured["api_key"] == "dummy-key" and captured["model"] == "gpt-6-luna"


@pytest.mark.parametrize("status", [401, 403])
def test_auth_error_does_not_crash(monkeypatch, status):
    monkeypatch.setenv("FACTCHAT_API_KEY", "dummy-key")

    class AuthError(Exception):
        status_code = status

    def boom(api_key):
        raise AuthError("unauthorized")

    monkeypatch.setattr(llm_client, "make_client", boom)
    r = llm_client.diagnose("x")
    assert not r.ok and str(status) in r.text


def test_network_error_does_not_crash(monkeypatch):
    monkeypatch.setenv("FACTCHAT_API_KEY", "dummy-key")
    monkeypatch.setattr(llm_client, "make_client", lambda k: (_ for _ in ()).throw(ConnectionError("no route")))
    r = llm_client.diagnose("x")
    assert not r.ok and "ConnectionError" in r.text


def test_streamlit_app_renders():
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=30).run()
    assert not at.exception
    assert any("WSL" in t.value for t in at.title)
