# Tennis Udine API

Minimal FastAPI backend to manage community tennis matches in Udine with ELO-based rankings, REST endpoints, and Postgres persistence.

## Features

- JWT authentication with password hashing, refresh tokens and logout endpoint.
- Password policy enforcement (uppercase/lowercase/number) and rate limiting on auth endpoints.
- Configurable rating engine (ELO by default, switchable to Glicko-2 with rating deviation + volatility tracking).
- Core entities: users, profiles, ratings, courts, matches, match participants, rating history.
- Match flow: create → accept → report → confirm → automatic ELO recalculation.
- Leaderboard filtered by city (and optionally surface).
- Initial questionnaire mapping to 5 skill bands for starting ELO.
- Matchmaking suggestions within configurable rating range per city, now filterable by surface, availability slots, and recent history.
- Match creation flow with auto court suggestions, notification preferences, and invitation lifecycle.
- Ready to extend toward Glicko-2 (model hooks + rating history already in place).
- Structured logging (structlog) and Prometheus metrics endpoint (`/metrics`).

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL instance (local or hosted, e.g. Neon/Supabase). Create an empty database (default name `tennis_udine`).

### Installation

```bash
python -m venv .venv
.\.venv\Scripts\activate  # Windows PowerShell
pip install -r requirements.txt
```

Create a `.env` file (copy `.env.example` once you generate it) with:

```
DATABASE_URL=postgresql+psycopg://user:password@host:5432/tennis_udine
JWT_SECRET_KEY=super-long-secret
JWT_REFRESH_SECRET_KEY=super-long-refresh-secret
ACCESS_TOKEN_EXPIRE_MINUTES=1440
REFRESH_TOKEN_EXPIRE_MINUTES=10080
RATING_ALGORITHM=elo
GLICKO_DEFAULT_RATING_DEVIATION=350
GLICKO_DEFAULT_VOLATILITY=0.06
GLICKO_TAU=0.5
GLICKO_MIN_RATING_DEVIATION=30
```

All environment variables map to `app.config.Settings`.

### Database

Run metadata creation once:

```bash
python -m app.database
```

Or wire up Alembic migrations (recommended for production).

### Run API

```bash
uvicorn app.main:app --reload
```

Swagger docs available at `http://localhost:8000/docs`.
Metrics scrape endpoint: `http://localhost:8000/metrics`.
Auth endpoints:
- `/api/auth/token` (login, returns access + refresh tokens)
- `/api/auth/refresh` (exchange refresh token for new access token)
- `/api/auth/logout` (stateless logout for clients)
- Registration enforces mixed-case + numeric passwords; login is limited to 5 requests/minute and refresh to 10 requests/5 minutes.
- Set `RATING_ALGORITHM=glicko2` to enable Glicko-2 updates (defaults keep working with ELO).

### Docker

Build and run the API locally with Docker:

```bash
docker build -t tennis-udine-api .
docker run --rm -p 8000:8000 --env-file .env tennis-udine-api
```

### Deploy to Render

- The repository ships with `render.yaml` (Infrastructure as Code) targeting a Docker-based web service.  
- Push to GitHub, import the repo in Render, and the platform will build using the provided `Dockerfile`.  
- Configure environment variables in Render’s dashboard (all secrets marked `sync: false` in `render.yaml`).

### Rating Engine

- `ELO` (default): adaptive K-factor based on matches played and rating tiers.
- `Glicko-2`: tracks rating deviation/volatility. Configure via `.env` and all new/updated ratings will switch automatically.

### Frontend (Next.js 14 + Tailwind CSS)

Located in `frontend/`, includes React Query hooks y Tailwind CSS con páginas: Login, Registro, Cuestionario, Explorar, Matchmaking, Match detail, Match create y Ranking con panel de rating personal.

```bash
cd frontend
npm install
npm run dev
```

Configure `frontend/.env.local` con `NEXT_PUBLIC_API_BASE_URL` apuntando al backend (por defecto `http://localhost:8000/api`). La app usa React Query (`@tanstack/react-query`) y Tailwind CSS para cachear solicitudes, manejar estados y renderizar UI responsiva.

## Project Structure

```
app/
  api/                # Route handlers
  services/           # Domain services (ELO logic)
  models.py           # SQLAlchemy ORM models
  schemas.py          # Pydantic DTOs
  config.py           # Settings via BaseSettings
  database.py         # Engine + session management
  main.py             # FastAPI application
```

### Maintenance CLI

Use the built-in CLI to rerun ratings if you change algorithm parameters:

```bash
python -m app.cli recalc-ratings --algorithm glicko2
```

Run it without `--algorithm` to use the current `RATING_ALGORITHM` setting. Ideal for scheduled cron jobs.

### Testing

```bash
pip install -r requirements-dev.txt
pytest
```

The suite covers auth (register/login/refresh) and the complete match lifecycle including rating updates.

### Frontend E2E Tests (Playwright)

```bash
cd frontend
npm install
npx playwright install
npm run test:e2e
```

Before running the E2E suite, ensure the API is reachable and set environment variables for the test user:

- `E2E_BASE_URL` (default `http://localhost:3000`)
- `E2E_API_URL` (default `http://localhost:8000`)
- `E2E_USER_EMAIL`, `E2E_USER_PASSWORD` for the seeded or test account

### Continuous Integration

A GitHub Actions workflow (`.github/workflows/ci.yml`) installs dependencies, runs backend tests (`python tests/test_auth.py`, `python -m compileall app`), and validates the frontend (`npm run lint`, `npm run build`, Playwright browser install). Push or PR branches `main`/`master` to trigger it.

## Next Steps

- Integrate Alembic migrations (`alembic upgrade head`) against your managed Postgres instance.
- Expand backend test coverage (leaderboard, matchmaking edge cases) and introduce frontend tests (Playwright/Cypress).
- Conectar el frontend con autenticación avanzada (refresh tokens) y flujo de creación de/confirmación de partidos.
- Activar notificaciones reales (email/push) para matchmaking y recordatorios de partido.
- Automate CI/CD to run lint + tests and deploy to Render (API) / Vercel (frontend).
- `/api/matchmaking/candidates` ahora acepta `surface=`, `time_slot=` y `exclude_recent_days=` para afinar las sugerencias.

