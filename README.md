# Support Ticket Triage API

A role-based REST API for managing customer support tickets. An LLM classifies each ticket (category, priority, sentiment), drafts a reply and suggests the team that should handle it. AI processing runs as a background job, and every LLM call is logged with its cost and latency.

**Live demo:** `<add URL after deploy>` | **API docs:** `<live URL>/docs` | **Demo video:** `<add link>`

![CI](https://github.com/<your-username>/ticket-triage-api/actions/workflows/ci.yml/badge.svg)

---

## Features

- JWT authentication with access and refresh tokens, and password hashing
- Role-based access control: `admin`, `agent`, `customer`
- Ticket CRUD with pagination and filters (status, priority, category)
- Rate limiting on login and ticket creation; idempotency keys on ticket creation
- LLM triage returning JSON validated by Pydantic, with retries on invalid output
- Background job queue (PostgreSQL-backed) with job status tracking
- Per-call LLM cost and latency logging, plus an admin stats endpoint
- Structured JSON logs with request IDs and a `/health` endpoint
- Dockerized (API, worker, database) with CI on GitHub Actions

## Tech stack

| Area | Tools |
|---|---|
| API | FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy 2, Alembic |
| LLM | `<Gemini / OpenAI>` API |
| Testing | Pytest (LLM calls mocked) |
| DevOps | Docker, Docker Compose, GitHub Actions, Ruff |
| Hosting | `<Render / Railway>` |

## Architecture

![Architecture diagram](docs/architecture.png)

```
Client --> FastAPI (auth, RBAC, rate limit) --> PostgreSQL
                         |                          ^
                         | enqueue job              | read/write
                         v                          |
                   ai_jobs table  <-- Worker -------+
                                        |
                                        v
                                   LLM provider
                          (validate JSON, retry, log cost/latency)
```

**Flow**

1. A customer creates a ticket (`POST /tickets`).
2. An agent triggers triage (`POST /tickets/{id}/triage`), which creates a `pending` job.
3. The worker picks up the job, calls the LLM and validates the response with Pydantic. It retries up to 2 times if the output is invalid.
4. The result is saved on the ticket, the job is marked `done` or `failed`, and the call is logged.
5. The agent polls `GET /jobs/{id}` and reads the updated ticket.

## Design decisions

- **DB-backed job queue instead of Celery/Redis:** fewer moving parts for a small project, and job state is easy to inspect. Trade-off: polling adds latency and it will not scale like a real broker.
- **Pydantic validation of LLM output:** the model is never trusted to return clean JSON. Invalid output triggers a capped retry, then the job fails with a stored error.
- **Ticket text treated as data:** the prompt separates instructions from customer text to reduce prompt-injection risk.
- **Idempotency keys:** retried client requests do not create duplicate tickets.

## Getting started

### Prerequisites

Docker and Docker Compose. For running without Docker: Python 3.11+ and PostgreSQL.

### Run with Docker

```bash
git clone https://github.com/<your-username>/ticket-triage-api.git
cd ticket-triage-api
cp .env.example .env        # fill in JWT_SECRET and LLM_API_KEY
docker compose up --build
```

The API runs at `http://localhost:8000` and the docs at `http://localhost:8000/docs`. Migrations run automatically on startup.

Create sample users and tickets:

```bash
docker compose exec api python scripts/seed.py
```

### Run locally (without Docker)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
# in another terminal
python -m app.workers.job_runner
```

### Environment variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `JWT_SECRET` | Secret used to sign tokens |
| `ACCESS_TOKEN_MINUTES` | Access token lifetime |
| `REFRESH_TOKEN_DAYS` | Refresh token lifetime |
| `LLM_API_KEY` | Key for the LLM provider |
| `LLM_MODEL` | Model name used for triage |
| `LLM_INPUT_COST_PER_1K` / `LLM_OUTPUT_COST_PER_1K` | Used to compute cost per call |

Never commit `.env`. Only `.env.example` (names, no real values) is tracked.

## API overview

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/auth/register` | public | Create an account |
| POST | `/auth/login` | public | Get access and refresh tokens |
| POST | `/auth/refresh` | public | Get a new access token |
| POST | `/tickets` | customer | Create a ticket |
| GET | `/tickets` | any user | List tickets (customers see their own; agents/admins see all). Supports `page`, `page_size`, `status`, `priority`, `category` |
| GET | `/tickets/{id}` | owner, agent, admin | Get one ticket |
| PATCH | `/tickets/{id}` | agent, admin | Update status or assignment |
| POST | `/tickets/{id}/triage` | agent, admin | Enqueue AI triage |
| GET | `/jobs/{id}` | agent, admin | Check job status |
| GET | `/admin/llm-stats` | admin | Total cost, average latency, failure rate |
| GET | `/health` | public | Health check |

Example requests and responses are in [`docs/api-examples.md`](docs/api-examples.md).

**Triage output**

```json
{
  "category": "billing",
  "priority": "high",
  "sentiment": "frustrated",
  "assigned_team": "payments",
  "draft_reply": "..."
}
```

## Database

Tables: `users`, `tickets`, `ai_jobs`, `llm_call_logs`, `refresh_tokens`.
Indexes on `tickets(status, priority)`, `tickets(customer_id)` and `ai_jobs(status)`.

## Testing

```bash
pytest -v
```

Tests run against a separate test database. All LLM calls are mocked, including a bad-JSON case that checks retry behaviour, so tests are fast and free. They cover auth, role rules, ticket CRUD, pagination, idempotency, job flow and LLM logging.

CI (`.github/workflows/ci.yml`) runs Ruff, Pytest with a PostgreSQL service, and a Docker image build on every push and pull request.

## Project structure

```
app/
├── core/        config, security, logging, middleware, rate limiting
├── db/          engine, session, base
├── models/      SQLAlchemy models
├── schemas/     Pydantic schemas
├── api/         dependencies and routes
├── services/    business logic, LLM client, triage
└── workers/     background job runner
alembic/         migrations
tests/           pytest suite
scripts/         seed data, DB wait script
docs/            architecture diagram, API examples, failure log
```

## What broke and how I fixed it

_Fill this in as you build. Example format:_

| Problem | Cause | Fix |
|---|---|---|
| `<e.g. LLM returned text around the JSON>` | `<model added commentary>` | `<stricter prompt + parse/validate + retry>` |
| `<e.g. duplicate tickets on retry>` | `<no idempotency>` | `<idempotency key with unique constraint>` |

More detail in [`docs/what-broke.md`](docs/what-broke.md).

## Known limitations and next steps

- Polling worker adds delay; a broker (Redis + a task queue) would be the next step at scale
- Rate limiter is basic; a shared store would be needed across multiple API instances
- No email integration or file attachments
- Triage quality is not formally evaluated here (see my RAG project for evaluation work)

## Author

`<SrimanNarayan>` | `<LinkedIn>` | `<srimann798@gmail.com>`
