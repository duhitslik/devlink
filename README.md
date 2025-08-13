# DevLink – Scalable URL Shortener & Analytics

Production-ready URL shortener with **custom aliases**, **expiry**, **real-time analytics**, **JWT auth**, **rate limiting**, and **Dockerized** deployment.

## Features
- User registration & login (JWT, hashed passwords)
- Create short links with custom alias or auto-generated
- Optional expiry per link
- Redirect service `/r/{alias}` with analytics (clicks, referrer, user-agent, IP)
- Link analytics APIs (total clicks, daily breakdown)
- Global & per-user **rate limiting** via Redis
- Postgres + SQLAlchemy models; tables auto-created on startup
- Dockerized with `docker-compose` (API + Postgres + Redis)

## Tech
- Python **FastAPI**
- **PostgreSQL** + SQLAlchemy
- **Redis** (rate limiting)
- JWT auth (python-jose) + passlib[bcrypt]
- Uvicorn ASGI server

## Quickstart (Docker)
```bash
cp .env.example .env   # edit secrets if you want
docker-compose up --build
# API: http://localhost:8000/docs
```
Create a user:
- `POST /auth/register` {email, password}
- `POST /auth/login` -> returns `access_token`

Create a short link:
- `POST /links` (Authorization: Bearer <token>)
```json
{ "target_url": "https://example.com", "alias": "my-link", "expires_in_days": 7 }
```
Redirect:
- Open `http://localhost:8000/r/my-link`

Analytics:
- `GET /analytics/my-link/summary` (auth)
- `GET /analytics/my-link/daily` (auth)

## Local (without Docker)
```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Start Postgres & Redis locally or update .env to point to your instances
uvicorn app.main:app --reload
```

## Deploy
- Works on Render/Heroku/Fly.io. Provide env vars and run `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
- For persistent DB/Redis, use managed Postgres/Redis add-ons.

## Project Structure
```
app/
  core/        # config, security
  models/      # SQLAlchemy models
  routers/     # API routers: auth, links, analytics, redirect
  schemas/     # Pydantic schemas
  services/    # DB/session, rate limiter
  utils/       # helpers (alias generator, ip parse)
```
