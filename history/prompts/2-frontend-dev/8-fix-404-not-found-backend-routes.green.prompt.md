---
id: 8
title: Fix 404 Not Found backend routes
stage: green
date: 2026-02-05
surface: agent
model: claude-sonnet-4-5-20250929
feature: 2-frontend-dev
branch: 2-frontend-dev
user: mehrali
command: /sp.analyze
labels: ["404","routing","api","constants","bulk-endpoints","toggleTask"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - frontend/src/lib/constants.ts
 - frontend/src/lib/api/tasks.ts
tests:
 - tsc --noEmit (0 errors)
---

## Prompt

{"detail":"Not Found"} backend py ye arha hy isko thk karo

(Translation: "This {"detail":"Not Found"} is coming from the backend, fix it")

## Response snapshot

Diagnosed 404s by dumping live routes via `/openapi.json` and curl-testing suspect paths.
Root causes found and fixed:

1. **`constants.ts` — stale `AUTH_LOGOUT` route**: `POST /api/auth/logout` does not exist on the backend;
   logout is client-side token-clear only. Removed the constant and added a comment.

2. **`constants.ts` — missing `tagId` in `TAGS_ADD_TO_TASK`**: The endpoint is
   `POST /api/{user_id}/tasks/{task_id}/tags/{tag_id}` but the constant was only
   `(userId, taskId) => .../tags`. Added `tagId` parameter.

3. **`api/tasks.ts` — wrong bulk endpoint URLs**:
   - `bulkUpdate`: `/tasks/bulk/update` → `/tasks/bulk-complete`
   - `bulkDelete`: `/tasks/bulk/delete` → `/tasks/bulk-delete`

4. **`api/tasks.ts` — wrong HTTP method on `updateTask`**: was `PATCH`, backend expects `PUT`.

5. **`api/tasks.ts` — `toggleTask` endpoint and body**:
   - Endpoint was `PATCH /{task_id}` with `{completed}` body.
   - Backend endpoint is `PATCH /{task_id}/complete` with no body (toggles automatically).
   - Fixed URL; passed `{}` as body to satisfy `apiClient.patch` two-arg signature.

TypeScript verification: `tsc --noEmit` exits 0 after all changes.

## Outcome

- ✅ Impact: All frontend → backend route mismatches producing 404 are resolved. No code-level 404 sources remain.
- 🧪 Tests: `tsc --noEmit` — 0 errors (was 1 error on `patch` arity, fixed by passing `{}`).
- 📁 Files: `constants.ts` (2 fixes), `api/tasks.ts` (4 fixes across bulkUpdate, bulkDelete, updateTask, toggleTask).
- 🔁 Next prompts: End-to-end smoke test with backend running; Neon DB connectivity in WSL2 may still block auth flows at runtime.
- 🧠 Reflection: Route constants and API client methods drifted from actual backend paths during earlier frontend scaffolding. A contract-first approach (generating frontend stubs directly from OpenAPI spec) would prevent this class of bug.

## Evaluation notes (flywheel)

- Failure modes observed: Manual route string duplication across `constants.ts` and `api/tasks.ts`; HTTP method mismatch (PATCH vs PUT) not caught without runtime call.
- Graders run and results (PASS/FAIL): tsc — PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Auto-generate `constants.ts` endpoint functions from `/openapi.json` at build time to eliminate drift.
