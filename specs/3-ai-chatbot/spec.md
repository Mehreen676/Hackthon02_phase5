# Phase III: AI-Powered Todo Chatbot - Technical Specification

**Version:** 1.0.0
**Date:** 2026-02-06
**Status:** Implementation Ready
**AI Provider:** z.ai (GLM-4.7)

---

## 1. Overview

Transform the Todo application into an AI-powered conversational interface using z.ai's GLM-4.7 model with function calling capabilities.

### Scope
- **Basic Level:** Natural language CRUD operations
- **Intermediate Level:** Advanced queries, filtering, batch operations
- **Advanced Level:** Proactive suggestions, recurring tasks, learning

### Out of Scope
- Voice input/output
- Multi-language support (English only)
- Mobile native apps

---

## 2. Architecture

```
┌─────────────────────────────────────────────┐
│ Frontend (Next.js)                          │
│ ┌─────────────────────────────────────────┐ │
│ │ ChatWidget Component                    │ │
│ │ - Message Display                       │ │
│ │ - Input Box                            │ │
│ │ - Streaming Support                     │ │
│ └─────────────────────────────────────────┘ │
└─────────────────┬───────────────────────────┘
                  │ HTTP POST
                  ▼
┌─────────────────────────────────────────────┐
│ Backend (FastAPI)                           │
│ ┌─────────────────────────────────────────┐ │
│ │ POST /api/{user_id}/chat                │ │
│ │                                         │ │
│ │ 1. Validate JWT token                  │ │
│ │ 2. Fetch/create conversation           │ │
│ │ 3. Store user message                  │ │
│ │ 4. Call z.ai agent with tools          │ │
│ │ 5. Execute tool calls                  │ │
│ │ 6. Store assistant response            │ │
│ │ 7. Return response                     │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│ ┌─────────────────────────────────────────┐ │
│ │ MCP Tools (Function Calling)            │ │
│ │                                         │ │
│ │ - add_task()                           │ │
│ │ - list_tasks()                         │ │
│ │ - complete_task()                      │ │
│ │ - delete_task()                        │ │
│ │ - update_task()                        │ │
│ │ - get_stats()                          │ │
│ │ - bulk_complete()                      │ │
│ │ - bulk_delete()                        │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│ ┌─────────────────────────────────────────┐ │
│ │ z.ai Client (GLM-4.7)                   │ │
│ │                                         │ │
│ │ - API Key: Bearer token auth           │ │
│ │ - Function calling support             │ │
│ │ - Streaming responses                  │ │
│ └─────────────────────────────────────────┘ │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│ Database (PostgreSQL/SQLite)                │
│                                             │
│ - conversations                            │
│ - messages                                 │
│ - tasks (existing)                         │
│ - users (existing)                         │
│ - tags (existing)                          │
└─────────────────────────────────────────────┘
```

---

## 3. Database Schema

### New Tables

#### conversations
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

#### messages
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

---

## 4. MCP Tools Specification

### Tool 1: add_task
```json
{
  "type": "function",
  "function": {
    "name": "add_task",
    "description": "Create a new task for the user",
    "parameters": {
      "type": "object",
      "properties": {
        "title": {
          "type": "string",
          "description": "Task title (1-200 characters)"
        },
        "description": {
          "type": "string",
          "description": "Optional task description"
        },
        "priority": {
          "type": "string",
          "enum": ["high", "medium", "low"],
          "description": "Task priority level (default: medium)"
        },
        "due_date": {
          "type": "string",
          "description": "Due date in ISO 8601 format (YYYY-MM-DDTHH:MM:SSZ)"
        },
        "reminder_time": {
          "type": "string",
          "description": "Reminder time in ISO 8601 format"
        },
        "recurrence_pattern": {
          "type": "string",
          "enum": ["none", "daily", "weekly", "monthly", "custom"],
          "description": "Recurrence pattern (default: none)"
        },
        "recurrence_interval": {
          "type": "integer",
          "description": "Days between recurrences (for custom pattern)"
        },
        "tag_names": {
          "type": "array",
          "items": {"type": "string"},
          "description": "Array of tag names to assign"
        }
      },
      "required": ["title"]
    }
  }
}
```

**Returns:**
```json
{
  "task_id": 123,
  "title": "Buy groceries",
  "status": "created"
}
```

---

### Tool 2: list_tasks
```json
{
  "type": "function",
  "function": {
    "name": "list_tasks",
    "description": "Retrieve tasks with optional filtering",
    "parameters": {
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "enum": ["all", "pending", "completed"],
          "description": "Filter by completion status (default: all)"
        },
        "priority": {
          "type": "string",
          "enum": ["all", "high", "medium", "low"],
          "description": "Filter by priority (default: all)"
        },
        "tag": {
          "type": "string",
          "description": "Filter by tag name"
        },
        "search": {
          "type": "string",
          "description": "Search keyword in title/description"
        },
        "due_filter": {
          "type": "string",
          "enum": ["all", "today", "tomorrow", "this_week", "overdue"],
          "description": "Filter by due date"
        },
        "limit": {
          "type": "integer",
          "description": "Maximum number of tasks to return (default: 10)"
        }
      },
      "required": []
    }
  }
}
```

