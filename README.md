# CP Nexus

**One Dashboard. Every Platform. Every Contest.**

A centralized dashboard for tracking competitive programming progress across Codeforces, LeetCode, CodeChef, and GeeksforGeeks.

## Current status

This repo currently implements the foundation slice plus the first two platform integrations:

- Auth (register / login / JWT-protected routes — access tokens only, no refresh tokens yet)
- Database schema for all six core models (`User`, `PlatformHandle`, `CachedStat`, `RatingHistory`, `RecentSubmission`, `Contest`)
- The adapter pattern, with **Codeforces** and **LeetCode fully implemented end-to-end** (link a handle → verify it exists → sync stats → cache → serve)
- A working dashboard UI: register/login, link a Codeforces or LeetCode handle, see synced rating/solved-count, manual sync button

CodeChef and GeeksforGeeks adapters are not implemented yet — `app/adapters/adapter_factory.py` has commented-out registry entries showing where they'll plug in. Contests, analytics, heatmaps, goals, achievements, notifications, background scheduling (APScheduler), and Docker/CI are intentionally out of scope for this slice and will be layered on in later phases.

## Architecture

Clean architecture on the backend: routes never touch the database directly.

```
Client (React)
  -> REST API (Flask blueprints, app/api/)
  -> Service layer (app/services/) — business rules, error translation
  -> Repository layer (app/repositories/) — pure data access
  -> Adapter layer (app/adapters/) — normalizes each platform into one shape
  -> Database (PostgreSQL via SQLAlchemy)
```

Every platform adapter implements `BasePlatformAdapter` and returns the same normalized JSON shape:

```json
{
  "platform": "codeforces",
  "username": "tourist",
  "rating": 3800,
  "max_rating": 3979,
  "rank": "legendary grandmaster",
  "solved": 1843,
  "contests": [...],
  "recentSubmissions": [...],
  "heatmap": [],
  "ratingHistory": [...]
}
```

The frontend and the service layer never know which platform they're talking to — adding a new platform later means writing one new adapter and registering it in `adapter_factory.py`. Nothing else changes.

Codeforces uses its official public REST API. LeetCode has no official public API, so its adapter uses the same unofficial GraphQL endpoint (`leetcode.com/graphql`) that leetcode.com's own frontend calls — the community-standard approach, requiring no auth for public profile data. Both adapters normalize fundamentally different rating semantics (Codeforces gives explicit before/after rating per contest; LeetCode only reports the post-contest rating, so `rating_before` is derived from the previous attended contest) into the same shape.

### Caching strategy

`SyncService.get_stats()` checks `CachedStat.last_synced_at` against `STATS_CACHE_TTL_MINUTES` (default 15). If the cache is fresh, it's served directly with zero calls to the platform. If stale (or a manual sync is triggered), the adapter is called, the result is normalized and written to `cached_stats` / `rating_history` / `recent_submissions`, and the fresh data is returned.

## Tech stack (current slice)

**Backend:** Flask, SQLAlchemy, Flask-Migrate (Alembic), Flask-JWT-Extended, Marshmallow, PostgreSQL
**Frontend:** React 19, Vite, TypeScript, Tailwind CSS v4, shadcn/ui-style components, TanStack Query, React Router, React Hook Form + Zod, Axios

Celery, Redis, Selenium, Docker, and CI are deliberately deferred until they're needed by a concrete phase (background sync, CodeChef/GfG scraping, deployment) rather than scaffolded unused.

## Local setup

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env           # edit DATABASE_URL / secrets as needed

# Create the database (adjust to your local Postgres setup)
createdb cp_nexus

export FLASK_APP=wsgi.py
flask db upgrade                # applies the initial migration
flask run --port 5000
```

### Frontend

```bash
cd frontend
npm install
npm run dev                     # http://localhost:5173, proxies /api to :5000
```

Visit `http://localhost:5173`, register an account, then link a Codeforces handle (e.g. `tourist`) from the dashboard to see a live sync.

## Project structure

```
backend/
  app/
    api/            Flask blueprints (routes only — no business logic)
    services/        Business logic, orchestrates repositories + adapters
    adapters/         Platform integrations, all conforming to BasePlatformAdapter
    repositories/     Pure data access, one per model group
    models/           SQLAlchemy models
    schemas/          Marshmallow request/response validation
    config/           Environment-driven settings
    constants/        Shared enums (Platform, SyncStatus)
    middlewares/       Error handlers
    scrapers/         Reserved for CodeChef/GfG scraping (Phase 2 continuation)
    scheduler/        Reserved for APScheduler jobs (Phase 5)
  migrations/         Alembic migrations

frontend/
  src/
    pages/            Route-level components (Login, Register, Dashboard)
    components/
      ui/              shadcn-style primitives (Button, Input, Card, Label)
      layout/           Navbar, AuthLayout
      widgets/          Self-contained dashboard widgets (PlatformCard, LinkPlatformForm)
      auth/             ProtectedRoute
    services/          Axios API clients, one per backend resource
    hooks/             TanStack Query hooks wrapping the services
    contexts/          AuthContext (current user, login/register/logout)
    types/             TypeScript types mirroring backend response shapes
    utils/             Token storage, Zod validation schemas
```

## What's next

The agreed build order continues with: CodeChef adapter (scraping) → GeeksforGeeks adapter (scraping), each plugged into the existing `adapter_factory.py` registry with zero changes to routes, services, or frontend components. After that: contest aggregation via Clist.by, rating-history charts, the activity feed, APScheduler-driven background sync, and eventually Docker/CI for deployment.
