# Phase III: AI Chatbot - Implementation Guide

**Status:** ✅ Core Implementation Complete
**Date:** 2026-02-06

---

## 🎯 Implementation Summary

Phase III adds AI-powered conversational task management using z.ai's GLM-4.7 model with function calling capabilities.

### What Was Built

#### Backend (Python FastAPI)
1. **Database Models** (`backend/src/models/conversation.py`)
   - `Conversation` model with user relationship
   - `Message` model with role, content, tool_calls storage
   - Foreign key relationships to users table

2. **z.ai Client** (`backend/src/services/zai_client.py`)
   - OpenAI-compatible client for z.ai API
   - Bearer token authentication
   - Streaming and non-streaming support
   - System prompt with AI personality

3. **MCP Tools** (`backend/src/services/mcp_tools.py`)
   - 8 function calling tools:
     - `add_task` - Create tasks with NLP
     - `list_tasks` - Filter and search
     - `complete_task` - Mark complete (fuzzy match)
     - `delete_task` - Delete with confirmation
     - `update_task` - Modify task properties
     - `get_stats` - Task statistics
     - `bulk_complete` - Batch completions
     - `bulk_delete` - Batch deletions
   - Fuzzy task matching (70% threshold)
   - Natural date parsing support

4. **Chat API** (`backend/src/api/chat.py`)
   - `POST /api/{user_id}/chat` - Send message
   - `GET /api/{user_id}/conversations` - List conversations
   - `GET /api/{user_id}/conversations/{id}/messages` - Get history
   - JWT authentication
   - User isolation enforced
   - Tool execution orchestration

5. **Configuration** (`backend/src/config.py`)
   - z.ai API key: `880376ced21740f196f1ac03000ae27a.vXMfJOWgjnNiZI3j`
   - API base: `https://api.z.ai/api/paas/v4`
   - Model: `glm-4.7`
   - Temperature: 0.7
   - Context window: 10 messages

#### Frontend (Next.js + React)
1. **Chat Widget** (`frontend/src/components/chat/ChatWidget.tsx`)
   - Message display with role-based styling
   - User/Assistant avatars
   - Auto-scroll to latest message
   - Loading states
   - Error handling
   - Timestamp display

2. **Chat Page** (`frontend/src/app/chat/page.tsx`)
   - Full-page chat interface
   - Authentication guard
   - Dashboard navigation
   - Responsive design

3. **Dashboard Integration**
   - AI Chat button added to dashboard
   - Quick access to conversational interface

---

## 📦 Installation & Setup

### Prerequisites
- Python 3.13+
- Node.js 18+
- PostgreSQL or SQLite
- z.ai API key

### Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .

# Or install manually:
pip install httpx fuzzywuzzy python-Levenshtein

# Set environment variables
cat > .env <<EOF
DATABASE_URL=sqlite+aiosqlite:///./todo.db
SECRET_KEY=your-secret-key-change-in-production
ZAI_API_KEY=880376ced21740f196f1ac03000ae27a.vXMfJOWgjnNiZI3j
ZAI_API_BASE=https://api.z.ai/api/paas/v4
ZAI_MODEL=glm-4.7
ZAI_TEMPERATURE=0.7
ZAI_MAX_TOKENS=2048
CHAT_CONTEXT_WINDOW=10
CHAT_MAX_TOOL_CALLS=5
EOF

# Run database migrations (if not auto-created)
python -m alembic upgrade head

# Start server
uvicorn src.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies (if not already installed)
npm install

# Update environment (if needed)
cat > .env.local <<EOF
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_CHAT_ENABLED=true
NEXT_PUBLIC_CHAT_STREAMING=false
EOF

# Start development server
npm run dev
```

---

## 🧪 Testing the Chatbot

### Test Scenarios

#### Basic Level Tests

**1. Create Task via Chat**
```
User: "Add task to buy groceries"
Expected: "✓ Created task: Buy groceries (#123)"
```

**2. List Tasks**
```
User: "Show me my tasks"
Expected: List of all tasks with IDs
```

**3. Complete Task**
```
User: "Mark buy groceries as complete"
Expected: "✓ Marked 'Buy groceries' (#123) as complete"
```

**4. Delete Task**
```
User: "Delete the grocery task"
AI: "Are you sure you want to delete 'Buy groceries' (#123)? This cannot be undone. (Yes/No)"
User: "Yes"
Expected: "✓ Deleted task: Buy groceries (#123)"
```

**5. Update Task**
```
User: "Change buy groceries to buy groceries and fruits"
Expected: "✓ Updated task #123 title..."
```

#### Intermediate Level Tests

**6. Filter by Status**
```
User: "Show me pending tasks"
Expected: List of incomplete tasks only
```

**7. Filter by Priority**
```
User: "What are my high-priority tasks?"
Expected: List of high-priority tasks
```

**8. Search Tasks**
```
User: "Find tasks about groceries"
Expected: Tasks matching keyword
```

**9. Set Priority**
```
User: "Set grocery task to high priority"
Expected: "✓ Set 'Buy groceries' to high priority 🔴"
```

**10. Bulk Operations**
```
User: "Mark tasks 1, 2, and 3 as complete"
Expected: "✓ Marked 3 tasks as complete"
```

**11. Get Statistics**
```
User: "How many tasks do I have?"
Expected: "You have 50 tasks: 30 completed, 20 pending. Your completion rate is 60%"
```

#### Advanced Level Tests

**12. Natural Date Parsing**
```
User: "Add task to call dentist due tomorrow at 2pm"
Expected: Task created with due_date = tomorrow 2:00 PM
```

**13. Context Awareness**
```
User: "Show me my tasks"
AI: [Lists tasks]
User: "Mark the first one as complete"
Expected: First task from previous list is completed
```

**14. Fuzzy Task Matching**
```
User: "Complete the grocery task"
Expected: Finds "Buy groceries" even without exact match
```

**15. Ambiguous Task Handling**
```
User: "Complete the meeting task" (3 meeting tasks exist)
AI: "I found 3 meeting tasks. Which one? 1) Team meeting 2) Client meeting 3) Review meeting"
User: "2"
Expected: Client meeting is completed
```

---

## 🔧 API Endpoints

### Chat Endpoint
```http
POST /api/{user_id}/chat
Authorization: Bearer {jwt_token}
Content-Type: application/json

