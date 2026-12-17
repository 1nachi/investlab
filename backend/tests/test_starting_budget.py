"""Tests for the starting budget (AB#92)."""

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


def test_starting_budget_is_exactly_100000(client: TestClient) -> None:
    body = client.get("/api/balance/starting").json()
    assert body["startingCash"] == 100000
    assert body["virtual"] is True
    assert client.get("/api/portfolio").json()["startingCash"] == 100000


def test_reset_restores_exactly_100000_cash(client: TestClient) -> None:
    client.post("/api/trades", json={"type": "BUY", "symbol": "NVDA", "shares": 5})
    response = client.post("/api/balance/reset")
    assert response.status_code == 200
    portfolio = response.json()["portfolio"]
    assert portfolio["cash"] == 100000
    assert portfolio["totalValue"] == 100000
    assert portfolio["totalReturn"] == 0


def test_reset_clears_holdings_and_trades(client: TestClient) -> None:
    portfolio = client.post("/api/balance/reset").json()["portfolio"]
    assert portfolio["holdings"] == []
    assert portfolio["trades"] == []
    assert client.get("/api/balance").json()["investedValue"] == 0


def test_trading_works_after_reset(client: TestClient) -> None:
    client.post("/api/balance/reset")
    response = client.post("/api/trades", json={"type": "BUY", "symbol": "AAPL", "shares": 2})
    assert response.status_code == 201
    assert response.json()["portfolio"]["cash"] == pytest.approx(100000 - 451.00)
