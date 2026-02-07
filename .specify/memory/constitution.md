<!--
================================================================================
SYNC IMPACT REPORT
================================================================================
Version change: 0.0.0 → 1.0.0 (MAJOR: Initial constitution creation)

Modified principles: None (new creation)

Added sections:
  - Core Principles (6 principles)
  - Technology Stack (per phase)
  - Architectural Constraints (5 constraints)
  - Code Quality Standards (4 areas)
  - Deployment Standards (4 areas)
  - Monitoring and Observability (2 areas)
  - Git Workflow (3 areas)
  - Performance Expectations (2 areas)
  - Submission Standards (4 areas)
  - Governance

Removed sections: None (new creation)

Templates requiring updates:
  - .specify/templates/plan-template.md: ✅ Compatible (Constitution Check aligns)
  - .specify/templates/spec-template.md: ✅ Compatible (Requirements pattern matches)
  - .specify/templates/tasks-template.md: ✅ Compatible (Phase structure aligns)
  - .specify/templates/phr-template.prompt.md: ✅ Compatible (No changes needed)

Follow-up TODOs: None
================================================================================
-->

# Todo Evolution Constitution

## Project Identity

**Name:** Todo Evolution - Spec-Driven Development Hackathon II
**Mission:** Master the art of building AI-native applications iteratively, from console to cloud-native distributed systems, using Spec-Driven Development as the core methodology.
**Philosophy:** Engineers are system architects; AI agents are syntax writers. Every line of code must trace back to a validated specification.

## Core Principles

### I. Spec-Driven Development is Mandatory

No code shall be written manually. All implementation MUST be generated through Claude Code based on specifications.

**Rationale:** This hackathon teaches spec-driven architecture. Manual coding defeats the learning objective.

**Enforcement:**
- Every feature MUST have a corresponding spec file in `/specs/`
- Every code file MUST reference its source Task ID and Spec section
- Judges review the spec refinement process, not just the final code

**Consequences of Violation:** Disqualification from phase or entire hackathon.

### II. Iterative Evolution Over Big Bang

Build incrementally. Each phase MUST be complete and working before advancing to the next.

**Rationale:** Real-world software evolves; this hackathon simulates that journey.

**Phase Dependency Chain:**
```
Phase I (Console) → Phase II (Web) → Phase III (Chatbot) → Phase IV (K8s Local) → Phase V (Cloud)
```

**Enforcement:**
- No skipping phases
- Each phase has distinct deliverables and submission deadlines
- Previous phase MUST be functional before next phase begins

### III. AI-Native Architecture

Leverage AI at every layer - development (Claude Code), runtime (OpenAI Agents SDK), and operations (kubectl-ai, kagent, Gordon).

**Rationale:** Future software is AI-first. This hackathon trains AI-native thinking.

**Manifestation:**
- Development: Claude Code + Spec-Kit Plus for code generation
- Runtime: OpenAI Agents SDK + MCP for intelligent task management
- Operations: kubectl-ai, kagent, Docker AI for infrastructure automation

### IV. Cloud-Native First

Design for distributed systems from day one, even in the console phase.

**Rationale:** Monolithic thinking doesn't scale. Cloud-native patterns MUST be internalized early.

**Requirements:**
- Stateless design (conversation state in DB, not memory)
- Event-driven architecture (Kafka for decoupling)
- Containerized deployments (Docker)
- Orchestrated operations (Kubernetes)
- Secrets management (Better Auth JWT, Dapr Secrets, or K8s Secrets)

### V. Security by Default

Every endpoint, every database query, every secret MUST be secured.

**Requirements:**
- **Authentication:** Better Auth with JWT tokens (Phase II onwards)
- **Authorization:** User isolation - users only see their own tasks
- **API Security:** JWT verification on every backend request
- **Secrets:** Never hardcode credentials; use environment variables or Dapr Secrets
- **Data Validation:** Sanitize all inputs; use Pydantic models for FastAPI

**Forbidden:**
- Storing passwords in plaintext
- Exposing internal IDs without auth checks
- CORS set to `*` in production
- API keys in public repositories

### VI. Simplicity Over Cleverness

Prefer readable, maintainable code over "clever" solutions.

**Rationale:** AI agents generate code. Humans MUST understand and debug it.

**Guidelines:**
- Clear variable names (`user_id`, not `u`)
- Explicit error messages
- No unnecessary abstractions
- Comment complex logic with Task ID references

**Example (Compliant):**
```python
async def get_user_tasks(user_id: str, status: str = "all"):
    """Fetch tasks for a specific user, filtered by status.

    [Task]: T-012
    [From]: speckit.specify §3.2, speckit.plan §4.1
    """
    # Implementation
```