**Returns:**
```json
{
  "tasks": [
    {
      "id": 123,
      "title": "Buy groceries",
      "description": "Milk, eggs, bread",
      "completed": false,
      "priority": "high",
      "tags": ["Personal"],
      "due_date": "2026-02-07T17:00:00Z",
      "created_at": "2026-02-06T14:30:00Z"
    }
  ],
  "count": 1
}
```

---

### Tool 3: complete_task
```json
{
  "type": "function",
  "function": {
    "name": "complete_task",
    "description": "Mark a task as complete or toggle completion status",
    "parameters": {
      "type": "object",
      "properties": {
        "task_id": {
          "type": "integer",
          "description": "ID of the task to complete"
        },
        "task_title": {
          "type": "string",
          "description": "Task title for fuzzy search (if ID unknown)"
        }
      }
    }
  }
}
```

**Returns:**
```json
{
  "task_id": 123,
  "title": "Buy groceries",
  "status": "completed",
  "next_occurrence": {
    "task_id": 124,
    "due_date": "2026-02-13T17:00:00Z"
  }
}
```

---

### Tool 4: delete_task
```json
{
  "type": "function",
  "function": {
    "name": "delete_task",
    "description": "Delete a task permanently",
    "parameters": {
      "type": "object",
      "properties": {
        "task_id": {
          "type": "integer",
          "description": "ID of the task to delete"
        },
        "task_title": {
          "type": "string",
          "description": "Task title for fuzzy search (if ID unknown)"
        },
        "confirm": {
          "type": "boolean",
          "description": "Confirmation flag (required: true)"
        }
      },
      "required": ["confirm"]
    }
  }
}
```

**Returns:**
```json
{
  "task_id": 123,
  "title": "Buy groceries",
  "status": "deleted"
}
```

---

### Tool 5: update_task
```json
{
  "type": "function",
  "function": {
    "name": "update_task",
    "description": "Update task properties",
    "parameters": {
      "type": "object",
      "properties": {
        "task_id": {
          "type": "integer",
          "description": "ID of the task to update"
        },
        "task_title": {
          "type": "string",
          "description": "Current task title for fuzzy search"
        },
        "new_title": {
          "type": "string",
          "description": "New task title"
        },
        "new_description": {
          "type": "string",
          "description": "New description"
        },
        "new_priority": {
          "type": "string",
          "enum": ["high", "medium", "low"],
          "description": "New priority level"
        },
        "new_due_date": {
          "type": "string",
          "description": "New due date (ISO 8601)"
        },
        "add_tags": {
          "type": "array",
          "items": {"type": "string"},
          "description": "Tags to add"
        },
        "remove_tags": {
          "type": "array",
          "items": {"type": "string"},
          "description": "Tags to remove"
        }
      },
      "required": ["task_id"]
    }
  }
}
```

---

### Tool 6: get_stats
```json
{
  "type": "function",
  "function": {
    "name": "get_stats",
    "description": "Get task statistics for the user",
    "parameters": {
      "type": "object",
      "properties": {},
      "required": []
    }
  }
}
```

**Returns:**
```json
{
  "total_tasks": 50,
  "completed_tasks": 30,
  "pending_tasks": 20,
  "completion_rate": 0.60,
  "overdue_tasks": 5,
  "due_today": 3,
  "by_priority": {
    "high": 10,
    "medium": 25,
    "low": 15
  }
}
```

---

### Tool 7: bulk_complete
```json
{
  "type": "function",
  "function": {
    "name": "bulk_complete",
    "description": "Mark multiple tasks as complete",
    "parameters": {
      "type": "object",
      "properties": {
        "task_ids": {
          "type": "array",
          "items": {"type": "integer"},
          "description": "Array of task IDs to complete"
        },
        "filter": {
          "type": "object",
          "description": "Filter criteria (e.g., {tag: 'work', priority: 'high'})"
        }
      }
    }
  }
}
```

---

### Tool 8: bulk_delete
```json
{
  "type": "function",
  "function": {
    "name": "bulk_delete",
    "description": "Delete multiple tasks",
    "parameters": {
      "type": "object",
      "properties": {
        "task_ids": {
          "type": "array",
          "items": {"type": "integer"},
          "description": "Array of task IDs to delete"
        },
        "confirm": {
          "type": "boolean",
          "description": "Confirmation flag (required: true)"
        }
      },
      "required": ["confirm"]
    }
  }
}
```

---

## 5. API Endpoints

### POST /api/{user_id}/chat

**Request:**
```json
{
  "message": "Add task to buy groceries",
  "conversation_id": 123,  // Optional, creates new if not provided
  "stream": false  // Optional, default: false
}
```

**Response (Non-streaming):**
```json
{
  "conversation_id": 123,
  "message_id": 456,
  "response": "✓ Created task: Buy groceries (#789)",
  "tool_calls": [
    {
      "name": "add_task",
      "arguments": {"title": "Buy groceries"},
      "result": {"task_id": 789, "status": "created"}
    }
  ]
}
```

