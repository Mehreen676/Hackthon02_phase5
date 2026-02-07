# 🚀 Phase III Quick Start Guide

Get the AI chatbot running in 5 minutes!

---

## Prerequisites
- Python 3.13+ installed
- Node.js 18+ installed
- Phase II already working (backend + frontend)

---

## Backend Setup (2 minutes)

```bash
cd backend

# Create virtual environment (if not exists)
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install new dependencies
pip install httpx fuzzywuzzy python-Levenshtein

# Verify .env has z.ai config (should already be there)
cat .env | grep ZAI

# If missing, add these lines:
echo "ZAI_API_KEY=880376ced21740f196f1ac03000ae27a.vXMfJOWgjnNiZI3j" >> .env
echo "ZAI_API_BASE=https://api.z.ai/api/paas/v4" >> .env
echo "ZAI_MODEL=glm-4.7" >> .env

# Start backend
uvicorn src.main:app --reload --port 8000
```

✅ Backend ready at http://localhost:8000

---

## Frontend Setup (1 minute)

```bash
# Open new terminal
cd frontend

# No new dependencies needed (lucide-react already installed)

# Start frontend
npm run dev
```

✅ Frontend ready at http://localhost:3000

---

## Test the Chatbot (2 minutes)

1. Open browser: http://localhost:3000
2. Login with your existing account
3. Click **"AI Chat"** button on dashboard
4. Try these commands:

```
You: "Add task to buy groceries"
AI: "✓ Created task: Buy groceries (#123)"

You: "Show me my tasks"
AI: [Lists all your tasks]

You: "Mark buy groceries as complete"
AI: "✓ Marked 'Buy groceries' as complete. Well done! 🎉"

You: "How many tasks do I have?"
AI: "You have X tasks: Y completed, Z pending. Your completion rate is N%"
```

---

## Troubleshooting

### "Module not found: httpx"
```bash
cd backend
source venv/bin/activate
pip install httpx fuzzywuzzy python-Levenshtein
```

### "z.ai API error: 401"
Check `.env` has correct API key:
```bash
cat backend/.env | grep ZAI_API_KEY
```

### "Conversation not found"
Database tables auto-create on first run. Restart backend:
```bash
cd backend
uvicorn src.main:app --reload
```

### Chat widget not showing
Clear browser cache and reload:
```
Ctrl+Shift+R (Windows/Linux)
Cmd+Shift+R (Mac)
```

---

## What's New in Phase III?

### Backend
- ✅ `/api/{user_id}/chat` endpoint
- ✅ 8 MCP tools (add, list, complete, delete, update, stats, bulk ops)
- ✅ z.ai GLM-4.7 integration
- ✅ Conversation persistence
- ✅ Fuzzy task matching

### Frontend
- ✅ Chat widget component
- ✅ `/chat` page
- ✅ AI Chat button on dashboard

### Features
- ✅ Natural language task management
- ✅ Context-aware conversations
- ✅ Fuzzy task matching (don't need exact titles)
- ✅ Batch operations
- ✅ Task statistics
- ✅ Confirmation flows for deletions

---

## Example Conversations

**Create tasks:**
```
"Add task to buy milk"
"Create a high-priority task for client meeting tomorrow at 2pm"
"New task: finish report, description: needs charts and summary"
```

**Query tasks:**
```
"Show me my pending tasks"
"What are my high-priority tasks?"
"Find tasks about groceries"
"What's due today?"
```

**Complete/Delete:**
```
"Mark task 123 as complete"
"Complete the grocery task"
"Delete all completed tasks"
```

**Statistics:**
```
"How many tasks do I have?"
"What's my completion rate?"
"Show me my task statistics"
```

---

## Next Steps

1. ✅ Test all MCP tools
2. ✅ Try advanced queries (filters, search)
3. ✅ Test fuzzy matching (approximate task titles)
4. ✅ Verify conversation history persists

### Optional Enhancements
- Enable streaming responses
- Add proactive overdue alerts
- Implement daily summaries
- Add conversation export

---

## Documentation

- **Full Spec:** `/specs/3-ai-chatbot/spec.md`
- **Implementation Guide:** `/specs/3-ai-chatbot/IMPLEMENTATION_GUIDE.md`
- **Summary:** `/PHASE_III_COMPLETE.md`
- **PHR:** `/history/prompts/3-ai-chatbot/001-phase3-implementation.implementation.prompt.md`

---

## Need Help?

**Check logs:**
```bash
# Backend logs
cd backend && uvicorn src.main:app --reload --log-level debug

# Frontend logs
cd frontend && npm run dev
# Check browser console (F12)
```

**Verify database:**
```bash
cd backend
sqlite3 todo.db "SELECT * FROM conversations LIMIT 5;"
sqlite3 todo.db "SELECT * FROM messages LIMIT 5;"
```

---

## Success! 🎉

You now have an AI-powered todo assistant using z.ai GLM-4.7!

Try: "Add task to celebrate Phase III completion! 🚀"
