# Data Model: AI-Powered Todo Chatbot

**Feature**: 3-ai-chatbot | **Date**: 2026-02-06
**Source**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

---

## Overview

This document defines the data models for conversation and message persistence in the AI chatbot feature. It extends the existing Phase II schema (users, tasks, tags) with two new entities for chat functionality.

---

## Entity Relationship Diagram

```
┌──────────────┐
│    users     │
│ (existing)   │
└──────┬───────┘
       │ 1
       │
       │ N
┌──────▼─────────────┐
│  conversations     │
│                    │
│ - id (PK)         │
│ - user_id (FK)    │
│ - title           │
│ - created_at      │
│ - updated_at      │
└──────┬─────────────┘
       │ 1
       │
       │ N
┌──────▼─────────────────────┐
│       messages             │
│                            │
│ - id (PK)                 │
│ - conversation_id (FK)    │
│ - user_id (FK)            │
│ - role                    │
│ - content                 │
│ - tool_calls              │
│ - tool_call_results       │
│ - created_at              │
└────────────────────────────┘

       ┌──────────────┐
       │    tasks     │
       │ (existing)   │
       │              │
       │ Referenced   │
       │ by MCP tools │
       └──────────────┘
```

---

## New Entities

### 1. Conversation

**Purpose**: Groups related messages in a chat session.

#### Schema (SQL)

```sql
CREATE TABLE conversations (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_updated_at ON conversations(updated_at);
```

#### Schema (SQLModel / Python)

```python
from sqlmodel import Field, SQLModel, Relationship
from datetime import datetime
from typing import Optional, List

class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(foreign_key="users.id", index=True, max_length=255)
    title: Optional[str] = Field(default=None, max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})

    # Relationships
    messages: List["Message"] = Relationship(back_populates="conversation", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
```

#### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | SERIAL | PRIMARY KEY | Auto-incrementing unique identifier |
| `user_id` | VARCHAR(255) | NOT NULL, FK → users(id), INDEXED | Owner of the conversation |
| `title` | VARCHAR(255) | NULLABLE | Human-readable conversation title (optional, AI-generated later) |
| `created_at` | TIMESTAMP WITH TIME ZONE | DEFAULT NOW() | Conversation creation timestamp |
| `updated_at` | TIMESTAMP WITH TIME ZONE | DEFAULT NOW(), INDEXED | Last message timestamp (for sorting) |

#### Validation Rules

- `user_id` MUST reference an existing user in `users` table
- `title` is optional on creation; may be auto-generated after 3+ messages (Phase P2)
- `title` max length: 255 characters (truncate if AI-generated summary exceeds)
- On DELETE user → CASCADE delete conversations and messages
- `updated_at` MUST be updated when a new message is added to the conversation

#### State Transitions

```
[Create] → Active (has messages)
        ↓
[No activity 30+ days] → Archived (Phase P2 feature, not implemented in P0)
        ↓
[User deletes] → Deleted (cascade to messages)
```

#### Indexes

- **Primary Key**: `id` (clustered)
- **Foreign Key**: `user_id` (for `SELECT * FROM conversations WHERE user_id = ?` queries)
- **Updated At**: `updated_at` (for sorting recent conversations: `ORDER BY updated_at DESC`)

---

### 2. Message

**Purpose**: Stores individual chat messages (user prompts, assistant responses, system messages).

#### Schema (SQL)

```sql
CREATE TABLE messages (
    id SERIAL PRIMARY KEY,
    conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    user_id VARCHAR(255) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    tool_calls TEXT,  -- JSON array of tool calls
    tool_call_results TEXT,  -- JSON array of tool results
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);
CREATE INDEX idx_messages_user_id ON messages(user_id);
CREATE INDEX idx_messages_created_at ON messages(created_at);
```

#### Schema (SQLModel / Python)

```python
from sqlmodel import Field, SQLModel, Relationship, Column, TEXT
from sqlalchemy import CheckConstraint
from datetime import datetime
from typing import Optional, List
from enum import Enum

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class Message(SQLModel, table=True):
    __tablename__ = "messages"
    __table_args__ = (
        CheckConstraint("role IN ('user', 'assistant', 'system')", name="valid_role"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversations.id", index=True)
    user_id: str = Field(foreign_key="users.id", index=True, max_length=255)
    role: MessageRole = Field(max_length=20)
    content: str = Field(sa_column=Column(TEXT))
    tool_calls: Optional[str] = Field(default=None, sa_column=Column(TEXT))  # JSON string
    tool_call_results: Optional[str] = Field(default=None, sa_column=Column(TEXT))  # JSON string
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)

    # Relationships
    conversation: Optional["Conversation"] = Relationship(back_populates="messages")
```

