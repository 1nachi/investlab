from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import get_repository
from .routers import stocks

app = FastAPI(title="InvestLab API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

repository = get_repository()

app.include_router(stocks.router, prefix="/api", tags=["stocks"])


@app.get("/api/health")
def health() -> dict:
    """Proves the frontend, backend and database path is alive."""
    return repository.health()


# Remaining Stage 3 routers are added by their own branches as they merge:
# app.include_router(portfolio.router, prefix="/api", tags=["portfolio"])
# app.include_router(trades.router, prefix="/api", tags=["trades"])

from .routers import portfolio
app.include_router(portfolio.router, prefix="/api", tags=["portfolio"])
