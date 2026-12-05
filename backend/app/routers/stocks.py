"""GET /api/stocks — owned by Akiva on branch akiva/get-stocks."""

import httpx
from fastapi import APIRouter, HTTPException

from ..db import get_repository

router = APIRouter()


@router.get("/stocks")
def list_stocks() -> dict:
    """Return the stock list read from the shared database."""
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

    return {"stocks": stocks}
