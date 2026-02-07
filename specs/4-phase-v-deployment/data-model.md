# Data Model: Phase V - Advanced Cloud Deployment

**Feature**: Phase V Specification | **Created**: 2026-02-03

## Entity Definitions

### Task Entity

**Purpose**: Core domain entity representing a todo item with extended capabilities (due dates, priority, tags, recurrence).

**Fields**:

| Field | Type | Nullable | Indexed | Constraints | Purpose |
|-------|------|----------|---------|-------------|---------|
| id | UUID | No | Yes (PK) | Primary Key | Unique task identifier |
| user_id | UUID | No | Yes (FK) | Foreign Key → User | Task ownership |
| title | String(255) | No | No | 1–255 chars, required | Task name |
| description | Text | Yes | No | Optional | Detailed task info |
| status | Enum | No | Yes | pending \| completed | Task state |
| due_date | DateTime | Yes | Yes | Future date if set | When task is due |
| priority | Enum | No | No | High \| Medium \| Low (default: Medium) | Task urgency |
| tags | JSON Array[String] | Yes | Yes (GIN index) | searchable keywords | Task categorization (max 10 tags) |
| recurring_rule | String(255) | Yes | No | RFC 5545 RRULE format or null | Recurrence pattern (e.g., FREQ=WEEKLY;BYDAY=MO) |
| reminder_settings | JSON Object | Yes | No | {lead_time_hours: [int, ...]} | Reminder configuration |
| created_at | DateTime | No | No | auto-generated | Record creation timestamp |
| updated_at | DateTime | No | No | auto-updated | Last modification timestamp |
| completed_at | DateTime | Yes | Yes | Set when status→completed | Task completion timestamp |

**Relationships**:
- Many-to-One with User (user_id FK)
- One-to-Many with Reminder (1 task can have multiple reminders)
- One-to-Many with Event (audit trail, optional)

**Validations**:
- title: 1–255 characters, non-empty
- description: max 1000 characters
- due_date: must be future date (if provided); must be on or after current timestamp
- priority: must be High, Medium, or Low
- tags: max 10 tags, each 1–50 characters, no duplicates
- recurring_rule: must conform to RFC 5545 RRULE syntax (validated on parse, e.g., "FREQ=WEEKLY;BYDAY=MO,WE,FR")
- reminder_settings.lead_time_hours: each value 0–720 (30 days), array not empty if present
- status transition: pending → completed only (not reversible)
- completed_at: only set when status transitions to completed

**State Transitions**:
```
pending → completed (via PATCH /tasks/{id}/complete)
(no other transitions allowed)
```

### Reminder Entity

**Purpose**: Represents a scheduled reminder notification for a task's due date.

**Fields**:

| Field | Type | Nullable | Indexed | Constraints | Purpose |
|-------|------|----------|---------|-------------|---------|
| id | UUID | No | Yes (PK) | Primary Key | Unique reminder ID |
| task_id | UUID | No | Yes (FK) | Foreign Key → Task | Links to task |
| user_id | UUID | No | Yes (FK) | Foreign Key → User | Reminder recipient |
| reminder_time | DateTime | No | Yes | Must be before task due_date | When reminder triggers |
| lead_time_hours | Integer | No | No | 0–720 hours | Hours before due_date |
| status | Enum | No | No | pending \| delivered \| dismissed | Reminder state |
| delivered_at | DateTime | Yes | No | Set when status→delivered | When reminder was sent |
| created_at | DateTime | No | No | auto-generated | Record creation timestamp |

**Relationships**:
- Many-to-One with Task (task_id FK)
- Many-to-One with User (user_id FK)

**Validations**:
- reminder_time: must be ≤ task.due_date
- lead_time_hours: 0–720 hours (1–30 days)
- status: pending → delivered or pending → dismissed
- delivered_at: only set when status→delivered

**State Transitions**:
```
pending → delivered (when reminder is sent)
pending → dismissed (user dismisses notification)
```

### Event Entity (Optional Audit Trail)

**Purpose**: Optional persistent storage of Kafka events for debugging, replay, and compliance auditing.

**Fields**:

| Field | Type | Purpose |
|-------|------|---------|
| id | UUID | Primary key |
| event_id | String | UUID from Kafka, globally unique |
| event_type | String | task-created, task-updated, task-completed, reminder-triggered, etc. |
| task_id | UUID | Associated task |
| user_id | UUID | Actor/owner |
| payload | JSON | Full event data (immutable) |
| timestamp | DateTime | Event occurrence time |
| source_service | String | Service that published event (task-api, recurring-worker, etc.) |
| created_at | DateTime | When event was stored |

