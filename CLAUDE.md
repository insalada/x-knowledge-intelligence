# CLAUDE.md — X-RAG Knowledge Graph App

> This file is read automatically by Claude Code when launched in this directory.
> It provides project context, conventions, and frequently used commands.

---

## What this project does

A RAG (Retrieval-Augmented Generation) application that:
1. **Ingests** posts from X (Twitter) from selected accounts via periodic scraping
2. **Stores** posts as embeddings in Qdrant and as a knowledge graph in Neo4j
3. **Generates** daily summaries with the Claude API and optionally publishes them as an X thread
4. **Exposes** a web interface (React) where users can run semantic queries and visualise
   the relationship graph between accounts and topics

Deployed on **K3s on Hetzner** with **Traefik** as ingress and **GitHub Actions** for CI/CD.

---

## Service architecture

```
services/
├── rag-api/       FastAPI · LangChain · Qdrant              port 8001
├── graph-api/     FastAPI · neo4j-driver                     port 8002
├── admin-api/     FastAPI · SQLAlchemy · Alembic             port 8003
├── workers/       Celery tasks (scraper, embedder, graph_builder, daily_summary)
└── frontend/      React 18 + Vite + Tailwind + Cytoscape.js

infra/
└── helm/x-rag/    Helm chart for K3s deployment

docker-compose.yml Full local stack (development)
```

---

## Technology stack

| Layer | Technology |
|---|---|
| Backend language | Python 3.12 |
| API framework | FastAPI (async/await) |
| Validation | Pydantic v2 |
| ORM | SQLAlchemy 2.0 |
| Migrations | Alembic |
| Task queue | Celery + Redis |
| Scheduler | Celery Beat |
| Vector DB | Qdrant (`qdrant-client`) |
| Graph DB | Neo4j (`neo4j` Python driver) |
| Relational DB | PostgreSQL 16 |
| Cache / Broker | Redis |
| Embeddings | `sentence-transformers` (local, no API cost) |
| LLM | Claude API via `anthropic` SDK |
| RAG | LangChain |
| X scraping | `ntscraper` + Playwright (fallback) |
| Frontend | React 18 + Vite + TypeScript + TailwindCSS |
| Graph viz | Cytoscape.js |
| Ingress | Traefik v3 (K3s built-in) |
| K8s distro | K3s (Hetzner CX31, ~EUR 11/month) |
| DNS / CDN | Cloudflare (free tier) |
| CI/CD | GitHub Actions |
| Containers | Docker · GitHub Container Registry (ghcr.io) |

---

## Code conventions

### Python (backend + workers)
- **Always** use async/await in FastAPI endpoints and all database I/O
- **Mandatory type hints** on every function (mypy strict mode)
- **Pydantic v2** for all request/response/config models
- **Repository pattern** for database access — no raw queries in endpoints
- **Dependency injection** via `FastAPI Depends()` for DB sessions, settings, etc.
- **Settings** with `pydantic-settings` reading from env vars; never hardcode secrets
- **Structured logging** with `structlog`; never use `print()`
- Formatting: `ruff format` + `ruff check` (replaces black + flake8 + isort)

```python
# Example of a correct endpoint
from fastapi import APIRouter, Depends
from app.core.deps import get_qdrant_client
from app.schemas.query import QueryRequest, QueryResponse

router = APIRouter()

async def search_posts(
    request: QueryRequest,
    qdrant=Depends(get_qdrant_client),
) -> QueryResponse:
    """Run a semantic search over indexed posts.

    Generates an embedding for the query and retrieves the top-k most
    relevant posts from Qdrant.
    """
    ...
```

### TypeScript / React (frontend)
- Functional components with hooks only; no class components
- Props always typed with TypeScript interfaces
- Styles with **TailwindCSS** utility classes; no CSS modules or styled-components
- API calls with **React Query** (`@tanstack/react-query`) for caching and loading states
- No `any` in TypeScript

---

## Frequently used commands

### Local development
```bash
docker-compose up -d              # start all databases and services
docker-compose logs -f rag-api    # follow logs for a specific service
docker-compose down               # stop everything
```

### Database
```bash
# From services/admin-api/
alembic upgrade head                                  # apply migrations
alembic revision --autogenerate -m "describe_change"  # create migration
docker-compose exec postgres psql -U xrag -d xrag     # connect to DB
```

### Celery workers
```bash
# From services/workers/
celery -A workers.app worker --loglevel=info --concurrency=2
celery -A workers.app beat --loglevel=info
celery -A workers.app flower   # monitor (requires flower)
```

