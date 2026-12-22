"""Tests for the AI coach concept Q&A chat (AB#470)."""

import httpx
import pytest
from fastapi.testclient import TestClient

from app import coach
from app.coach_prompt import build_question_prompt
from app.main import app


@pytest.fixture(autouse=True)
def no_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def ask(client: TestClient, question: str):
    return client.post("/api/coach/ask", json={"question": question})


def test_answer_from_gemini(client: TestClient, monkeypatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": "P/E compares price and profit."}]}}]}

    monkeypatch.setattr(coach.httpx, "post", lambda *a, **k: FakeResponse())
    body = ask(client, "What is a P/E ratio?").json()
    assert body == {"available": True, "source": "gemini", "answer": "P/E compares price and profit."}


def test_without_key_falls_back_with_glossary_tip(client: TestClient) -> None:
    response = ask(client, "What is diversification?")
    assert response.status_code == 200
    body = response.json()
    assert body["available"] is False and body["source"] == "fallback"
    assert "spreading your money" in body["tip"]


def test_ai_failure_falls_back(client: TestClient, monkeypatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    def boom(*args, **kwargs):
        raise httpx.ReadTimeout("slow")

    monkeypatch.setattr(coach.httpx, "post", boom)
    assert ask(client, "What is an ETF?").json()["available"] is False


def test_unknown_concept_without_ai_has_no_tip(client: TestClient) -> None:
    body = ask(client, "What is a bond ladder?").json()
    assert body["available"] is False and "tip" not in body


def test_empty_question_returns_400(client: TestClient) -> None:
    assert ask(client, "   ").status_code == 400


def test_too_long_question_is_rejected(client: TestClient) -> None:
    assert ask(client, "x" * 301).status_code == 422


def test_prompt_keeps_no_advice_and_on_topic_rules() -> None:
    prompt = build_question_prompt("What is a dividend?")
    assert "Never give real financial advice" in prompt
    assert "only questions about investing" in prompt
    assert "What is a dividend?" in prompt
