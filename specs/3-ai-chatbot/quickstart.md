# Quickstart Guide: AI-Powered Todo Chatbot

**Feature**: 3-ai-chatbot | **Date**: 2026-02-06
**For**: Developers implementing Phase III
**Prerequisites**: Phase II complete (backend + frontend with auth)

---

## Overview

This guide walks you through setting up and testing the AI chatbot feature locally. Expected time: 15-20 minutes.

---

## Prerequisites

### Phase II Must Be Working

Before starting Phase III, verify:

- ✅ Backend running on `http://localhost:8000`
- ✅ Frontend running on `http://localhost:3000`
- ✅ PostgreSQL database accessible (Neon or local)
- ✅ Better Auth JWT authentication functional
- ✅ User can create/list/complete tasks via web UI

### Required Tools

- **Python**: 3.13+ with `uv` package manager
- **Node.js**: 20+ with `npm`
- **Database**: PostgreSQL (Neon Serverless recommended)
- **API Key**: z.ai API key (provided in spec)

---

## Step 1: Environment Setup

### 1.1 Backend Environment Variables

Add to `backend/.env`:

```bash
# Existing Phase II variables (keep these)
DATABASE_URL=postgresql://user:password@host:5432/todo_db
JWT_SECRET=your-jwt-secret
BETTER_AUTH_SECRET=your-auth-secret

# NEW: z.ai Configuration
ZAI_API_KEY=880376ced21740f196f1ac03000ae27a.vXMfJOWgjnNiZI3j
ZAI_API_BASE=https://api.z.ai/api/paas/v4
ZAI_MODEL=glm-4.7
ZAI_TEMPERATURE=0.7
ZAI_MAX_TOKENS=2048

# NEW: Chat Configuration
CHAT_CONTEXT_WINDOW=10  # Number of previous messages to include
CHAT_MAX_TOOL_CALLS=5   # Max tools per message

# NEW: Rate Limiting (optional - uses in-memory by default)
# REDIS_URL=redis://localhost:6379/0  # Uncomment for Redis-based rate limiting
```

**Security Note**: The provided z.ai API key is for hackathon purposes. In production, use your own key and store securely.

### 1.2 Frontend Environment Variables

Add to `frontend/.env.local`:

```bash
# Existing Phase II variables (keep these)
NEXT_PUBLIC_API_URL=http://localhost:8000

# NEW: Chat Feature Flags
NEXT_PUBLIC_CHAT_ENABLED=true
NEXT_PUBLIC_CHAT_STREAMING=true
```

---

## Step 2: Database Migration

### 2.1 Install Migration Tool (if not already)

```bash
cd backend
uv pip install alembic
```

### 2.2 Run Migration

Apply the Phase III migration to add `conversations` and `messages` tables:

```bash
# Auto-generate migration from SQLModel changes
alembic revision --autogenerate -m "Add chatbot tables"

# Review generated migration at alembic/versions/003_*.py

# Apply migration
alembic upgrade head
```

**Expected Output**:
```
INFO  [alembic.runtime.migration] Running upgrade 002 -> 003, Add chatbot tables
```

### 2.3 Verify Tables

```bash
# Connect to database and verify
psql $DATABASE_URL -c "\dt"
```

**Expected Tables**:
- `users` (Phase II)
- `tasks` (Phase II)
- `tags` (Phase II)
- `task_tags` (Phase II)
- `conversations` (NEW)
- `messages` (NEW)

---

## Step 3: Install Dependencies

### 3.1 Backend Dependencies

Add to `backend/pyproject.toml`:

```toml
[project.dependencies]
# Existing dependencies...
openai = "^1.50.0"       # OpenAI-compatible client for z.ai
httpx = "^0.28.0"        # HTTP client (if not already present)
tiktoken = "^0.8.0"      # Token counting
python-dateutil = "^2.9.0"  # Natural date parsing
sse-starlette = "^2.2.2"    # Server-Sent Events for streaming
slowapi = "^0.1.9"       # Rate limiting
```

Install:
```bash
cd backend
uv pip install -r pyproject.toml
```

### 3.2 Frontend Dependencies

```bash
cd frontend
npm install eventsource-parser@^2.0.1
```

---

## Step 4: Test z.ai API Connection

Before implementing the full feature, verify z.ai API works:

### 4.1 Create Test Script

Create `backend/test_zai.py`:

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("ZAI_API_KEY"),
    base_url=os.getenv("ZAI_API_BASE")
)

# Test basic completion
response = client.chat.completions.create(
    model="glm-4.7",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Say hello in 5 words or less."}
    ]
)

