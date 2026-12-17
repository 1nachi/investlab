"""POST /api/trades — implemented by Nachman while covering Yehouda's task."""

import math
import re

import httpx
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from ..config import settings
from ..db import get_repository
from ..schemas import TradeRequest

router = APIRouter()


@router.post("/trades", status_code=status.HTTP_201_CREATED)
def create_trade(payload: TradeRequest) -> dict:
    """Buy or sell shares and return the new trade plus the updated portfolio."""
    trade_type = payload.type.strip().upper()
    symbol = payload.symbol.strip().upper()
    shares = payload.shares

    if trade_type not in ("BUY", "SELL"):
        raise HTTPException(status_code=400, detail="type must be BUY or SELL")
    if not re.fullmatch(r"[A-Z]{1,10}", symbol):
        raise HTTPException(status_code=400, detail="symbol must be 1-10 letters")
    if not math.isfinite(shares) or shares <= 0:
        raise HTTPException(status_code=400, detail="shares must be a positive number")
    if shares > 1_000_000:
        raise HTTPException(status_code=400, detail="shares must be at most 1,000,000")

    order_id = (payload.clientOrderId or "").strip() or None
    if order_id and not re.fullmatch(r"[A-Za-z0-9-]{8,64}", order_id):
        raise HTTPException(status_code=400, detail="clientOrderId must be 8-64 letters, digits or dashes")

    repository = get_repository()
    try:
        if order_id:
            existing = repository.find_trade_by_order_id(settings.demo_user_id, order_id)
            if existing:
                # The same order was already executed (double click or retry): do not repeat it.
                return JSONResponse(
                    status_code=200,
                    content={
                        "trade": existing,
                        "portfolio": repository.get_portfolio(settings.demo_user_id),
                        "duplicate": True,
                    },
                )
        return repository.execute_trade(
            settings.demo_user_id, trade_type, symbol, shares, client_order_id=order_id
        )
    except ValueError as exc:
        # Unknown/inactive symbol, insufficient cash or insufficient shares.
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Database returned an error ({exc.response.status_code})",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail="Database is unreachable") from exc


@router.get("/holdings/{symbol}")
def get_owned_shares(symbol: str) -> dict:
    """Return how many shares of a symbol the user owns (used before selling)."""
    symbol = symbol.strip().upper()
    if not re.fullmatch(r"[A-Z]{1,10}", symbol):
        raise HTTPException(status_code=400, detail="symbol must be 1-10 letters")
    try:
        owned = get_repository().get_owned_shares(settings.demo_user_id, symbol)
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Database returned an error ({exc.response.status_code})",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail="Database is unreachable") from exc
    return {"symbol": symbol, "ownedShares": owned}
