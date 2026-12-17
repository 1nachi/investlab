"""Tests for the price chart: GET /api/stocks/{symbol}/history (AB#123)."""

import time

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


def history(client: TestClient, symbol: str, period: str):
    return client.get(f"/api/stocks/{symbol}/history", params={"period": period})


@pytest.mark.parametrize("period,days", [("1w", 7), ("1m", 30), ("1y", 365)])
def test_periods_return_one_point_per_day(client: TestClient, period: str, days: int) -> None:
    response = history(client, "AAPL", period)
    assert response.status_code == 200
    body = response.json()
    assert body["period"] == period
    assert len(body["points"]) == days + 1


def test_chart_ends_at_the_current_price(client: TestClient) -> None:
    body = history(client, "AAPL", "1m").json()
    assert body["points"][-1]["close"] == pytest.approx(225.50)
    assert body["simulated"] is True


def test_low_high_and_change_are_consistent(client: TestClient) -> None:
    body = history(client, "MSFT", "1y").json()
    closes = [p["close"] for p in body["points"]]
    assert body["low"] == min(closes)
    assert body["high"] == max(closes)
    assert all(c > 0 for c in closes)
    expected = (closes[-1] - closes[0]) / closes[0] * 100
    assert body["changePercent"] == pytest.approx(expected, abs=0.01)


def test_same_symbol_gives_the_same_curve(client: TestClient) -> None:
    assert history(client, "TSLA", "1w").json() == history(client, "TSLA", "1w").json()


def test_invalid_period_and_symbol(client: TestClient) -> None:
    assert history(client, "AAPL", "5y").status_code == 400
    assert history(client, "A1", "1m").status_code == 400
    assert history(client, "ZZZZ", "1m").status_code == 404


def test_chart_data_is_fast(client: TestClient) -> None:
    started = time.perf_counter()
    assert history(client, "SPY", "1y").status_code == 200
    assert time.perf_counter() - started < 2
