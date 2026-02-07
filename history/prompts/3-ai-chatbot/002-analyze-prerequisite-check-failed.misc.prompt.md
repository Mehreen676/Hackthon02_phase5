---
id: 002
title: analyze-prerequisite-check-failed
stage: misc
date: 2026-02-06
surface: agent
model: claude-sonnet-4-5-20250929
feature: 3-ai-chatbot
branch: none
user: mehrali
command: /sp.analyze
labels: ["analyze", "prerequisite-check", "missing-artifacts"]
links:
  spec: specs/3-ai-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
tests:
---

## Prompt

(User invoked `/sp.analyze` command with no additional input)

## Response snapshot

Analysis aborted: Feature `3-ai-chatbot` is missing required artifacts `plan.md` and `tasks.md`. The `/sp.analyze` command requires all three artifacts (spec.md, plan.md, tasks.md) to be present for cross-artifact consistency analysis.

User was informed that they must first:
1. Run `/sp.plan` to generate the architectural plan
2. Run `/sp.tasks` to generate the task breakdown

User was offered alternatives:
- Analyze complete features (1-todo-backend-api or 2-frontend-dev)
- Proceed with planning workflow for 3-ai-chatbot

## Outcome

- ✅ Impact: Prevented invalid analysis run; clearly communicated prerequisites
- 🧪 Tests: N/A (prerequisite check only)
- 📁 Files: None modified (read-only operation)
- 🔁 Next prompts: User should run `/sp.plan` or select a different feature for analysis
- 🧠 Reflection: Prerequisite validation worked correctly; command contract enforced

## Evaluation notes (flywheel)

- Failure modes observed: User attempted to analyze incomplete feature set
- Graders run and results (PASS/FAIL): PASS - Correctly blocked invalid operation
- Prompt variant (if applicable): none
- Next experiment (smallest change to try): None needed; working as designed
