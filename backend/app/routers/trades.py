"""POST /api/trades — owned by Yehouda on branch yehouda/post-trades."""

from fastapi import APIRouter

from ..schemas import TradeRequest

router = APIRouter()


@router.post("/trades")
def create_trade(payload: TradeRequest) -> dict:
    """Execute a BUY/SELL and return the trade plus the updated portfolio.

    TODO(Yehouda): call ``get_repository().execute_trade`` with
    ``settings.demo_user_id``, ``payload.type``, ``payload.symbol`` and
    ``payload.shares``. Return ``{"trade": ..., "portfolio": ...}`` and turn
    ``ValueError`` into an HTTP 400 response.
    """
    raise NotImplementedError("Implement POST /api/trades on branch yehouda/post-trades")
