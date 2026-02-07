# Research: Todo Backend API

**Branch**: `1-todo-backend-api` | **Date**: 2026-01-31

## Overview

Technology decisions and best practices research for the Todo Backend API implementation.

---

## 1. Authentication Strategy

### Decision: JWT with HS256 Algorithm

**Rationale**:
- Constitution mandates "Better Auth with JWT" for Phase II
- HS256 (symmetric) is simpler and sufficient for single-service architecture
- 7-day token expiration balances security and user convenience

**Alternatives Considered**:
| Option | Pros | Cons | Verdict |
|--------|------|------|---------|
| RS256 (asymmetric) | Better for distributed systems | Overkill for single backend | Rejected |
| Session-based auth | Simpler state management | Not stateless, constitution violation | Rejected |
| OAuth2 (external) | Social login support | Out of scope for Phase II | Rejected |

**Implementation Details**:
- Library: `python-jose[cryptography]` for JWT encoding/decoding
- Secret key: Minimum 256-bit (32 characters) from environment variable
- Token payload: `user_id`, `email`, `iat`, `exp`
- Password hashing: `passlib[bcrypt]` with cost factor 12

---

## 2. Database Design

### Decision: PostgreSQL with SQLModel ORM

**Rationale**:
- Constitution mandates Neon PostgreSQL for Phase II
- SQLModel combines SQLAlchemy Core with Pydantic validation
- Alembic for version-controlled migrations

**Connection Pooling**:
- Neon serverless handles pooling automatically
- Configure min 5, max 20 connections for local development
- Use `asyncpg` driver for async support

**Schema Strategy**:
- Single schema with 4 tables: users, tasks, tags, task_tags
- Foreign keys with CASCADE delete where appropriate
- Indexes on: user_id (all tables), email (users), completed/priority/due_date (tasks)

---

## 3. API Design Patterns

### Decision: RESTful with Resource-Based URLs

**Rationale**:
- Constitution specifies `/api/{user_id}/{resource}` pattern
- REST is widely understood and tooling-rich
- OpenAPI 3.0 for contract documentation

**URL Patterns**:
```
POST   /api/auth/register
POST   /api/auth/login
GET    /api/{user_id}/tasks
POST   /api/{user_id}/tasks
GET    /api/{user_id}/tasks/{id}
PUT    /api/{user_id}/tasks/{id}
DELETE /api/{user_id}/tasks/{id}
PATCH  /api/{user_id}/tasks/{id}/complete
GET    /api/{user_id}/tasks/upcoming
GET    /api/{user_id}/tasks/overdue
POST   /api/{user_id}/tasks/bulk-complete
POST   /api/{user_id}/tasks/bulk-delete
GET    /api/{user_id}/tasks/stats
GET    /api/{user_id}/tags
POST   /api/{user_id}/tags
DELETE /api/{user_id}/tags/{id}
POST   /api/{user_id}/tasks/{task_id}/tags
DELETE /api/{user_id}/tasks/{task_id}/tags/{tag_id}
GET    /health
GET    /health/ready
```

**Response Format** (per constitution):
```json
{
  "success": true,
  "data": {...},
  "error": null,
  "message": "Operation successful"
}
```

---

## 4. Password Hashing

### Decision: bcrypt with Cost Factor 12

**Rationale**:
- Industry standard for password hashing
- Cost factor 12 provides ~250ms hash time (secure but responsive)
- Built-in salt generation

**Alternatives Considered**:
| Option | Pros | Cons | Verdict |
|--------|------|------|---------|
| Argon2 | Memory-hard, newer | More complex setup | Future consideration |
| PBKDF2 | NIST approved | Slower, less memory-hard | Rejected |
| SHA-256 | Fast | Not designed for passwords | Rejected (insecure) |

---

## 5. Error Handling Strategy

### Decision: Custom Exception Classes with HTTP Mapping

**Implementation**:
```python
class TodoAPIException(Exception):
    status_code: int
    error_code: str
    message: str

class NotFoundError(TodoAPIException):
    status_code = 404
    error_code = "NOT_FOUND"

class ForbiddenError(TodoAPIException):
    status_code = 403
    error_code = "FORBIDDEN"

class UnauthorizedError(TodoAPIException):
    status_code = 401
    error_code = "UNAUTHORIZED"

class ValidationError(TodoAPIException):
    status_code = 400
    error_code = "VALIDATION_ERROR"
```

