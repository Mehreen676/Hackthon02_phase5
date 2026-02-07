---
description: "Implementation tasks for AI-Powered Todo Chatbot"
feature: "3-ai-chatbot"
date: "2026-02-06"
---

# Tasks: AI-Powered Todo Chatbot

**Input**: Design documents from `/specs/3-ai-chatbot/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/chat-api.yaml

**Tests**: Tests are OPTIONAL - not included in this task list as not explicitly requested in spec.

**Organization**: Tasks are grouped by user story (success criteria levels) to enable independent implementation and testing.

## Format: `- [ ] [ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1=Basic, US2=Intermediate, US3=Advanced)
- Include exact file paths in descriptions

## Path Conventions

This is a **web application** with:
- Backend: `backend/src/` (Python/FastAPI)
- Frontend: `frontend/src/` (Next.js/TypeScript)
- Tests: `backend/tests/` and `frontend/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency setup for Phase III

- [X] T001 Install backend dependencies (openai, sse-starlette, slowapi, tiktoken, python-dateutil) in backend/pyproject.toml
- [X] T002 Install frontend dependency (eventsource-parser) in frontend/package.json
- [X] T003 [P] Add z.ai configuration to backend/.env (ZAI_API_KEY, ZAI_API_BASE, ZAI_MODEL, ZAI_TEMPERATURE, ZAI_MAX_TOKENS)
- [X] T004 [P] Add chat configuration to backend/.env (CHAT_CONTEXT_WINDOW=10, CHAT_MAX_TOOL_CALLS=5)
- [X] T005 [P] Add chat feature flags to frontend/.env.local (NEXT_PUBLIC_CHAT_ENABLED, NEXT_PUBLIC_CHAT_STREAMING)
- [X] T006 [P] Create backend/tests/unit/ directory structure
- [X] T007 [P] Create backend/tests/integration/ directory structure

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database Schema

- [X] T008 Create Conversation SQLModel in backend/src/models/conversation.py (id, user_id FK, title nullable, created_at, updated_at, relationships to messages)
- [X] T009 Create Message SQLModel in backend/src/models/message.py (id, conversation_id FK, user_id FK, role enum, content TEXT, tool_calls JSON, tool_call_results JSON, created_at)
- [X] T010 Create Alembic migration script for conversations and messages tables in backend/alembic/versions/003_add_chatbot_tables.py
- [X] T011 Apply database migration (alembic upgrade head)

### AI Client & Infrastructure

- [X] T012 Implement z.ai client wrapper in backend/src/services/zai_client.py (OpenAI SDK configured for z.ai endpoint, chat completion method, streaming support, error handling)
- [X] T013 Create MCP tool registry in backend/src/services/mcp_tools.py (tool schema definitions for 8 tools, tool function stubs)
- [X] T014 Implement rate limiting middleware in backend/src/middleware/rate_limit.py (SlowAPI integration, per-user 10 msg/min limit, JWT extraction, rate limit headers)
- [X] T015 Create chat service orchestrator in backend/src/services/chat_service.py (conversation CRUD, message storage, context window management, tool execution coordination)

### API Routing

- [X] T016 Create chat API router in backend/src/api/chat.py (FastAPI router, POST /api/{user_id}/chat endpoint stub, JWT auth dependency, request/response models)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Basic Chat Operations (Priority: P0/Basic) 🎯 MVP

**Goal**: Users can perform CRUD operations on tasks via natural language chat

**Success Criteria** (from spec.md Basic Level):
- ✓ User creates tasks via natural language
- ✓ User lists tasks (all/pending/completed)
- ✓ User completes tasks via chat
- ✓ User deletes tasks with confirmation
- ✓ User updates task properties
- ✓ Conversation history persists
- ✓ Response time < 3s (p95)

**Independent Test**:
```bash
# Send: "Add task to buy groceries"
# Expect: Task created, response includes task ID
# Send: "Show my tasks"
# Expect: List includes newly created task
# Send: "Complete task #123"
# Expect: Task marked complete
# Reload page → conversation history still visible
```

### Backend: Core MCP Tools Implementation

- [X] T017 [P] [US1] Implement add_task MCP tool in backend/src/services/mcp_tools.py (parse title/description/priority/due_date/tags, validate user_id, create task in DB, return task_id and status)
- [X] T018 [P] [US1] Implement list_tasks MCP tool in backend/src/services/mcp_tools.py (parse status/priority/tag/search/due_filter/limit params, validate user_id, query tasks with filters, return tasks array and count)
- [X] T019 [P] [US1] Implement complete_task MCP tool in backend/src/services/mcp_tools.py (parse task_id or task_title for fuzzy match, validate user_id ownership, mark task completed, handle recurring task logic, return status)
- [X] T020 [P] [US1] Implement delete_task MCP tool in backend/src/services/mcp_tools.py (parse task_id or task_title, require confirm=true, validate user_id ownership, delete task, return status)
- [X] T021 [P] [US1] Implement update_task MCP tool in backend/src/services/mcp_tools.py (parse task_id, new_title/description/priority/due_date, add/remove tags, validate user_id ownership, update task fields, return updated task)

### Backend: Chat Service Integration

- [X] T022 [US1] Implement conversation creation in backend/src/services/chat_service.py (create_conversation method, store user_id, set initial title=null, return conversation_id)
- [X] T023 [US1] Implement message storage in backend/src/services/chat_service.py (add_message method, store role/content/tool_calls/tool_call_results, update conversation updated_at timestamp)
- [X] T024 [US1] Implement conversation history loading in backend/src/services/chat_service.py (get_conversation_messages method, fetch last N messages ordered by created_at, respect CHAT_CONTEXT_WINDOW limit)
- [X] T025 [US1] Implement tool execution orchestrator in backend/src/services/chat_service.py (execute_tool method, map tool name to function, pass user_id and args, catch exceptions, return result dict)

### Backend: Chat Endpoint Implementation

- [X] T026 [US1] Implement non-streaming chat endpoint in backend/src/api/chat.py (parse request body, validate JWT matches user_id, create/fetch conversation, store user message, build tool registry, call z.ai client with conversation history and tools, execute tool calls, store assistant response, return ChatResponse)
- [X] T027 [US1] Add input validation to chat endpoint in backend/src/api/chat.py (message length 1-2000 chars, conversation_id exists and belongs to user, sanitize content, return 400 on invalid input)
- [X] T028 [US1] Add error handling to chat endpoint in backend/src/api/chat.py (catch z.ai API errors, rate limit exceeded, DB errors, return appropriate HTTP status codes 401/404/429/500 with ErrorResponse)

### Frontend: Chat UI Components

- [X] T029 [P] [US1] Create ChatWidget component in frontend/src/components/ChatWidget.tsx (container for chat interface, state management for messages and conversation_id, handles message submission)
- [X] T030 [P] [US1] Create MessageList component in frontend/src/components/MessageList.tsx (displays messages array, differentiates user vs assistant roles, shows tool calls optionally, auto-scrolls to bottom)
- [X] T031 [P] [US1] Create ChatInput component in frontend/src/components/ChatInput.tsx (input box with send button, handles Enter key, disables during loading, shows loading spinner)

### Frontend: API Integration

- [X] T032 [US1] Implement chat API client in frontend/src/lib/chat-api.ts (sendMessage function, POST to /api/{user_id}/chat with JWT header, returns ChatResponse, error handling)
- [X] T033 [US1] Create chat page route in frontend/src/app/(authenticated)/chat/page.tsx (renders ChatWidget, fetches conversation history on mount, handles authentication redirect if not logged in)
- [X] T034 [US1] Integrate JWT from Better Auth in frontend/src/lib/chat-api.ts (extract token from session, add Authorization header to all requests)

### Integration & Validation

- [ ] T035 [US1] Test end-to-end chat flow (manual test: create conversation, add task via chat, list tasks, complete task, delete task, verify conversation persists across page reload)
- [ ] T036 [US1] Verify rate limiting (manual test: send 11 messages rapidly, verify 11th returns 429 with rate limit headers)
- [X] T037 [US1] Add logging for chat operations in backend/src/services/chat_service.py (log conversation_id, user_id, tool calls, response times, errors with context)

**Checkpoint**: At this point, User Story 1 should be fully functional - users can chat with AI to manage tasks using 5 core operations

---

## Phase 4: User Story 2 - Advanced Features (Priority: P1/Intermediate)

**Goal**: Enhanced chat capabilities with filtering, search, batch operations, and statistics

**Success Criteria** (from spec.md Intermediate Level):
- ✓ Filtering by status, priority, tags
- ✓ Keyword search works
- ✓ Batch operations functional
- ✓ Statistics via chat
- ✓ Combined filters work

**Independent Test**:
```bash
# Send: "Show high priority tasks tagged work"
# Expect: Filtered list with only high priority + work tag
# Send: "What are my task statistics?"
# Expect: Total, completed, pending, overdue counts
# Send: "Complete all work tasks"
# Expect: Batch operation confirmation and execution
```

### Backend: Additional MCP Tools

- [X] T038 [P] [US2] Implement get_stats MCP tool in backend/src/services/mcp_tools.py (query user's total_tasks, completed_tasks, pending_tasks, overdue_tasks, due_today, completion_rate, by_priority breakdown, return stats dict)
- [X] T039 [P] [US2] Implement bulk_complete MCP tool in backend/src/services/mcp_tools.py (parse task_ids array or filter object, validate user_id ownership for all tasks, mark all as completed in transaction, return count and updated_ids)
- [X] T040 [P] [US2] Implement bulk_delete MCP tool in backend/src/services/mcp_tools.py (parse task_ids array, require confirm=true, validate user_id ownership, delete all in transaction, return count and deleted_ids)

### Backend: Enhanced Tool Features

- [X] T041 [US2] Add advanced filtering to list_tasks tool in backend/src/services/mcp_tools.py (support combined filters: status AND priority AND tag AND search, implement due_filter logic for today/tomorrow/this_week/overdue, respect limit parameter)
- [X] T042 [US2] Add fuzzy task matching to complete_task and delete_task tools in backend/src/services/mcp_tools.py (when task_title provided, use ILIKE search or fuzzy string matching, return best match or ask for clarification if multiple matches)

### Backend: Confirmation Flows

- [ ] T043 [US2] Implement confirmation flow for delete operations in backend/src/services/chat_service.py (detect delete_task without confirm=true, store pending action in conversation context, prompt user for confirmation, execute on next message if confirmed)

### Frontend: Enhanced UI

- [ ] T044 [P] [US2] Add tool call visualization to MessageList component in frontend/src/components/MessageList.tsx (display which tools were called, show tool arguments and results in collapsible sections, use icons for different tool types)
- [ ] T045 [P] [US2] Add loading states to ChatWidget in frontend/src/components/ChatWidget.tsx (show typing indicator while AI responds, disable input during processing, show "AI is thinking..." message)

### Integration & Validation

- [ ] T046 [US2] Test advanced filtering (manual test: "show completed high priority tasks tagged personal", verify correct filter combination)
- [ ] T047 [US2] Test batch operations (manual test: "complete all overdue tasks", verify confirmation flow, verify all marked complete)
- [ ] T048 [US2] Test statistics tool (manual test: "what are my stats?", verify accurate counts match database state)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently - basic CRUD plus advanced filtering and batch operations

---

## Phase 5: User Story 3 - Streaming Support (Priority: P1/Intermediate)

**Goal**: Real-time streaming responses for better UX

**Success Criteria**:
- ✓ Streaming responses via Server-Sent Events
- ✓ Character-by-character text display
- ✓ Tool calls streamed in real-time
- ✓ Response time feels instant (< 500ms to first token)

**Independent Test**:
```bash
# Enable streaming in request
# Send: "Show my tasks"
# Expect: Text appears character-by-character as AI generates it
# Observe: Tool call and result events stream in real-time
```

### Backend: Streaming Implementation

- [ ] T049 [US3] Implement streaming chat endpoint in backend/src/api/chat.py (add stream=true parameter support, use EventSourceResponse from sse-starlette, yield SSE chunks with data: prefix)
- [ ] T050 [US3] Implement streaming response handler in backend/src/services/chat_service.py (call z.ai client with stream=True, iterate over response chunks, parse delta content, yield ContentChunk for text, yield ToolCallChunk and ToolResultChunk for tools, yield DoneChunk at end with conversation_id and message_id)
- [ ] T051 [US3] Add streaming support to zai_client in backend/src/services/zai_client.py (handle OpenAI SDK streaming, parse chunk types, extract content deltas and tool call deltas, yield structured chunks)

### Frontend: Streaming UI

- [ ] T052 [US3] Implement SSE client in frontend/src/lib/chat-api.ts (use eventsource-parser, handle data: events, parse JSON chunks, handle done event, reconnect on error)
- [ ] T053 [US3] Add streaming mode to ChatWidget in frontend/src/components/ChatWidget.tsx (when NEXT_PUBLIC_CHAT_STREAMING=true, use streaming API, accumulate chunks into message state, append content character-by-character)
- [ ] T054 [US3] Add streaming visual feedback to MessageList in frontend/src/components/MessageList.tsx (show typing cursor at end of streaming message, animate tool call appearance, smooth scroll as content grows)

### Integration & Validation

- [ ] T055 [US3] Test streaming end-to-end (manual test: enable streaming, send message, verify character-by-character display, verify tool calls appear in real-time)
- [ ] T056 [US3] Test streaming error handling (manual test: disconnect network mid-stream, verify graceful error message and recovery)

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should work - full chat with streaming enabled

---

## Phase 6: User Story 4 - Intelligence Features (Priority: P2/Advanced)

**Goal**: Proactive AI assistance with natural language understanding

**Success Criteria** (from spec.md Advanced Level):
- ✓ Natural date parsing (e.g., "tomorrow at 3pm", "next Friday")
- ✓ Recurring tasks via chat
- ✓ Proactive alerts (e.g., "You have 5 overdue tasks")
- ✓ Multi-turn creation flows
- ✓ Context-aware suggestions

**Independent Test**:
```bash
# Send: "Add task to call dentist tomorrow at 2pm"
# Expect: Due date correctly parsed to tomorrow 14:00
# Send: "Make it a weekly recurring task"
# Expect: Recurrence pattern set to weekly
# On new conversation: AI proactively mentions overdue tasks
```

### Backend: Natural Language Processing

- [X] T057 [P] [US4] Implement natural date parsing in backend/src/services/mcp_tools.py (use python-dateutil to parse "tomorrow", "next Friday", "in 3 days", "2pm", convert to ISO 8601 timestamp for due_date field)
- [ ] T058 [P] [US4] Add recurring task support to add_task tool in backend/src/services/mcp_tools.py (parse recurrence_pattern and recurrence_interval from natural language like "daily", "every week", "every 3 days", set fields in task model)

### Backend: Context Awareness

- [ ] T059 [US4] Implement proactive suggestions in backend/src/services/chat_service.py (on conversation start, check for overdue tasks, add system message with alert if overdue_count > 0, inject into context before AI call)
- [ ] T060 [US4] Implement multi-turn conversation tracking in backend/src/services/chat_service.py (store conversation state, detect incomplete task creation, prompt for missing fields like due date or priority, combine across messages to create complete task)
- [ ] T061 [US4] Add conversation title generation in backend/src/services/chat_service.py (after 3+ messages, use z.ai to generate 5-word summary title, update conversation.title, only if currently null)

### Backend: Enhanced AI Prompting

- [ ] T062 [US4] Update system prompt in backend/src/services/chat_service.py (add instructions for proactive behavior, natural date understanding, recurring task creation, multi-turn clarification, friendly personality traits from spec)

### Frontend: Enhanced UX

- [ ] T063 [P] [US4] Add conversation title display to ChatWidget in frontend/src/components/ChatWidget.tsx (show title at top if available, fallback to "New Chat" if null, update when title generates)
- [ ] T064 [P] [US4] Add proactive alert display to MessageList in frontend/src/components/MessageList.tsx (highlight system messages with special styling, use warning icon for overdue alerts)

### Integration & Validation

- [ ] T065 [US4] Test natural date parsing (manual test: "add task due tomorrow", "add task for next Monday at 9am", verify correct ISO 8601 timestamps)
- [ ] T066 [US4] Test recurring tasks (manual test: "create weekly task to review reports", verify recurrence_pattern=weekly)
- [ ] T067 [US4] Test proactive alerts (manual test: create overdue task, start new conversation, verify AI mentions it proactively)
- [ ] T068 [US4] Test multi-turn flows (manual test: "add a task" → AI asks "what task?" → "buy groceries" → AI asks "when?" → "tomorrow" → task created)

**Checkpoint**: All user stories complete - full intelligent chat system functional

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and deployment readiness

- [ ] T069 [P] Add comprehensive error messages to all MCP tools in backend/src/services/mcp_tools.py (user-friendly error text for validation failures, DB errors, not found cases)
- [ ] T070 [P] Add input sanitization to chat endpoint in backend/src/api/chat.py (strip XSS patterns from message content, validate JSON in tool_calls, escape special characters before DB storage)
- [ ] T071 [P] Add CORS configuration to chat API in backend/src/api/chat.py (allow frontend origin, include credentials, expose rate limit headers)
- [ ] T072 [P] Add conversation list endpoint in backend/src/api/chat.py (GET /api/{user_id}/conversations, return array of conversations with title, last message preview, updated_at, message_count)
- [ ] T073 [P] Add conversation history endpoint in backend/src/api/chat.py (GET /api/{user_id}/conversations/{conversation_id}/messages, return paginated messages array, support offset/limit params)
- [ ] T074 [P] Add conversation deletion endpoint in backend/src/api/chat.py (DELETE /api/{user_id}/conversations/{conversation_id}, validate ownership, cascade delete messages, return 204)
- [ ] T075 [P] Create conversation sidebar component in frontend/src/components/ConversationSidebar.tsx (list recent conversations, show titles, click to load conversation, new chat button)
- [ ] T076 Integrate conversation sidebar into chat page in frontend/src/app/(authenticated)/chat/page.tsx (add sidebar to layout, handle conversation switching, update URL with conversation_id param)
- [ ] T077 [P] Add performance monitoring in backend/src/services/chat_service.py (log response times for z.ai calls, tool executions, DB queries, alert if p95 > 3s)
- [ ] T078 [P] Add token counting in backend/src/services/zai_client.py (use tiktoken to count prompt and completion tokens, log usage, warn if context window approaching limit)
- [ ] T079 Update quickstart.md validation (run through all examples in specs/3-ai-chatbot/quickstart.md, verify all curl commands work, update any outdated examples)
- [ ] T080 [P] Add frontend error boundaries in frontend/src/components/ChatWidget.tsx (catch React errors, display fallback UI, log to console, allow retry)
- [ ] T081 [P] Add loading skeletons to frontend chat UI in frontend/src/components/MessageList.tsx (show skeleton message while loading conversation history, smooth transitions)
- [ ] T082 Security audit (verify JWT validation on all chat endpoints, ensure user_id isolation in all MCP tools, check for SQL injection vulnerabilities, test rate limiting enforcement)
- [ ] T083 Performance optimization (add database indexes for conversation_id and created_at on messages table, cache tool schemas, optimize context window query with LIMIT)
- [ ] T084 Documentation update (add API documentation comments to all endpoints in backend/src/api/chat.py, add JSDoc to frontend components, update README with Phase III setup)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational phase completion
- **User Story 2 (Phase 4)**: Depends on Foundational phase completion (can run in parallel with US1 if separate developers)
- **User Story 3 (Phase 5)**: Depends on User Story 1 completion (builds on non-streaming chat endpoint)
- **User Story 4 (Phase 6)**: Depends on User Story 1 completion (enhances core chat)
- **Polish (Phase 7)**: Depends on desired user stories being complete (typically US1-US3 for MVP)

### User Story Dependencies

```
Foundational (Phase 2) BLOCKS ALL
         ↓
    ┌────┴────┬─────────┐
    ↓         ↓         ↓
   US1       US2       US4
