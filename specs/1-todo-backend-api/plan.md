# Implementation Plan: Todo Backend API

**Branch**: `1-todo-backend-api` | **Date**: 2026-01-31 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/1-todo-backend-api/spec.md`

## Summary

Build a secure, scalable RESTful API backend for the Todo application implementing authentication (JWT), task CRUD operations with user isolation, tag-based organization, filtering/search/sorting, recurring tasks, bulk operations, and analytics. The implementation follows Phase II of the Todo Evolution hackathon, using Python FastAPI with SQLModel ORM and Neon PostgreSQL.

## Technical Context

**Language/Version**: Python 3.13+
**Primary Dependencies**: FastAPI, SQLModel, Pydantic v2, python-jose (JWT), passlib (bcrypt), Alembic
**Storage**: Neon Serverless PostgreSQL
**Testing**: pytest
**Target Platform**: Linux server (stateless, horizontally scalable)
**Project Type**: Web API (backend only for Phase II Step 1)
**Performance Goals**: <200ms p95 response time, 100 concurrent users
**Constraints**: <50ms p95 database queries, stateless design, user isolation enforced
**Scale/Scope**: 100 concurrent users, 1000+ tasks per user supported via pagination

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Spec-Driven Development | ✅ PASS | All code generated via Claude Code from specs |
| II. Iterative Evolution | ✅ PASS | Phase II Step 1 - backend only, builds on Phase I |
| III. AI-Native Architecture | ✅ PASS | Claude Code + Spec-Kit Plus for generation |
| IV. Cloud-Native First | ✅ PASS | Stateless design, PostgreSQL, containerizable |
| V. Security by Default | ✅ PASS | JWT auth, bcrypt hashing, user isolation, input validation |
| VI. Simplicity Over Cleverness | ✅ PASS | Standard REST patterns, clear naming, explicit error handling |

**Technology Stack Compliance (Phase II)**:
- ✅ Python FastAPI backend
- ✅ SQLModel ORM
- ✅ Neon PostgreSQL
- ✅ Better Auth pattern (JWT)
- ✅ Pydantic validation

**API Design Standards Compliance**:
- ✅ Endpoint pattern: `/api/{user_id}/{resource}`
- ✅ Standard HTTP methods and status codes
- ✅ JSON responses with data, error, message fields

**Code Quality Standards**:
- ✅ Black formatter, Ruff linter
- ✅ Type hints mandatory
- ✅ Docstrings with Task ID references
- ✅ Async/await for I/O operations

## Project Structure

### Documentation (this feature)

```text
specs/1-todo-backend-api/
├── spec.md              # Feature specification
├── plan.md              # This file
├── research.md          # Phase 0 output - technology decisions
├── data-model.md        # Phase 1 output - entity definitions
├── quickstart.md        # Phase 1 output - setup guide
├── contracts/           # Phase 1 output - API specifications
│   └── openapi.yaml     # OpenAPI 3.0 specification
├── checklists/          # Validation checklists
│   └── requirements.md  # Spec quality checklist
└── tasks.md             # Phase 2 output (created by /sp.tasks)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Settings and environment
│   ├── database.py          # Database connection and session
│   ├── models/              # SQLModel database models
│   │   ├── __init__.py
│   │   ├── user.py          # User model
│   │   ├── task.py          # Task model
│   │   └── tag.py           # Tag and TaskTag models
│   ├── schemas/             # Pydantic request/response schemas
│   │   ├── __init__.py
│   │   ├── auth.py          # Auth schemas
│   │   ├── task.py          # Task schemas
│   │   ├── tag.py           # Tag schemas
│   │   └── common.py        # Shared response schemas
│   ├── api/                 # API route handlers
│   │   ├── __init__.py
│   │   ├── auth.py          # /api/auth/* endpoints
│   │   ├── tasks.py         # /api/{user_id}/tasks/* endpoints
│   │   └── tags.py          # /api/{user_id}/tags/* endpoints
│   ├── services/            # Business logic layer
│   │   ├── __init__.py
│   │   ├── auth.py          # Authentication logic
│   │   ├── task.py          # Task CRUD and operations
│   │   └── tag.py           # Tag management
│   ├── middleware/          # Request processing
│   │   ├── __init__.py
│   │   └── auth.py          # JWT verification middleware
│   └── utils/               # Shared utilities
│       ├── __init__.py
│       ├── security.py      # Password hashing, JWT
│       └── exceptions.py    # Custom exception classes
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # pytest fixtures
│   ├── unit/                # Unit tests
│   │   ├── test_security.py
│   │   └── test_models.py
│   └── integration/         # API integration tests
│       ├── test_auth.py
│       ├── test_tasks.py
│       └── test_tags.py
├── alembic/                 # Database migrations
│   ├── versions/
│   └── env.py
├── alembic.ini
├── requirements.txt
├── pyproject.toml
└── Dockerfile
```

**Structure Decision**: Single backend project following Python FastAPI conventions. Layered architecture with clear separation: models (database), schemas (validation), services (business logic), api (HTTP handlers). This aligns with Phase II requirements and constitution guidelines.

## Complexity Tracking

> No constitution violations requiring justification. Design follows standard patterns.

| Decision | Rationale | Simpler Alternative |
|----------|-----------|---------------------|
| Service layer | Separates business logic from HTTP handlers for testability | Direct DB access in handlers - rejected for maintainability |
| SQLModel | Combines SQLAlchemy + Pydantic (constitution requirement) | Raw SQLAlchemy - rejected per stack mandate |

## Implementation Phases

### Phase 0: Research (Complete)
See [research.md](./research.md) for technology decisions.

### Phase 1: Design & Contracts (Complete)
- [data-model.md](./data-model.md) - Entity definitions
- [contracts/openapi.yaml](./contracts/openapi.yaml) - API specification
- [quickstart.md](./quickstart.md) - Development setup

### Phase 2: Task Generation
Run `/sp.tasks` to generate actionable implementation tasks.
