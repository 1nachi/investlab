"""AI coach endpoints (owned by Avinoam).

GET  /api/coach/feedback - feedback on the latest trade.
POST /api/coach/ask      - concept Q&A chat (AB#470).
"""

import httpx
from fastapi import APIRouter, HTTPException

from ..coach import answer_question, get_trade_feedback
from ..config import settings
from ..db import get_repository
from ..schemas import CoachQuestion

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


@router.post("/coach/ask")
def ask_coach(body: CoachQuestion) -> dict:
    """Answer a question about an investing concept; falls back when the AI is unavailable."""
    question = body.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="question must not be empty")
    return answer_question(question)
