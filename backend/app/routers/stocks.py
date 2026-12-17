"""GET /api/stocks - stock list, stock search and stock details (owned by Akiva)."""

import hashlib
import math
import re
from datetime import date, timedelta

import httpx
from fastapi import APIRouter, HTTPException, Query

from ..config import settings

from ..db import get_repository

router = APIRouter()

MAX_QUERY_LENGTH = 50


def _matches(stock: dict, needle: str) -> bool:
    """True when the search text appears in the symbol, name or sector."""
    return (
        needle in stock["symbol"].lower()
        or needle in stock["name"].lower()
        or needle in stock["sector"].lower()
    )


@router.get("/stocks")
def list_stocks(
    q: str | None = Query(default=None, description="Search by symbol, name or sector"),
) -> dict:
    """Return the stock list read from the shared database, optionally filtered."""
    needle = (q or "").strip().lower()
    if len(needle) > MAX_QUERY_LENGTH:
        raise HTTPException(
            status_code=400,
            detail=f"search text must be at most {MAX_QUERY_LENGTH} characters",
        )

    try:
        stocks = get_repository().list_stocks()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Database returned an error ({exc.response.status_code})",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail="Database is unreachable") from exc
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=500, detail="Stock data is malformed") from exc

    if needle:
        stocks = [stock for stock in stocks if _matches(stock, needle)]
    return {"stocks": stocks, "query": needle, "count": len(stocks)}


@router.get("/stocks/{symbol}")
def get_stock_details(symbol: str) -> dict:
    """Return one stock with its daily change and the user's position in it."""
    symbol = symbol.strip().upper()
    if not re.fullmatch(r"[A-Z]{1,10}", symbol):
        raise HTTPException(status_code=400, detail="symbol must be 1-10 letters")

    repository = get_repository()
    try:
        stock = next((s for s in repository.list_stocks() if s["symbol"] == symbol), None)
        if stock is None:
            raise HTTPException(status_code=404, detail=f"stock {symbol} was not found")
        owned = repository.get_owned_shares(settings.demo_user_id, symbol)
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Database returned an error ({exc.response.status_code})",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail="Database is unreachable") from exc

    return {
        **stock,
        "ownedShares": owned,
        "positionValue": round(owned * stock["price"], 2),
    }


PERIOD_DAYS = {"1w": 7, "1m": 30, "1y": 365}


def _simulated_history(symbol: str, price: float, days: int) -> list[dict]:
    """Deterministic simulated daily closes that end at the current price.

    InvestLab is a simulator without a market data feed yet, so the history is
    generated from the symbol (same symbol, same curve) and is labelled simulated.
    """
    seed = int(hashlib.sha256(symbol.encode()).hexdigest()[:8], 16)
    today = date.today()
    points = []
    for back in range(days, -1, -1):
        wave = math.sin((back + seed % 97) / 6.0) * 0.04 + math.sin((back + seed % 13) / 1.7) * 0.01
        trend = back * ((seed % 7) - 3) / 4000.0
        close = round(price * (1 - trend + wave - math.sin((seed % 97) / 6.0) * 0.04 - math.sin((seed % 13) / 1.7) * 0.01), 2)
        points.append({"date": (today - timedelta(days=back)).isoformat(), "close": max(close, 0.01)})
    points[-1]["close"] = round(price, 2)
    return points


@router.get("/stocks/{symbol}/history")
def get_stock_history(symbol: str, period: str = Query(default="1m")) -> dict:
    """Return daily closes for the price chart: period 1w, 1m or 1y (AB#122)."""
    symbol = symbol.strip().upper()
    period = period.strip().lower()
    if not re.fullmatch(r"[A-Z]{1,10}", symbol):
        raise HTTPException(status_code=400, detail="symbol must be 1-10 letters")
    if period not in PERIOD_DAYS:
        raise HTTPException(status_code=400, detail="period must be one of 1w, 1m, 1y")
    try:
        stock = next((s for s in get_repository().list_stocks() if s["symbol"] == symbol), None)
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Database returned an error ({exc.response.status_code})",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail="Database is unreachable") from exc
    if stock is None:
        raise HTTPException(status_code=404, detail=f"stock {symbol} was not found")

    points = _simulated_history(symbol, stock["price"], PERIOD_DAYS[period])
    closes = [p["close"] for p in points]
    first = closes[0]
    return {
        "symbol": symbol,
        "period": period,
        "simulated": True,
        "points": points,
        "low": min(closes),
        "high": max(closes),
        "changePercent": round((closes[-1] - first) / first * 100, 2) if first else 0.0,
    }
