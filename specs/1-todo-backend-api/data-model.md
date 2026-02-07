# Data Model: Todo Backend API

**Branch**: `1-todo-backend-api` | **Date**: 2026-01-31

## Overview

Entity definitions for the Todo Backend API, derived from functional requirements FR-001 through FR-047.

---

## Entity Relationship Diagram

```
┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│    User     │       │    Task     │       │    Tag      │
├─────────────┤       ├─────────────┤       ├─────────────┤
│ id (PK)     │◄──────│ user_id (FK)│       │ id (PK)     │
│ email       │       │ id (PK)     │       │ user_id (FK)│──────►│ User │
│ name        │       │ title       │       │ name        │
│ hashed_pwd  │       │ description │       │ color       │
│ created_at  │       │ completed   │       └─────────────┘
│ updated_at  │       │ priority    │             │
└─────────────┘       │ due_date    │             │
                      │ reminder    │       ┌─────┴─────┐
                      │ recurrence  │       │  TaskTag  │
                      │ interval    │       ├───────────┤
                      │ parent_id   │◄──────│ task_id   │
                      │ created_at  │       │ tag_id    │
                      │ updated_at  │       └───────────┘
                      │ completed_at│
                      └─────────────┘
```

---

## Entity: User

**Purpose**: Represents a registered account holder (FR-001, FR-002)

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | VARCHAR(255) | PK | Unique identifier (prefixed: usr_) |
| email | VARCHAR(255) | UNIQUE, NOT NULL | User's email address |
| name | VARCHAR(100) | NOT NULL | Display name |
| hashed_password | VARCHAR(255) | NOT NULL | bcrypt-hashed password |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Account creation time |
| updated_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Last modification time |

**Indexes**:
- `idx_users_email` on email (lookup by email during login)

**Validation Rules** (FR-001):
- email: Valid email format (contains @)
- password (input): Minimum 8 characters
- name: 1-100 characters

**SQLModel Definition**:
```python
class User(SQLModel, table=True):
    __tablename__ = "users"

    id: str = Field(primary_key=True)
    email: str = Field(sa_column=Column(String(255), unique=True, nullable=False))
    name: str = Field(sa_column=Column(String(100), nullable=False))
    hashed_password: str = Field(sa_column=Column(String(255), nullable=False))
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(TIMESTAMP(timezone=True), nullable=False)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(TIMESTAMP(timezone=True), nullable=False)
    )

    # Relationships
    tasks: list["Task"] = Relationship(back_populates="user")
    tags: list["Tag"] = Relationship(back_populates="user")
```

---

## Entity: Task

**Purpose**: Represents a todo item owned by a user (FR-009 through FR-036)

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | SERIAL | PK | Auto-incrementing identifier |
| user_id | VARCHAR(255) | FK → users.id, NOT NULL | Owner reference |
| title | VARCHAR(200) | NOT NULL | Task title |
| description | TEXT | NULLABLE | Task description |
| completed | BOOLEAN | NOT NULL, DEFAULT FALSE | Completion status |
| priority | VARCHAR(20) | NOT NULL, DEFAULT 'medium' | high/medium/low |
| due_date | TIMESTAMPTZ | NULLABLE | Deadline with time |
| reminder_time | TIMESTAMPTZ | NULLABLE | Reminder before due date |
| recurrence_pattern | VARCHAR(20) | NOT NULL, DEFAULT 'none' | none/daily/weekly/monthly/custom |
| recurrence_interval | INTEGER | NULLABLE | Days for custom recurrence |
| parent_task_id | INTEGER | FK → tasks.id, NULLABLE | Original recurring task |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Creation time |
| updated_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Last modification time |
| completed_at | TIMESTAMPTZ | NULLABLE | When marked complete |

**Indexes**:
- `idx_tasks_user_id` on user_id
- `idx_tasks_completed` on completed
- `idx_tasks_priority` on priority
- `idx_tasks_due_date` on due_date
- `idx_tasks_user_completed_created` on (user_id, completed, created_at)

**Constraints**:
- priority CHECK (priority IN ('high', 'medium', 'low'))
- recurrence_pattern CHECK (recurrence_pattern IN ('none', 'daily', 'weekly', 'monthly', 'custom'))
- ON DELETE CASCADE for user_id foreign key
- ON DELETE SET NULL for parent_task_id foreign key

**Validation Rules**:
- title: 1-200 characters, required (FR-009)
- description: max 1000 characters, optional (FR-009)
- due_date: must be in future at creation (FR-029)
- reminder_time: must be before due_date and in future (FR-030)
- recurrence_interval: positive integer when pattern is 'custom' (FR-034)

