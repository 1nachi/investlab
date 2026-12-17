"""Tests for stock search: GET /api/stocks?q=... (AB#113)."""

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


def search(client: TestClient, text: str):
    return client.get("/api/stocks", params={"q": text})


def symbols(response) -> list[str]:
    return [stock["symbol"] for stock in response.json()["stocks"]]


def test_without_search_returns_all_stocks(client: TestClient) -> None:
    response = client.get("/api/stocks")
    assert response.status_code == 200
    assert response.json()["count"] == 8


def test_search_by_symbol(client: TestClient) -> None:
    response = search(client, "AAPL")
    assert response.status_code == 200
    assert symbols(response) == ["AAPL"]


def test_search_by_name_is_case_insensitive(client: TestClient) -> None:
    assert symbols(search(client, "micro")) == ["MSFT"]
    assert symbols(search(client, "MICRO")) == ["MSFT"]


def test_search_by_sector(client: TestClient) -> None:
    assert set(symbols(search(client, "technology"))) == {"AAPL", "MSFT", "NVDA"}


def test_search_ignores_surrounding_spaces(client: TestClient) -> None:
    assert symbols(search(client, "  tsla  ")) == ["TSLA"]


def test_search_without_matches_returns_empty_list(client: TestClient) -> None:
    response = search(client, "zzzz")
    assert response.status_code == 200
    assert response.json()["stocks"] == []
    assert response.json()["count"] == 0


def test_too_long_search_returns_400(client: TestClient) -> None:
    response = search(client, "a" * 51)
    assert response.status_code == 400
    assert "50" in response.json()["detail"]


def test_search_responds_within_two_seconds(client: TestClient) -> None:
    started = time.perf_counter()
    response = search(client, "a")
    assert response.status_code == 200
    assert time.perf_counter() - started < 2
