"""Tests for reliable trade execution (AB#149)."""

import copy

import pytest
from fastapi.testclient import TestClient

from app import db
from app.db import SupabaseRepository, get_repository
from app.main import app


@pytest.fixture(autouse=True)
def fresh_repository():
    get_repository.cache_clear()
    yield
    get_repository.cache_clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


ORDER = {"type": "BUY", "symbol": "NVDA", "shares": 2, "clientOrderId": "order-12345678"}


def test_same_order_twice_executes_once(client: TestClient) -> None:
    before = client.get("/api/portfolio").json()
    first = client.post("/api/trades", json=ORDER)
    second = client.post("/api/trades", json=ORDER)
    assert first.status_code == 201
    assert second.status_code == 200
    assert second.json()["duplicate"] is True
    assert second.json()["trade"]["id"] == first.json()["trade"]["id"]
    after = client.get("/api/portfolio").json()
    assert after["cash"] == pytest.approx(before["cash"] - 276.40)
    assert len(after["trades"]) == len(before["trades"]) + 1


def test_different_orders_both_execute(client: TestClient) -> None:
    client.post("/api/trades", json=ORDER)
    client.post("/api/trades", json={**ORDER, "clientOrderId": "order-87654321"})
    nvda = next(h for h in client.get("/api/portfolio").json()["holdings"] if h["symbol"] == "NVDA")
    assert nvda["shares"] == 4


def test_invalid_order_id_is_rejected(client: TestClient) -> None:
    response = client.post("/api/trades", json={**ORDER, "clientOrderId": "bad id!"})
    assert response.status_code == 400


def test_order_without_id_still_works(client: TestClient) -> None:
    payload = {k: v for k, v in ORDER.items() if k != "clientOrderId"}
    assert client.post("/api/trades", json=payload).status_code == 201


def test_failure_in_the_middle_changes_nothing(client: TestClient, monkeypatch) -> None:
    before = client.get("/api/portfolio").json()
    real_apply = db._apply_trade

    def half_then_fail(state, *args):
        real_apply(state, *args)  # cash and holdings already changed on the draft...
        raise ValueError("simulated failure")  # ...then the trade fails

    monkeypatch.setattr(db, "_apply_trade", half_then_fail)
    assert client.post("/api/trades", json=ORDER).status_code == 400
    after = client.get("/api/portfolio").json()
    assert after["cash"] == before["cash"]
    assert after["holdings"] == before["holdings"]
    assert after["trades"] == before["trades"]


def test_supabase_failure_restores_cash_and_holdings(monkeypatch) -> None:
    repo = SupabaseRepository()
    state = {
        "stocks": [{"symbol": "NVDA", "price": 100.0, "isActive": True}],
        "user": {"id": "u1"},
        "cash": 1000.0,
        "startingCash": 1000.0,
        "holdings": [{"symbol": "AAPL", "shares": 1.0, "averagePrice": 90.0}],
        "trades": [],
    }
    monkeypatch.setattr(repo, "_load_state", lambda user_id: copy.deepcopy(state))
    calls = []

    def fake_request(method, path, **kwargs):
        calls.append((method, path, kwargs.get("payload")))
        if method == "POST" and path == "/trades":
            raise RuntimeError("database insert failed")
        return []

    monkeypatch.setattr(repo, "_request", fake_request)
    with pytest.raises(RuntimeError):
        repo.execute_trade("u1", "BUY", "NVDA", 2, client_order_id="order-12345678")

    cash_updates = [p["cash"] for m, path, p in calls if m == "PATCH" and path == "/portfolios"]
    assert cash_updates == [800.0, 1000.0]  # changed, then restored
    restored = [p for m, path, p in calls if m == "POST" and path == "/holdings"][-1]
    assert restored["symbol"] == "AAPL"
    deleted = [m for m, path, p in calls if m == "DELETE" and path == "/holdings"]
    assert deleted  # the NVDA holding created by the failed trade was removed
