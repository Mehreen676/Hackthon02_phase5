# Contributing to Phase V

Thank you for contributing to Phase V - Advanced Cloud Deployment! This document provides guidelines for development.

## Development Setup

### 1. Clone Repository

```bash
git clone <repository-url>
cd phase-05
git checkout 001-phase-v-deployment
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # macOS/Linux
# or venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env.local
# Edit .env.local with your configuration
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Setup environment variables
cp .env.local.example .env.local
# Edit .env.local with your configuration
```

### 4. Start Local Stack

```bash
# From project root
docker-compose up -d

# Verify services are running
docker-compose ps

# Check backend health
curl http://localhost:8000/health

# Access frontend
open http://localhost:3000
```

## Code Style

### Backend (Python)

```bash
# Format code
black backend/

# Lint code
flake8 backend/

# Type checking
mypy backend/

# Import sorting
isort backend/
```

### Frontend (TypeScript)

```bash
# Format code
npm run format

# Lint code
npm run lint

# Type checking
npm run type-check
```

## Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/integration/test_task_creation.py -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
# Open htmlcov/index.html to view coverage report
```

### Frontend Tests

```bash
cd frontend

# Run tests
npm test

# Run with coverage
npm test -- --coverage

# Watch mode
npm test -- --watch
```

## Git Workflow

### Branch Naming

Feature branches should follow this pattern:

```
<feature-type>/<description>

Examples:
- feature/recurring-tasks
- fix/dapr-connection
- docs/event-schemas
- chore/update-dependencies
```

### Commit Messages

Follow conventional commits:

```
<type>(<scope>): <subject>

<body>

<footer>

Types:
- feat: New feature
- fix: Bug fix
- docs: Documentation
- style: Code style changes
- refactor: Code refactoring
- test: Test changes
- chore: Maintenance

Example:
feat(tasks): add recurring task support

- Implement RRULE parsing for recurring rules
- Add recurring_rule field to Task model
- Create recurring-task-worker service

Closes #123
```

### Creating Pull Requests

1. **Branch**: Create feature branch from `001-phase-v-deployment`
2. **Changes**: Make focused, testable changes
3. **Tests**: Add tests for new functionality
4. **Docs**: Update relevant documentation
5. **PR Template**:
   ```
   ## Summary
   Brief description of changes

   ## Type of Change
   - [ ] New feature
   - [ ] Bug fix
   - [ ] Documentation update
   - [ ] Infrastructure change

   ## Testing
   - [ ] Tests added/updated
   - [ ] All tests passing
   - [ ] Manual testing completed

   ## Checklist
   - [ ] Code follows style guidelines
   - [ ] No breaking changes
   - [ ] Documentation updated
   - [ ] Git history is clean
   ```

## Architecture Guidelines

### Constraint Adherence

All code MUST follow Phase V Constitution principles:

- **No Direct Kafka**: Use Dapr Pub/Sub at `localhost:3500`
- **No Cron Polling**: Use Dapr Jobs API for scheduled tasks
- **Stateless Services**: Store state in PostgreSQL or Dapr State Store
- **No Hardcoded Secrets**: Use K8s Secrets via Dapr Secret Store
- **Infrastructure Agnostic**: Code doesn't assume specific Kafka/DB implementation

### File Organization

```
New Python module:
backend/app/services/my_service.py
- Clear module docstring
- Proper imports organization
- Type hints on all functions
- Descriptive docstrings

New React component:
frontend/app/components/MyComponent.tsx
- Functional component (hooks)
- TypeScript with proper typing
- Clear prop interface
- Docstring comments for complex logic
```

## Database Changes

### Creating Migrations

```bash
cd backend

# Create new migration
alembic revision --autogenerate -m "description"

# Edit alembic/versions/<revision>.py
# - Implement upgrade() function
# - Implement downgrade() function

# Test migration
alembic upgrade head
alembic downgrade -1
alembic upgrade head
```

### Migration Guidelines

- Always write both upgrade and downgrade functions
- Test migrations work both directions
- Use descriptive names
- Add docstring explaining changes

## Event Schema Changes

When modifying Kafka event schemas:

1. Update event schema in `docs/EVENT_SCHEMAS.md`
2. Add version field to event payload
3. Update consumer to handle multiple versions
4. Deprecate old version gradually
5. Document breaking changes

## Documentation

### Code Comments

Use clear, concise comments for complex logic:

```python
# Good
# Calculate next recurrence date using RRULE and user's timezone
next_date = rrule_handler.get_next_occurrence(recurring_rule, user_tz)

# Avoid
# Loop through tasks
for task in tasks:
    ...
```

### API Documentation

All endpoints should have docstrings:

```python
@app.get("/api/v1/tasks")
async def list_tasks(
    filter_priority: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 20,
) -> Dict[str, Any]:
    """List tasks with filtering and search.

    Args:
        filter_priority: Filter by priority (High/Medium/Low)
        search: Search keyword in title/description
        limit: Number of results to return

    Returns:
        Dictionary with items list and pagination info

    Example:
        GET /api/v1/tasks?filter_priority=High&search=urgent&limit=20
    """
```

## Performance Guidelines

### Database

- Use indexes on commonly filtered fields
- Lazy load relationships when possible
- Batch operations for bulk updates
- Connection pooling is configured

### Frontend

- Use React.memo for components with expensive renders
- Lazy load routes with next/dynamic
- Optimize images and assets
- Debounce search/filter operations

### Services

- Async/await for all I/O operations
- Connection pooling for external services
- Timeout handling for Dapr calls
- Circuit breaker pattern for failures

## Security Guidelines

### Secrets Handling

```python
# WRONG - Never hardcode
PASSWORD = "super_secret_123"

# RIGHT - Use environment variables
PASSWORD = os.getenv("DB_PASSWORD")

# RIGHT - Use Dapr Secrets
password = await dapr_client.get_secret("db-creds", "password")
```

### Input Validation

```python
# Use Pydantic for request validation
class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    priority: str = Field(default="Medium", regex="^(High|Medium|Low)$")

# Type hint all function parameters
def process_task(task: Task) -> None:
    ...
```

### SQL Injection Prevention

```python
# RIGHT - Use parameterized queries (SQLModel/SQLAlchemy)
tasks = session.query(Task).filter(Task.title == user_input).all()

# WRONG - Never concatenate user input
query = f"SELECT * FROM task WHERE title = '{user_input}'"
```

## Debugging

### Backend

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
uvicorn app.main:app --reload

# Use pdb for debugging
import pdb; pdb.set_trace()

# Check Dapr sidecar logs
kubectl logs -f <pod-name> -c daprd

# View database
psql -h localhost -U postgres -d todo_db
```

### Frontend

```bash
# Browser DevTools (F12)
- Network tab for API calls
- Console for JavaScript errors
- React DevTools extension

# Terminal logs
npm run dev
```

### Kubernetes

```bash
# Check pod status
kubectl get pods -A

# View pod logs
kubectl logs -f <pod-name>

# Describe pod for events
kubectl describe pod <pod-name>

# Port forward for debugging
kubectl port-forward <pod-name> 8000:8000
```

## Release Process

1. Update version in package.json and backend/__init__.py
2. Update CHANGELOG.md
3. Create release branch: `release/v1.x.x`
4. Create pull request with release notes
5. Merge to `main`
6. Create GitHub release with tags
7. Build and push Docker images
8. Deploy to cloud environments

## Questions?

- Check existing documentation in `/docs`
- Review existing code for examples
- Ask in GitHub Discussions
- Create an issue for bugs/improvements

---

**Thank you for contributing to Phase V!** 🚀
