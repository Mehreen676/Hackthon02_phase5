# Tasks: Phase V - Advanced Cloud Deployment

**Input**: Design documents from `/specs/001-phase-v-deployment/`
**Prerequisites**: plan.md, spec.md, data-model.md, contracts/task-api.openapi.yaml, quickstart.md
**Total Tasks**: 87 | **Setup**: 8 | **Foundational**: 15 | **P1 (Minikube)**: 18 | **P1 (Cloud)**: 16 | **P2 (Recurring)**: 12 | **P2 (Reminders)**: 10 | **P2 (Sync)**: 12 | **P3 (Search)**: 10 | **Polish**: 8

**Organization**: Tasks are grouped by user story (P1, P2, P3) to enable independent implementation and testing. Each user story can be deployed independently.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story (US1, US2, US3, etc.) - omitted for Setup/Foundational/Polish phases
- **File paths**: Absolute or relative to repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create project directory structure (backend/, frontend/, workers/, kubernetes/, helm/, docs/)
- [ ] T002 [P] Initialize backend Python project with FastAPI, SQLModel, Alembic, pydantic dependencies in backend/requirements.txt
- [ ] T003 [P] Initialize frontend Next.js project with TypeScript, Tailwind, axios in frontend/package.json
- [ ] T004 [P] Create Dockerfile for backend application in backend/Dockerfile
- [ ] T005 [P] Create Dockerfile for frontend application in frontend/Dockerfile
- [ ] T006 [P] Create Docker Compose file for local development in docker-compose.yml
- [ ] T007 Create .gitignore with Python, Node.js, K8s, IDE entries in .gitignore
- [ ] T008 [P] Setup GitHub Actions workflow directories in .github/workflows/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database & ORM

- [ ] T009 Initialize Alembic migrations framework in backend/alembic/
- [ ] T010 Create SQLModel base models (TimestampMixin, BaseModel) in backend/app/models/__init__.py
- [ ] T011 [P] Create database connection and session management in backend/app/db/database.py
- [ ] T012 Create SQLAlchemy and Alembic configuration in backend/alembic.ini and backend/app/db/engine.py

### Data Models (Task & User)

- [ ] T013 [P] Create User model with timezone_preference field in backend/app/models/user.py
- [ ] T014 Create Task model with Phase V fields (due_date, priority, tags, recurring_rule, reminder_settings) in backend/app/models/task.py
- [ ] T015 [P] Create Alembic migration for Task table with Phase V columns in backend/alembic/versions/001_add_phase_v_fields.py
- [ ] T016 Create indexes on Task table (due_date, priority, tags, status) in backend/alembic/versions/001_add_phase_v_fields.py

### Dapr Integration

- [ ] T017 [P] Implement Dapr HTTP client (Pub/Sub, State, Secrets) in backend/app/services/dapr_client.py
- [ ] T018 Create Dapr component configurations (pubsub-kafka.yaml, statestore-redis.yaml, secrets-k8s.yaml) in kubernetes/dapr/
- [ ] T019 [P] Create FastAPI middleware for Dapr service invocation headers in backend/app/middleware/dapr.py

### API Framework

- [ ] T020 [P] Setup FastAPI application with health check endpoint in backend/app/main.py
- [ ] T021 Create API router structure (tasks router, reminders router) in backend/app/api/__init__.py
- [ ] T022 [P] Setup error handling and validation middleware in backend/app/middleware/error_handler.py
- [ ] T023 [P] Create logging configuration in backend/app/utils/logging.py

### Frontend Setup

- [ ] T024 [P] Create Next.js base layout and routing structure in frontend/app/layout.tsx
- [ ] T025 [P] Create TypeScript API client with axios in frontend/app/services/api.ts
- [ ] T026 [P] Create environment configuration (API_URL, WebSocket URL) in frontend/.env.local

### Documentation

- [ ] T027 Create initial README.md with project overview and quickstart reference
- [ ] T028 [P] Create CONTRIBUTING.md with development guidelines

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Deploy Todo to Minikube Locally (Priority: P1)

**Goal**: Developers can run entire Phase V stack on Minikube and test basic task creation with event publishing.

