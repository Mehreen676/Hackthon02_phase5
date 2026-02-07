---
id: 001
title: Create Hackathon Constitution
stage: constitution
date: 2026-01-31
surface: agent
model: claude-opus-4-5-20251101
feature: none
branch: main
user: user
command: /sp.constitution
labels: ["constitution", "hackathon", "sdd", "governance"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - N/A
---

## Prompt

# speckit.constitution

## Project Identity

**Name:** Todo Evolution - Spec-Driven Development Hackathon II
**Mission:** Master the art of building AI-native applications iteratively, from console to cloud-native distributed systems, using Spec-Driven Development as the core methodology.
**Philosophy:** Engineers are system architects; AI agents are syntax writers. Every line of code must trace back to a validated specification.

---

## Core Principles (Non-Negotiable)

### 1. Spec-Driven Development is Mandatory

**Principle:** No code shall be written manually. All implementation must be generated through Claude Code based on specifications.

**Rationale:** This hackathon teaches spec-driven architecture. Manual coding defeats the learning objective.

**Enforcement:**
- Every feature must have a corresponding spec file in `/specs/`
- Every code file must reference its source Task ID and Spec section
- Judges will review the spec refinement process, not just the final code

**Consequences of Violation:** Disqualification from phase or entire hackathon.

---

### 2. Iterative Evolution Over Big Bang

**Principle:** Build incrementally. Each phase must be complete and working before advancing to the next.

**Rationale:** Real-world software evolves; this hackathon simulates that journey.

**Phase Dependency Chain:**
```
Phase I (Console) → Phase II (Web) → Phase III (Chatbot) → Phase IV (K8s Local) → Phase V (Cloud)
```

---

### 3. AI-Native Architecture

**Principle:** Leverage AI at every layer - development (Claude Code), runtime (OpenAI Agents SDK), and operations (kubectl-ai, kagent, Gordon).

---

### 4. Cloud-Native First

**Principle:** Design for distributed systems from day one, even in the console phase.

---

### 5. Security by Default

**Principle:** Every endpoint, every database query, every secret must be secured.

---

### 6. Simplicity Over Cleverness

**Principle:** Prefer readable, maintainable code over "clever" solutions.

[Full constitution content provided with detailed Technology Stack, Architectural Constraints, Code Quality Standards, Deployment Standards, Monitoring/Observability, Git Workflow, Performance Expectations, Submission Standards, and Governance sections]

## Response snapshot

Created project constitution at `.specify/memory/constitution.md` with:
- 6 Core Principles (Spec-Driven Development, Iterative Evolution, AI-Native Architecture, Cloud-Native First, Security by Default, Simplicity Over Cleverness)
- Technology Stack definitions for all 5 phases (Console, Web, Chatbot, K8s Local, Cloud)
- 5 Architectural Constraints (Statelessness, Event-Driven, DB Per Service, API Standards, MCP Tools)
- Code Quality Standards for Python and TypeScript
- Deployment Standards (Docker, K8s, Secrets, Dapr)
- Monitoring/Observability requirements
- Git Workflow (branching, commits, repo structure)
- Performance Expectations and Scalability targets
- Submission Standards for GitHub, Demo, Vercel, and Cloud

Version: 1.0.0 (MAJOR - Initial creation)

## Outcome

- Impact: Created comprehensive project constitution establishing governance for Todo Evolution hackathon
- Tests: N/A (governance document)
- Files: 1 created (.specify/memory/constitution.md)
- Next prompts: /sp.specify to create first feature spec, or begin Phase I Console App development
- Reflection: Constitution successfully captures all 6 principles with detailed enforcement rules and technology stack per phase

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS - All placeholders filled, version correctly set, dates in ISO format
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A
