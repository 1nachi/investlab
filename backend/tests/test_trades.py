"""Tests for POST /api/trades in demo (in-memory) mode."""

import pytest
from fastapi.testclient import TestClient

from app.db import get_repository
from app.main import app


@pytest.fixture(autouse=True)
def fresh_repository():
    """Reset the cached demo repository so each test starts from seed data."""
    get_repository.cache_clear()
    yield
    get_repository.cache_clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def get_portfolio(client: TestClient) -> dict:
    response = client.get("/api/portfolio")
    assert response.status_code == 200
    return response.json()


def post_trade(client: TestClient, payload: dict) -> object:
    return client.post("/api/trades", json=payload)


def test_buy_reduces_cash_and_creates_holding(client: TestClient) -> None:
    before = get_portfolio(client)

    response = post_trade(client, {"type": "BUY", "symbol": "NVDA", "shares": 2})

    assert response.status_code == 201
    body = response.json()
    assert body["trade"]["type"] == "BUY"
    assert body["trade"]["symbol"] == "NVDA"
    assert body["trade"]["shares"] == 2
    assert body["trade"]["total"] == pytest.approx(276.40)
    assert body["trade"]["id"] == body["portfolio"]["trades"][0]["id"]
    assert body["portfolio"]["cash"] == pytest.approx(before["cash"] - 276.40)

    nvda = next(h for h in body["portfolio"]["holdings"] if h["symbol"] == "NVDA")
    assert nvda["shares"] == 2
    assert nvda["averagePrice"] == pytest.approx(138.20)


def test_buy_updates_existing_holding_and_average_price(client: TestClient) -> None:
    response = post_trade(client, {"type": "BUY", "symbol": "AAPL", "shares": 10})

    assert response.status_code == 201
    aapl = next(h for h in response.json()["portfolio"]["holdings"] if h["symbol"] == "AAPL")
    assert aapl["shares"] == 20
    assert aapl["averagePrice"] == pytest.approx((10 * 190 + 10 * 225.50) / 20)


def test_partial_sell_reduces_shares_and_increases_cash(client: TestClient) -> None:
    response = post_trade(client, {"type": "SELL", "symbol": "AAPL", "shares": 4})

    assert response.status_code == 201
    body = response.json()
    aapl = next(h for h in body["portfolio"]["holdings"] if h["symbol"] == "AAPL")
    assert aapl["shares"] == 6
    assert aapl["averagePrice"] == pytest.approx(190.00)
    assert body["trade"]["total"] == pytest.approx(902.00)


def test_selling_everything_removes_the_holding(client: TestClient) -> None:
    response = post_trade(client, {"type": "SELL", "symbol": "MSFT", "shares": 5})

    assert response.status_code == 201
    symbols = {h["symbol"] for h in response.json()["portfolio"]["holdings"]}
    assert "MSFT" not in symbols


def test_symbol_is_normalized_to_uppercase(client: TestClient) -> None:
    response = post_trade(client, {"type": "buy", "symbol": " aapl ", "shares": 1})

    assert response.status_code == 201
    assert response.json()["trade"]["symbol"] == "AAPL"


def test_insufficient_cash_returns_400(client: TestClient) -> None:
    response = post_trade(client, {"type": "BUY", "symbol": "AAPL", "shares": 1000})

    assert response.status_code == 400
    assert "cash" in response.json()["detail"].lower()


def test_insufficient_shares_returns_400(client: TestClient) -> None:
    response = post_trade(client, {"type": "SELL", "symbol": "AAPL", "shares": 11})

    assert response.status_code == 400
    assert "shares" in response.json()["detail"].lower()


def test_unknown_symbol_returns_400(client: TestClient) -> None:
    response = post_trade(client, {"type": "BUY", "symbol": "ZZZZ", "shares": 1})

    assert response.status_code == 400
    assert "symbol" in response.json()["detail"].lower()


def test_bad_type_returns_400(client: TestClient) -> None:
    response = post_trade(client, {"type": "HOLD", "symbol": "AAPL", "shares": 1})

    assert response.status_code == 400
    assert "type" in response.json()["detail"].lower()


@pytest.mark.parametrize("shares", [0, -1, "NaN"])
def test_invalid_share_count_returns_400(client: TestClient, shares: object) -> None:
    response = client.post(
        "/api/trades",
        content='{"type": "BUY", "symbol": "AAPL", "shares": %s}' % shares,
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 400


def test_trade_is_visible_in_later_portfolio_requests(client: TestClient) -> None:
    trade = post_trade(client, {"type": "BUY", "symbol": "JNJ", "shares": 3}).json()["trade"]

    portfolio = get_portfolio(client)
    assert portfolio["trades"][0]["id"] == trade["id"]
    jnj = next(h for h in portfolio["holdings"] if h["symbol"] == "JNJ")
    assert jnj["shares"] == 3