print("Response:", response.choices[0].message.content)
print("✅ z.ai API connection successful!")
```

### 4.2 Run Test

```bash
cd backend
uv run test_zai.py
```

**Expected Output**:
```
Response: Hello! How can I help?
✅ z.ai API connection successful!
```

**Troubleshooting**:
- `401 Unauthorized`: Check `ZAI_API_KEY` is correct
- `Connection Error`: Verify `ZAI_API_BASE` URL
- `Model not found`: Ensure `glm-4.7` is available (try `glm-4` if not)

---

## Step 5: Implement Core Components (Overview)

This is a **high-level overview**. Detailed implementation comes from `/sp.tasks` output.

### 5.1 Backend Structure

Create these files (implementations in tasks.md):

```
backend/src/
├── models/
│   ├── conversation.py      # Conversation SQLModel
│   └── message.py           # Message SQLModel
├── services/
│   ├── zai_client.py        # z.ai API wrapper
│   ├── mcp_tools.py         # MCP tool implementations
│   └── chat_service.py      # Chat orchestration logic
└── api/
    └── chat.py              # FastAPI route: POST /api/{user_id}/chat
```

### 5.2 Frontend Structure

Create these files:

```
frontend/src/
├── components/
│   ├── ChatWidget.tsx       # Main chat UI component
│   ├── MessageList.tsx      # Message display
│   └── ChatInput.tsx        # Input box with send button
├── lib/
│   └── chat-api.ts          # API client for chat endpoint
└── app/(authenticated)/chat/
    └── page.tsx             # Chat page route
```

---

## Step 6: Test Chat Endpoint

Once backend implementation is complete (via `/sp.tasks`), test with curl:

### 6.1 Get JWT Token

Login via Better Auth to get a valid JWT token:

```bash
# Example login (adjust to your Phase II auth flow)
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}'
```

Extract `access_token` from response.

### 6.2 Send Chat Message (Non-Streaming)

```bash
export JWT_TOKEN="your-jwt-token-here"
export USER_ID="user123"  # Replace with your test user ID

curl -X POST http://localhost:8000/api/$USER_ID/chat \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Show me my pending tasks",
    "stream": false
  }'
```

**Expected Response**:
```json
{
  "conversation_id": 1,
  "message_id": 2,
  "response": "You have 3 pending tasks:\n1. Buy groceries (#5)\n2. Finish report (#6)\n3. Call dentist (#7)",
  "tool_calls": [
    {
      "name": "list_tasks",
      "arguments": {"status": "pending", "limit": 10},
      "result": {
        "tasks": [
          {"id": 5, "title": "Buy groceries", "completed": false, ...},
          {"id": 6, "title": "Finish report", "completed": false, ...},
          {"id": 7, "title": "Call dentist", "completed": false, ...}
        ],
        "count": 3
      }
    }
  ]
}
```

### 6.3 Create Task via Chat

```bash
curl -X POST http://localhost:8000/api/$USER_ID/chat \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id": 1,
    "message": "Add a task to buy milk",
    "stream": false
  }'
```

**Expected Response**:
```json
{
  "conversation_id": 1,
  "message_id": 3,
  "response": "✓ Created task: Buy milk (#8)",
  "tool_calls": [
    {
      "name": "add_task",
      "arguments": {"title": "Buy milk"},
      "result": {"task_id": 8, "status": "created"}
    }
  ]
}
```

### 6.4 Test Streaming (SSE)

```bash
curl -N -X POST http://localhost:8000/api/$USER_ID/chat \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Show my task stats",
    "stream": true
  }'
```

**Expected Output** (Server-Sent Events):
```
data: {"type": "content", "content": "You have"}

data: {"type": "content", "content": " 10 total tasks"}

data: {"type": "tool_call", "name": "get_stats", "arguments": {}}

data: {"type": "tool_result", "result": {"total_tasks": 10, "completed_tasks": 5, ...}}

data: {"type": "done", "conversation_id": 1, "message_id": 4}
```

---

## Step 7: Test Frontend Chat UI

### 7.1 Access Chat Page

Navigate to: `http://localhost:3000/chat`

**Expected Behavior**:
- Chat widget displays
- Input box at bottom
- Empty message area (if new conversation)

### 7.2 Send Test Messages

1. **Type**: "Show me my pending tasks"
2. **Press**: Enter or click Send
3. **Observe**:
   - Streaming text appears character-by-character (if streaming enabled)
   - Tool calls displayed (optional UI feature)
   - Tasks listed in response

### 7.3 Verify Conversation Persistence

1. Send: "Add task to call dentist"
2. Refresh page
3. **Expected**: Previous messages still visible (loaded from DB)

---

## Step 8: Verify MCP Tools

Test each MCP tool individually:

### 8.1 add_task

```bash
curl -X POST http://localhost:8000/api/$USER_ID/chat \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Create a high priority task to prepare presentation due tomorrow"}'
```

**Expected**: Task created with priority=high, due_date parsed from "tomorrow"

### 8.2 list_tasks (with filters)

```bash
curl -X POST http://localhost:8000/api/$USER_ID/chat \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Show me high priority tasks"}'
```

**Expected**: Only high-priority tasks returned

### 8.3 complete_task

```bash
curl -X POST http://localhost:8000/api/$USER_ID/chat \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Mark task #8 as complete"}'
```

**Expected**: Task 8 marked completed

### 8.4 update_task

```bash
curl -X POST http://localhost:8000/api/$USER_ID/chat \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Change the title of task #8 to Buy organic milk"}'
```

