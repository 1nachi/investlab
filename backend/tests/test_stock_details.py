"""Tests for the stock details page: GET /api/stocks/{symbol} (AB#118)."""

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


def test_details_show_price_change_and_name(client: TestClient) -> None:
    response = client.get("/api/stocks/AAPL")
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Apple Inc."
    assert body["price"] == pytest.approx(225.50)
    assert body["change"] == pytest.approx(2.40)
    assert body["changePercent"] == pytest.approx(1.08, abs=0.01)


def test_details_show_the_users_position(client: TestClient) -> None:
    body = client.get("/api/stocks/AAPL").json()
    assert body["ownedShares"] == 10
    assert body["positionValue"] == pytest.approx(2255.00)


def test_symbol_is_case_insensitive(client: TestClient) -> None:
    assert client.get("/api/stocks/msft").json()["symbol"] == "MSFT"


def test_stock_not_owned_has_zero_position(client: TestClient) -> None:
    body = client.get("/api/stocks/NVDA").json()
    assert body["ownedShares"] == 0
    assert body["positionValue"] == 0


def test_unknown_stock_returns_404(client: TestClient) -> None:
    response = client.get("/api/stocks/ZZZZ")
    assert response.status_code == 404
    assert "ZZZZ" in response.json()["detail"]


def test_invalid_symbol_returns_400(client: TestClient) -> None:
    assert client.get("/api/stocks/A1").status_code == 400


def test_position_updates_after_buy(client: TestClient) -> None:
    client.post("/api/trades", json={"type": "BUY", "symbol": "NVDA", "shares": 3})
    body = client.get("/api/stocks/NVDA").json()
    assert body["ownedShares"] == 3
    assert body["positionValue"] == pytest.approx(414.60)