**Independent Test**: `kubectl apply -f kubernetes/base/` starts all services on Minikube; `kubectl port-forward svc/todo-frontend 3000:3000` allows accessing frontend at localhost:3000; creating a task appears in database and publishes task-created event to Kafka.

### Kubernetes Manifests (Base)

- [ ] T029 [P] [US1] Create Kubernetes namespace manifest in kubernetes/base/namespace.yaml
- [ ] T030 [P] [US1] Create PostgreSQL Deployment and Service in kubernetes/base/postgres.yaml
- [ ] T031 [P] [US1] Create Redis Deployment and Service in kubernetes/base/redis.yaml
- [ ] T032 [P] [US1] Create Kafka/Redpanda Deployment and Service in kubernetes/base/kafka.yaml
- [ ] T033 [P] [US1] Create ConfigMap for application secrets in kubernetes/base/secrets-configmap.yaml

### Service Deployments

- [ ] T034 [P] [US1] Create Task API Deployment with Dapr sidecar injection in kubernetes/services/task-api-deployment.yaml
- [ ] T035 [P] [US1] Create Task API Service and service-to-service communication in kubernetes/services/task-api-service.yaml
- [ ] T036 [P] [US1] Create Frontend Deployment with Node.js runtime in kubernetes/services/frontend-deployment.yaml
- [ ] T037 [P] [US1] Create Frontend Service (LoadBalancer) in kubernetes/services/frontend-service.yaml

### Helm Chart

- [ ] T038 [US1] Create Helm chart directory structure and Chart.yaml in helm/todo-app/Chart.yaml
- [ ] T039 [P] [US1] Create Helm values for Minikube in helm/todo-app/values-minikube.yaml
- [ ] T040 [P] [US1] Create Helm chart templates for all services in helm/todo-app/templates/
- [ ] T041 [US1] Add Dapr component templates to Helm chart in helm/todo-app/templates/dapr-components.yaml

### Quickstart & Setup Scripts

- [ ] T042 [US1] Create Minikube setup script in scripts/setup-minikube.sh
- [ ] T043 [P] [US1] Create Helm install script for Minikube in scripts/deploy-minikube.sh
- [ ] T044 [US1] Create verification script to check pod status in scripts/verify-deployment.sh
- [ ] T045 [P] [US1] Create port-forward helper script in scripts/port-forward.sh

### Integration Test

- [ ] T046 [US1] Create Minikube deployment test (end-to-end) in backend/tests/integration/test_minikube_deployment.py

**Checkpoint**: User Story 1 complete - Minikube deployment works, tasks can be created and events flow to Kafka

---

## Phase 4: User Story 2 - Deploy to Cloud (AKS/GKE/Oracle OKE) (Priority: P1)

**Goal**: DevOps engineers can deploy to managed cloud Kubernetes clusters with auto-scaling, persistent volumes, and cloud-managed databases.

**Independent Test**: `helm install todo-app ./helm/todo-app -f values-aks.yaml` on cloud cluster; all pods reach Running state; frontend URL is accessible from load balancer; smoke tests pass.

### Cloud-Specific Helm Values

- [ ] T047 [P] [US2] Create Helm values for AKS in helm/todo-app/values-aks.yaml
- [ ] T048 [P] [US2] Create Helm values for GKE in helm/todo-app/values-gke.yaml
- [ ] T049 [P] [US2] Create Helm values for Oracle OKE in helm/todo-app/values-oracleoke.yaml
- [ ] T050 [P] [US2] Create Helm values for managed databases (Azure, Google, Oracle) in helm/todo-app/values-managed-db.yaml

### Cloud Deployment Documentation

- [ ] T051 [US2] Create AKS deployment guide in docs/CLOUD_DEPLOYMENT_AKS.md
- [ ] T052 [P] [US2] Create GKE deployment guide in docs/CLOUD_DEPLOYMENT_GKE.md
- [ ] T053 [P] [US2] Create Oracle OKE deployment guide in docs/CLOUD_DEPLOYMENT_OKE.md
- [ ] T054 [US2] Create cloud provider prerequisites checklist in docs/CLOUD_PREREQUISITES.md

### Cloud Ingress & Load Balancing

