"""GET /api/stocks - stock list, stock search and stock details (owned by Akiva)."""

import re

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
