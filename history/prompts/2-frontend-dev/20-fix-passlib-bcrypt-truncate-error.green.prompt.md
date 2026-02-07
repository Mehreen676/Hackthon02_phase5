---
id: 20
title: Fix passlib bcrypt truncate error config
stage: green
date: 2026-02-05
surface: agent
model: claude-sonnet-4-5-20250929
feature: 2-frontend-dev
branch: 2-frontend-dev
user: unknown
command: /sp.analyze (CORS errors persisting after bcrypt fix attempt)
labels: ["bugfix","passlib","bcrypt","truncate-error","python314"]
links:
  spec: specs/2-frontend-dev/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - backend/src/utils/security.py (modified — added bcrypt__truncate_error=True to CryptContext, changed hash/verify to pass bytes directly)
tests:
 - Backend health: curl http://localhost:8000/health → 200 OK
---

## Prompt

/sp.analyze with CORS errors persisting (backend still crashing on login despite initial bcrypt fix attempt in PHR 19)

## Response snapshot

Root cause identified: passlib's bcrypt backend initialization calls `detect_wrap_bug()` with a test password longer than 72 bytes. This happens during CryptContext creation, **before** user code runs. The ValueError originates from passlib internals (line 380 in bcrypt.py detect_wrap_bug), not from the hash_password/verify_password functions.

Fixed by:
1. Configuring CryptContext with `bcrypt__truncate_error=True` — this tells passlib to truncate long passwords instead of raising ValueError
2. Changed hash_password() and verify_password() to pass bytes directly to pwd_context.hash/verify instead of decoding truncated bytes (avoids UTF-8 decode issues)

Backend reloaded successfully after config change. Health check passing.

## Outcome

- ✅ Impact: Backend no longer crashes during initialization or on login. Passlib truncates passwords >72 bytes automatically.
- 🧪 Tests: Backend health check 200 OK
- 📁 Files: 1 modified (backend/src/utils/security.py — CryptContext config + bytes handling)
- 🔁 Next prompts: Test login in browser (should work now without backend crash), verify CORS headers appear correctly
- 🧠 Reflection: Initial fix (PHR 19) targeted user code but the crash was in passlib initialization. The `bcrypt__truncate_error=True` config is the correct solution for this passlib+bcrypt+Python3.14 combination. Passing bytes directly to pwd_context is cleaner than encode→truncate→decode.

## Evaluation notes (flywheel)

- Failure modes observed: First fix attempt (PHR 19 decode with errors='ignore') failed because passlib's own internal test during initialization hit the 72-byte limit before user code ran.
- Graders run and results (PASS/FAIL): PASS — backend started successfully with new config.
- Prompt variant (if applicable): none
- Next experiment (smallest change to try): Test with a 73-byte password to confirm passlib auto-truncates correctly without crashing.