**Error Response Format**:
```json
{
  "success": false,
  "data": null,
  "error": "VALIDATION_ERROR",
  "message": "Title must be between 1 and 200 characters"
}
```

---

## 6. Filtering and Search

### Decision: Query Parameter Based with SQLAlchemy Dynamic Filters

**Implementation**:
- Status: `?status=pending|completed|all`
- Priority: `?priority=high|medium|low`
- Tags: `?tag=1,2,3` (OR logic)
- Search: `?q=keyword` (ILIKE on title and description)
- Sort: `?sort=created_at|due_date|priority|title&order=asc|desc`
- Pagination: `?page=1&limit=20`

**Query Building**:
```python
query = select(Task).where(Task.user_id == user_id)
if status == "pending":
    query = query.where(Task.completed == False)
if priority:
    query = query.where(Task.priority == priority)
if tag_ids:
    query = query.join(TaskTag).where(TaskTag.tag_id.in_(tag_ids))
if search:
    query = query.where(
        or_(
            Task.title.ilike(f"%{search}%"),
            Task.description.ilike(f"%{search}%")
        )
    )
```

---

## 7. Recurring Task Logic

### Decision: Create-on-Complete with Parent Reference

**Algorithm**:
1. When task with recurrence_pattern != "none" is marked complete
2. Calculate next due_date based on pattern:
   - daily: +1 day
   - weekly: +7 days
   - monthly: +1 month (using dateutil.relativedelta)
   - custom: +recurrence_interval days
3. Create new task copying: title, description, priority, tags, recurrence settings
4. Set parent_task_id to original task's ID
5. If original had no due_date, use current timestamp as base

**Edge Cases**:
- End of month handling: Feb 28 + 1 month = Mar 28 (not Mar 31)
- Timezone: All calculations in UTC

---

## 8. Bulk Operations

### Decision: Transaction-Wrapped Batch Updates

**Implementation**:
```python
async def bulk_complete(user_id: str, task_ids: list[int]) -> int:
    # Validate ownership first
    owned_tasks = await get_tasks_by_ids(user_id, task_ids)
    if len(owned_tasks) != len(task_ids):
        raise ForbiddenError("Some tasks do not belong to user")

    # Batch update in transaction
    async with session.begin():
        result = await session.execute(
            update(Task)
            .where(Task.id.in_(task_ids))
            .values(completed=True, updated_at=datetime.utcnow())
        )
    return result.rowcount
```

**Constraints**:
- Maximum 100 tasks per operation
- All-or-nothing: if any task not owned, entire operation fails
- Returns count of affected rows

---

## 9. Performance Optimizations

### Decision: Index Strategy and Query Optimization

**Indexes**:
```sql
CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_completed ON tasks(completed);
CREATE INDEX idx_tasks_priority ON tasks(priority);
CREATE INDEX idx_tasks_due_date ON tasks(due_date);
CREATE INDEX idx_tasks_user_status_created ON tasks(user_id, completed, created_at);
CREATE INDEX idx_tags_user_id ON tags(user_id);
CREATE INDEX idx_task_tags_task_id ON task_tags(task_id);
CREATE INDEX idx_task_tags_tag_id ON task_tags(tag_id);
```

**Query Optimizations**:
- Use `selectinload` for tags to avoid N+1 queries
- Pagination with OFFSET/LIMIT (sufficient for expected scale)
- Connection pooling via Neon serverless

---

## 10. Testing Strategy

### Decision: pytest with async Support

**Test Layers**:
1. **Unit Tests**: Security utilities, model validations
2. **Integration Tests**: Full API endpoint tests with test database

**Fixtures**:
```python
@pytest.fixture
async def test_client():
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client

@pytest.fixture
async def auth_headers(test_client, test_user):
    response = await test_client.post("/api/auth/login", json=credentials)
    token = response.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}
```

**Coverage Targets**:
- Authentication flow: 100%
- CRUD operations: 100%
- Filtering/sorting: 90%
- Edge cases: 80%

---

## Summary

All technology decisions align with the constitution's Phase II requirements. No clarifications needed - the spec provided sufficient detail for implementation planning.

| Area | Decision | Confidence |
|------|----------|------------|
| Auth | JWT HS256, bcrypt | High |
| Database | PostgreSQL + SQLModel | High (mandated) |
| API | REST, OpenAPI 3.0 | High (mandated) |
| Errors | Custom exceptions | High |
| Filtering | Query params, dynamic SQL | High |
| Recurring | Create-on-complete | High |
| Testing | pytest async | High |