(Basic)  (Advanced) (Intelligence)
    ↓
   US3
(Streaming)
```

- **User Story 1 (Basic)**: Can start after Foundational - No dependencies on other stories
- **User Story 2 (Advanced)**: Can start after Foundational - Independent of US1 but typically done after for logical flow
- **User Story 3 (Streaming)**: Depends on US1 (extends the chat endpoint with streaming)
- **User Story 4 (Intelligence)**: Can start after Foundational - Independent but builds on US1 concepts

### Within Each User Story

- Backend MCP tools can be implemented in parallel [P]
- Frontend components can be built in parallel [P]
- Backend chat service methods are sequential (conversation → messages → tool execution → endpoint)
- Integration tasks come after implementation tasks within same story

### Parallel Opportunities

**Setup Phase (Phase 1)**: Tasks T003, T004, T005, T006, T007 can all run in parallel

**Foundational Phase (Phase 2)**:
- T008 + T009 (models) can run in parallel
- T012 + T013 + T014 + T015 can run in parallel after T008-T011 complete

**User Story 1 (Phase 3)**:
- Backend tools T017-T021 can all run in parallel [P]
- Frontend components T029-T031 can all run in parallel [P]
- Backend service methods T022-T025 are sequential
- T032 + T033 + T034 can run in parallel after component basics exist

**User Story 2 (Phase 4)**:
- T038-T040 can run in parallel [P]
- T044 + T045 can run in parallel [P]

**User Story 4 (Phase 6)**:
- T057 + T058 can run in parallel [P]
- T063 + T064 can run in parallel [P]

**Polish Phase (Phase 7)**:
- Most tasks marked [P] can run in parallel (T069-T084)

---

## Parallel Example: User Story 1 (Basic Chat)

```bash
# Step 1: Launch all backend MCP tools in parallel
Task: "Implement add_task MCP tool in backend/src/services/mcp_tools.py"
Task: "Implement list_tasks MCP tool in backend/src/services/mcp_tools.py"
Task: "Implement complete_task MCP tool in backend/src/services/mcp_tools.py"
Task: "Implement delete_task MCP tool in backend/src/services/mcp_tools.py"
Task: "Implement update_task MCP tool in backend/src/services/mcp_tools.py"