## Technology Stack

### Phase I: Console App
- **Language:** Python 3.13+
- **Package Manager:** UV
- **Environment:** WSL 2 (for Windows users)
- **Development:** Claude Code + Spec-Kit Plus

### Phase II: Full-Stack Web
- **Frontend:** Next.js 16+ (App Router), TypeScript, Tailwind CSS
- **Backend:** Python FastAPI, SQLModel ORM
- **Database:** Neon Serverless PostgreSQL
- **Authentication:** Better Auth with JWT
- **Hosting:** Vercel (frontend), Render/Railway (backend)

### Phase III: AI Chatbot
- **Frontend:** OpenAI ChatKit
- **Backend:** FastAPI + OpenAI Agents SDK
- **MCP Server:** Official MCP SDK (Python)
- **Database:** Neon PostgreSQL (conversations + messages tables)

### Phase IV: Local Kubernetes
- **Containerization:** Docker Desktop + Docker AI (Gordon)
- **Orchestration:** Minikube
- **Package Manager:** Helm Charts
- **AI Ops:** kubectl-ai, kagent

### Phase V: Cloud Deployment
- **Cloud Platform:** DigitalOcean Kubernetes (DOKS) OR Azure AKS OR Google Cloud GKE OR Oracle OKE
- **Event Streaming:** Kafka (Redpanda Cloud Serverless OR Strimzi self-hosted)
- **Runtime:** Dapr (Pub/Sub, State, Secrets, Service Invocation, Jobs API)
- **CI/CD:** GitHub Actions

**Stack Modification Rules:**
- Core technologies are locked per phase
- Additional libraries/tools allowed if they enhance (not replace) the stack
- Any deviation MUST be justified in specs and approved by mentors

## Architectural Constraints

### 1. Statelessness (Phase III onwards)

Server processes MUST hold no in-memory state between requests.

**Requirements:**
- Conversation history stored in database, not server memory
- MCP tools are stateless; fetch data from DB per request
- No global variables for user sessions

**Exception:** Caching layers (Redis) allowed in Phase V for performance.

### 2. Event-Driven Communication (Phase V)

Services communicate via Kafka events, not direct HTTP calls (where applicable).

**Use Cases:**
- Task created → Publish `task-events` → Audit service logs it
- Recurring task completed → Publish `task-events` → Recurring service spawns next instance
- Due date set → Publish `reminders` → Notification service schedules reminder

**Anti-Pattern:** Synchronous HTTP calls for non-critical workflows.

### 3. Database Per Service (Preferred)

In Phase V, if multiple services exist, prefer separate DB schemas or tables.

**Example:**
- `tasks_service` → `tasks` table
- `notification_service` → `notifications` table
- `audit_service` → `audit_log` table

### 4. API Design Standards

**REST API Rules:**
- **Endpoint Pattern:** `/api/{user_id}/{resource}`
- **Methods:** GET (list/read), POST (create), PUT (update), PATCH (partial update), DELETE (remove)
- **Status Codes:** 200 OK, 201 Created, 400 Bad Request, 401 Unauthorized, 404 Not Found, 500 Server Error
- **Response Format:** Always JSON; include `data`, `error`, and `message` fields

**Chat API:**
- **Endpoint:** `POST /api/{user_id}/chat`
- **Request:** `{ "conversation_id": 123, "message": "Show my pending tasks" }`
- **Response:** `{ "conversation_id": 123, "response": "...", "tool_calls": [...] }`

### 5. MCP Tools Design (Phase III)

Each MCP tool is a pure function - takes inputs, returns outputs, no side effects beyond DB writes.

**Required Tools:**
1. `add_task` - Create task
2. `list_tasks` - Fetch tasks with filters
3. `complete_task` - Mark task done
4. `delete_task` - Remove task
5. `update_task` - Modify task

**Constraint:** Tools MUST never call other tools directly. Agent orchestrates tool chaining.

## Code Quality Standards

### Python Code Style
- **Formatter:** Black (line length 100)
- **Linter:** Ruff
- **Type Hints:** Mandatory for all functions
- **Docstrings:** Required for public functions (include Task ID reference)
- **Async/Await:** Use async for all I/O operations (DB, API calls)

### TypeScript/JavaScript Code Style (Frontend)
- **Framework:** Next.js 16+ App Router
- **Type Safety:** TypeScript strict mode
- **Styling:** Tailwind CSS only (no inline styles)
- **Components:** Server components by default; client components (`'use client'`) only when interactivity needed
- **API Calls:** Centralized in `/lib/api.ts`

### Error Handling
- Catch all exceptions at route handlers
- Log errors with context (user_id, request_id, timestamp)
- Return user-friendly error messages
- Use appropriate HTTP status codes
- Never expose internal errors to users

