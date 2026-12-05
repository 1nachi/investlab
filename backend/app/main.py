from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import get_repository

app = FastAPI(title="InvestLab API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

repository = get_repository()


@app.get("/api/health")
def health() -> dict:
    """Proves the frontend, backend and database path is alive."""
    return repository.health()


# Stage 3 feature routers are owned by team members on separate branches.
# Uncomment the matching lines as each branch is merged:
#
# from .routers import portfolio, stocks, trades
# app.include_router(stocks.router, prefix="/api", tags=["stocks"])
# app.include_router(portfolio.router, prefix="/api", tags=["portfolio"])
# app.include_router(trades.router, prefix="/api", tags=["trades"])

from .routers import stocks
app.include_router(stocks.router, prefix="/api", tags=["stocks"])