### Tests
```bash
pytest -v --asyncio-mode=auto               # run tests
pytest --cov=app --cov-report=term-missing  # with coverage
npm run test        # vitest (frontend)
npm run type-check  # tsc --noEmit
```

### Linting
```bash
ruff check . --fix && ruff format . && mypy .   # Python
npm run lint                                     # eslint (frontend)
```

---

## Required environment variables

Create a `.env` file at the repo root (already in `.gitignore`):

```bash
ANTHROPIC_API_KEY=sk-ant-...
X_API_KEY=...                    # optional — only needed to publish posts

POSTGRES_URL=postgresql+asyncpg://xrag:xrag@localhost:5432/xrag
QDRANT_URL=http://localhost:6333
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=changeme
REDIS_URL=redis://localhost:6379/0

EMBEDDING_MODEL=all-MiniLM-L6-v2
LLM_MODEL=claude-sonnet-4-5
SCRAPING_CRON=0 2 * * *
SUMMARY_CRON=0 20 * * *
RATE_LIMIT_PER_MINUTE=10
```

---

## How to work with Claude Code on this project

### Iteration principle — phase by phase

Do not implement Phase 2 until Phase 1 works locally with docker-compose.

```
Phase 1  docker-compose.yml (all DBs) → admin-api CRUD → scraper_worker
Phase 2  embedder_worker → rag-api semantic search → Claude API integration
Phase 3  graph_builder_worker → graph-api → React frontend + Cytoscape.js
Phase 4  daily_summary_worker → Helm charts → GitHub Actions → Hetzner deploy
```

### Prompting patterns that work well

```
# Be explicit about phase and file:
"I'm on Phase 1. Generate docker-compose.yml with PostgreSQL, Qdrant,
Neo4j and Redis, with healthchecks and persistent volumes."

"I'm implementing scraper_worker. Generate scrape_account(username: str)
in workers/tasks/scraper.py using ntscraper, saving posts to raw_posts."

# Always request tests:
"...and generate the pytest tests for this function too."

# Ask for explanations:
"Why asyncpg instead of the standard psycopg2 driver?"
```

### Debugging checklist

1. Paste the **full** error — not just the last line
2. State which phase you are on and the exact command you ran
3. For container errors: `docker-compose logs <service>`

---

## PostgreSQL schema

```sql
CREATE TABLE x_accounts (
    id           SERIAL PRIMARY KEY,
    username     VARCHAR(50) UNIQUE NOT NULL,
    display_name VARCHAR(100),
    active       BOOLEAN DEFAULT TRUE,
    created_at   TIMESTAMP DEFAULT NOW()
);

CREATE TABLE raw_posts (
    id         BIGSERIAL PRIMARY KEY,
    x_id       VARCHAR(30) UNIQUE NOT NULL,
    account_id INTEGER REFERENCES x_accounts(id),
    content    TEXT NOT NULL,
    likes      INTEGER DEFAULT 0,
    retweets   INTEGER DEFAULT 0,
    replies    INTEGER DEFAULT 0,
    posted_at  TIMESTAMP NOT NULL,
    scraped_at TIMESTAMP DEFAULT NOW(),
    embedded   BOOLEAN DEFAULT FALSE,   -- processed by embedder_worker?
    graphed    BOOLEAN DEFAULT FALSE    -- processed by graph_builder_worker?
);

CREATE TABLE daily_summaries (
    id          SERIAL PRIMARY KEY,
    date        DATE UNIQUE NOT NULL,
    content     TEXT NOT NULL,
    x_thread_id VARCHAR(30),
    graph_image BYTEA,
    created_at  TIMESTAMP DEFAULT NOW()
);
```

---

## Key design notes

- **Neo4j nodes**: `User`, `Topic`, `Hashtag`. Relationships: `MENTIONS`, `RETWEETS`, `REPLIES_TO`, `DISCUSSES`.
- **Qdrant collection**: `x_posts`. Metadata per vector: `account_id`, `posted_at`, `x_id`, `likes`, `retweets`.
- **Claude API**: use ONLY in `graph_builder_worker` (entity extraction) and `daily_summary_worker` (summarisation). Keep embeddings local with `sentence-transformers` to minimise costs.
- **Traefik rate limit**: Middleware in namespace `x-rag-prod`, counters stored in Redis for cross-replica consistency.
- **Never** commit `.env` or secrets to git. Use GitHub Secrets for CI/CD and K8s Secrets in production.