#### Fields

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | SERIAL | PRIMARY KEY | Auto-incrementing unique identifier |
| `conversation_id` | INTEGER | NOT NULL, FK → conversations(id), INDEXED | Parent conversation |
| `user_id` | VARCHAR(255) | NOT NULL, FK → users(id), INDEXED | Message author (for audit trail) |
| `role` | VARCHAR(20) | NOT NULL, CHECK (IN 'user', 'assistant', 'system') | Message type |
| `content` | TEXT | NOT NULL | Message text content |
| `tool_calls` | TEXT | NULLABLE | JSON array of tool invocations (assistant role only) |
| `tool_call_results` | TEXT | NULLABLE | JSON array of tool execution results (assistant role only) |
| `created_at` | TIMESTAMP WITH TIME ZONE | DEFAULT NOW(), INDEXED | Message timestamp (for ordering) |

#### Role Descriptions

| Role | Purpose | Content Example | Tool Calls? |
|------|---------|-----------------|-------------|
| `user` | User prompt/question | "Show me my pending tasks" | No |
| `assistant` | AI response | "You have 5 pending tasks: ..." | Yes (if tools used) |
| `system` | System instructions | "You are a helpful task assistant..." | No |

#### Tool Calls Schema

**Format**: JSON array stored as TEXT

**Example (`tool_calls` field)**:
```json
[
  {
    "id": "call_abc123",
    "type": "function",
    "function": {
      "name": "list_tasks",
      "arguments": "{\"status\": \"pending\", \"limit\": 10}"
    }
  },
  {
    "id": "call_def456",
    "type": "function",
    "function": {
      "name": "get_stats",
      "arguments": "{}"
    }
  }
]
```

**Example (`tool_call_results` field)**:
```json
[
  {
    "tool_call_id": "call_abc123",
    "role": "tool",
    "name": "list_tasks",
    "content": "{\"tasks\": [{\"id\": 123, \"title\": \"Buy groceries\", ...}], \"count\": 5}"
  },
  {
    "tool_call_id": "call_def456",
    "role": "tool",
    "name": "get_stats",
    "content": "{\"total_tasks\": 50, \"completed_tasks\": 30, ...}"
  }
]
```

#### Validation Rules

- `role` MUST be one of: `user`, `assistant`, `system`
- `content` MUST NOT be empty (at least 1 character)
- `tool_calls` and `tool_call_results`:
  - MUST be valid JSON if present
  - Only populated for `assistant` role messages that invoked tools
  - MUST be `null` for `user` and `system` roles
- `conversation_id` MUST reference an existing conversation
- `user_id` MUST match the conversation's `user_id` (auth isolation check)
- `created_at` MUST be chronologically after or equal to the conversation's `created_at`

#### Indexes

- **Primary Key**: `id` (clustered)
- **Foreign Keys**: `conversation_id`, `user_id`
- **Created At**: `created_at` (for `ORDER BY created_at ASC` when loading conversation history)

---

## Existing Entities (No Schema Changes)

### 3. User (Phase II - No Changes)

**Relevant Fields**:
- `id` (VARCHAR 255, PK) - Referenced by conversations and messages
- `email`, `hashed_password`, `created_at` - Auth fields

**Note**: No changes to existing user table. Chatbot reuses Phase II authentication.

---

### 4. Task (Phase II - No Changes)

**Relevant Fields**:
- `id`, `user_id`, `title`, `description`, `completed`, `priority`, `due_date`, `reminder_time`, `recurrence_pattern`, `created_at`, `updated_at`

**Note**: MCP tools (add_task, list_tasks, etc.) interact with this table. No schema changes needed.

---

### 5. Tag (Phase II - No Changes)

**Relevant Fields**:
- `id`, `name`, `color` (via many-to-many `task_tags` junction table)

**Note**: MCP tools can filter/assign tags. No schema changes needed.

---

## Data Access Patterns

### 1. Create New Conversation

**Use Case**: User sends first message in new chat
**Query**:
```sql
-- 1. Create conversation
INSERT INTO conversations (user_id, title, created_at, updated_at)
VALUES ('user123', NULL, NOW(), NOW())
RETURNING id;

-- 2. Insert user message
INSERT INTO messages (conversation_id, user_id, role, content, created_at)
VALUES (456, 'user123', 'user', 'Show my pending tasks', NOW())
RETURNING id;
```

**Expected Performance**: < 10ms (two inserts with RETURNING)

---

### 2. Load Conversation History

**Use Case**: Load last 10 messages for context window
**Query**:
```sql
SELECT id, role, content, tool_calls, tool_call_results, created_at
FROM messages
WHERE conversation_id = 456
ORDER BY created_at DESC
LIMIT 10;
```

**Expected Performance**: < 20ms (indexed on conversation_id + created_at)

---

### 3. Append Assistant Response