# Step 2: Launch all frontend components in parallel
Task: "Create ChatWidget component in frontend/src/components/ChatWidget.tsx"
Task: "Create MessageList component in frontend/src/components/MessageList.tsx"
Task: "Create ChatInput component in frontend/src/components/ChatInput.tsx"

# Step 3: Sequential backend service integration
Task: "Implement conversation creation in backend/src/services/chat_service.py"
Task: "Implement message storage in backend/src/services/chat_service.py"
Task: "Implement conversation history loading in backend/src/services/chat_service.py"
Task: "Implement tool execution orchestrator in backend/src/services/chat_service.py"

# Step 4: Sequential endpoint implementation
Task: "Implement non-streaming chat endpoint in backend/src/api/chat.py"
Task: "Add input validation to chat endpoint in backend/src/api/chat.py"
Task: "Add error handling to chat endpoint in backend/src/api/chat.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only) - RECOMMENDED

**Goal**: Working chat with basic CRUD operations in ~3-5 days

1. ✅ Complete Phase 1: Setup (~1 hour)
2. ✅ Complete Phase 2: Foundational (~1 day - database, z.ai client, infrastructure)
3. ✅ Complete Phase 3: User Story 1 (~2-3 days - 5 tools + chat service + endpoint + UI)
4. **STOP and VALIDATE**: Test all 5 basic operations independently
5. Deploy/demo if ready (MVP complete!)

