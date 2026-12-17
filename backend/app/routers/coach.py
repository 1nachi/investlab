"""GET /api/coach/feedback - AI coach feedback on the latest trade (owned by Avinoam)."""

import httpx
from fastapi import APIRouter, HTTPException

from ..coach import get_trade_feedback
from ..config import settings
from ..db import get_repository

router = APIRouter()


@router.get("/coach/feedback")
def latest_trade_feedback() -> dict:
    """Feedback on the most recent trade; falls back when the AI is unavailable."""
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
    if not portfolio["trades"]:
        raise HTTPException(status_code=404, detail="there are no trades yet")
    return get_trade_feedback(portfolio["trades"][0], portfolio)
