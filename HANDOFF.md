# Handoff — Akiva Kochav

**Branch:** `akiva/get-stocks`
**Role:** Scrum Master (daily scrum and retrospective docs in the [Azure DevOps wiki](https://dev.azure.com/nbensous/YYY-InvestLab/_wiki/wikis/YYY-InvestLab.wiki/))

## Task

Implement `GET /api/stocks`, a database read used by the initial screen.

## Files

- `backend/app/routers/stocks.py` — stub to complete.
- `backend/app/main.py` — uncomment the `stocks` import and `include_router` line when ready.

## Acceptance criteria

1. `GET /api/stocks` returns `{"stocks": [...]}` with fields `symbol`, `name`, `sector`, `price`, `previousClose`, `change`, `changePercent`, `isActive`.
2. Data comes from `get_repository().list_stocks()` (Supabase when configured, demo memory otherwise).
3. Errors return a meaningful HTTP status, not an unhandled exception.
4. `docker compose up --build` still starts, and `curl http://localhost:8000/api/stocks` returns the seeded stocks.
5. A PR is opened from this branch with a reviewer requested.

## Hints

- The repository interface lives in `backend/app/db.py`.
- Backend checks: `cd backend && python -c "from app.main import app"` (inside the container or a venv with `requirements.txt` installed).
- Add the related Azure Boards work-item link to the PR description if one exists.