**Purpose**: Non-critical, used only for audit/debugging. Can be a separate event log table or document store.

### User Entity (Pre-existing from Phase I-IV)

**Assumed fields** (used for foreign keys):
- id: UUID (primary key)
- email: String (unique)
- timezone_preference: String (e.g., "America/New_York", default: "UTC")
- created_at: DateTime
- updated_at: DateTime

**Extension for Phase V**:
- Add optional timezone_preference field if not present (for reminder time calculations)

---

## Database Schema (SQL)

### Task Table

```sql
CREATE TABLE task (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
  title VARCHAR(255) NOT NULL,
  description TEXT,
  status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'completed')),
  due_date TIMESTAMP,
  priority VARCHAR(10) NOT NULL DEFAULT 'Medium' CHECK (priority IN ('High', 'Medium', 'Low')),
  tags JSONB DEFAULT '[]'::jsonb,
  recurring_rule VARCHAR(255),
  reminder_settings JSONB DEFAULT '{}'::jsonb,
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
  completed_at TIMESTAMP
);

CREATE INDEX idx_task_user_id ON task(user_id);
CREATE INDEX idx_task_status ON task(status);
CREATE INDEX idx_task_due_date ON task(due_date);
CREATE INDEX idx_task_priority ON task(priority);
CREATE INDEX idx_task_tags ON task USING GIN(tags);
CREATE INDEX idx_task_created_at ON task(created_at DESC);
```

### Reminder Table

```sql
CREATE TABLE reminder (
  id UUID PRIMARY KEY,
  task_id UUID NOT NULL REFERENCES task(id) ON DELETE CASCADE,
  user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
  reminder_time TIMESTAMP NOT NULL,
  lead_time_hours INTEGER NOT NULL CHECK (lead_time_hours >= 0 AND lead_time_hours <= 720),
  status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'delivered', 'dismissed')),
  delivered_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_reminder_task_id ON reminder(task_id);
CREATE INDEX idx_reminder_user_id ON reminder(user_id);
CREATE INDEX idx_reminder_time ON reminder(reminder_time);
CREATE INDEX idx_reminder_status ON reminder(status);
```

### Event Log Table (Optional)

```sql
CREATE TABLE event_log (
  id UUID PRIMARY KEY,
  event_id VARCHAR(255) UNIQUE NOT NULL,
  event_type VARCHAR(50) NOT NULL,
  task_id UUID REFERENCES task(id) ON DELETE SET NULL,
  user_id UUID REFERENCES "user"(id) ON DELETE SET NULL,
  payload JSONB NOT NULL,
  timestamp TIMESTAMP NOT NULL,
  source_service VARCHAR(100) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_event_log_event_id ON event_log(event_id);
CREATE INDEX idx_event_log_task_id ON event_log(task_id);
CREATE INDEX idx_event_log_user_id ON event_log(user_id);
CREATE INDEX idx_event_log_timestamp ON event_log(timestamp DESC);
CREATE INDEX idx_event_log_event_type ON event_log(event_type);
```

---

## SQLModel Definitions (Python)

```python
# models/task.py
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from sqlmodel import SQLModel, Field, Relationship
from pydantic import field_validator

class TaskBase(SQLModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    status: str = Field(default="pending")
    due_date: Optional[datetime] = None
    priority: str = Field(default="Medium")
    tags: List[str] = Field(default_factory=list)
    recurring_rule: Optional[str] = None
    reminder_settings: dict = Field(default_factory=dict)

    @field_validator('priority')
    def validate_priority(cls, v):
        if v not in ['High', 'Medium', 'Low']:
            raise ValueError('Invalid priority')
        return v

    @field_validator('status')
    def validate_status(cls, v):
        if v not in ['pending', 'completed']:
            raise ValueError('Invalid status')
        return v

    @field_validator('tags')
    def validate_tags(cls, v):
        if len(v) > 10:
            raise ValueError('Max 10 tags allowed')
        return v

    @field_validator('recurring_rule')
    def validate_rrule(cls, v):
        if v:
            from rrule import rrulestr
            try:
                rrulestr(v)
            except Exception as e:
                raise ValueError(f'Invalid RRULE: {e}')
        return v

class Task(TaskBase, table=True):
    __tablename__ = "task"
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None

    # Relationships
    user: "User" = Relationship(back_populates="tasks")
    reminders: List["Reminder"] = Relationship(back_populates="task")

class TaskRead(TaskBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]

# models/reminder.py
class ReminderBase(SQLModel):
    task_id: UUID
    user_id: UUID
    reminder_time: datetime
    lead_time_hours: int = Field(ge=0, le=720)
    status: str = Field(default="pending")
    delivered_at: Optional[datetime] = None

class Reminder(ReminderBase, table=True):
    __tablename__ = "reminder"
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    task: Task = Relationship(back_populates="reminders")
```

