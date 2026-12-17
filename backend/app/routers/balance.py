"""GET /api/balance - the user's virtual cash balance (owned by Nachman)."""

import httpx
from fastapi import APIRouter, HTTPException

from ..config import settings
from ..db import get_repository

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
