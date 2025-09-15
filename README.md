# Stocky Backend - FastAPI Implementation (Assignment)

**Stack:** Python 3.10+, FastAPI, SQLAlchemy, PostgreSQL (config via DATABASE_URL)

## What's included
- `main.py` - FastAPI app with the required endpoints:
  - POST `/reward`
  - GET `/today-stocks/{user_id}`
  - GET `/historical-inr/{user_id}`
  - GET `/stats/{user_id}`
  - GET `/portfolio/{user_id}` (bonus)
- `models.py` - SQLAlchemy models (Users, Rewards, Ledger)
- `schemas.py` - Pydantic request/response schemas
- `database.py` - DB connection (SQLAlchemy engine + session)
- `services/price_service.py` - mock hourly price provider (random)
- `migrations.sql` - SQL script to create the schema in PostgreSQL
- `requirements.txt` - Python dependencies
- `README.md` - this file

## Quick start (local development)
1. Create a Python virtualenv and activate it:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Create a PostgreSQL database and set the DATABASE_URL environment variable. Example:
   ```bash
   export DATABASE_URL="postgresql://user:password@localhost:5432/stocky"
   ```
3. Run the SQL in `migrations.sql` to create tables.
4. Start the app:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```
5. Open API docs at: `http://localhost:8000/docs`

## Notes / design choices
- Stock quantities use `NUMERIC(18,6)` and INR amounts use `NUMERIC(18,4)` as required.
- A simple mock price service is included; it's deterministic-random for reproducible demos.
- Idempotency: `reward_idempotency_key` supported in POST /reward to avoid duplicate/replay events.
- Ledger implements a simple double-entry pattern in `ledger` table.
- Historical INR calculation uses stored reward events and fetches price snapshots (mock).