### Testing (Recommended)
- **Priority 1:** MCP tool tests (inputs → expected outputs)
- **Priority 2:** API endpoint tests (auth, validation, CRUD)
- **Priority 3:** Database model tests (constraints, relationships)
- **Framework:** pytest for Python, Jest for TypeScript

## Deployment Standards

### Docker Best Practices
- Use official slim images (`python:3.13-slim`, `node:20-alpine`)
- Multi-stage builds for build/runtime separation
- Order Dockerfile to maximize layer caching
- Run as non-root user
- Scan images for vulnerabilities

### Kubernetes Resource Limits
All deployments MUST set resource requests and limits:
```yaml
resources:
  requests:
    memory: "128Mi"
    cpu: "100m"
  limits:
    memory: "256Mi"
    cpu: "200m"
```

### Secrets Management
- Never commit secrets to Git
- Use environment variables in local development (`.env` file, gitignored)
- Use Kubernetes Secrets or Dapr Secrets in production
- Rotate secrets periodically

### Dapr Configuration (Phase V)
**Required Components:**
- **Pub/Sub:** `pubsub.kafka` (for Kafka integration)
- **State Store:** `state.postgresql` (for conversation state)
- **Secrets:** `secretstores.kubernetes` (for credentials)
- **Jobs API:** For scheduled reminders

**Component Location:** `/dapr-components/` in project root

## Monitoring and Observability (Phase V)

### Logging Standards
Use structured JSON logging with standardized fields:
```json
{
  "timestamp": "2026-01-31T12:00:00Z",
  "level": "INFO",
  "service": "backend",
  "user_id": "user123",
  "request_id": "abc123",
  "message": "Task created successfully",
  "task_id": 5
}
```

### Health Checks
All services MUST expose:
- `GET /health` → Returns 200 if service is up
- `GET /health/ready` → Returns 200 if service is ready (DB connected, etc.)

## Git Workflow

### Branching Strategy
- `main` - Production-ready code
- `phase-1`, `phase-2`, etc. - Phase-specific development
- `feature/<feature-name>` - Individual features

**Rules:**
- Never push directly to `main`
- Merge phase branches to `main` after phase completion
- Tag releases: `v1.0.0-phase1`, `v2.0.0-phase2`, etc.

### Commit Messages
**Format:** Conventional Commits `<type>(<scope>): <description>`

**Types:** feat, fix, docs, refactor, test, chore

**Examples:**
```
feat(chatbot): add MCP tool for task completion [T-023]
fix(api): handle missing conversation_id in chat endpoint [T-019]
```

### Repository Structure
```
hackathon-todo/
├── .specify/
├── specs/
├── history/
│   ├── prompts/
│   └── adr/
├── frontend/
├── backend/
├── dapr-components/ (Phase V)
├── helm-charts/ (Phase IV-V)
├── docker-compose.yml
└── .github/workflows/
```

## Performance Expectations

### Response Times
- API endpoints: < 200ms (p95)
- Database queries: < 50ms (p95)
- Chatbot responses: < 3s (including AI inference)

### Scalability (Phase V)
- Backend: 100 concurrent users, replicas min 2, max 10
- Frontend: 1000 page views/hour, replicas min 2, max 5
- Kafka: 1000 events/minute

## Submission Standards

### GitHub Repository
- Public repository with clear README
- All spec files in `/specs/`
- Working setup instructions
- Video demo link (< 90 seconds)

### Demo Video
- Maximum 90 seconds
- Show working features, not just code
- Clear audio quality

### Vercel Deployment (Phase II onwards)
- Frontend deployed on Vercel
- Environment variables configured
- Build succeeds without errors

### Cloud Deployment (Phase V)
- Application accessible via public URL
- Health checks passing
- All services running healthy
- Kafka topics operational

## Governance

This constitution supersedes all other practices during the hackathon.

**Hierarchy of Authority (when conflicts arise):**
1. **Spec-Kit Artifacts** (`constitution` > `speckit.specify` > `speckit.plan` > `speckit.tasks`)
2. **Hackathon Documentation** (official PDF)
3. **AGENTS.md** (agent interaction rules)
4. **Mentor Clarifications**

**Amendment Process:**
- Constitution is immutable during the hackathon
- Post-hackathon: Propose amendments via GitHub issues
- Panaversity team reviews and approves changes

**Compliance:**
- All PRs/reviews MUST verify compliance with these principles
- Complexity MUST be justified with explicit rationale
- Use CLAUDE.md for runtime development guidance

**Version**: 1.0.0 | **Ratified**: 2026-01-31 | **Last Amended**: 2026-01-31
