"""Tests for total value and profit/loss in GET /api/portfolio (AB#160)."""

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


def portfolio(client: TestClient) -> dict:
    response = client.get("/api/portfolio")
    assert response.status_code == 200
    return response.json()


def test_total_value_is_cash_plus_holdings(client: TestClient) -> None:
    body = portfolio(client)
    holdings_value = sum(h["totalValue"] for h in body["holdings"])
    assert body["investedValue"] == pytest.approx(holdings_value)
    assert body["totalValue"] == pytest.approx(body["cash"] + holdings_value)


def test_seeded_totals(client: TestClient) -> None:
    body = portfolio(client)
    # AAPL 10 x 225.50 + MSFT 5 x 420.75 + SPY 20 x 590.10
    assert body["investedValue"] == pytest.approx(16160.75)
    # Bought for 10 x 190 + 5 x 380 + 20 x 550
    assert body["costBasis"] == pytest.approx(14800.00)
    assert body["unrealizedPl"] == pytest.approx(1360.75)
    assert body["unrealizedPlPercent"] == pytest.approx(9.19, abs=0.01)


def test_profit_loss_in_dollars_and_percent(client: TestClient) -> None:
    body = portfolio(client)
    assert body["totalReturn"] == pytest.approx(body["totalValue"] - body["startingCash"])
    assert body["totalReturnPercent"] == pytest.approx(
        body["totalReturn"] / body["startingCash"] * 100, abs=0.01
    )


def test_totals_update_after_buy(client: TestClient) -> None:
    before = portfolio(client)
    response = client.post("/api/trades", json={"type": "BUY", "symbol": "NVDA", "shares": 2})
    assert response.status_code == 201
    after = response.json()["portfolio"]
    assert after["investedValue"] == pytest.approx(before["investedValue"] + 276.40)
    assert after["costBasis"] == pytest.approx(before["costBasis"] + 276.40)
    # Buying at the current price does not change the total value.
    assert after["totalValue"] == pytest.approx(before["totalValue"])