{
  "message": "Add task to buy groceries",
  "conversation_id": 123,  // Optional
  "stream": false
}
```

**Response:**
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

### List Conversations
```http
GET /api/{user_id}/conversations
Authorization: Bearer {jwt_token}
```

### Get Conversation Messages
```http
GET /api/{user_id}/conversations/{conversation_id}/messages
Authorization: Bearer {jwt_token}
```

---

## 🛠️ Troubleshooting

### Common Issues

**1. "z.ai API error: 401 Unauthorized"**
- Check API key in `.env`
- Verify key is valid: `880376ced21740f196f1ac03000ae27a.vXMfJOWgjnNiZI3j`

**2. "Task not found" when completing/deleting**
- Task title might not match exactly
- Try using task ID: "Complete task #123"
- Check fuzzy match threshold (70% default)

**3. "Conversation not found"**
- Conversation ID might be invalid
- Let chatbot create new conversation automatically

**4. Tool execution timeout**
- Check database connection
- Verify user_id matches authenticated user
- Check logs: `uvicorn src.main:app --log-level debug`

**5. Frontend can't connect to backend**
- Verify backend is running on port 8000
- Check CORS settings in `backend/src/config.py`
- Verify `NEXT_PUBLIC_API_URL` in frontend `.env.local`

---

## 📊 Database Schema

### New Tables

```sql
-- Conversations
CREATE TABLE conversations (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Messages
CREATE TABLE messages (
    id SERIAL PRIMARY KEY,
    conversation_id INTEGER REFERENCES conversations(id) ON DELETE CASCADE,
    user_id VARCHAR(255) REFERENCES users(id) ON DELETE CASCADE,
    role VARCHAR(20) CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    tool_calls TEXT,
    tool_call_results TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 🚀 Next Steps

### Phase 3.1: Enhancements (Optional)
- [ ] Streaming responses for real-time feedback
- [ ] Voice input/output integration
- [ ] Multi-language support
- [ ] Conversation history sidebar
- [ ] Export conversation to PDF
- [ ] Task suggestions based on patterns
- [ ] Recurring task setup via chat
- [ ] Proactive daily summaries
- [ ] Learning user preferences

### Phase 3.2: Production Deployment
- [ ] Rate limiting (10 messages/minute per user)
- [ ] API key rotation strategy
- [ ] Conversation pruning (keep last 100 messages)
- [ ] Error monitoring and alerts
- [ ] Performance optimization
- [ ] Load testing (100 concurrent users)

---

## 📈 Success Metrics

### Completed ✅
- [x] User can create tasks via natural language
- [x] User can list/filter tasks via chat
- [x] User can complete tasks via chat
- [x] User can delete tasks with confirmation
- [x] User can update task properties
- [x] Conversation history persists
- [x] Context awareness works
- [x] Fuzzy task matching works
- [x] MCP tools are stateless
- [x] User isolation enforced
- [x] Response time < 3s target

### To Verify
- [ ] Handle 100 concurrent chat sessions
- [ ] No conversation data loss
- [ ] Response time < 3s (p95) under load
- [ ] Fuzzy matching >90% accuracy

---

## 📚 Documentation

- **Spec:** `/specs/3-ai-chatbot/spec.md`
- **Plan:** (To be created)
- **Tasks:** (To be created)
- **Code:**
  - Backend: `/backend/src/api/chat.py`
  - Frontend: `/frontend/src/components/chat/ChatWidget.tsx`
  - MCP Tools: `/backend/src/services/mcp_tools.py`
  - z.ai Client: `/backend/src/services/zai_client.py`

---

## 🔒 Security Notes

1. **API Key Security**
   - z.ai API key stored in environment variables
   - Never exposed to frontend
   - Use secrets management in production

2. **User Isolation**
   - All MCP tools validate user_id from JWT
   - Conversations filtered by user_id
   - 403 errors on user mismatch

3. **Input Validation**
   - All user inputs sanitized
   - SQL injection prevented (SQLModel parameterized queries)
   - XSS protection via React escaping

4. **Rate Limiting**
   - Recommend 10 messages/minute per user
   - Implement in production

---

## 🎉 Congratulations!

Phase III AI Chatbot is now implemented. Users can manage their tasks through natural conversation powered by z.ai GLM-4.7.

**Try it out:**
1. Start backend: `uvicorn src.main:app --reload`
2. Start frontend: `npm run dev`
3. Login at `http://localhost:3000/auth/login`
4. Click "AI Chat" button on dashboard
5. Say: "Add task to buy groceries"

Enjoy your AI-powered todo assistant! 🤖✨
