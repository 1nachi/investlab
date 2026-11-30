"""GET /api/stocks — owned by Akiva on branch akiva/get-stocks."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/stocks")
def list_stocks() -> dict:
    """Return the stock list read from the shared database.

    TODO(Akiva): call ``get_repository().list_stocks()`` and return
    ``{"stocks": [...]}``. Handle repository errors with an HTTPException.
    """
    raise NotImplementedError("Implement GET /api/stocks on branch akiva/get-stocks")
