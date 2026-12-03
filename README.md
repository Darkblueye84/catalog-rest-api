# Catalog REST API

Production-style product catalog HTTP API for **Darkblueye84 / Vincenzo Caggiula**. Built with **FastAPI**, **SQLAlchemy 2.0**, and **PostgreSQL**, with optional SQLite for local development and tests.

## Architecture

```
Client ──► Uvicorn ──► FastAPI (main)
              │           ├── middleware: structured JSON access logs
              │           ├── /health, /ready, /metrics
              │           └── /api/v1/* (categories, items)
              └──► SQLAlchemy ──► PostgreSQL (or SQLite)
```

- **Routers** (`app/routers/`): HTTP layer for categories and items.
- **Services** (`app/services/catalog.py`): business rules, soft delete, conflicts.
- **Models** (`app/models.py`): `Category`, `Item`, `ApiKey` with timestamps and soft delete.
- **Auth**: `X-API-Key` header validated against hashed keys in `api_keys` (optional when `REQUIRE_AUTH=false`).

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

export DATABASE_URL=sqlite+pysqlite:///./catalog.db
export REQUIRE_AUTH=false
uvicorn app.main:app --reload

python scripts/seed.py   # optional demo data + API key
```

With Docker Compose (Postgres + API):

```bash
docker compose up --build
```

## API overview

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness |
| GET | `/ready` | DB readiness |
| GET | `/metrics` | Simple request counters |
| GET/POST | `/api/v1/categories` | List (paginated) / create |
| GET/PATCH/DELETE | `/api/v1/categories/{id}` | Read / partial update / soft delete |
| GET/POST | `/api/v1/items` | List with `category_id`, `sku`, `q` filters |
| GET/PATCH/DELETE | `/api/v1/items/{id}` | Read / partial update / soft delete |

List endpoints support `limit`, `offset`, and return `total`.

See [docs/API.md](docs/API.md) for request/response examples.

## Authentication

When `REQUIRE_AUTH=true` (default in production), send:

```http
X-API-Key: <your-plaintext-key>
```

Keys are stored as SHA-256 hashes. Use `scripts/seed.py` to generate a development key.

## Tests

```bash
make test
```

Uses in-memory SQLite and disables auth unless a test explicitly enables it.

## License

MIT — see [LICENSE](LICENSE).