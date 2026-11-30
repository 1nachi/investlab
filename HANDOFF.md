# Handoff — Nachman Bensoussan

**Branch:** `nachman/initial-screen`
**Role:** Product Owner (sprint planning and sprint review docs in the [Azure DevOps wiki](https://dev.azure.com/nbensous/YYY-InvestLab/_wiki/wikis/YYY-InvestLab.wiki/))

## Task

Build the initial screen and wire it to the backend requests implemented by the other members.

## Files

- `frontend/src/components/MarketOverview.tsx` — stub to complete.
- `frontend/src/components/PortfolioSummary.tsx` — stub to complete.
- `frontend/src/components/TradeModal.tsx` — stub to complete.
- `frontend/src/App.tsx` — replace the task-list placeholder with the real screen.

## Acceptance criteria

1. The screen shows a market table (symbol, name, price, change), a portfolio summary, and a buy/sell control.
2. Requests use the helpers in `frontend/src/api.ts`: `getStocks()`, `getPortfolio()`, `postTrade()`.
3. Loading, empty and error states are handled; the educational disclaimer remains visible.
4. UI is original code written for this project; the AI Studio prototype may be used only as a visual reference.
5. `npm run build` passes and `docker compose up --build` serves the screen at <http://localhost:5173>.
6. A PR is opened from this branch with a reviewer requested.

## Hints

- API endpoints become available as the other branches merge: `GET /api/stocks`, `GET /api/portfolio`, `POST /api/trades`.
- Keep the dark theme but do not copy prototype code.
- Add the related Azure Boards work-item link to the PR description if one exists.