---

## Data Relationships Diagram

```
User (1)
  ↓ (1:N)
Task (N)
  ↓ (1:N)
Reminder (N)

User (1)
  ↓ (1:N)
Reminder (N)

Task (1)
  ↓ (1:N)
EventLog (N) [optional audit]
```

---

## Query Patterns & Indexes

| Query | Index Used | Performance Note |
|-------|-----------|------------------|
| Get all pending tasks for user | idx_task_user_id, idx_task_status | Fast |
| Get tasks due in next 7 days | idx_task_due_date | Fast |
| Filter by priority | idx_task_priority | Fast |
| Search tags | idx_task_tags (GIN index) | Fast |
| Get reminders for task | idx_reminder_task_id | Fast |
| Get pending reminders before time T | idx_reminder_time, idx_reminder_status | Fast |
| List all reminders for user | idx_reminder_user_id | Medium (consider pagination) |
| Get tasks by keyword (title/description) | Full-text search index needed | Requires GIN index on title/description |

---

## Data Migration Strategy

### Migration 1: Add Phase V fields to Task

```python
# alembic/versions/001_add_phase_v_fields.py
from alembic import op
import sqlalchemy as sa

def upgrade():
    op.add_column('task', sa.Column('due_date', sa.DateTime, nullable=True))
    op.add_column('task', sa.Column('priority', sa.String(10), nullable=False, server_default='Medium'))
    op.add_column('task', sa.Column('tags', sa.JSON, nullable=False, server_default='[]'))
    op.add_column('task', sa.Column('recurring_rule', sa.String(255), nullable=True))
    op.add_column('task', sa.Column('reminder_settings', sa.JSON, nullable=False, server_default='{}'))
    op.add_column('task', sa.Column('completed_at', sa.DateTime, nullable=True))

    op.create_index('idx_task_due_date', 'task', ['due_date'])
    op.create_index('idx_task_priority', 'task', ['priority'])
    op.create_index('idx_task_tags', 'task', ['tags'], postgresql_using='gin')

def downgrade():
    op.drop_index('idx_task_tags')
    op.drop_index('idx_task_priority')
    op.drop_index('idx_task_due_date')
    op.drop_column('task', 'completed_at')
    op.drop_column('task', 'reminder_settings')
    op.drop_column('task', 'recurring_rule')
    op.drop_column('task', 'tags')
    op.drop_column('task', 'priority')
    op.drop_column('task', 'due_date')
```

### Migration 2: Create Reminder table

```python
# alembic/versions/002_create_reminder_table.py
def upgrade():
    op.create_table(
        'reminder',
        sa.Column('id', sa.UUID, primary_key=True),
        sa.Column('task_id', sa.UUID, sa.ForeignKey('task.id')),
        sa.Column('user_id', sa.UUID, sa.ForeignKey('user.id')),
        sa.Column('reminder_time', sa.DateTime, nullable=False),
        sa.Column('lead_time_hours', sa.Integer, nullable=False),
        sa.Column('status', sa.String(20), nullable=False, server_default='pending'),
        sa.Column('delivered_at', sa.DateTime, nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.func.now())
    )
    op.create_index('idx_reminder_task_id', 'reminder', ['task_id'])
    op.create_index('idx_reminder_user_id', 'reminder', ['user_id'])
    op.create_index('idx_reminder_time', 'reminder', ['reminder_time'])
    op.create_index('idx_reminder_status', 'reminder', ['status'])

def downgrade():
    op.drop_table('reminder')
```

---

## Notes

- All migrations are backward-compatible; no breaking schema changes
- Existing tasks retain NULL/default values for new fields
- Indexes are strategically placed for common query patterns
- JSON fields (tags, reminder_settings) chosen for flexibility and semi-structured data
- Event log is optional; recommended for compliance but not required for base functionality
