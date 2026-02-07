---
id: 14
title: Analyze spec plan tasks consistency
stage: misc
date: 2026-02-05
surface: agent
model: claude-sonnet-4-5-20250929
feature: 2-frontend-dev
branch: 2-frontend-dev
user: unknown
command: /sp.analyze
labels: ["analysis","consistency","cors","security","constitution"]
links:
  spec: specs/2-frontend-dev/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/2-frontend-dev/spec.md (read)
 - specs/2-frontend-dev/plan.md (read)
 - specs/2-frontend-dev/tasks.md (read)
 - .specify/memory/constitution.md (read)
 - frontend/src/lib/api.ts (read)
 - frontend/src/components/dashboard/DatePickerComponent.tsx (read)
 - backend/src/main.py (read)
 - backend/src/config.py (read)
 - backend/src/api/tasks.py (read)
tests:
 - none (read-only analysis)
---

## Prompt

/sp.analyze with console error context:
- CORS blocks on /tasks/{id}/complete endpoint
- Date format overflow: "+020266-10-09" does not conform to "yyyy-MM-dd"
- AbortError on play() (non-critical audio artifact)
- Fast Refresh rebuild logs

## Response snapshot

Produced a full cross-artifact consistency report across spec.md, plan.md, tasks.md, and constitution.md. Identified 3 CRITICAL, 4 HIGH, 6 MEDIUM, and 3 LOW findings.

Key findings:
- CRITICAL S1: JWT stored in localStorage in api.ts — violates Constitution §V and spec NFR-5. Must use HTTP-only cookies with credentials: include.
- CRITICAL S2: api.ts missing credentials: include in fetch — directly causes the live CORS errors on /complete endpoint.
- CRITICAL S3: spec.md bans Context API but plan.md and tasks use AuthContext/ThemeContext — spec constraint must be updated.
- HIGH D1: DatePickerComponent produces +020266-year dates due to unsafe Date parsing — needs guard.
- HIGH C2: T042 (middleware route protection) is the only incomplete P0 task.
- HIGH I1: Three-way mismatch on /complete endpoint contract (spec says body, client sends none, backend toggles).

Coverage: 16/17 requirements have tasks. NFR-7 (SEO) has no tasks. 69.8% of tasks completed.

## Outcome

- ✅ Impact: Surfaced 2 constitution violations (both CRITICAL) and confirmed the live CORS errors are caused by missing credentials in fetch, not a backend misconfiguration.
- 🧪 Tests: none (read-only analysis pass)
- 📁 Files: 9 files read; 0 modified (strict read-only)
- 🔁 Next prompts: Fix api.ts (S1+S2), update spec constraint (S3), guard DatePickerComponent (D1), implement T042
- 🧠 Reflection: The CORS errors in the console are a downstream symptom of the localStorage token pattern — fixing the token strategy to cookie-based with credentials will resolve both the security finding and the runtime errors in one change.

## Evaluation notes (flywheel)

- Failure modes observed: api.ts was implemented with a localStorage-based Bearer-token pattern instead of the cookie-based pattern specified in plan §2.1. This likely occurred because the implementation agent followed a generic Next.js auth pattern rather than reading the constitution constraint.
- Graders run and results (PASS/FAIL): N/A (analysis only)
- Prompt variant (if applicable): none
- Next experiment (smallest change to try): Add credentials: include to api.ts request() and remove getToken/setToken — verify CORS errors disappear before touching anything else.
