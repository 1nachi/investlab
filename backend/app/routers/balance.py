"""GET /api/balance - the user's virtual cash balance (owned by Nachman)."""

import math
import re

import httpx
from fastapi import APIRouter, HTTPException

from ..config import settings
from ..db import get_repository
from ..seed import STARTING_CASH

router = APIRouter()


@router.get("/balance")
def get_balance() -> dict:
    """Return the cash balance together with the invested value and cash share."""
    try:
        portfolio = get_repository().get_portfolio(settings.demo_user_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Database returned an error ({exc.response.status_code})",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail="Database is unreachable") from exc

    cash = round(float(portfolio["cash"]), 2)
    invested = round(sum(float(h["totalValue"]) for h in portfolio["holdings"]), 2)
    total = cash + invested
    return {
        "cash": cash,
        "startingCash": float(portfolio["startingCash"]),
        "investedValue": invested,
        "cashPercent": round(cash / total * 100, 2) if total else 0.0,
    }


@router.get("/balance/max-buy/{symbol}")
def get_max_buy(symbol: str) -> dict:
    """Return how many whole shares of a stock the cash balance can pay for."""
    symbol = symbol.strip().upper()
    if not re.fullmatch(r"[A-Z]{1,10}", symbol):
        raise HTTPException(status_code=400, detail="symbol must be 1-10 letters")
    repository = get_repository()
    try:
        portfolio = repository.get_portfolio(settings.demo_user_id)
        stock = next((s for s in repository.list_stocks() if s["symbol"] == symbol), None)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Database returned an error ({exc.response.status_code})",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail="Database is unreachable") from exc
    if stock is None:
        raise HTTPException(status_code=404, detail=f"stock {symbol} was not found")

    cash = round(float(portfolio["cash"]), 2)
    price = float(stock["price"])
    return {
        "symbol": symbol,
        "price": price,
        "cash": cash,
        "maxShares": math.floor(cash / price + 1e-9) if price > 0 else 0,
    }


@router.get("/balance/starting")
def get_starting_budget() -> dict:
    """Every new investor starts with exactly this many virtual dollars (AB#90)."""
    return {"startingCash": STARTING_CASH, "currency": "USD", "virtual": True}


@router.post("/balance/reset")
def reset_balance() -> dict:
    """Start the simulation over: cash back to the starting budget, no holdings or trades."""
    try:
        portfolio = get_repository().reset_portfolio(settings.demo_user_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Database returned an error ({exc.response.status_code})",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail="Database is unreachable") from exc
    return {"message": "Your simulation was reset to the starting budget.", "portfolio": portfolio}
