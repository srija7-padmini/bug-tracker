# IssueHub — a Lightweight Bug Tracker

A minimal bug tracker: teams create projects, file issues, comment on them, and track status.

- **Backend:** Python + FastAPI, SQLAlchemy, Alembic migrations, JWT auth, pytest tests
- **Frontend:** React (Vite), React Router, plain `fetch`-based API client
- **Database:** SQLite by default for local dev; PostgreSQL supported via `DATABASE_URL`

---

## Project Structure

```
bug-tracker/
  backend/
    app/
      models/        SQLAlchemy ORM models (User, Project, ProjectMember, Issue, Comment)
      schemas/        Pydantic request/response models
      dao/             Data-access layer (raw queries, no business rules)
      services/       Business logic + authorization rules
      routes/          FastAPI routers (thin controllers, call services)
      core/            security (JWT/password hashing), deps (auth), exceptions
      config.py        Settings (env-driven)
      database.py      Engine/session/Base
      main.py          App factory, CORS, error handlers, router registration
    alembic/           Migrations
    tests/             pytest suite (auth, projects, issues, comments)
    seed.py            Demo data generator
    requirements.txt
  frontend/
    src/
      api/client.js          Fetch wrapper for the REST API
      context/AuthContext.jsx Auth state (token in localStorage)
      components/             Navbar, ProtectedRoute
      pages/                  Login, Signup, Projects, Project Detail, Issue Detail
    package.json
```

**Layering:** routes → services → dao → models. Routes only parse/validate input and call
services. Services own authorization rules (who can do what) and orchestrate DAO calls. DAO
functions are thin, single-purpose DB queries with no business logic.

---

## Setup & Run

### Backend

Requirements: Python 3.11+ (tested on 3.13).

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

copy .env.example .env       # defaults to SQLite; edit DATABASE_URL for Postgres

alembic upgrade head          # create tables
python seed.py                 # optional: create demo users/projects/issues

uvicorn app.main:app --reload --port 8000
```

API available at `http://localhost:8000`, interactive docs at `http://localhost:8000/docs`.

To use PostgreSQL instead of SQLite, set in `.env`:

```
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/issuehub
```

then run `alembic upgrade head` again against that database.

**Demo login (after `python seed.py`):** `ava@issuehub.dev` / `password123`

### Frontend

Requirements: Node.js 18+.

```powershell
cd frontend
npm install
copy .env.example .env    # VITE_API_URL defaults to http://localhost:8000
npm run dev
```

App available at `http://localhost:5173`.

### Tests

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pytest -q
```

23 tests cover signup/login, project creation & membership rules, issue CRUD & permission
boundaries (reporter vs. maintainer vs. outsider), and comments.

---

## Architecture Notes

### Auth

- Passwords hashed with bcrypt (`passlib`).
- Login issues a JWT (`python-jose`) containing the user id as `sub`, sent back as
  `access_token`. The frontend stores it in `localStorage` and sends it as
  `Authorization: Bearer <token>` on every request.
- `POST /api/auth/logout` exists for API-contract completeness; since JWT auth is stateless,
  logout is really just the client discarding its token.

### Roles & Permissions

Roles are **per-project**, stored in `project_members.role` (`member` or `maintainer`). The
user who creates a project is automatically added as its `maintainer`.

- Any project member can view all issues/comments in that project and create issues (they
  become the reporter).
- A user can edit the `title`/`description` of an issue they reported.
- Only a project **maintainer** can change an issue's `status` or `assignee_id`, or delete an
  issue, or add new project members.
- Non-members get `403 Forbidden` on project-scoped resources; unauthenticated requests get
  `401 Unauthorized`.

### Errors

All errors are returned as `{"error": {"code": "...", "message": "...", "details": ...}}`
via FastAPI exception handlers, including validation errors (`code: "validation_error"`).

### Deviations from the sample API contract

- Added `GET /api/projects/{id}` (project detail with the current user's role) and
  `GET /api/projects/{id}/members` (list members) — needed by the frontend's project page.
- Added `POST /api/auth/logout` (no-op on the server, see above).
- Query param is `status` (not `state`) on `GET /api/projects/{id}/issues`, matching the
  contract; `assignee` filters by `assignee_id`.
- `sort` accepts `created_at`, `-created_at`, `updated_at`, `-updated_at`, `priority`,
  `-priority` (default `-created_at`).

---

## Seed Data

`python seed.py` creates 4 demo users, 2 projects (`WEB`, `MOB`), 10–20 issues per project
with randomized status/priority/assignee, and a few comments per issue. All demo users share
the password `password123`.