**Why MVP First?**
- Delivers immediate value (users can chat with AI)
- Validates architecture before investing in advanced features
- Enables early user feedback
- Can ship Phase III MVP while continuing with US2-US4

### Incremental Delivery (Full Feature Set)

**Goal**: Complete AI chatbot with all features in ~7-10 days

1. ✅ Complete Setup + Foundational → Foundation ready (~1 day)
2. ✅ Add User Story 1 (Basic) → Test independently (~2-3 days) → **MVP Deploy**
3. ✅ Add User Story 2 (Advanced) → Test independently (~1-2 days) → **V1.1 Deploy**
4. ✅ Add User Story 3 (Streaming) → Test independently (~1 day) → **V1.2 Deploy**
5. ✅ Add User Story 4 (Intelligence) → Test independently (~2 days) → **V2.0 Deploy**
6. ✅ Polish → Final validation → **Production Deploy**

Each increment adds value without breaking previous functionality.

### Parallel Team Strategy

With 3 developers:

1. **All together**: Complete Setup + Foundational (critical path) (~1 day)
2. **Once Foundational done**:
   - Developer A: User Story 1 (Basic) - Priority 1
   - Developer B: User Story 2 (Advanced) - Priority 2
   - Developer C: Frontend infrastructure + UI polish
3. **After US1 complete**:
   - Developer A: User Story 3 (Streaming) - extends US1
   - Developer B: Continue US2
   - Developer C: User Story 4 (Intelligence)
