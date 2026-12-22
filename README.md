# InvestLab — Smart Investment Simulator

InvestLab is a web application that lets beginners practise investing with virtual money. It is an educational simulation only: **no real money is used, no real trades are executed, and nothing here is investment advice.**

This repository contains the InvestLab system: a React frontend, a Python FastAPI backend, a shared Supabase database, and Docker Compose to run everything together. All project stages are complete: infrastructure (Stage 3), three development sprints with releases `v0.1-sprint1`, `v0.2-sprint2` and `v1.0-sprint3` (Stage 4), and system/integration testing with 10 automated Playwright tests (Stage 5).

## Links

- Azure DevOps wiki (sprint planning, daily scrum, reviews, retrospectives, test summary, user guide): <https://dev.azure.com/nbensous/YYY-InvestLab/_wiki/wikis/YYY-InvestLab.wiki/>
- User guide: wiki page **מדריך למשתמש** (written guide with screenshots)
- Azure Boards backlog (Epic → Feature → User Story → Task): <https://dev.azure.com/nbensous/YYY-InvestLab/_backlogs/>

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Backend | Python, FastAPI, uvicorn |
| Database | Supabase (Postgres), accessed server-side only |
| Local runtime | Docker Compose |
| Tests | pytest (backend), Playwright (system/integration) |

Gemini AI coach feedback is used when `GEMINI_API_KEY` is set; without a key, or if the call fails, the app shows a rule-based fallback so a trade is never blocked. Finnhub market data is deferred: stock history is deterministic and clearly labelled as simulated.

## Prerequisites

- Docker Engine / Docker Desktop
- Git (GitHub CLI `gh` is optional)
- A Supabase project shared by the team (free tier is enough)

## Setup for a new team member

1. Clone the repository:

   ```bash
   git clone https://github.com/1nachi/investlab.git
   cd investlab
   ```

2. Create your local secrets file. It is gitignored and must never be committed:

   ```bash
   cp .env.example .env
   ```

   On Windows (cmd): `copy .env.example .env`

3. Create the database schema in Supabase:

   - Open your Supabase project → **SQL Editor**.
   - Run the files in `backend/sql/` in this order:
     1. `001_schema.sql` — tables and constraints
     2. `002_seed.sql` — demo stocks, user, portfolio, holdings and trades
     3. `003_owned_shares_view.sql` — `owned_shares` view used by stock details
     4. `004_cash_not_negative.sql` — portfolio cash cannot go below zero
     5. `005_trade_realized_pl.sql` — realised P/L on trades
     6. `006_starting_budget.sql` — 100,000 portfolio for every new user
     7. `007_trade_client_order_id.sql` — unique client order id for reliable trades
   - Reload the API schema cache after applying migrations: `notify pgrst, 'reload schema';`
   - Copy the project URL and **service-role** key from Supabase → **Project Settings → API** into `.env` as `SUPABASE_URL` and `SUPABASE_SERVICE_KEY`. The service-role key belongs on the backend only; never put it in frontend code or commit it. For the AI coach, `GEMINI_API_KEY` and optional `GEMINI_MODEL` are also set here.

   If `.env` is left empty, the backend starts in **demo mode** with in-memory seeded data. This is useful for checking Docker and the UI, but the team must use Supabase for shared data.

4. Build and start everything:

   ```bash
   docker compose up --build
   ```

5. Open the app at <http://localhost:5173>. The API is available at <http://localhost:8000/api/health>.

6. Stop the stack with `docker compose down`.

## Features (delivered in Sprints 1–3)

