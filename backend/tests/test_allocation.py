"""Tests for the portfolio allocation chart data (AB#165)."""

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


def allocation(client: TestClient) -> list[dict]:
    response = client.get("/api/portfolio")
    assert response.status_code == 200
    return response.json()["allocation"]


def test_allocation_has_each_holding_and_cash(client: TestClient) -> None:
    labels = [slice_["label"] for slice_ in allocation(client)]
    assert set(labels) == {"AAPL", "MSFT", "SPY", "CASH"}
    assert labels[-1] == "CASH"


def test_percentages_add_up_to_100(client: TestClient) -> None:
    assert sum(s["percent"] for s in allocation(client)) == pytest.approx(100, abs=0.05)


def test_holdings_are_sorted_by_value(client: TestClient) -> None:
    holdings = [s for s in allocation(client) if s["label"] != "CASH"]
    values = [s["value"] for s in holdings]
    assert values == sorted(values, reverse=True)
    assert holdings[0]["label"] == "SPY"


def test_cash_percent_matches_cash_balance(client: TestClient) -> None:
    portfolio = client.get("/api/portfolio").json()
    cash = next(s for s in portfolio["allocation"] if s["label"] == "CASH")
    assert cash["value"] == pytest.approx(portfolio["cash"])
    assert cash["percent"] == pytest.approx(portfolio["cash"] / portfolio["totalValue"] * 100, abs=0.01)


def test_allocation_updates_after_buy(client: TestClient) -> None:
    response = client.post("/api/trades", json={"type": "BUY", "symbol": "NVDA", "shares": 10})
    assert response.status_code == 201
    labels = [s["label"] for s in response.json()["portfolio"]["allocation"]]
    assert "NVDA" in labels