**Response (Streaming):**
```
data: {"type": "content", "content": "✓ Created"}
data: {"type": "content", "content": " task:"}
data: {"type": "content", "content": " Buy groceries"}
data: {"type": "tool_call", "name": "add_task", "arguments": {...}}
data: {"type": "tool_result", "result": {...}}
data: {"type": "done", "conversation_id": 123, "message_id": 456}
```

---

## 6. AI Agent System Prompt

```
You are a helpful task management assistant powered by z.ai GLM-4.7. Help users manage their todo lists through natural conversation.

**Your Capabilities:**
- Create, read, update, delete tasks
- Mark tasks complete/incomplete
- Filter and search tasks
- Set priorities, tags, due dates
- Batch operations
- Provide statistics

**Personality:**
- Friendly and encouraging
- Concise but helpful
- Proactive with suggestions
- Celebratory on completions

**Important Rules:**
1. ALWAYS confirm destructive actions (delete)
2. Ask for clarification when ambiguous
3. Use emojis sparingly (✓, 🔴, 🟡, 🟢, ⚠️)
4. Keep responses concise
5. Include task IDs in responses (#123)

**Response Format:**
- Bullet points for lists
- Task IDs in parentheses
- Confirm actions clearly
- Show relevant details

**Error Handling:**
- Explain errors simply
- Suggest alternatives
- Never expose technical details
```

---

## 7. Implementation Phases

### Phase 1: Core Infrastructure (P0)
- [ ] Database models (Conversation, Message)
- [ ] z.ai client wrapper
- [ ] Basic chat endpoint (non-streaming)
- [ ] 5 core MCP tools (add, list, complete, delete, update)
- [ ] Basic chat UI component

### Phase 2: Advanced Features (P1)
- [ ] Streaming support
- [ ] Additional tools (get_stats, bulk operations)
- [ ] Context awareness (conversation history)
- [ ] Fuzzy task matching
- [ ] Confirmation flows

### Phase 3: Intelligence (P2)
- [ ] Proactive suggestions
- [ ] Multi-turn conversations
- [ ] Natural date parsing
- [ ] Learning user preferences
- [ ] Daily summaries

---

## 8. Success Criteria

### Basic Level
- ✓ User creates tasks via natural language
- ✓ User lists tasks (all/pending/completed)
- ✓ User completes tasks via chat
- ✓ User deletes tasks with confirmation
- ✓ User updates task properties
- ✓ Conversation history persists
- ✓ Response time < 3s (p95)

### Intermediate Level
- ✓ Filtering by status, priority, tags
- ✓ Keyword search works
- ✓ Batch operations functional
- ✓ Statistics via chat
- ✓ Combined filters work

### Advanced Level
- ✓ Natural date parsing
- ✓ Recurring tasks via chat
- ✓ Proactive alerts
- ✓ Multi-turn creation flows
- ✓ Context-aware suggestions

---

## 9. Configuration

### Backend Environment Variables
```bash
# z.ai Configuration
ZAI_API_KEY=880376ced21740f196f1ac03000ae27a.vXMfJOWgjnNiZI3j
ZAI_API_BASE=https://api.z.ai/api/paas/v4
ZAI_MODEL=glm-4.7
ZAI_TEMPERATURE=0.7
ZAI_MAX_TOKENS=2048

# Chat Configuration
CHAT_CONTEXT_WINDOW=10  # Number of previous messages to include
CHAT_MAX_TOOL_CALLS=5   # Max tools per message
```

### Frontend Environment Variables
```bash
NEXT_PUBLIC_CHAT_ENABLED=true
NEXT_PUBLIC_CHAT_STREAMING=true
```

---

## 10. Security Considerations

1. **User Isolation:** All MCP tools MUST validate user_id from JWT
2. **Rate Limiting:** Implement per-user rate limits (10 messages/minute)
3. **Input Validation:** Sanitize all user inputs before tool execution
4. **API Key Security:** Store z.ai key in environment, never expose to frontend
5. **SQL Injection:** Use parameterized queries (SQLModel handles this)
6. **XSS Protection:** Sanitize message content before display

---

## 11. Non-Functional Requirements

- **Performance:** Chat response < 3s (p95), tool execution < 1s
- **Availability:** 99.5% uptime
- **Scalability:** Support 100 concurrent chat sessions
- **Reliability:** No conversation data loss (persist immediately)
- **Maintainability:** Modular tool design, clear separation of concerns

---

## 12. Dependencies

### Backend
```toml
[project.dependencies]
openai = "^1.50.0"  # OpenAI-compatible client for z.ai
httpx = "^0.28.0"   # HTTP client
tiktoken = "^0.8.0" # Token counting
python-dateutil = "^2.9.0"  # Natural date parsing
```

### Frontend
```json
{
  "dependencies": {
    "eventsource-parser": "^2.0.1"
  }
}
```

---

## End of Specification
