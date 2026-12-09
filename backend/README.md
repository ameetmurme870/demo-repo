# BizPilot Backend

Lean, modular FastAPI backend for **BizPilot (SA03)**.

## Quick Start (Local)

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload
```

## Supabase Setup (Section 27A)

1. Create a Supabase project (dev/prod separate).
2. Set `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `SUPABASE_JWKS_URL`, `SUPABASE_DB_POOLER_URL`, and `SUPABASE_DB_DIRECT_URL` in `.env` (never commit `.env`).
3. Run `alembic upgrade head` — this applies all tables and `app/db/rls_policies.sql` (enabling `pgvector`, `pg_trgm`, `pgcrypto`, RLS on every table, and private Storage bucket policies).
4. Create private Storage buckets: `invoices`, `receipts`, `voice-notes`, `product-images`.

## Quality & Tests

```bash
pytest
ruff check app tests
mypy app
```
