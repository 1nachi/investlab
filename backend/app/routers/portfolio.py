"""GET /api/portfolio — owned by Avinoam on branch avinoam/portfolio-schema."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/portfolio")
def get_portfolio() -> dict:
    """Return the demo user's portfolio summary, holdings and recent trades.

    TODO(Avinoam): call ``get_repository().get_portfolio(settings.demo_user_id)``
    and return the result. Also review ``backend/sql/001_schema.sql`` and
    ``002_seed.sql`` for this stage's needs.
    """
    raise NotImplementedError("Implement GET /api/portfolio on branch avinoam/portfolio-schema")
