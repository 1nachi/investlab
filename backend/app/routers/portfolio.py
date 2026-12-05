"""GET /api/portfolio — owned by Avinoam on branch avinoam/portfolio-schema."""

import httpx
from fastapi import APIRouter, HTTPException

from ..config import settings
from ..db import get_repository

router = APIRouter()


@router.get("/portfolio")
def get_portfolio() -> dict:
    """Return the demo user's portfolio summary, holdings and recent trades."""
    try:
        return get_repository().get_portfolio(settings.demo_user_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Database returned an error ({exc.response.status_code})",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail="Database is unreachable") from exc
