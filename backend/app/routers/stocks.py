"""GET /api/stocks - stock list and stock search (owned by Akiva)."""

import httpx
from fastapi import APIRouter, HTTPException, Query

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
