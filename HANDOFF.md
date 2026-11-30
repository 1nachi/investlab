# Handoff — Avinoam Muller

**Branch:** `avinoam/portfolio-schema`
**Role:** Team member

## Task

Implement `GET /api/portfolio`, a database read, and own the Stage 3 schema/seed files.

## Files

- `backend/app/routers/portfolio.py` — stub to complete.
- `backend/app/main.py` — uncomment the `portfolio` import and `include_router` line when ready.
- `backend/sql/001_schema.sql` and `backend/sql/002_seed.sql` — review and extend only if the endpoint needs it.

## Acceptance criteria

1. `GET /api/portfolio` returns `user`, `cash`, `startingCash`, `holdings`, `totalValue`, `totalReturn`, `totalReturnPercent`, and recent `trades`.
2. Holdings include `currentPrice`, `totalValue`, `unrealizedPl` and `unrealizedPlPercent`, calculated from current stock prices.
3. Data comes from `get_repository().get_portfolio(...)` (Supabase when configured, demo memory otherwise).
4. Supabase schema and seed run cleanly in the SQL Editor, and the README setup steps remain accurate.
5. A PR is opened from this branch with a reviewer requested.

## Hints

- Shared portfolio calculation logic is in `backend/app/db.py` (`_portfolio_view`).
- Use `curl http://localhost:8000/api/portfolio` to verify after wiring the router.
- Add the related Azure Boards work-item link to the PR description if one exists.
