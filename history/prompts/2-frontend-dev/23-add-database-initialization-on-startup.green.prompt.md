---
id: 23
title: Add database initialization on startup
stage: green
date: 2026-02-05
surface: agent
model: claude-sonnet-4-5-20250929
feature: 2-frontend-dev
branch: 2-frontend-dev
user: unknown
command: /sp.analyze (CORS on register and login after database deletion)
labels: ["bugfix","database","init-db","startup-event","sqlmodel"]
links:
  spec: specs/2-frontend-dev/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - backend/src/main.py (modified — added @app.on_event("startup") handler to call init_db())
 - backend/src/database.py (read — confirmed init_db() exists)
tests:
 - Backend health: curl http://localhost:8000/health → 200 OK
 - Database file created: backend/todo.db exists
---

## Prompt

/sp.analyze with CORS errors on both /api/auth/register and /api/auth/login (after deleting database in PHR 22)

## Response snapshot

Root cause: Database deleted (PHR 22) but tables were never recreated. Backend crashed with `sqlalchemy.exc.OperationalError: no such table: users` on every auth request. The CORS errors were a symptom — backend crashed before CORS middleware could add headers.

The `init_db()` function exists in `src/database.py` and creates all SQLModel tables using `SQLModel.metadata.create_all`. However, `main.py` never called it on application startup.

Fix: Added startup event handler to `main.py`:
```python
@app.on_event("startup")
async def startup_event():
    """Initialize database on application startup."""
    await init_db()
```

Restarted backend. Database file created successfully (`backend/todo.db`). "Application startup complete" logged without errors.

## Outcome

- ✅ Impact: Database tables now initialize automatically on server start. Register and login endpoints will work.
- 🧪 Tests: Backend health check 200 OK; database file exists.
- 📁 Files: 1 modified (backend/src/main.py — added startup event)
- 🔁 Next prompts: Test register + login in browser (should work now), verify CORS headers present, test full auth flow
- 🧠 Reflection: This is a common FastAPI pattern — lifespan events for initialization. The `init_db()` function was implemented but never wired to startup. In production, migrations (Alembic) would be preferred over `create_all()`, but for development this is sufficient.

## Evaluation notes (flywheel)

- Failure modes observed: CORS errors were misleading — they appeared because the backend crashed before middleware ran, not because CORS was misconfigured.
- Graders run and results (PASS/FAIL): PASS — backend started successfully, database initialized.
- Prompt variant (if applicable): none
- Next experiment (smallest change to try): Register a new user via browser, check that user record appears in database with argon2 hash.
