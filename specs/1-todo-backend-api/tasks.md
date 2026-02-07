# Tasks: Todo Backend API

**Input**: Design documents from `/specs/1-todo-backend-api/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/openapi.yaml

**Tests**: Not explicitly requested in spec. Tests are included as OPTIONAL tasks marked with ⚠️.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app backend**: `backend/src/`, `backend/tests/`
- Paths follow plan.md project structure

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project structure per plan.md in backend/
- [x] T002 Initialize Python project with pyproject.toml and requirements.txt in backend/
- [x] T003 [P] Configure Black formatter and Ruff linter in backend/pyproject.toml
- [x] T004 [P] Create environment configuration in backend/src/config.py
- [x] T005 [P] Create custom exception classes in backend/src/utils/exceptions.py
- [x] T006 [P] Create common response schemas in backend/src/schemas/common.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T007 Setup database connection and async session in backend/src/database.py
- [x] T008 [P] Create Alembic migration configuration in backend/alembic/env.py and backend/alembic.ini
- [x] T009 [P] Implement password hashing utilities in backend/src/utils/security.py
- [x] T010 [P] Implement JWT token creation/verification in backend/src/utils/security.py
- [x] T011 Create User model in backend/src/models/user.py
- [x] T012 Create initial database migration for users table in backend/alembic/versions/
- [x] T013 Create FastAPI application entry point in backend/src/main.py
- [x] T014 [P] Implement authentication middleware in backend/src/middleware/auth.py
- [x] T015 [P] Create health check endpoints in backend/src/api/health.py
- [x] T016 Register routers and middleware in backend/src/main.py

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - User Registration and Login (Priority: P1) 🎯 MVP

**Goal**: Users can register accounts and login to receive authentication tokens

**Independent Test**: Register new account → Login → Receive valid JWT token

### Tests for User Story 1 (OPTIONAL) ⚠️

- [ ] T017 [P] [US1] Unit test for password hashing in backend/tests/unit/test_security.py
- [ ] T018 [P] [US1] Unit test for JWT token creation/verification in backend/tests/unit/test_security.py
- [ ] T019 [P] [US1] Integration test for registration endpoint in backend/tests/integration/test_auth.py
- [ ] T020 [P] [US1] Integration test for login endpoint in backend/tests/integration/test_auth.py

### Implementation for User Story 1

- [x] T021 [P] [US1] Create auth request/response schemas in backend/src/schemas/auth.py
- [x] T022 [US1] Implement AuthService with register and login in backend/src/services/auth.py
- [x] T023 [US1] Implement auth endpoints (POST /api/auth/register, POST /api/auth/login) in backend/src/api/auth.py
- [x] T024 [US1] Add validation for email format and password strength in backend/src/schemas/auth.py
- [x] T025 [US1] Add error handling for duplicate email and invalid credentials in backend/src/services/auth.py

**Checkpoint**: User Story 1 complete - users can register and login

---

## Phase 4: User Story 2 - Task CRUD Operations (Priority: P1) 🎯 MVP

**Goal**: Authenticated users can create, read, update, and delete tasks with user isolation

**Independent Test**: Create task → View task → Update task → Mark complete → Delete task

### Tests for User Story 2 (OPTIONAL) ⚠️

- [ ] T026 [P] [US2] Integration test for task creation in backend/tests/integration/test_tasks.py
- [ ] T027 [P] [US2] Integration test for task list retrieval in backend/tests/integration/test_tasks.py
- [ ] T028 [P] [US2] Integration test for task update in backend/tests/integration/test_tasks.py
- [ ] T029 [P] [US2] Integration test for task deletion in backend/tests/integration/test_tasks.py
- [ ] T030 [P] [US2] Integration test for user isolation (403 on cross-user access) in backend/tests/integration/test_tasks.py

### Implementation for User Story 2

- [x] T031 [P] [US2] Create Task model with enums (PriorityEnum, RecurrenceEnum) in backend/src/models/task.py
- [x] T032 [US2] Create database migration for tasks table in backend/alembic/versions/
- [x] T033 [P] [US2] Create task request/response schemas in backend/src/schemas/task.py
- [x] T034 [US2] Implement TaskService with CRUD operations in backend/src/services/task.py
- [x] T035 [US2] Implement task endpoints (GET/POST /api/{user_id}/tasks, GET/PUT/DELETE /api/{user_id}/tasks/{id}) in backend/src/api/tasks.py
- [x] T036 [US2] Implement completion toggle endpoint (PATCH /api/{user_id}/tasks/{id}/complete) in backend/src/api/tasks.py
- [x] T037 [US2] Add user isolation validation in TaskService in backend/src/services/task.py
- [x] T038 [US2] Add automatic timestamp management (created_at, updated_at, completed_at) in backend/src/services/task.py

**Checkpoint**: User Stories 1-2 complete - full task CRUD with authentication

---

## Phase 5: User Story 3 - Task Prioritization (Priority: P2)

**Goal**: Users can assign and modify priority levels (high/medium/low) on tasks

**Independent Test**: Create task with priority=high → Verify stored → Update to low → Verify change

### Tests for User Story 3 (OPTIONAL) ⚠️

- [ ] T039 [P] [US3] Integration test for creating task with priority in backend/tests/integration/test_tasks.py
- [ ] T040 [P] [US3] Integration test for default priority (medium) in backend/tests/integration/test_tasks.py

### Implementation for User Story 3

- [x] T041 [US3] Add priority field handling in TaskService create/update in backend/src/services/task.py
- [x] T042 [US3] Add priority validation (enum check) in task schemas in backend/src/schemas/task.py
- [x] T043 [US3] Ensure priority defaults to 'medium' in Task model in backend/src/models/task.py

**Checkpoint**: User Story 3 complete - tasks can have priorities

---

## Phase 6: User Story 4 - Tag Organization (Priority: P2)

**Goal**: Users can create tags and assign multiple tags to tasks

**Independent Test**: Create tag → Assign to task → Remove from task → Delete tag (cascade)

### Tests for User Story 4 (OPTIONAL) ⚠️

- [ ] T044 [P] [US4] Integration test for tag CRUD in backend/tests/integration/test_tags.py
- [ ] T045 [P] [US4] Integration test for assigning tags to tasks in backend/tests/integration/test_tags.py
- [ ] T046 [P] [US4] Integration test for tag cascade delete in backend/tests/integration/test_tags.py

### Implementation for User Story 4

- [x] T047 [P] [US4] Create Tag model in backend/src/models/tag.py
- [x] T048 [P] [US4] Create TaskTag junction model in backend/src/models/tag.py
- [x] T049 [US4] Create database migration for tags and task_tags tables in backend/alembic/versions/
- [x] T050 [P] [US4] Create tag request/response schemas in backend/src/schemas/tag.py
- [x] T051 [US4] Implement TagService with CRUD and cascade delete in backend/src/services/tag.py
- [x] T052 [US4] Implement tag endpoints (GET/POST /api/{user_id}/tags, DELETE /api/{user_id}/tags/{id}) in backend/src/api/tags.py
- [x] T053 [US4] Implement task-tag association endpoints (POST /api/{user_id}/tasks/{task_id}/tags, DELETE /api/{user_id}/tasks/{task_id}/tags/{tag_id}) in backend/src/api/tags.py
- [x] T054 [US4] Add unique constraint validation (name per user) in TagService in backend/src/services/tag.py
- [x] T055 [US4] Update Task model relationships for tags in backend/src/models/task.py
- [x] T056 [US4] Update task schemas to include tags in response in backend/src/schemas/task.py

**Checkpoint**: User Story 4 complete - tasks can be organized with tags

---

## Phase 7: User Story 5 - Task Filtering and Search (Priority: P2)

**Goal**: Users can filter tasks by status, priority, tags, and search by keyword

**Independent Test**: Create varied tasks → Filter by status=pending → Filter by priority=high → Filter by tag → Search keyword

### Tests for User Story 5 (OPTIONAL) ⚠️

- [ ] T057 [P] [US5] Integration test for status filtering in backend/tests/integration/test_tasks.py
- [ ] T058 [P] [US5] Integration test for priority filtering in backend/tests/integration/test_tasks.py
- [ ] T059 [P] [US5] Integration test for tag filtering in backend/tests/integration/test_tasks.py
- [ ] T060 [P] [US5] Integration test for keyword search in backend/tests/integration/test_tasks.py
- [ ] T061 [P] [US5] Integration test for combined filters in backend/tests/integration/test_tasks.py

### Implementation for User Story 5

- [x] T062 [US5] Add filter query parameters to task list endpoint in backend/src/api/tasks.py
- [x] T063 [US5] Implement status filter (pending/completed/all) in TaskService in backend/src/services/task.py
- [x] T064 [US5] Implement priority filter in TaskService in backend/src/services/task.py
- [x] T065 [US5] Implement tag filter (OR logic) with join query in TaskService in backend/src/services/task.py
- [x] T066 [US5] Implement keyword search (ILIKE on title/description) in TaskService in backend/src/services/task.py
- [x] T067 [US5] Combine filters with AND logic in TaskService in backend/src/services/task.py

**Checkpoint**: User Story 5 complete - tasks can be filtered and searched

---

## Phase 8: User Story 6 - Task Sorting (Priority: P2)

**Goal**: Users can sort tasks by created_at, due_date, priority, or title

**Independent Test**: Create tasks → Sort by priority asc → Sort by title desc → Verify order

### Tests for User Story 6 (OPTIONAL) ⚠️

- [ ] T068 [P] [US6] Integration test for sorting by different fields in backend/tests/integration/test_tasks.py
- [ ] T069 [P] [US6] Integration test for default sort (created_at desc) in backend/tests/integration/test_tasks.py

### Implementation for User Story 6

- [x] T070 [US6] Add sort and order query parameters to task list endpoint in backend/src/api/tasks.py
- [x] T071 [US6] Implement dynamic sorting in TaskService in backend/src/services/task.py
- [x] T072 [US6] Add priority sort mapping (high=1, medium=2, low=3) in TaskService in backend/src/services/task.py

**Checkpoint**: User Story 6 complete - tasks can be sorted

---

## Phase 9: User Story 7 - Due Dates and Time Management (Priority: P3)

**Goal**: Users can set due dates and reminders, view upcoming and overdue tasks

**Independent Test**: Create task with due_date → Set reminder → Get upcoming tasks → Get overdue tasks

### Tests for User Story 7 (OPTIONAL) ⚠️

- [ ] T073 [P] [US7] Integration test for due date creation/validation in backend/tests/integration/test_tasks.py
- [ ] T074 [P] [US7] Integration test for reminder time validation in backend/tests/integration/test_tasks.py
- [ ] T075 [P] [US7] Integration test for upcoming tasks endpoint in backend/tests/integration/test_tasks.py
- [ ] T076 [P] [US7] Integration test for overdue tasks endpoint in backend/tests/integration/test_tasks.py

### Implementation for User Story 7

- [x] T077 [US7] Add due_date and reminder_time validation (future dates) in task schemas in backend/src/schemas/task.py
- [x] T078 [US7] Implement upcoming tasks endpoint (GET /api/{user_id}/tasks/upcoming) in backend/src/api/tasks.py
- [x] T079 [US7] Implement upcoming tasks query (due within N days) in TaskService in backend/src/services/task.py
- [x] T080 [US7] Implement overdue tasks endpoint (GET /api/{user_id}/tasks/overdue) in backend/src/api/tasks.py
- [x] T081 [US7] Implement overdue tasks query (past due_date, incomplete) in TaskService in backend/src/services/task.py

**Checkpoint**: User Story 7 complete - time-based task management available

---

## Phase 10: User Story 8 - Recurring Tasks (Priority: P3)

**Goal**: Users can create recurring tasks that auto-generate next occurrence on completion

**Independent Test**: Create recurring task (weekly) → Mark complete → Verify new task created with advanced due_date

### Tests for User Story 8 (OPTIONAL) ⚠️

- [ ] T082 [P] [US8] Integration test for creating recurring task in backend/tests/integration/test_tasks.py
- [ ] T083 [P] [US8] Integration test for auto-generation on completion in backend/tests/integration/test_tasks.py
- [ ] T084 [P] [US8] Integration test for inherited properties (title, tags, priority) in backend/tests/integration/test_tasks.py

### Implementation for User Story 8

- [x] T085 [US8] Add recurrence validation (pattern + interval for custom) in task schemas in backend/src/schemas/task.py
- [x] T086 [US8] Implement recurring task completion logic in TaskService in backend/src/services/task.py
- [x] T087 [US8] Calculate next due_date based on pattern (daily/weekly/monthly/custom) in backend/src/services/task.py
- [x] T088 [US8] Copy task properties (title, description, priority, tags) to new occurrence in backend/src/services/task.py
- [x] T089 [US8] Set parent_task_id reference in generated task in backend/src/services/task.py

**Checkpoint**: User Story 8 complete - recurring tasks auto-generate

---

## Phase 11: User Story 9 - Bulk Operations (Priority: P3)

**Goal**: Users can mark multiple tasks complete or delete multiple tasks at once

**Independent Test**: Create 5 tasks → Bulk complete 3 → Verify count → Bulk delete 2 → Verify count

### Tests for User Story 9 (OPTIONAL) ⚠️

- [ ] T090 [P] [US9] Integration test for bulk complete in backend/tests/integration/test_tasks.py
- [ ] T091 [P] [US9] Integration test for bulk delete in backend/tests/integration/test_tasks.py
- [ ] T092 [P] [US9] Integration test for bulk operation ownership validation in backend/tests/integration/test_tasks.py

### Implementation for User Story 9

- [x] T093 [P] [US9] Create bulk operation request schema (max 100 task_ids) in backend/src/schemas/task.py
- [x] T094 [US9] Implement bulk complete endpoint (POST /api/{user_id}/tasks/bulk-complete) in backend/src/api/tasks.py
- [x] T095 [US9] Implement bulk complete with ownership validation in TaskService in backend/src/services/task.py
- [x] T096 [US9] Implement bulk delete endpoint (POST /api/{user_id}/tasks/bulk-delete) in backend/src/api/tasks.py
- [x] T097 [US9] Implement bulk delete with ownership validation in TaskService in backend/src/services/task.py
- [x] T098 [US9] Wrap bulk operations in database transaction in backend/src/services/task.py

**Checkpoint**: User Story 9 complete - batch operations available

---

## Phase 12: User Story 10 - Task Analytics (Priority: P3)

**Goal**: Users can view productivity statistics and task breakdowns

**Independent Test**: Create varied tasks → Get stats → Verify counts and completion_rate

### Tests for User Story 10 (OPTIONAL) ⚠️

- [ ] T099 [P] [US10] Integration test for stats endpoint in backend/tests/integration/test_tasks.py
- [ ] T100 [P] [US10] Integration test for priority breakdown in backend/tests/integration/test_tasks.py
- [ ] T101 [P] [US10] Integration test for tag breakdown in backend/tests/integration/test_tasks.py

### Implementation for User Story 10

- [x] T102 [P] [US10] Create stats response schema in backend/src/schemas/task.py
- [x] T103 [US10] Implement stats endpoint (GET /api/{user_id}/tasks/stats) in backend/src/api/tasks.py
- [x] T104 [US10] Implement statistics calculation in TaskService in backend/src/services/task.py
- [x] T105 [US10] Calculate counts (total, completed, pending, overdue) in backend/src/services/task.py
- [x] T106 [US10] Calculate completion_rate percentage in backend/src/services/task.py
- [x] T107 [US10] Calculate tasks_completed_today and tasks_completed_this_week in backend/src/services/task.py
- [x] T108 [US10] Implement priority breakdown aggregation in backend/src/services/task.py
- [x] T109 [US10] Implement tag breakdown aggregation with names in backend/src/services/task.py

**Checkpoint**: User Story 10 complete - analytics available

---

## Phase 13: User Story 11 - Paginated Lists (Priority: P3)

**Goal**: Task lists support pagination with metadata

**Independent Test**: Create 50 tasks → Get page 2, limit 20 → Verify tasks 21-40 returned with metadata

### Tests for User Story 11 (OPTIONAL) ⚠️

- [ ] T110 [P] [US11] Integration test for pagination parameters in backend/tests/integration/test_tasks.py
- [ ] T111 [P] [US11] Integration test for pagination metadata in backend/tests/integration/test_tasks.py

### Implementation for User Story 11

- [x] T112 [P] [US11] Create pagination schema (page, limit, total, total_pages, has_next, has_prev) in backend/src/schemas/common.py
- [x] T113 [US11] Add page and limit query parameters to task list endpoint in backend/src/api/tasks.py
- [x] T114 [US11] Implement pagination with OFFSET/LIMIT in TaskService in backend/src/services/task.py
- [x] T115 [US11] Calculate and return pagination metadata in backend/src/services/task.py

**Checkpoint**: User Story 11 complete - scalable list browsing

---

## Phase 14: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T116 [P] Add comprehensive API documentation (docstrings, OpenAPI descriptions) in backend/src/api/
- [ ] T117 [P] Add request/response logging middleware in backend/src/middleware/
- [ ] T118 Run and validate quickstart.md setup instructions
- [x] T119 [P] Add CORS configuration for frontend integration in backend/src/main.py
- [ ] T120 Create Dockerfile for containerized deployment in backend/Dockerfile
- [ ] T121 Final code review and cleanup across all modules

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational - Authentication MVP
- **User Story 2 (Phase 4)**: Depends on Foundational + User Story 1 for auth - Task CRUD MVP
- **User Stories 3-11 (Phases 5-13)**: Depend on Foundational phase, can run in parallel after US2
- **Polish (Phase 14)**: Depends on all desired user stories being complete

### User Story Dependencies

| Story | Depends On | Can Parallelize With |
|-------|------------|---------------------|
| US1 (Auth) | Foundational | - |
| US2 (CRUD) | Foundational, US1 | - |
| US3 (Priority) | US2 | US4, US5, US6 |
| US4 (Tags) | US2 | US3, US5, US6 |
| US5 (Filtering) | US2, US4 (for tag filter) | US3, US6 |
| US6 (Sorting) | US2 | US3, US4, US5 |
| US7 (Due Dates) | US2 | US8, US9, US10, US11 |
| US8 (Recurring) | US2, US4 | US7, US9, US10, US11 |
| US9 (Bulk) | US2 | US7, US8, US10, US11 |
| US10 (Analytics) | US2, US4 | US7, US8, US9, US11 |
| US11 (Pagination) | US2 | US7, US8, US9, US10 |

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration

### Parallel Opportunities

Within Phase 1 (Setup):
- T003, T004, T005, T006 can run in parallel

Within Phase 2 (Foundational):
- T008, T009, T010 can run in parallel
- T014, T015 can run in parallel after T013

Within each User Story:
- All tests marked [P] can run in parallel
- All schemas marked [P] can run in parallel with models

---

## Parallel Example: Phase 2 Foundational

```bash
# After T007 (database setup) completes:
Task: "Create Alembic migration configuration in backend/alembic/env.py"
Task: "Implement password hashing utilities in backend/src/utils/security.py"
Task: "Implement JWT token creation/verification in backend/src/utils/security.py"

