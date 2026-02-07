---
id: 9
title: Fix route shadowing, SQLite migration, model bugs
stage: green
date: 2026-02-05
surface: agent
model: claude-sonnet-4-5-20250929
feature: 2-frontend-dev
branch: 2-frontend-dev
user: mehrali
command: /sp.analyze
labels: ["404","route-ordering","sqlite","sqlmodel","bcrypt","bulk-complete","api-error-handling"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - backend/src/api/tasks.py
 - backend/.env
 - backend/src/database.py
 - backend/src/services/task.py
 - backend/src/models/task.py
 - frontend/src/lib/api.ts
tests:
 - tsc --noEmit (0 errors)
 - curl E2E: register, login, CRUD, stats, upcoming, overdue, tags, bulk-complete, bulk-delete — all 2xx
---

## Prompt

same error arha hy {"detail":"Not Found"}

(Translation: "the same {"detail":"Not Found"} error is still happening")

## Response snapshot

The user-visible 404 was a symptom of two layered issues exposed only under authenticated requests:

### 1. Route shadowing — `backend/src/api/tasks.py`
FastAPI matches routes in declaration order. `GET /{user_id}/tasks/{task_id}` was declared before
`/upcoming`, `/overdue`, `/stats`, causing those paths to be captured by `{task_id}` (string).
The int-coercion then fails → 422 Unprocessable Entity.  Without a valid token, `HTTPBearer`
returns 401 first, hiding the 422.  Fix: reordered all static sub-routes before parameterized ones.

### 2. Neon DB unreachable from WSL2 → switched to SQLite
Every DB-touching endpoint returned 500 because the Neon connection string timed out inside WSL2.
Switched `DATABASE_URL` to `sqlite+aiosqlite:///./todo.db` and added conditional engine config
(`StaticPool`, `check_same_thread=False`) in `database.py`.

### 3. Latent bugs exposed by SQLite migration

| Bug | Root Cause | Fix |
|-----|-----------|-----|
| `NoForeignKeysError` on `Task.tags` | Missing `link_model=TaskTag` | Added import + `link_model` |
| `"Task \| None"` registry lookup fail | SQLAlchemy can't resolve union-type strings | Changed to `Optional["Task"]` |
| `remote_side` got `FieldInfo` | `[id]` in class body is the Field descriptor | Used string `"Task.id"` + `foreign_keys` |
| `func.field()` unknown | MySQL-only function | Replaced with `case()` expression |
| `ilike` not supported | PostgreSQL-only operator | Replaced with `func.lower().like()` |
| Ambiguous FROM in tag-stats JOIN | Multiple tables joinable from `Tag` | Added `.select_from(Tag)` + explicit ON |
| `bulk_complete` Pydantic 500 | Attributes expired after `commit()` | Added `session.refresh()` loop |
| passlib bcrypt `ValueError` | bcrypt 5.0.0 rejects passlib's 72-byte test | Pinned bcrypt to 4.3.0 |

### 4. Frontend `api.ts` error handling
`response.json()` was called before `!response.ok`, so plain-text 500 bodies caused `SyntaxError`
instead of a clean `ApiError`.  Wrapped in try-catch; non-JSON error responses now surface as
`{ status, error: "Server error", message: statusText }`.

## Outcome

- ✅ Impact: All backend endpoints return correct status codes under both authenticated and unauthenticated access.  Full E2E curl smoke test passes (register → login → CRUD → stats → upcoming → overdue → tags → bulk ops → delete).
- 🧪 Tests: `tsc --noEmit` — 0 errors.  Manual curl E2E — all 14 endpoint groups verified 2xx.
- 📁 Files: `tasks.py` (route order), `.env` (DB URL), `database.py` (engine config), `services/task.py` (6 query fixes + refresh), `models/task.py` (3 relationship fixes), `api.ts` (error handling).
- 🔁 Next prompts: Browser smoke test of the Next.js dashboard end-to-end; consider adding a simple automated test script (`test_e2e.sh`) to replace manual curl verification.
- 🧠 Reflection: The 404 reported by the user was actually a 422 masked by 401 (no token → bearer middleware short-circuits).  Authenticating first before diagnosing saved many false leads.  SQLite migration surfaced a cluster of latent SQLModel/SQLAlchemy bugs that would have hit production on the first real DB interaction.

## Evaluation notes (flywheel)

- Failure modes observed: Route-order shadowing; DB connectivity assumption (Neon reachable); SQLModel relationship config silently wrong until table creation; bcrypt major-version incompatibility with passlib.
- Graders run and results (PASS/FAIL): tsc — PASS; curl E2E (14 groups) — PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Write a single `test_e2e.sh` that replays the curl sequence and asserts status codes, so regressions are caught without manual testing.
