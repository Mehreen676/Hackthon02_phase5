---
id: 12
title: Fix RSC Client Manifest Windows Cache
stage: green
date: 2026-02-05
surface: agent
model: claude-sonnet-4-5-20250929
feature: frontend
branch: 2-frontend-dev
user: mehrali
command: fix RSC Client Manifest error on /auth/login
labels: ["next.js","rsc","webpack-cache","wsl2","windows-path"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .next/ (deleted entirely — stale webpack cache from Windows compilation)
tests:
 - curl /auth/login → 200, no D:\ paths in RSC payload, no 4:E error object
 - curl /dashboard → 200
 - curl /auth/register → 200
 - Next.js server log: zero errors, zero viewport warnings
---

## Prompt

ye error aya hy iskp fix karo

Error: Could not find the module "D:\fullstack_todo_app\frontend\src\app\auth\login\page.tsx#default" in the React Client Manifest. This is probably a bug in the React Server Components bundler.

## Response snapshot

Root cause identified as stale webpack client-production cache from a prior Windows compilation baked into compiled server chunks under .next/. The error appeared in the RSC payload as a 4:E{...} error object, causing the login page to render the 404/error fallback instead of the actual component.

Investigation steps:
1. Grepped .next JSON manifests for D:\ — none found (manifests were regenerated correctly).
2. Parsed actual RSC payload from curl response — found 4:E{"digest":"418237836","message":"Could not find the module \"D:\\fullstack_todo_app\\...\"..."} embedded in __next_f stream.
3. Ran grep -rl "D:\\\\" across ALL .next files (including compiled JS) — found 5 files with Windows paths:
   - .next/server/app/auth/login/page.js
   - .next/server/vendor-chunks/next.js
   - .next/static/chunks/app/layout.js
   - .next/static/chunks/main-app.js
   - .next/static/chunks/main.js
4. Identified .next/cache/webpack/client-production/*.pack (uncompressed, Windows) vs client-development/*.pack.gz (compressed, current Linux build). The production cache was polluting new dev builds.

Fix: Deleted .next entirely (rm -rf), restarted Next.js dev server. Clean rebuild produced all correct Linux paths. All routes serve 200 with no errors.

## Outcome

- ✅ Impact: RSC Client Manifest error eliminated. All three app routes (/auth/login, /auth/register, /dashboard) compile and serve 200 with correct module references. Server log is clean — zero errors, zero viewport warnings.
- 🧪 Tests: Manual curl verification on all routes; RSC payload inspected for D:\ paths and error objects — all clear.
- 📁 Files: .next/ directory deleted and rebuilt cleanly by Next.js dev server. No source files modified for this fix.
- 🔁 Next prompts: Browser smoke test recommended to confirm full register → dashboard flow works end-to-end with hydration.
- 🧠 Reflection: When a project migrates from Windows to WSL2, the .next cache can silently contain stale Windows paths in compiled chunks even after new compilations. The webpack client-production cache (.pack files) persists across dev restarts and is not invalidated by source changes. Diagnostic: always grep compiled .next files (not just JSON manifests) when path-mismatch errors appear.

## Evaluation notes (flywheel)

- Failure modes observed: Initial grep targeted only .next JSON manifests and missed compiled JS chunks. RSC error objects are embedded in inline __next_f script tags, not in separate files — required parsing the full HTML response to locate.
- Graders run and results (PASS/FAIL): PASS — all routes 200, no errors in server log, RSC payload clean.
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Add .next/ to .gitignore if not already present to prevent cache artifacts from being committed across platform boundaries.
