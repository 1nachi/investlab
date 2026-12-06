# InvestLab — Smart Investment Simulator

InvestLab is a web application that lets beginners practise investing with virtual money. It is an educational simulation only: **no real money is used, no real trades are executed, and nothing here is investment advice.**

This repository contains the Stage 3 development infrastructure: a React frontend, a Python FastAPI backend, a shared Supabase database, and Docker Compose to run everything together.

## Links

- Azure DevOps wiki (sprint planning, daily scrum, reviews, retrospectives): <https://dev.azure.com/nbensous/YYY-InvestLab/_wiki/wikis/YYY-InvestLab.wiki/>
- Azure Boards backlog (Epic → Feature → User Story → Task): <https://dev.azure.com/nbensous/YYY-InvestLab/_backlogs/>

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Backend | Python, FastAPI, uvicorn |
| Database | Supabase (Postgres), accessed server-side only |
| Local runtime | Docker Compose |

Gemini AI and Finnhub market data are intentionally deferred to later sprints. This stage uses seeded stock data so the team can verify the full path **frontend → backend → database** first.

## Prerequisites

- Docker Engine / Docker Desktop
- Git and GitHub CLI (`gh`)
- A Supabase project shared by the team (free tier is enough)

## Setup for a new team member

1. Clone the repository:

   ```bash
   gh repo clone 1nachi/investlab
   cd investlab
   ```

2. Create your local secrets file. It is gitignored and must never be committed:

   ```bash
   cp .env.example .env
   ```

3. Create the database schema in Supabase:

   - Open your Supabase project → **SQL Editor**.
   - Run `backend/sql/001_schema.sql`.
   - Run `backend/sql/002_seed.sql`.
   - Copy the project URL and **service-role** key from Supabase → **Project Settings → API** into `.env` as `SUPABASE_URL` and `SUPABASE_SERVICE_KEY`. The service-role key belongs on the backend only; never put it in frontend code or commit it.

   If `.env` is left empty, the backend starts in **demo mode** with in-memory seeded data. This is useful for checking Docker and the UI, but the team must use Supabase for shared data.

4. Build and start everything:

   ```bash
   docker compose up --build
   ```

5. Open the app at <http://localhost:5173>. The API is available at <http://localhost:8000/api/health>.

6. Stop the stack with `docker compose down`.

## API

| Method | Endpoint | Purpose | Owner |
|---|---|---|---|
| GET | `/api/health` | Infrastructure and DB connectivity check | shared |
| GET | `/api/stocks` | List stocks from the database | Akiva |
| GET | `/api/portfolio` | Portfolio summary, holdings and recent trades | Avinoam |
| POST | `/api/trades` | Buy/sell shares, updating cash and holdings | Nachman (covering Yehouda) |
| UI | initial screen | Market table, portfolio summary, trade modal | Nachman |

### POST /api/trades

Request:

```json
{ "type": "BUY", "symbol": "AAPL", "shares": 2 }
```

`type` must be `BUY` or `SELL`, `symbol` is a 1–10 letter ticker (case-insensitive), and `shares` must be a positive number up to 1,000,000. A successful trade returns `201 Created` with the new `trade` and the recalculated `portfolio`, which is the same shape as `GET /api/portfolio`.

Invalid input, unknown or inactive symbols, insufficient cash, and insufficient shares return `400` with a readable `detail`. Database failures return `502` or `503`.

## Team and roles

- Product Owner: **Nachman Bensoussan** — sprint planning and sprint review documentation in the Azure DevOps wiki.
- Scrum Master: **Akiva Kochav** — daily scrum and sprint retrospective documentation in the Azure DevOps wiki.
- All members: document work, break it into tasks, estimate effort.

Stage 3 task branches (created from `main`):

| Branch | Task |
|---|---|
| `nachman/initial-screen` | Build the initial screen and wire it to the API |
| `akiva/get-stocks` | Implement `GET /api/stocks` |
| `yehouda/post-trades` | Originally assigned `POST /api/trades`; superseded by `nachman/post-trades` while Yehouda is unavailable |
| `avinoam/portfolio-schema` | Implement `GET /api/portfolio`; own schema and seed data |
| `nachman/post-trades` | Implement `POST /api/trades` (temporary cover for Yehouda) |

Each branch contains a `HANDOFF.md` with acceptance criteria. Members implement their own task, commit from their own GitHub account, and open their own pull request.

## Branch and pull-request policy

1. `main` is protected: no direct pushes. Every change goes through a pull request.
2. Work on one branch per task, named `<member>/<short-task>`.
3. A pull request needs **at least one approving review from another member**. The author may not merge their own PR.
4. Use **squash merge**, delete the branch after merging, and write conventional commit messages (`feat:`, `fix:`, `docs:`, `chore:`).
5. Required checks before merge: frontend build, backend import check, `docker compose config`.
6. PR description must include: what changed, how to test, database changes, and a screenshot for UI changes. Add the Azure Boards work-item link when one exists.
7. Open a draft PR early, merge at least daily, and keep PRs small.
8. Secrets live only in local `.env`; `.env.example` contains names only.

### Daily workflow

```bash
git fetch origin
git switch nachman/initial-screen      # use your assigned branch
git pull --ff-only origin main         # keep your branch current
# make changes
git add .
git commit -m "feat: add market table"
git push -u origin nachman/initial-screen
gh pr create --fill                    # first PR for the branch
```

After being added as a collaborator, a member can push directly to their assigned branch. Otherwise, fork the repo and open a PR from your fork.

## Verification checklist

- `docker compose up --build` starts both containers without errors.
- `GET http://localhost:8000/api/health` returns `status: ok` and reports the DB mode.
- The screen at <http://localhost:5173> loads and displays the API status.
- Each member's branch implements one DB-backed request and is merged through an approved PR.
