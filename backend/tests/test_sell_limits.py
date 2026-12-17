"""Tests for the sell quantity check (AB#144)."""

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


def sell(client: TestClient, symbol: str, shares: float):
    return client.post("/api/trades", json={"type": "SELL", "symbol": symbol, "shares": shares})


def test_owned_shares_endpoint(client: TestClient) -> None:
    assert client.get("/api/holdings/AAPL").json() == {"symbol": "AAPL", "ownedShares": 10.0}
    assert client.get("/api/holdings/nvda").json() == {"symbol": "NVDA", "ownedShares": 0.0}


def test_owned_shares_rejects_invalid_symbol(client: TestClient) -> None:
    assert client.get("/api/holdings/A1").status_code == 400


def test_selling_more_than_owned_is_rejected(client: TestClient) -> None:
    response = sell(client, "AAPL", 11)
    assert response.status_code == 400
    detail = response.json()["detail"]
    assert "you own 10 AAPL" in detail
    assert "tried to sell 11" in detail


def test_selling_a_stock_not_owned_is_rejected(client: TestClient) -> None:
    response = sell(client, "NVDA", 1)
    assert response.status_code == 400
    assert "do not own any NVDA" in response.json()["detail"]


def test_rejected_sell_changes_nothing(client: TestClient) -> None:
    before = client.get("/api/portfolio").json()
    assert sell(client, "MSFT", 6).status_code == 400
    after = client.get("/api/portfolio").json()
    assert after["cash"] == before["cash"]
    assert after["holdings"] == before["holdings"]
    assert len(after["trades"]) == len(before["trades"])


def test_selling_exactly_all_shares_removes_the_holding(client: TestClient) -> None:
    response = sell(client, "MSFT", 5)
    assert response.status_code == 201
    symbols = [h["symbol"] for h in response.json()["portfolio"]["holdings"]]
    assert "MSFT" not in symbols
    assert client.get("/api/holdings/MSFT").json()["ownedShares"] == 0.0
