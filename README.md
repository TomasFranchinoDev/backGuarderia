# Boat Storage Management - Backend

## Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set environment variables:**
```bash
cp .env.example .env
# Edit .env with your Supabase DATABASE_URL
```

3. **Run the server:**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

- `GET /` - API status
- `GET /clients/{phone}` - Get client info and debt status
- `POST /webhook/generate-monthly-debt` - Generate monthly payments (requires `x-webhook-secret` header; called from the admin panel)
- `GET /docs` - Interactive API docs

## Deploy to Vercel

Vercel detects FastAPI automatically (`app` in `main.py`, dependencies from `requirements.txt`, Python version from `.python-version`). No `vercel.json` is needed.

1. In Vercel: **Add New → Project** and import this GitHub repo. Framework preset: FastAPI. Root directory: `/`.
2. Set environment variables (see `.env.example`):
   - `DATABASE_URL` — Supabase **Transaction pooler** URL (port 6543). The direct connection (port 5432) is IPv6-only and won't work from Vercel.
   - `ADMIN_SECRET`
   - `WEBHOOK_SECRET` — required; without it the generate-debt endpoint returns 403.
   - `MONTHLY_FEE`
3. **Settings → Functions → Function Region**: pick the region closest to the Supabase project.
4. Deploy and check `https://<project>.vercel.app/docs`.
5. Point the frontend's `NEXT_PUBLIC_API_URL` to the new URL and redeploy the frontend.

Notes:
- SQLAlchemy uses `NullPool`: connection pooling is done by Supabase (Supavisor).
- Tables are not created on startup. For a fresh local database set `INIT_DB_ON_STARTUP=true`.
- Rate limiting (slowapi) is in-memory per instance, so limits are approximate on serverless.