**Use Case**: Store AI response with tool calls
**Query**:
```sql
-- 1. Insert assistant message
INSERT INTO messages (conversation_id, user_id, role, content, tool_calls, tool_call_results, created_at)
VALUES (456, 'user123', 'assistant', 'You have 5 pending tasks...', '[{...}]', '[{...}]', NOW())
RETURNING id;

-- 2. Update conversation timestamp
UPDATE conversations
SET updated_at = NOW()
WHERE id = 456;
```

**Expected Performance**: < 15ms (insert + update with PK lookup)

---

### 4. List Recent Conversations

**Use Case**: Show user's chat history (sidebar)
**Query**:
```sql
SELECT id, title, updated_at,
       (SELECT content FROM messages WHERE conversation_id = c.id ORDER BY created_at DESC LIMIT 1) AS last_message
FROM conversations c
WHERE user_id = 'user123'
ORDER BY updated_at DESC
LIMIT 20;
```

**Expected Performance**: < 50ms (indexed on user_id + updated_at, subquery on indexed conversation_id)

---

### 5. Delete Conversation (Cascade)

**Use Case**: User deletes chat history
**Query**:
```sql
DELETE FROM conversations WHERE id = 456 AND user_id = 'user123';
-- Messages automatically deleted via ON DELETE CASCADE
```

**Expected Performance**: < 30ms (cascade to messages, indexed lookups)

---

## Migration Scripts

### Alembic Migration (Python)

**Filename**: `alembic/versions/003_add_chatbot_tables.py`

```python
"""Add chatbot tables (conversations, messages)

Revision ID: 003
Revises: 002
Create Date: 2026-02-06
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import CheckConstraint

revision = '003'
down_revision = '002'
branch_labels = None
depends_on = None

def upgrade():
    # Create conversations table
    op.create_table(
        'conversations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.String(length=255), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_conversations_user_id', 'conversations', ['user_id'])
    op.create_index('idx_conversations_updated_at', 'conversations', ['updated_at'])

    # Create messages table
    op.create_table(
        'messages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('conversation_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.String(length=255), nullable=False),
        sa.Column('role', sa.String(length=20), nullable=False),
        sa.Column('content', sa.TEXT(), nullable=False),
        sa.Column('tool_calls', sa.TEXT(), nullable=True),
        sa.Column('tool_call_results', sa.TEXT(), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.func.now(), nullable=False),
        CheckConstraint("role IN ('user', 'assistant', 'system')", name='valid_role'),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_messages_conversation_id', 'messages', ['conversation_id'])
    op.create_index('idx_messages_user_id', 'messages', ['user_id'])
    op.create_index('idx_messages_created_at', 'messages', ['created_at'])

def downgrade():
    op.drop_table('messages')
    op.drop_table('conversations')
```

---

## Data Retention Policy (Phase P2)

**Not implemented in P0, documented for future**:

- **Active Conversations**: Keep indefinitely
- **Archived Conversations**: Auto-archive after 30 days of inactivity
- **Deleted Conversations**: Soft delete with 30-day recovery window (add `deleted_at` column)
- **Message Pruning**: Keep last 100 messages per conversation, summarize older (AI-generated summaries)

**Constitution Alignment**: Stateless design enables easy archival (no in-memory state to worry about).

---

## Security Considerations

### 1. User Isolation
- **EVERY** database query MUST include `WHERE user_id = ?` clause
- MCP tools validate `user_id` from JWT before executing
- Messages table stores `user_id` redundantly for audit trail

### 2. Input Sanitization
- Validate `content` length (max 2000 chars per message)
- Escape JSON in `tool_calls` and `tool_call_results` before storage
- Use Pydantic models to enforce schema validation

### 3. Cascade Deletion
- `ON DELETE CASCADE` ensures orphaned messages are deleted with conversation
- User deletion cascades to conversations → messages → tasks

### 4. Rate Limiting Audit
- Log conversation_id and message_id for rate limit violations
- Track message creation rate per user (10 messages/minute)

---

## Testing Strategy

### Unit Tests (SQLModel)

```python
def test_conversation_creation():
    """Test conversation model validation"""
    conversation = Conversation(user_id="user123", title="Test Chat")
    assert conversation.user_id == "user123"
    assert conversation.title == "Test Chat"
    assert conversation.created_at is not None

def test_message_role_validation():
    """Test role enum constraint"""
    with pytest.raises(ValueError):
        Message(conversation_id=1, user_id="user123", role="invalid", content="test")
```

### Integration Tests (Database)

```python
async def test_cascade_delete():
    """Test conversation deletion cascades to messages"""
    # Create conversation with 3 messages
    conv = await create_conversation(user_id="user123")
    await create_message(conv.id, role="user", content="Hello")
    await create_message(conv.id, role="assistant", content="Hi there")

    # Delete conversation
    await delete_conversation(conv.id, user_id="user123")

    # Verify messages deleted
    messages = await get_messages(conv.id)
    assert len(messages) == 0
```

---

## End of Data Model Document
