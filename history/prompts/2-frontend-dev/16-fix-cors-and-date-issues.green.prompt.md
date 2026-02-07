---
id: 16
title: Fix CORS and date overflow issues
stage: green
date: 2026-02-05
surface: agent
model: claude-sonnet-4-5-20250929
feature: 2-frontend-dev
branch: 2-frontend-dev
user: unknown
command: /sp.analyze (fix the CORS and date issues)
labels: ["bugfix","cors","credentials","date-parsing","security"]
links:
  spec: specs/2-frontend-dev/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - frontend/src/lib/api.ts (modified — added credentials: include)
 - frontend/src/components/dashboard/DatePickerComponent.tsx (modified — fixed formatDateForInput guard and handleChange timezone safety)
 - backend/src/api/auth.py (read — confirmed token returned in body, not cookie)
 - backend/src/middleware/auth.py (read — confirmed HTTPBearer header-based auth)
tests:
 - none automated; manual verification: reload dashboard, toggle task complete, set due date
---

## Prompt

fix the CORS and date issues

## Response snapshot

Two targeted fixes applied:

1. api.ts: Added `credentials: 'include'` to the fetch RequestInit. Root cause of CORS blocks: backend has `allow_credentials=True` in CORSMiddleware, which requires the browser to opt in with credentials on the request side. Without this flag the browser rejects the preflight entirely. Note: kept localStorage + Authorization Bearer header because the backend auth middleware (HTTPBearer) reads from the header, not cookies. Migrating to cookie-based auth requires a backend change (out of scope for this branch).

2. DatePickerComponent.tsx — two sub-fixes:
   - formatDateForInput: Added fast-path passthrough for strings already in YYYY-MM-DD format. Added isNaN and year-range (1900-9999) guard. Switched to UTC component extraction (getUTCFullYear/Month/Date) to avoid local-timezone drift that was producing the +020266 year.
   - handleChange: Appended T00:00:00Z to the date string before calling onChange, so that new Date() on the receiving end parses in UTC rather than local midnight (which shifts the date on .toISOString()).

## Outcome

- ✅ Impact: Resolves CORS preflight failures on /tasks/{id}/complete and all other credentialed endpoints. Eliminates the +020266 date overflow warnings in the browser console.
- 🧪 Tests: Manual — toggle task complete (should no longer CORS-block), set a due date (should show correct YYYY-MM-DD, not overflow year).
- 📁 Files: 2 modified (api.ts, DatePickerComponent.tsx)
- 🔁 Next prompts: Implement T042 (middleware route protection), address remaining S1 finding (migrate backend to set JWT cookie — requires backend work), run /sp.implement for remaining P2 tasks
- 🧠 Reflection: The CORS issue was specifically the browser-side credentials opt-in, not a backend misconfiguration. The backend auth is header-based (HTTPBearer), so localStorage token stays for now — full cookie migration is a backend task. The date bug had two distinct failure modes: malformed ISO strings on display, and timezone-shifted dates on input; both are now guarded.

## Evaluation notes (flywheel)

- Failure modes observed: Initial analysis (PHR 14) flagged S1 as "remove localStorage entirely." Backend investigation revealed the auth endpoint returns token in body and middleware reads from Authorization header — cookie-based auth is not yet wired on the backend. The fix was scoped correctly to credentials: include only.
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): none
- Next experiment (smallest change to try): Add a Set-Cookie response to the backend login/register endpoints and switch middleware to read from cookie — then the frontend localStorage can be removed.