**Expected**: Task 8 title updated

### 8.5 delete_task

```bash
curl -X POST http://localhost:8000/api/$USER_ID/chat \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Delete task #8"}'
```

**Expected**: AI asks for confirmation, then deletes on second prompt

### 8.6 get_stats

```bash
curl -X POST http://localhost:8000/api/$USER_ID/chat \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "What are my task statistics?"}'
```

**Expected**: Response with total, completed, pending, overdue counts

---

## Step 9: Test Rate Limiting

### 9.1 Rapid Fire Requests

Send 11+ messages within 60 seconds:

```bash
for i in {1..12}; do
  curl -X POST http://localhost:8000/api/$USER_ID/chat \
    -H "Authorization: Bearer $JWT_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"message": "Hello"}' &
done
wait
```

**Expected**: 11th and 12th requests return `429 Too Many Requests`

### 9.2 Verify Headers

```bash
curl -i -X POST http://localhost:8000/api/$USER_ID/chat \
  -H "Authorization: Bearer $JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Test"}'
```

**Expected Headers**:
```
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 9
X-RateLimit-Reset: 1643700000
```

---

## Step 10: Load Conversation History

### 10.1 List User's Conversations

```bash
curl -X GET http://localhost:8000/api/$USER_ID/conversations \
  -H "Authorization: Bearer $JWT_TOKEN"
```

**Expected Response**:
```json
{
  "conversations": [
    {
      "id": 1,
      "title": null,
      "updated_at": "2026-02-06T14:30:00Z",
      "message_count": 5
    }
  ],
  "count": 1
}
```

### 10.2 Load Conversation Messages

```bash
curl -X GET http://localhost:8000/api/$USER_ID/conversations/1/messages \
  -H "Authorization: Bearer $JWT_TOKEN"
```

**Expected Response**:
```json
{
  "messages": [
    {"id": 1, "role": "user", "content": "Show me my pending tasks", ...},
    {"id": 2, "role": "assistant", "content": "You have 3 pending tasks...", ...},
    ...
  ],
  "count": 5
}
```

---

## Troubleshooting

### Issue: "401 Unauthorized" on Chat Endpoint

**Cause**: Invalid or expired JWT token

**Fix**:
1. Re-login to get fresh token
2. Verify `user_id` in path matches JWT `sub` claim
3. Check `JWT_SECRET` matches between auth service and chat endpoint

---

### Issue: "z.ai API Key Invalid"

**Cause**: Incorrect or expired API key

**Fix**:
1. Verify `ZAI_API_KEY` in `.env`
2. Test with standalone script (Step 4.2)
3. Contact hackathon mentors if key is truly invalid

---

### Issue: Streaming Not Working

**Cause**: Incorrect SSE implementation or client parsing

**Fix**:
1. Verify `Content-Type: text/event-stream` header in response
2. Check browser console for EventSource errors
3. Test with curl `-N` flag (Step 6.4)
4. Ensure `eventsource-parser` is installed on frontend

---

### Issue: MCP Tools Not Called

**Cause**: Tool descriptions unclear or function calling not working

**Fix**:
1. Check tool schemas in `mcp_tools.py` match OpenAPI spec
2. Verify z.ai model supports function calling (test in Step 4)
3. Review AI system prompt - ensure it mentions tools are available
4. Check `CHAT_MAX_TOOL_CALLS` is not 0

---

### Issue: Database Migration Fails

**Cause**: Alembic conflict or existing tables

**Fix**:
1. Check for schema drift: `alembic current`
2. Manual fix: Drop new tables and re-run migration
   ```sql
   DROP TABLE IF EXISTS messages CASCADE;
   DROP TABLE IF EXISTS conversations CASCADE;
   ```
3. Re-run: `alembic upgrade head`

---

## Next Steps

Once all tests pass:

1. **Run `/sp.analyze`**: Verify spec ↔ plan ↔ tasks consistency
2. **Begin Implementation**: Follow tasks from `/sp.tasks` output
3. **Incremental Testing**: Test each task's acceptance criteria
4. **Integration**: Merge chat UI into main app layout (Phase P1)
5. **Deploy**: Push to Vercel (frontend) + Render/Railway (backend)

---

## Reference Links

- **z.ai Documentation**: https://bigmodel.cn/dev/api (Chinese - use translate)
- **OpenAI Function Calling**: https://platform.openai.com/docs/guides/function-calling
- **sse-starlette Docs**: https://github.com/sysid/sse-starlette
- **SlowAPI (Rate Limiting)**: https://github.com/laurentS/slowapi
- **eventsource-parser**: https://github.com/rexxars/eventsource-parser

---

## Support

- **Phase III Issues**: Open GitHub issue with `[Phase-3]` prefix
- **z.ai API Problems**: Contact hackathon mentors on Discord
- **General Questions**: Panaversity Slack #hackathon-help channel

---

**Quickstart Status**: ✅ Ready for Implementation
**Last Updated**: 2026-02-06
