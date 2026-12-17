"""Tests for the overspending check (AB#102)."""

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


def buy(client: TestClient, symbol: str, shares: float):
    return client.post("/api/trades", json={"type": "BUY", "symbol": symbol, "shares": shares})


def test_buy_above_balance_is_rejected_with_clear_message(client: TestClient) -> None:
    response = buy(client, "SPY", 200)  # 200 x 590.10 = 118,020 > 85,200
    assert response.status_code == 400
    detail = response.json()["detail"]
    assert "insufficient cash" in detail
    assert "$118,020.00" in detail
    assert "$85,200.00" in detail


def test_rejected_buy_changes_nothing(client: TestClient) -> None:
    before = client.get("/api/portfolio").json()
    assert buy(client, "SPY", 200).status_code == 400
    after = client.get("/api/portfolio").json()
    assert after["cash"] == before["cash"]
    assert after["holdings"] == before["holdings"]
    assert len(after["trades"]) == len(before["trades"])


def test_max_buy_returns_whole_affordable_shares(client: TestClient) -> None:
    body = client.get("/api/balance/max-buy/SPY").json()
    assert body["cash"] == pytest.approx(85200.00)
    assert body["price"] == pytest.approx(590.10)
    assert body["maxShares"] == 144  # 144 x 590.10 = 84,974.40


def test_buying_max_shares_succeeds_and_one_more_fails(client: TestClient) -> None:
    max_shares = client.get("/api/balance/max-buy/SPY").json()["maxShares"]
    assert buy(client, "SPY", max_shares).status_code == 201
    assert buy(client, "SPY", 1).status_code == 400
    assert client.get("/api/balance").json()["cash"] >= 0


def test_max_buy_unknown_and_invalid_symbol(client: TestClient) -> None:
    assert client.get("/api/balance/max-buy/ZZZZ").status_code == 404
    assert client.get("/api/balance/max-buy/A1").status_code == 400