4. **Convergence**: All devs on Polish phase together

---

## Task Summary

**Total Tasks**: 84

**By Phase**:
- Phase 1 (Setup): 7 tasks
- Phase 2 (Foundational): 9 tasks
- Phase 3 (US1 - Basic): 21 tasks
- Phase 4 (US2 - Advanced): 11 tasks
- Phase 5 (US3 - Streaming): 8 tasks
- Phase 6 (US4 - Intelligence): 12 tasks
- Phase 7 (Polish): 16 tasks

**By User Story**:
- User Story 1 (Basic Chat): 21 tasks (T017-T037)
- User Story 2 (Advanced Features): 11 tasks (T038-T048)
- User Story 3 (Streaming): 8 tasks (T049-T056)
- User Story 4 (Intelligence): 12 tasks (T057-T068)

**Parallel Opportunities**: 38 tasks marked [P] can run in parallel within their phase

**MVP Scope** (User Story 1 only): 37 tasks (Setup + Foundational + US1)
**Time Estimate**: MVP in 3-5 days, Full feature in 7-10 days (single developer)

**Independent Test Criteria**:
- US1: Can chat to create/list/complete/delete/update tasks
- US2: Can use filters, batch operations, view statistics
- US3: Responses stream in real-time
- US4: Natural language dates work, recurring tasks functional, AI proactive

