"""Tests for the cash balance: GET /api/balance (AB#97)."""

import pytest
from fastapi.testclient import TestClient

from app.db import get_repository
from app.main import app


@pytest.fixture(autouse=True)
def fresh_repository():
    get_repository.cache_clear()
    yield
    get_repository.cache_clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def balance(client: TestClient) -> dict:
    response = client.get("/api/balance")
    assert response.status_code == 200
    return response.json()


def test_balance_shows_seeded_cash(client: TestClient) -> None:
    body = balance(client)
    assert body["cash"] == pytest.approx(85200.00)
    assert body["startingCash"] == pytest.approx(100000.00)


def test_balance_matches_portfolio(client: TestClient) -> None:
    portfolio = client.get("/api/portfolio").json()
    body = balance(client)
    invested = sum(h["totalValue"] for h in portfolio["holdings"])
    assert body["cash"] == pytest.approx(portfolio["cash"])
    assert body["investedValue"] == pytest.approx(invested)
    assert body["cashPercent"] == pytest.approx(
        body["cash"] / (body["cash"] + invested) * 100, abs=0.01
    )


def test_balance_decreases_after_buy(client: TestClient) -> None:
    before = balance(client)["cash"]
    response = client.post("/api/trades", json={"type": "BUY", "symbol": "NVDA", "shares": 2})
    assert response.status_code == 201
    assert balance(client)["cash"] == pytest.approx(before - 276.40)


def test_balance_increases_after_sell(client: TestClient) -> None:
    before = balance(client)["cash"]
    response = client.post("/api/trades", json={"type": "SELL", "symbol": "AAPL", "shares": 1})
    assert response.status_code == 201
    assert balance(client)["cash"] == pytest.approx(before + 225.50)


def test_failed_trade_does_not_change_balance(client: TestClient) -> None:
    before = balance(client)["cash"]
    response = client.post("/api/trades", json={"type": "BUY", "symbol": "SPY", "shares": 1000})
    assert response.status_code == 400
    assert balance(client)["cash"] == pytest.approx(before)
