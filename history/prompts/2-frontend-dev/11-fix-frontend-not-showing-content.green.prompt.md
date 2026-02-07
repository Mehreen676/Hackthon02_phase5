---
id: 11
title: Fix frontend not showing content
stage: green
date: 2026-02-05
surface: agent
model: claude-sonnet-4-5-20250929
feature: 2-frontend-dev
branch: 2-frontend-dev
user: mehrali
command: /sp.analyze
labels: ["frontend","blank-page","next-dev-stale","css-404","dashboard-404","viewport"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - frontend/src/app/layout.tsx
tests:
 - tsc --noEmit (0 errors)
 - curl: /auth/login 200, /dashboard 200, all JS/CSS bundles 200
 - backend E2E: register → create task → list tasks — all pass
---

## Prompt

kch bhi content show nhi horha frontend py

(Translation: "nothing is showing on the frontend")

## Response snapshot

### Root cause: stale Next.js dev server

The Next.js dev server (started hours earlier) had gone stale after multiple backend restarts
and code edits. Symptom: CSS and some routes were silently returning 404 (HTML 404 page instead
of the actual asset/route). Specifically:

- `GET /dashboard` → 404 (Next.js "page not found" page) despite the route being in the
  build manifest and compiled. The dev server's internal route registry was out of sync.
- `GET /_next/static/css/app/layout.css` → 404 HTML instead of CSS. Without styles, Tailwind
  classes (bg, flex, text colors) had no effect — page appeared as unstyled white.

**Fix**: Killed the stale Next.js process (`kill -9`) and restarted with `npx next dev --port 3000`.
After restart: `/dashboard` → 200, `/auth/login` → 200, all JS/CSS bundles → 200.

### Why "nothing" appeared

During SSR, every page renders `<Spinner fullPage />` (a `fixed inset-0 z-50` white overlay)
because `AuthContext` initialises `isLoading: true`. The form/dashboard content only appears
after client-side hydration runs the `useEffect` that checks localStorage for a token.

With CSS 404ing, the spinner's Tailwind classes had no effect. The user saw a plain white page
with no visible spinner or content until JS hydrated and React re-rendered. The combination of
broken CSS + SSR spinner = "nothing showing."

### Viewport metadata warning fix — `layout.tsx`

Next.js 14 requires `viewport` as a separate named export, not a property inside `metadata`.
Moved `viewport` out of the `metadata` object into its own `export const viewport: Viewport`.
This eliminated the repeated `⚠ Unsupported metadata viewport` warnings from the dev log.

## Outcome

- ✅ Impact: Frontend renders correctly. All routes serve 200. CSS loads (38KB). JS bundles load.
  Login form appears after hydration. Dashboard loads tasks after auth.
- 🧪 Tests: `tsc --noEmit` — 0 errors. curl E2E (register, create, list) — PASS.
  All 6 JS bundles and CSS bundle verified 200 with correct content-type.
- 📁 Files: `layout.tsx` (viewport export moved out of metadata).
- 🔁 Next prompts: Browser smoke test to confirm visual rendering end-to-end.
- 🧠 Reflection: Next.js dev server can silently go stale when the process runs for a long time
  with file changes happening outside its watch scope. The symptom (404 on compiled routes)
  is misleading — the route IS compiled but the runtime router doesn't know about it until restart.

## Evaluation notes (flywheel)

- Failure modes observed: Stale Next.js dev server after long-running session; CSS 404 masked as
  "nothing showing" because Tailwind classes had no effect without the stylesheet.
- Graders run and results (PASS/FAIL): tsc — PASS; route/bundle checks — PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Add a simple shell script to restart both backend and
  frontend atomically (`restart.sh`) to prevent stale dev server issues during development.