# After T013 (main.py) completes:
Task: "Implement authentication middleware in backend/src/middleware/auth.py"
Task: "Create health check endpoints in backend/src/api/health.py"
```

## Parallel Example: User Story 4 (Tags)

```bash
# Models can be created in parallel:
Task: "Create Tag model in backend/src/models/tag.py"
Task: "Create TaskTag junction model in backend/src/models/tag.py"

# After migration completes, schemas and services:
Task: "Create tag request/response schemas in backend/src/schemas/tag.py"
```

---

## Implementation Strategy

### MVP First (User Stories 1-2 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Authentication)
4. Complete Phase 4: User Story 2 (Task CRUD)
5. **STOP and VALIDATE**: Test auth + CRUD independently
6. Deploy/demo if ready - this is a functional MVP!

### Incremental Delivery

| Increment | User Stories | Value Delivered |
|-----------|--------------|-----------------|
| MVP | US1 + US2 | Basic authenticated task management |
| v1.1 | + US3 + US4 | Priority and tag organization |
| v1.2 | + US5 + US6 | Filtering and sorting |
| v1.3 | + US7 + US8 | Time management and recurring tasks |
| v1.4 | + US9 + US10 + US11 | Power features (bulk, analytics, pagination) |

### Suggested MVP Scope

**Minimum Viable Product**: User Stories 1 and 2 (Phases 1-4)
- Total tasks: 38 (T001-T038)
- Delivers: Authentication + Task CRUD
- Testable independently before proceeding

---

## Summary

| Category | Count |
|----------|-------|
| Total Tasks | 121 |
| Setup Tasks | 6 |
| Foundational Tasks | 10 |
| User Story Tasks | 99 |
| Polish Tasks | 6 |
| Parallel Opportunities | 47 tasks marked [P] |

| User Story | Task Count | Priority |
|------------|------------|----------|
| US1 - Authentication | 9 | P1 |
| US2 - Task CRUD | 13 | P1 |
| US3 - Prioritization | 5 | P2 |
| US4 - Tags | 13 | P2 |
| US5 - Filtering | 11 | P2 |
| US6 - Sorting | 5 | P2 |
| US7 - Due Dates | 9 | P3 |
| US8 - Recurring | 8 | P3 |
| US9 - Bulk Ops | 9 | P3 |
| US10 - Analytics | 11 | P3 |
| US11 - Pagination | 6 | P3 |

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing (if using TDD)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- All file paths relative to repository root
