"""Tests for the sell order (AB#139)."""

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


def holding(portfolio: dict, symbol: str) -> dict | None:
    return next((h for h in portfolio["holdings"] if h["symbol"] == symbol), None)


def test_sell_increases_cash_by_quantity_times_price(client: TestClient) -> None:
    before = client.get("/api/portfolio").json()
    response = sell(client, "AAPL", 4)
    assert response.status_code == 201
    after = response.json()["portfolio"]
    assert after["cash"] == pytest.approx(before["cash"] + 4 * 225.50)


def test_sell_decreases_the_holding_and_keeps_average_price(client: TestClient) -> None:
    after = sell(client, "AAPL", 4).json()["portfolio"]
    aapl = holding(after, "AAPL")
    assert aapl["shares"] == 6
    assert aapl["averagePrice"] == pytest.approx(190.00)


def test_sell_records_realized_profit(client: TestClient) -> None:
    trade = sell(client, "AAPL", 4).json()["trade"]
    assert trade["type"] == "SELL"
    assert trade["total"] == pytest.approx(902.00)
    assert trade["realizedPl"] == pytest.approx((225.50 - 190.00) * 4)


def test_buy_has_no_realized_profit(client: TestClient) -> None:
    trade = client.post("/api/trades", json={"type": "BUY", "symbol": "NVDA", "shares": 1}).json()["trade"]
    assert trade["realizedPl"] is None


def test_sell_appears_first_in_recent_trades(client: TestClient) -> None:
    trade = sell(client, "MSFT", 2).json()["trade"]
    portfolio = client.get("/api/portfolio").json()
    assert portfolio["trades"][0]["id"] == trade["id"]
    assert portfolio["trades"][0]["realizedPl"] == pytest.approx((420.75 - 380.00) * 2)


def test_fractional_sell(client: TestClient) -> None:
    response = sell(client, "SPY", 0.5)
    assert response.status_code == 201
    assert holding(response.json()["portfolio"], "SPY")["shares"] == pytest.approx(19.5)
