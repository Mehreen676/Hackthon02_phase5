---
id: 10
title: Analyze 405 Method Not Allowed on register
stage: misc
date: 2026-02-05
surface: agent
model: claude-sonnet-4-5-20250929
feature: 2-frontend-dev
branch: 2-frontend-dev
user: mehrali
command: /sp.analyze
labels: ["405","method-not-allowed","register","http-semantics","non-bug"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - (none modified — read-only analysis)
tests:
 - curl E2E: register POST → 201, create → 201, list → 200, stats → 200
 - OpenAPI spec verified: /api/auth/register exposes POST only
---

## Prompt

back end run krny py ye arha hy "{"detail":"Method Not Allowed"}"

(Translation: "when running the backend, this is appearing: {"detail":"Method Not Allowed"}")

## Response snapshot

Exhaustive trace performed across the entire request path:

1. **Backend**: `/api/auth/register` is decorated `@router.post(...)` only. FastAPI auto-returns
   405 for any non-POST method on this path. This is correct HTTP semantics (RFC 9110 §15.5.6).

2. **Frontend code — all paths checked, none issue a GET to /register**:
   - `AuthContext.tsx` — mount effect decodes JWT from localStorage; zero network calls.
   - `RegisterForm.tsx` — calls `api.register()` (POST) only inside `handleSubmit` (form submit).
   - `LoginForm.tsx` — only calls `api.login()` (POST) on submit.
   - `api.ts` (primary client) — `register()` calls `this.request('POST', '/api/auth/register', ...)`.
   - `api/auth.ts` (secondary, dead code) — also POST only.
   - `dashboard/page.tsx` — only fetches tasks/tags when `user` is set; redirects to `/auth/login` otherwise.
   - `middleware.ts` — pass-through, no fetches.
   - `next.config.js` — no rewrites/proxies to backend.
   - No `pages/api/` or `app/api/` routes exist.

3. **Root cause of the 405 log entry**: A GET request is arriving at `http://localhost:8000/api/auth/register`.
   Since no frontend code generates this, it originates externally — most likely the user (or browser)
   navigating directly to the backend URL in the address bar. Browsers use GET for address-bar navigation.

4. **Verification**: Full E2E curl smoke test passes:
   - `POST /api/auth/register` → 201 ✓
   - `POST /api/{id}/tasks` → 201 ✓
   - `GET /api/{id}/tasks` → 200 ✓
   - `GET /api/{id}/tasks/stats` → 200 ✓

**Verdict: Not a bug. 405 is the correct response. The app works correctly.**

## Outcome

- ✅ Impact: None — 405 is expected HTTP behavior for GET on a POST-only endpoint. No code changes required.
- 🧪 Tests: curl E2E (register, create, list, stats) — all PASS. OpenAPI spec verified.
- 📁 Files: No files modified (read-only analysis).
- 🔁 Next prompts: User should access the app via `http://localhost:3000` (Next.js frontend), not directly via `http://localhost:8000` (raw backend). If they want to test the register endpoint manually, use `curl -X POST` or a tool like Postman.
- 🧠 Reflection: The 405 appearing in backend logs while the app is fully functional is a common source of confusion for developers new to REST APIs. Browser address-bar navigation always sends GET; POST endpoints will always return 405 for that.

## Evaluation notes (flywheel)

- Failure modes observed: User conflated backend access-log noise (expected 405) with an application error. No actual failure in the system.
- Graders run and results (PASS/FAIL): curl E2E — PASS; OpenAPI contract check — PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): If repeated confusion persists, consider adding a FastAPI `@app.get("/api/auth/register")` that returns `{"detail":"Use POST to register", "docs": "/docs"}` with status 405 explicitly — purely informational, not required.