---

## Notes

- All tasks follow strict checklist format: `- [ ] [ID] [P?] [Story] Description with file path`
- [P] tasks = different files, no blocking dependencies within phase
- [Story] label (US1, US2, US3, US4) maps task to user story for traceability
- Each user story can be independently completed and tested
- Stop at any checkpoint to validate story independently
- Commit after each task or logical group
- Refer to specs/3-ai-chatbot/quickstart.md for testing procedures
- Refer to specs/3-ai-chatbot/research.md for implementation guidance on z.ai, MCP tools, streaming, rate limiting

---

## Validation Checklist

Before considering Phase III complete:

- [ ] All 5 core MCP tools (add, list, complete, delete, update) functional
- [ ] Conversation history persists across page reloads
- [ ] JWT authentication enforced on all chat endpoints
- [ ] Rate limiting works (429 after 10 messages/minute)
- [ ] Response time < 3s for 95% of requests
- [ ] Streaming responses display character-by-character (if US3 implemented)
- [ ] Natural date parsing works for common phrases (if US4 implemented)
- [ ] All examples in quickstart.md work correctly
- [ ] No unhandled exceptions in backend logs
- [ ] Frontend error boundaries catch and display errors gracefully
- [ ] Database migration applied successfully (conversations + messages tables exist)
- [ ] z.ai API key working (test with standalone script from quickstart.md)
- [ ] User isolation verified (user A cannot access user B's conversations)
- [ ] Tool calls execute successfully and return valid results
- [ ] Confirmation flows work for destructive actions (delete task)

---

**End of Tasks Document**
