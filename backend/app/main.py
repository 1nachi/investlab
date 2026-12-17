from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import get_repository
from .routers import balance, coach, portfolio, stocks, trades

app = FastAPI(title="InvestLab API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stocks.router, prefix="/api", tags=["stocks"])
app.include_router(portfolio.router, prefix="/api", tags=["portfolio"])
app.include_router(trades.router, prefix="/api", tags=["trades"])
app.include_router(balance.router, prefix="/api", tags=["balance"])
app.include_router(coach.router, prefix="/api", tags=["coach"])


@app.get("/api/health")
def health() -> dict:
    """Proves the frontend, backend and database path is alive."""
    return get_repository().health()
