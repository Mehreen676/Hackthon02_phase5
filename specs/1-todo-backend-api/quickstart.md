# Quickstart Guide: Todo Backend API

**Branch**: `1-todo-backend-api` | **Date**: 2026-01-31

## Prerequisites

- Python 3.13+
- PostgreSQL 15+ (or Neon serverless account)
- Git

## Quick Setup

### 1. Clone and Navigate

```bash
git clone <repository-url>
cd fullstack_todo_app
git checkout 1-todo-backend-api
```

### 2. Create Virtual Environment

```bash
cd backend
python -m venv venv

# Linux/macOS
source venv/bin/activate

# Windows
.\venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Create `.env` file in `backend/` directory:

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/todo_db

# For Neon serverless:
# DATABASE_URL=postgresql+asyncpg://user:password@ep-xxx.region.aws.neon.tech/todo_db?sslmode=require

# JWT Configuration
JWT_SECRET_KEY=your-256-bit-secret-key-minimum-32-characters
JWT_ALGORITHM=HS256
JWT_EXPIRATION_DAYS=7

# Application
DEBUG=true
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

Generate a secure secret key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 5. Database Setup

**Option A: Local PostgreSQL**

```bash
createdb todo_db
```

**Option B: Neon Serverless**

1. Create account at [neon.tech](https://neon.tech)
2. Create new project
3. Copy connection string to `.env`

### 6. Run Migrations

```bash
alembic upgrade head
```

### 7. Start Development Server

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

API available at: http://localhost:8000

## Verify Installation

### Health Check

```bash
curl http://localhost:8000/health
# Expected: {"status": "ok", "timestamp": "..."}

curl http://localhost:8000/health/ready
# Expected: {"status": "ready", "database": "connected", "timestamp": "..."}
```

### API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Development Workflow

### Running Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=src --cov-report=html

# Specific test file
pytest tests/integration/test_auth.py -v
```

### Code Quality

```bash
# Format code
black src tests

# Lint
ruff check src tests

# Type check
mypy src
```

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1
```

## Project Structure Overview

```
backend/
├── src/
│   ├── main.py           # FastAPI app entry point
│   ├── config.py         # Environment configuration
│   ├── database.py       # Database session management
│   ├── models/           # SQLModel database models
│   ├── schemas/          # Pydantic request/response schemas
│   ├── api/              # API route handlers
│   ├── services/         # Business logic layer
│   ├── middleware/       # Request processing (auth)
│   └── utils/            # Shared utilities
├── tests/
│   ├── unit/             # Unit tests
│   └── integration/      # API integration tests
├── alembic/              # Database migrations
├── requirements.txt
└── pyproject.toml
```

## Common Tasks

### Register a User

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123", "name": "Test User"}'
```

### Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}'
```

### Create a Task (with token)

```bash
export TOKEN="your-jwt-token-here"
export USER_ID="usr_abc123"

curl -X POST "http://localhost:8000/api/${USER_ID}/tasks" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${TOKEN}" \
  -d '{"title": "My first task", "priority": "high"}'
```

## Troubleshooting

### Database Connection Issues

1. Verify PostgreSQL is running
2. Check DATABASE_URL format in `.env`
3. Ensure database exists: `psql -c "\l" | grep todo_db`

### Migration Errors

```bash
# Reset migrations (development only)
alembic downgrade base
alembic upgrade head
```

### JWT Errors

1. Verify JWT_SECRET_KEY is at least 32 characters
2. Check token expiration (default: 7 days)
3. Ensure Authorization header format: `Bearer <token>`

## Next Steps

1. Review [spec.md](./spec.md) for feature requirements
2. Review [plan.md](./plan.md) for architecture decisions
3. Review [data-model.md](./data-model.md) for entity definitions
4. Review [contracts/openapi.yaml](./contracts/openapi.yaml) for API specification
5. Run `/sp.tasks` to generate implementation tasks