- Stock search, stock details and a simulated price chart (1w / 1m / 1y)
- Cash balance, portfolio value, profit/loss and allocation
- Buy and sell with validation (no overspending, no selling more than owned) and realised P/L
- 100,000 starting budget and "Start over"
- Reliable (idempotent) trade execution
- AI coach feedback after each trade, with a safe fallback
- "Ask the AI coach" concept Q&A chat (added after Sprint 3, US #470)

## API

| Method | Endpoint | Purpose | Owner |
|---|---|---|---|
| GET | `/api/health` | Infrastructure and DB connectivity check | shared |
| GET | `/api/stocks` | List/search stocks | Akiva |
| GET | `/api/stocks/{symbol}` | One stock with daily change and user position | Akiva |
| GET | `/api/stocks/{symbol}/history?period=1w\|1m\|1y` | Simulated daily closes for the price chart | Akiva |
| GET | `/api/portfolio` | Portfolio summary, holdings and recent trades | Avinoam |
| GET | `/api/holdings/{symbol}` | Owned shares in one symbol | Avinoam |
| POST | `/api/trades` | Buy/sell shares, updating cash and holdings | Nachman / Yehouda |
| GET | `/api/balance` | Cash balance | Nachman |
| GET | `/api/balance/max-buy/{symbol}` | Maximum shares affordable | Nachman |
| GET | `/api/balance/starting` | Starting budget amount | Nachman |
| POST | `/api/balance/reset` | Start over with 100,000 and no holdings/trades | Nachman |
| GET | `/api/coach/feedback` | AI coach feedback on the latest trade, with fallback | Avinoam |
| POST | `/api/coach/ask` | AI coach concept Q&A chat, with fallback | Akiva |
| UI | initial screen | Market table, portfolio summary, trade modal, price chart, coach feedback, Start over | Nachman / Akiva / Avinoam |

### POST /api/trades

Request:

```json
{ "type": "BUY", "symbol": "AAPL", "shares": 2 }
```

`type` must be `BUY` or `SELL`, `symbol` is a 1–10 letter ticker (case-insensitive), and `shares` must be a positive number up to 1,000,000. A successful trade returns `201 Created` with the new `trade` and the recalculated `portfolio`, which is the same shape as `GET /api/portfolio`.

Invalid input, unknown or inactive symbols, insufficient cash, and insufficient shares return `400` with a readable `detail`. Database failures return `502` or `503`.

An optional `clientOrderId` (8–64 letters, digits or dashes) makes the request idempotent: a retry with the same id returns `200` with `duplicate: true` and the original trade instead of executing it twice. This requires `007_trade_client_order_id.sql` in Supabase. Failed trades roll cash and holdings back.

### Other endpoints

- `GET /api/stocks/{symbol}/history` returns `simulated: true`, daily closes ending at the current price, plus `low`, `high` and `changePercent`. Periods: `1w`, `1m`, `1y`.
- `GET /api/coach/feedback` uses Gemini when `GEMINI_API_KEY` is configured; otherwise it returns `available: false` with a rule-based `tip`. A missing key or AI failure never blocks a trade.
- `POST /api/coach/ask` takes `{ "question": "What is a P/E ratio?" }` (up to 300 characters) and answers investing-concept questions with Gemini, with no-advice and on-topic rules. Without a key, or if the AI fails, it returns `available: false` and, for common concepts, a built-in glossary `tip`. An empty question returns `400`.
- `POST /api/balance/reset` clears holdings and trades and restores cash to the 100,000 starting budget. The UI asks for confirmation before calling it.

## Team and roles

- Product Owner and team lead: **Nachman Bensoussan** — sprint planning and sprint review documentation in the Azure DevOps wiki.
- Scrum Master: **Akiva Kochav** — daily scrum and sprint retrospective documentation in the Azure DevOps wiki.
- Developers: **Avinoam Muller**, **Yehouda Lejdstrom**.
- All members: document work, break it into tasks, estimate effort.

Stage 3 task branches (completed and merged through PRs #1–#4; kept here for history):

| Branch | Task |
|---|---|
| `nachman/initial-screen` | Build the initial screen and wire it to the API |
| `akiva/get-stocks` | Implement `GET /api/stocks` |
| `yehouda/post-trades` | Originally assigned `POST /api/trades`; superseded by `nachman/post-trades` while Yehouda was unavailable |
| `avinoam/portfolio-schema` | Implement `GET /api/portfolio`; own schema and seed data |
| `nachman/post-trades` | Implement `POST /api/trades` (temporary cover for Yehouda) |

Each branch contains a `HANDOFF.md` with acceptance criteria. Members implement their own task, commit from their own GitHub account, and open their own pull request.

## Work-item linking (Azure Boards ↔ GitHub)

The Azure DevOps project is connected to this repository through the Azure Boards GitHub App. Azure shows only changes that are linked to a work item, so these rules are mandatory:

1. **No work without a task.** Every change starts from a Task in the Azure Boards backlog.
2. **One branch per task**, created from the task itself (Development → Create a GitHub branch), based on `main`, named:

   ```text
   feature/<task-id>-<short-description>
   ```

   Example: `feature/123-login-page`. If the branch is created in GitHub instead, the `AB#` rules below still link it.
3. **Every commit message includes `AB#<task-id>`:**

   ```bash
   git commit -m "feat: add login form validation AB#123"
   ```

4. **Every pull request title or description includes `Fixes AB#<task-id>`.** When the PR is merged, the task moves to Done (Closed) automatically.
5. Task state in Azure: set the task (and its user story) to **Active** when you start, fill in the actual hours when you finish, and set the task to **Closed**. When all tasks of a user story are closed, set the story to **Resolved**, and to **Closed** after its tests pass.

## Branch and pull-request policy

1. `main` is protected: no direct pushes. Every change goes through a pull request.
2. Branch names follow `feature/<task-id>-<short-description>` (see above).
3. A pull request needs **at least one approving review from another member**. The author may not merge their own PR. The team lead (Nachman) approves merges to `main`.
4. Use **squash merge**, delete the branch after merging, and write conventional commit messages (`feat:`, `fix:`, `docs:`, `test:`, `chore:`) that end with `AB#<task-id>`.
5. Required checks before merge: frontend build, backend import check, `docker compose config`.
6. PR description must include: `Fixes AB#<task-id>`, what changed, how to test, database changes, and a screenshot for UI changes.
7. Open a draft PR early, merge at least daily, and keep PRs small.
8. Secrets live only in local `.env`; `.env.example` contains names only.

### Daily workflow

```bash
git fetch origin
git switch feature/123-login-page      # the branch created from your task
git pull --ff-only origin main         # keep your branch current
# make changes
git add .
git commit -m "feat: add login form AB#123"
git push -u origin feature/123-login-page
gh pr create --title "Add login form" --body "Fixes AB#123"
```

At the end of each sprint the team tags a release on `main` (releases: `v0.1-sprint1`, `v0.2-sprint2`, `v1.0-sprint3`).

## Tests

### Backend unit tests (pytest)

```bash
docker compose run --rm backend sh -c "pip install -q -r requirements-dev.txt && pytest -q"
```

### System / integration tests (Playwright, Stage 5)

The `e2e/` folder holds one file per test case (TC01-TC10, linked to Azure Test Cases #532-#541) and `run_all_tests.py`, which runs them all. The latest documented run is on the wiki page **סיכום בדיקות**.

1. Start the app: `docker compose up -d --build`
2. Run all 10 tests: `docker compose --profile test run --rm e2e`

Without Docker: `pip install playwright requests`, `playwright install chromium`, then `python e2e/run_all_tests.py` while the app runs on <http://localhost:5173>.

## Verification checklist

- `docker compose up --build` starts both containers without errors.
- `GET http://localhost:8000/api/health` returns `status: ok` and reports the DB mode.
- The screen at <http://localhost:5173> loads, shows the market table and portfolio, and a buy/sell updates cash and holdings.
- Backend unit tests pass (`pytest -q`).
- All 10 Playwright tests pass (`docker compose --profile test run --rm e2e`).
- Each new commit and PR is linked to its Azure Boards task (`AB#<task-id>`), and the link appears on the task card.
