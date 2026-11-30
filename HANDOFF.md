# Handoff — Yehouda Lejdstrom

**Branch:** `yehouda/post-trades`
**Role:** Team member

## Task

Implement `POST /api/trades`, a database write used by the trade modal on the initial screen.

## Files

- `backend/app/routers/trades.py` — stub to complete.
- `backend/app/main.py` — uncomment the `trades` import and `include_router` line when ready.

## Acceptance criteria

1. `POST /api/trades` accepts `{"type": "BUY" | "SELL", "symbol": "AAPL", "shares": 2}`.
2. A valid BUY reduces cash, updates/creates the holding, and records a trade.
3. A valid SELL increases cash, reduces/removes the holding, and records a trade.
4. Invalid symbol, insufficient cash, insufficient shares, or bad type return HTTP 400 with a clear `detail`.
5. The response contains the new `trade` and the recalculated `portfolio`.
6. Data is written through `get_repository().execute_trade(...)` — Supabase when configured, demo memory otherwise.
7. A PR is opened from this branch with a reviewer requested.

## Hints

- The trade logic already lives in `backend/app/db.py`; the router should validate input and call it.
- Use `curl` or the frontend trade modal to test. Do not commit `.env` or credentials.
- Add the related Azure Boards work-item link to the PR description if one exists.