**SQLModel Definition**:
```python
class PriorityEnum(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class RecurrenceEnum(str, Enum):
    NONE = "none"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    CUSTOM = "custom"

class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: int | None = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id", nullable=False)
    title: str = Field(sa_column=Column(String(200), nullable=False))
    description: str | None = Field(default=None, sa_column=Column(Text))
    completed: bool = Field(default=False, nullable=False)
    priority: PriorityEnum = Field(default=PriorityEnum.MEDIUM, nullable=False)
    due_date: datetime | None = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True))
    )
    reminder_time: datetime | None = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True))
    )
    recurrence_pattern: RecurrenceEnum = Field(
        default=RecurrenceEnum.NONE, nullable=False
    )
    recurrence_interval: int | None = Field(default=None)
    parent_task_id: int | None = Field(
        default=None,
        foreign_key="tasks.id"
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(TIMESTAMP(timezone=True), nullable=False)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(TIMESTAMP(timezone=True), nullable=False)
    )
    completed_at: datetime | None = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True))
    )

    # Relationships
    user: "User" = Relationship(back_populates="tasks")
    tags: list["Tag"] = Relationship(
        back_populates="tasks",
        link_model="TaskTag"
    )
    parent_task: "Task" | None = Relationship(
        sa_relationship_kwargs={"remote_side": "Task.id"}
    )
```

---

## Entity: Tag

**Purpose**: Represents a user-defined category (FR-018, FR-019)

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | SERIAL | PK | Auto-incrementing identifier |
| user_id | VARCHAR(255) | FK → users.id, NOT NULL | Owner reference |
| name | VARCHAR(50) | NOT NULL | Tag name |
| color | VARCHAR(7) | NULLABLE | Hex color code (#RRGGBB) |

**Indexes**:
- `idx_tags_user_id` on user_id

**Constraints**:
- UNIQUE (user_id, name) - tag names unique per user (FR-019)
- ON DELETE CASCADE for user_id foreign key

**Validation Rules**:
- name: 1-50 characters, required (FR-018)
- color: valid hex format #RRGGBB or null (FR-018)

**SQLModel Definition**:
```python
class Tag(SQLModel, table=True):
    __tablename__ = "tags"

    id: int | None = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id", nullable=False)
    name: str = Field(sa_column=Column(String(50), nullable=False))
    color: str | None = Field(
        default=None,
        sa_column=Column(String(7))
    )

    # Relationships
    user: "User" = Relationship(back_populates="tags")
    tasks: list["Task"] = Relationship(
        back_populates="tags",
        link_model="TaskTag"
    )

    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_tag_user_name"),
    )
```

---

## Entity: TaskTag (Junction Table)

**Purpose**: Many-to-many relationship between tasks and tags (FR-020, FR-021)

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| task_id | INTEGER | PK, FK → tasks.id | Task reference |
| tag_id | INTEGER | PK, FK → tags.id | Tag reference |

**Indexes**:
- `idx_task_tags_task_id` on task_id
- `idx_task_tags_tag_id` on tag_id

**Constraints**:
- PRIMARY KEY (task_id, tag_id)
- ON DELETE CASCADE for both foreign keys (FR-022)

**SQLModel Definition**:
```python
class TaskTag(SQLModel, table=True):
    __tablename__ = "task_tags"

    task_id: int = Field(
        foreign_key="tasks.id",
        primary_key=True
    )
    tag_id: int = Field(
        foreign_key="tags.id",
        primary_key=True
    )
```

---

## State Transitions

### Task Completion State

```
┌──────────────┐     complete()     ┌──────────────┐
│  Incomplete  │ ──────────────────►│   Complete   │
│ completed=F  │                    │ completed=T  │
│              │◄────────────────── │completed_at= │
└──────────────┘   uncomplete()     │   NOW()      │
                                    └──────────────┘
```

### Recurring Task Generation

```
┌─────────────────┐
│ Recurring Task  │
│ (completed=F)   │
└────────┬────────┘
         │ mark complete
         ▼
┌─────────────────┐     auto-create     ┌─────────────────┐
│ Original Task   │ ───────────────────►│ New Occurrence  │
│ (completed=T)   │                     │ (completed=F)   │
│                 │                     │ parent_id=orig  │
└─────────────────┘                     │ due_date+=delta │
                                        └─────────────────┘
```

---

## Database Migrations

**Initial Migration (001_initial_schema.py)**:
1. Create users table
2. Create tasks table with foreign key to users
3. Create tags table with foreign key to users
4. Create task_tags junction table
5. Create all indexes

**Migration Strategy**:
- Use Alembic for version-controlled migrations
- Each migration is idempotent (can run multiple times safely)
- Include rollback (downgrade) for each migration
- Test migrations on empty database and with sample data