- [ ] T055 [P] [US2] Create Kubernetes Ingress resource for cloud in kubernetes/services/ingress.yaml
- [ ] T056 [P] [US2] Create Network Policy manifests for cloud security in kubernetes/services/network-policy.yaml
- [ ] T057 [US2] Create certificate provisioning documentation (Let's Encrypt) in docs/CERTIFICATE_SETUP.md

### Smoke Tests

- [ ] T058 [US2] Create smoke test script in scripts/smoke-tests.sh
- [ ] T059 [P] [US2] Create API endpoint validation tests in backend/tests/integration/test_smoke_api.py
- [ ] T060 [P] [US2] Create Dapr connectivity smoke tests in backend/tests/integration/test_dapr_connectivity.py

### CI/CD Pipeline

- [ ] T061 [US2] Create GitHub Actions build workflow in .github/workflows/build.yml
- [ ] T062 [P] [US2] Create GitHub Actions cloud deploy workflow in .github/workflows/deploy-cloud.yml
- [ ] T063 [P] [US2] Create GitHub Actions test workflow in .github/workflows/test.yml

**Checkpoint**: User Story 2 complete - Cloud deployment works, applications accessible via load balancer

---

## Phase 5: User Story 3 - Create Recurring Tasks (Priority: P2)

**Goal**: Users can create recurring tasks; background worker automatically creates next instance based on RRULE schedule.

**Independent Test**: Create task with `recurring_rule: "FREQ=WEEKLY;BYDAY=MO"`; verify task-created event published; worker consumes event, calculates next Monday; verify new task auto-created in database on next occurrence.

### Data Models

- [ ] T064 [P] [US3] Extend Task model with recurring_rule validation in backend/app/models/task.py
- [ ] T065 [P] [US3] Create RecurringTaskSchedule model for tracking next occurrence in backend/app/models/recurring_schedule.py

### API Endpoints

- [ ] T066 [US3] Implement POST /tasks with recurring_rule parameter in backend/app/api/tasks.py
- [ ] T067 [US3] Implement PUT /tasks/{id} to update recurring_rule in backend/app/api/tasks.py
- [ ] T068 [P] [US3] Add recurring_rule field to TaskCreate/TaskUpdate schemas in backend/app/schemas/task.py

### Event Publishing

- [ ] T069 [US3] Implement task-created event publishing in backend/app/services/event_publisher.py
- [ ] T070 [P] [US3] Create event schema for task-created in backend/app/schemas/events.py
- [ ] T071 [P] [US3] Add Dapr Pub/Sub call to publish task-created to task-events topic in backend/app/services/task_service.py

### Recurring Task Worker Service

- [ ] T072 [P] [US3] Create recurring task worker main application in workers/recurring-task-worker/main.py
- [ ] T073 [US3] Implement Dapr Pub/Sub consumer for task-created events in workers/recurring-task-worker/main.py
- [ ] T074 [P] [US3] Create RRULE calculation handler using icalendar library in workers/recurring-task-worker/rrule_handler.py
- [ ] T075 [P] [US3] Implement next recurrence date calculation in workers/recurring-task-worker/rrule_handler.py
- [ ] T076 [US3] Implement auto-creation of next task in database in workers/recurring-task-worker/task_creator.py
- [ ] T077 [P] [US3] Implement error handling and DLQ for failed recurring tasks in workers/recurring-task-worker/main.py

### Kubernetes Deployment (Worker)

- [ ] T078 [P] [US3] Create recurring-task-worker Dockerfile in workers/recurring-task-worker/Dockerfile
- [ ] T079 [US3] Create recurring-task-worker Kubernetes Deployment in kubernetes/services/recurring-worker-deployment.yaml
- [ ] T080 [P] [US3] Add recurring-task-worker to Helm chart in helm/todo-app/templates/recurring-worker.yaml

### Tests

- [ ] T081 [P] [US3] Create unit tests for RRULE calculation in workers/recurring-task-worker/tests/test_rrule_handler.py
- [ ] T082 [US3] Create integration test for recurring task creation in backend/tests/integration/test_recurring_tasks.py

**Checkpoint**: User Story 3 complete - Recurring tasks auto-create on schedule

---

## Phase 6: User Story 4 - Due Dates & Reminders (Priority: P2)

**Goal**: Users set due dates and receive reminders; Dapr Jobs API schedules reminder triggers; notification service sends reminders.

**Independent Test**: Create task with due_date and reminder_settings (lead_time_hours: [24]); verify Dapr Jobs API schedules callback; when reminder time arrives, reminder-triggered event published; notification service processes and stores reminder; user sees notification.

### Data Models

- [ ] T083 [P] [US4] Create Reminder model in backend/app/models/reminder.py
- [ ] T084 [P] [US4] Add index on Reminder.reminder_time for efficient querying in backend/alembic/versions/002_create_reminder_table.py
- [ ] T085 [P] [US4] Create Alembic migration for Reminder table in backend/alembic/versions/002_create_reminder_table.py

### API Endpoints

- [ ] T086 [US4] Implement GET /reminders endpoint in backend/app/api/reminders.py
- [ ] T087 [P] [US4] Implement PATCH /reminders/{id}/dismiss endpoint in backend/app/api/reminders.py
- [ ] T088 [P] [US4] Create reminder schemas in backend/app/schemas/reminder.py

### Reminder Scheduling (Dapr Jobs API)

- [ ] T089 [US4] Implement reminder scheduling logic using Dapr Jobs API in backend/app/services/reminder_scheduler.py
- [ ] T090 [P] [US4] Create HTTP callback endpoint for reminder triggers in backend/app/api/callbacks/reminder_callback.py
- [ ] T091 [P] [US4] Implement reminder-triggered event publishing in backend/app/services/event_publisher.py

### Notification Service

- [ ] T092 [P] [US4] Create notification service main application in notification-service/main.py
- [ ] T093 [US4] Implement Dapr Pub/Sub consumer for reminder-triggered events in notification-service/main.py
- [ ] T094 [P] [US4] Implement reminder status update (pending → delivered) in notification-service/main.py
- [ ] T095 [P] [US4] Create notification-service Dockerfile in notification-service/Dockerfile

### Kubernetes Deployment (Notification Service)

- [ ] T096 [US4] Create notification-service Kubernetes Deployment in kubernetes/services/notification-deployment.yaml
- [ ] T097 [P] [US4] Add notification-service to Helm chart in helm/todo-app/templates/notification-service.yaml

### Tests

- [ ] T098 [P] [US4] Create integration test for reminder scheduling in backend/tests/integration/test_reminders.py
- [ ] T099 [US4] Create integration test for notification delivery in notification-service/tests/test_notification_delivery.py

**Checkpoint**: User Story 4 complete - Reminders scheduled and delivered on time

---

## Phase 7: User Story 5 - Real-Time Sync (Priority: P2)

**Goal**: Changes on one client appear instantly on other clients via WebSocket + Kafka task-updates topic.

**Independent Test**: Open two browser windows; create/update task in window 1; within 500ms, task appears/updates in window 2 without page refresh.

### Frontend WebSocket Client

- [ ] T100 [P] [US5] Create WebSocket client in frontend/app/services/websocketClient.ts
- [ ] T101 [P] [US5] Implement connection management (reconnect, heartbeat) in frontend/app/services/websocketClient.ts
- [ ] T102 [P] [US5] Create task update subscriber in frontend/app/services/websocketClient.ts
- [ ] T103 [US5] Implement UI update handlers for real-time changes in frontend/app/components/TaskList.tsx

### Backend WebSocket Service

- [ ] T104 [P] [US5] Implement WebSocket endpoint in FastAPI in backend/app/api/websocket.py
- [ ] T105 [US5] Create WebSocket connection manager in backend/app/services/websocket_manager.py
- [ ] T106 [P] [US5] Implement client subscription to task-updates Kafka topic in backend/app/services/websocket_manager.py
- [ ] T107 [P] [US5] Implement broadcast to all connected clients in backend/app/services/websocket_manager.py

### Event Publishing

- [ ] T108 [P] [US5] Publish task-updated events to task-updates topic in backend/app/services/event_publisher.py
- [ ] T109 [P] [US5] Publish task-completed events to task-updates topic in backend/app/services/event_publisher.py

### Conflict Resolution

- [ ] T110 [P] [US5] Implement last-write-wins conflict detection in backend/app/services/task_service.py
- [ ] T111 [US5] Implement optimistic locking with version field in backend/app/models/task.py
- [ ] T112 [P] [US5] Create conflict resolution UI in frontend/app/components/ConflictResolver.tsx

### Tests

- [ ] T113 [US5] Create integration test for WebSocket real-time sync in backend/tests/integration/test_websocket_sync.py
- [ ] T114 [P] [US5] Create multi-client synchronization test in backend/tests/integration/test_multi_client_sync.py

**Checkpoint**: User Story 5 complete - Real-time sync works across devices

---

## Phase 8: User Story 6 - Search & Filter (Priority: P3)

**Goal**: Users filter tasks by priority, due date, tags; search by keywords; results appear instantly.

**Independent Test**: Create tasks with different priorities/due dates/tags; filter by priority "High"; verify only high-priority tasks displayed; search for keyword; verify matching tasks appear.

### API Query Parameters

- [ ] T115 [P] [US6] Add filter_priority query parameter to GET /tasks in backend/app/api/tasks.py
- [ ] T116 [P] [US6] Add filter_due_date_start, filter_due_date_end parameters in backend/app/api/tasks.py
- [ ] T117 [P] [US6] Add filter_tags parameter (comma-separated) in backend/app/api/tasks.py
- [ ] T118 [P] [US6] Add filter_status parameter in backend/app/api/tasks.py
- [ ] T119 [P] [US6] Add search (keyword) parameter for title/description matching in backend/app/api/tasks.py
- [ ] T120 [P] [US6] Add sort_by parameter (title, due_date, priority, created_at) in backend/app/api/tasks.py
- [ ] T121 [P] [US6] Add sort_order parameter (asc, desc) in backend/app/api/tasks.py
- [ ] T122 [US6] Add limit (default 20, max 100) and offset pagination parameters in backend/app/api/tasks.py

### Database Query Implementation

- [ ] T123 [US6] Implement dynamic query building based on filters in backend/app/services/task_service.py
- [ ] T124 [P] [US6] Implement full-text search on title/description in backend/app/services/task_service.py
- [ ] T125 [P] [US6] Implement pagination logic in backend/app/services/task_service.py

### Frontend UI

- [ ] T126 [P] [US6] Create filter UI component in frontend/app/components/TaskFilter.tsx
- [ ] T127 [P] [US6] Create search bar component in frontend/app/components/SearchBar.tsx
- [ ] T128 [P] [US6] Create sort dropdown component in frontend/app/components/SortDropdown.tsx
- [ ] T129 [US6] Integrate filters into TaskList component in frontend/app/components/TaskList.tsx

### Tests

- [ ] T130 [P] [US6] Create API filter tests in backend/tests/integration/test_task_filtering.py
- [ ] T131 [US6] Create search functionality tests in backend/tests/integration/test_task_search.py

**Checkpoint**: User Story 6 complete - Search and filtering works

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories, documentation, security, performance

### Documentation

- [ ] T132 Create comprehensive README.md with architecture overview in README.md
- [ ] T133 [P] Create architecture documentation in docs/ARCHITECTURE.md
- [ ] T134 [P] Create event schema documentation in docs/EVENT_SCHEMAS.md
- [ ] T135 [P] Create Dapr configuration guide in docs/DAPR_CONFIGURATION.md
- [ ] T136 [P] Create troubleshooting guide in docs/TROUBLESHOOTING.md

### Logging & Observability

- [ ] T137 [P] Add structured logging to all services in backend/app/utils/logging.py
- [ ] T138 [P] Add request/response logging middleware in backend/app/middleware/logging.py
- [ ] T139 Implement log aggregation script in scripts/collect-logs.sh

### Security

- [ ] T140 [P] Implement secrets scanning in GitHub Actions in .github/workflows/security.yml
- [ ] T141 [P] Create secrets rotation documentation in docs/SECRETS_MANAGEMENT.md
- [ ] T142 Implement CORS configuration for cloud environments in backend/app/main.py

### Performance

- [ ] T143 [P] Implement caching for frequently accessed tasks in backend/app/services/cache.py
- [ ] T144 [P] Add database connection pooling configuration in backend/app/db/database.py
- [ ] T145 Implement query performance monitoring in backend/tests/performance/

### Final Validation

- [ ] T146 Run complete Minikube deployment test in scripts/final-validation.sh
- [ ] T147 [P] Run cloud deployment smoke tests in scripts/final-cloud-validation.sh
- [ ] T148 Update quickstart.md with final verification steps in docs/quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup (T001-T008) - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational (T009-T028)
- **User Story 2 (Phase 4)**: Depends on Foundational + US1 (can start after Foundational if separate team)
- **User Story 3 (Phase 5)**: Depends on Foundational only - can run parallel with US1/US2
- **User Story 4 (Phase 6)**: Depends on Foundational only - can run parallel with US3/US1/US2
- **User Story 5 (Phase 7)**: Depends on Foundational only - can run parallel with others
- **User Story 6 (Phase 8)**: Depends on Foundational only - can run parallel with others
- **Polish (Phase 9)**: Depends on all desired stories being complete

### Within-Story Dependencies

**US1 (Minikube)**:
- Kubernetes manifests (T029-T037) before Helm chart (T038-T041)
- Helm chart ready before quickstart scripts (T042-T045)

**US2 (Cloud)**:
- Helm chart (T038-T041) before cloud-specific values (T047-T050)
- Values before deployment guides (T051-T054)

**US3 (Recurring)**:
- Models (T064-T065) before API endpoints (T066-T068)
- Event publishing (T069-T071) before worker (T072-T077)
- Worker before K8s deployment (T078-T080)

**US4 (Reminders)**:
- Models (T083-T085) before API endpoints (T086-T088)
- Scheduling logic (T089-T091) before notification service (T092-T095)

**US5 (Sync)**:
- Backend WebSocket (T104-T107) before frontend client (T100-T103)
- Event publishing (T108-T109) before conflict resolution (T110-T112)

**US6 (Search)**:
- API endpoints (T115-T122) before query implementation (T123-T125)
- Query implementation before frontend UI (T126-T129)

### Parallel Opportunities

**Phase 1 (Setup)**: All [P] tasks (T002-T008) can run in parallel
**Phase 2 (Foundational)**:
- Database tasks (T009-T016) can run after T009
- Dapr tasks (T017-T019) can run in parallel
- API tasks (T020-T023) can run in parallel after T020
- Frontend tasks (T024-T026) can run in parallel
- Docs (T027-T028) can run anytime

**Phase 3 (US1)**:
- K8s manifests (T029-T033) can run in parallel
- Service deployments (T034-T037) can run in parallel
- Helm chart (T038-T041) can start after Helm values setup
- Scripts (T042-T045) can run in parallel

**Phase 4 (US2)**:
- Helm values (T047-T050) can run in parallel
- Deployment guides (T051-T054) can run in parallel
- Ingress & security (T055-T057) can run in parallel after cloud values
- Smoke tests (T058-T060) can run in parallel
- CI/CD pipelines (T061-T063) can run in parallel

**Phase 5-8**: All story phases can run in parallel after Foundational completion:
- Developer A: US3 (Recurring)
- Developer B: US4 (Reminders)
- Developer C: US5 (Sync)
- Developer D: US6 (Search)

**Phase 9 (Polish)**: Documentation tasks can run in parallel; security/perf tasks after main stories

---

## Parallel Example: User Story 1

All K8s manifests can be created in parallel:

```bash
Task: "Create PostgreSQL Deployment in kubernetes/base/postgres.yaml" [T030]
Task: "Create Redis Deployment in kubernetes/base/redis.yaml" [T031]
Task: "Create Kafka Deployment in kubernetes/base/kafka.yaml" [T032]
Task: "Create ConfigMap for secrets in kubernetes/base/secrets-configmap.yaml" [T033]

# Once base manifests done, service deployments in parallel:
Task: "Create Task API Deployment in kubernetes/services/task-api-deployment.yaml" [T034]
Task: "Create Frontend Deployment in kubernetes/services/frontend-deployment.yaml" [T036]
```

---

## Parallel Example: User Story 3 (Recurring Tasks)

Once Foundational complete, recurring tasks can run independently:

```bash
# Models in parallel:
Task: "Extend Task model with recurring_rule in backend/app/models/task.py" [T064]
Task: "Create RecurringTaskSchedule model in backend/app/models/recurring_schedule.py" [T065]

# API & event publishing in parallel (after models):
Task: "Implement POST /tasks with recurring_rule in backend/app/api/tasks.py" [T066]
Task: "Implement event publishing in backend/app/services/event_publisher.py" [T070]

# Worker service in parallel (after event publishing):
Task: "Create recurring worker main in workers/recurring-task-worker/main.py" [T072]
Task: "Create RRULE handler in workers/recurring-task-worker/rrule_handler.py" [T074]
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

**Deployment**: Deliver just Minikube deployment capability (US1)

1. Complete Phase 1: Setup (T001-T008)
2. Complete Phase 2: Foundational (T009-T028) ← CRITICAL GATE
3. Complete Phase 3: User Story 1 (T029-T046)
4. **STOP and VALIDATE**:
   - Run `scripts/setup-minikube.sh`
   - Deploy with `scripts/deploy-minikube.sh`
   - Verify with `scripts/verify-deployment.sh`
   - Access frontend at localhost:3000
   - Create a task and verify event in Kafka
5. **Deploy to staging/demo environment**

### Incremental Delivery (Add Stories Progressively)

```
Week 1: Setup + Foundational + US1 (Minikube)  → MVP with local dev environment
Week 2: US2 (Cloud deployment)                  → Production-ready cloud deployment
Week 3: US3 (Recurring) + US4 (Reminders)       → Advanced features
Week 4: US5 (Sync) + US6 (Search)               → UX polish
Week 5: Polish + optimization                   → Production-hardened
```

### Parallel Team Strategy (4 Developers)

```
Team Lead: Oversees Foundational tasks, gates completion
Developer A: US1 (Minikube) + US2 (Cloud) [weeks 1-2]
Developer B: US3 (Recurring) [week 3]
Developer C: US4 (Reminders) [week 3]
Developer D: US5 (Sync) + US6 (Search) [week 4]
```

---

## Notes

- **[P] markers**: Tasks can run in parallel (different files, no dependencies)
- **[Story] labels**: Maps tasks to specific user story for traceability
- **File paths**: All relative to repository root
- **Stop at checkpoints**: Verify each story independently before moving forward
- **Commit frequency**: After each task or logical group (e.g., all K8s manifests)
- **Tests optional**: Only included if requested; implement core functionality first
- **Avoid**:
  - Same file being edited by multiple tasks simultaneously
  - Skipping Foundational phase (blocks all user stories)
  - Merging stories' work before each is independently tested

---

## Task Status Tracking

Use this template to track progress:

```
Phase 1: Setup                        [████░░░░░░░░░░░░░░░░░░░░░] 5/8 tasks
Phase 2: Foundational                 [░░░░░░░░░░░░░░░░░░░░░░░░░░░] 0/20 tasks
Phase 3: US1 Minikube                 [░░░░░░░░░░░░░░░░░░░░░░░░░░░] 0/18 tasks
Phase 4: US2 Cloud                    [░░░░░░░░░░░░░░░░░░░░░░░░░░░] 0/16 tasks
Phase 5: US3 Recurring                [░░░░░░░░░░░░░░░░░░░░░░░░░░░] 0/12 tasks
Phase 6: US4 Reminders                [░░░░░░░░░░░░░░░░░░░░░░░░░░░] 0/10 tasks
Phase 7: US5 Sync                     [░░░░░░░░░░░░░░░░░░░░░░░░░░░] 0/12 tasks
Phase 8: US6 Search                   [░░░░░░░░░░░░░░░░░░░░░░░░░░░] 0/10 tasks
Phase 9: Polish                       [░░░░░░░░░░░░░░░░░░░░░░░░░░░] 0/8 tasks

Overall:                              [████░░░░░░░░░░░░░░░░░░░░░░░] 5/104 tasks (4.8%)
```
