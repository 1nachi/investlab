"""Tests for the AI coach fallback (AB#192)."""

import httpx
import pytest
from fastapi.testclient import TestClient

from app import coach
from app.coach_prompt import build_feedback_prompt
from app.db import get_repository
from app.main import app


@pytest.fixture(autouse=True)
def fresh_repository(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    get_repository.cache_clear()
    yield
    get_repository.cache_clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def buy(client: TestClient, symbol: str = "NVDA", shares: float = 2):
    return client.post("/api/trades", json={"type": "BUY", "symbol": symbol, "shares": shares})


def test_without_api_key_feedback_is_unavailable_but_trade_completes(client: TestClient) -> None:
    trade = buy(client)
    assert trade.status_code == 201
    body = client.get("/api/coach/feedback").json()
    assert body["available"] is False
    assert "unavailable" in body["message"].lower()
    assert body["tradeId"] == trade.json()["trade"]["id"]
    assert body["tip"]


def test_ai_failure_falls_back(client: TestClient, monkeypatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    def boom(*args, **kwargs):
        raise httpx.ConnectError("network down")

    monkeypatch.setattr(coach.httpx, "post", boom)
    buy(client)
    body = client.get("/api/coach/feedback").json()
    assert body["available"] is False
    assert body["source"] == "fallback"


def test_ai_success_returns_gemini_text(client: TestClient, monkeypatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": "Nice diversification."}]}}]}

    monkeypatch.setattr(coach.httpx, "post", lambda *a, **k: FakeResponse())
    buy(client)
    body = client.get("/api/coach/feedback").json()
    assert body == {**body, "available": True, "source": "gemini", "message": "Nice diversification."}


def test_ai_call_uses_a_timeout(client: TestClient, monkeypatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    seen = {}

    def capture(*args, **kwargs):
        seen.update(kwargs)
        raise httpx.ReadTimeout("slow")

    monkeypatch.setattr(coach.httpx, "post", capture)
    buy(client)
    assert client.get("/api/coach/feedback").json()["available"] is False
    assert seen["timeout"] <= 10


def test_concentrated_position_gets_diversification_tip(client: TestClient) -> None:
    buy(client, "SPY", 100)  # $59,010 in one stock
    assert "SPY" in client.get("/api/coach/feedback").json()["tip"]


def test_prompt_contains_the_trade_and_no_advice_rule(client: TestClient) -> None:
    result = buy(client).json()
    prompt = build_feedback_prompt(result["trade"], result["portfolio"])
    assert "NVDA" in prompt and "bought 2 shares" in prompt
    assert "Never give real financial advice" in prompt


def test_no_trades_returns_404(client: TestClient) -> None:
    get_repository()._state["trades"] = []
    assert client.get("/api/coach/feedback").status_code == 404
