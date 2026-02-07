# Implementation Plan: Phase V - Advanced Cloud Deployment

**Branch**: `001-phase-v-deployment` | **Date**: 2026-02-03 | **Spec**: [specs/001-phase-v-deployment/spec.md](spec.md)
**Input**: Feature specification from `/specs/001-phase-v-deployment/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Phase V transforms the Todo application into a production-grade, event-driven, cloud-native system. The primary requirement is to deploy the entire stack (frontend, backend APIs, Kafka, Dapr sidecars, PostgreSQL, Redis) on Minikube locally and then to managed Kubernetes clusters (AKS, GKE, Oracle OKE) in the cloud. Secondary requirements add advanced features: recurring tasks via event-driven rescheduling, due dates with reminder scheduling via Dapr Jobs API, and real-time synchronization across multiple clients via WebSocket + Kafka.

Technical approach: Infrastructure-as-Code via Helm charts and Kubernetes manifests; event-driven architecture using Kafka topics abstracted through Dapr Pub/Sub; microservices for recurring task worker and notification handler; GitHub Actions CI/CD for automated image builds and cloud deployments.

## Technical Context

**Language/Version**: Python 3.11 (backend), TypeScript/Next.js (frontend)
**Primary Dependencies**: FastAPI (API), SQLModel (ORM), Dapr SDK, Kubernetes client, Helm, pydantic-rrule (recurrence rules)
**Storage**: PostgreSQL 14+ (persistent data), Redis 6+ (Dapr State Store backend), Kafka 3.x via Redpanda (event streaming)
**Testing**: pytest (backend integration tests), Jest/Vitest (frontend), kubectl validation (K8s manifests)
**Target Platform**: Kubernetes (Minikube local, AKS/GKE/Oracle OKE cloud), Docker containers
**Project Type**: Distributed system (monorepo: frontend + backend + infrastructure)
**Performance Goals**: <500ms WebSocket updates, <100ms event publish latency, <5s worker processing, support 100 concurrent users
**Constraints**: No direct Kafka clients (Dapr-only), no cron polling (Jobs API only), stateless services, secrets via K8s/Dapr
**Scale/Scope**: Multi-tenant ready, 10k-50k tasks per user, 3-5 microservices, Helm + GitHub Actions

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Mandatory Principles from Phase V Constitution

- ✅ **Event-Driven Architecture (EDA)**: Plan includes Kafka topics (task-events, reminders, task-updates) with Dapr Pub/Sub abstraction
- ✅ **Infrastructure Abstraction (Dapr)**: All services configured with Dapr sidecars; Pub/Sub, State, Secrets, Jobs API required
- ✅ **Cloud-Native First**: Kubernetes orchestration (Minikube + AKS/GKE/OKE); stateless services; horizontal scaling support
- ✅ **AI-Native Operations**: kubectl-ai/kagent for IaC; Helm for declarative deployment; no imperative scripts
- ✅ **No Direct External Dependencies**: All service calls via Dapr at localhost:3500; no direct Kafka client libraries
- ✅ **Stateless Services**: Task API and Notification Service store state in PostgreSQL (domain) or Dapr State Store (session)
- ✅ **Security-First**: Secrets injected via Kubernetes Secrets/Dapr Secret Store; no hardcoded credentials

### Gate Status

**PASS**: All constitution principles are respected in the plan. No violations detected.

## Project Structure

### Documentation (this feature)

```text
specs/001-phase-v-deployment/
├── plan.md                    # This file
├── research.md                # Phase 0: Technology choices, event schemas, best practices
├── data-model.md              # Phase 1: Entity definitions, relationships, validations
├── quickstart.md              # Phase 1: Local dev setup, Minikube deployment
├── contracts/                 # Phase 1: API schemas (OpenAPI for REST)
│   ├── task-api.openapi.yaml
│   ├── notification-api.openapi.yaml
│   └── event-schemas.json
└── checklists/
    └── requirements.md        # Quality validation (created by /sp.specify)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app with Dapr integration
│   ├── models/
│   │   ├── task.py             # SQLModel Task with new fields (due_date, priority, tags, recurring_rule)
│   │   ├── reminder.py         # Reminder entity
│   │   └── event.py            # Event schema for Kafka
│   ├── api/
│   │   ├── tasks.py            # Task CRUD with new query params (filter, search, sort)
│   │   ├── reminders.py        # Reminder endpoints
│   │   └── health.py           # Health check for Dapr
│   ├── services/
│   │   ├── task_service.py     # Business logic: create, update, complete
│   │   ├── dapr_client.py      # Dapr HTTP client (Pub/Sub, State, Secrets)
│   │   └── event_publisher.py  # Publish task-created, task-updated, task-completed
│   └── db/
│       ├── database.py         # SQLAlchemy session, connection pooling
│       └── migrations/         # Alembic migrations for new fields
├── tests/
│   ├── unit/
│   │   ├── test_task_service.py
│   │   └── test_event_publisher.py
│   ├── integration/
│   │   ├── test_dapr_pubsub.py
│   │   └── test_api_endpoints.py
│   └── contract/
│       └── test_event_schemas.py
├── Dockerfile
├── requirements.txt
└── alembic.ini

frontend/
├── app/
│   ├── layout.tsx
│   ├── page.tsx
│   ├── components/
│   │   ├── TaskForm.tsx          # Create task with due_date, priority, tags
│   │   ├── TaskList.tsx          # Display, filter, sort, search
│   │   └── WebSocketSync.tsx     # Real-time updates via Kafka task-updates
│   └── services/
│       ├── taskApi.ts            # REST client with new query params
│       └── websocketClient.ts    # WebSocket connection for real-time sync
├── Dockerfile
├── package.json
└── tests/

workers/
└── recurring-task-worker/
    ├── main.py                   # Consume task-created events, detect recurring_rule, auto-create next task
    ├── rrule_handler.py          # Calculate next recurrence date using rrule
    ├── Dockerfile
    └── tests/
        └── test_recurring_logic.py

notification-service/
├── main.py                        # Consume reminder-triggered events
├── Dockerfile
└── tests/

kubernetes/
├── base/                          # Core K8s manifests
│   ├── namespace.yaml
│   ├── postgres.yaml             # PostgreSQL Deployment + Service
│   ├── redis.yaml                # Redis Deployment + Service
│   └── kafka.yaml                # Redpanda or Kafka Deployment
├── dapr/                          # Dapr component configurations
│   ├── pubsub-kafka.yaml         # Dapr Pub/Sub component (tasks-pubsub)
│   ├── statestore-redis.yaml     # Dapr State Store (Redis backend)
│   └── secrets-k8s.yaml          # Dapr Secret Store (K8s Secrets)
└── services/                      # Service deployments
    ├── task-api-deployment.yaml
    ├── notification-deployment.yaml
    ├── recurring-worker-deployment.yaml
    └── frontend-deployment.yaml

helm/
├── todo-app/                      # Umbrella chart
│   ├── Chart.yaml
│   ├── values.yaml
│   └── templates/
│       ├── frontend.yaml
│       ├── backend.yaml
│       ├── workers.yaml
│       ├── postgres.yaml
│       ├── redis.yaml
│       ├── kafka.yaml
│       └── dapr-components.yaml
└── README.md                      # Helm deployment instructions

.github/
└── workflows/
    ├── build.yml                  # Build Docker images on push
    ├── deploy.yml                 # Deploy to cloud on merge to main
    └── smoke-tests.yml            # Post-deployment validation

docs/
├── MINIKUBE_SETUP.md             # Local development quickstart
├── CLOUD_DEPLOYMENT.md           # AKS/GKE/Oracle OKE setup
├── EVENT_SCHEMAS.md              # Kafka event formats
└── DAPR_COMPONENTS.md            # Dapr configuration guide
```

**Structure Decision**:
- **Option 2 (Web Application)** selected: separate frontend (Next.js) and backend (FastAPI) with worker services
- **Infrastructure as separate directory**: kubernetes/ and helm/ for declarative K8s/Dapr configs
- **Worker services separate**: recurring-task-worker and notification-service as independent microservices
- **Rationale**: Enables independent scaling of frontend, backend, and workers; clear separation of concerns; Helm charts for reusability across Minikube and cloud clusters

## Complexity Tracking

| Decision | Why Needed | Rationale |
|----------|-----------|-----------|
| Multi-service architecture (3+ services) | Event-driven decoupling required; recurring tasks + notifications + real-time sync need independent consumers | Monolithic API insufficient; background workers must be separate from request-path API |
| Kubernetes orchestration | Production-grade cloud deployment, horizontal scaling, Dapr sidecar injection | Docker-only insufficient; K8s provides pod lifecycle, secrets management, multi-replica deployment |
| Helm umbrella chart | Single command to deploy entire stack (frontend, backend, workers, data stores, Kafka, Dapr) | Manual kubectl apply brittle and hard to version; Helm enables reproducible, templated deployments |
| Dapr abstraction layer | Constitution mandates infrastructure agnosticism; enables swapping Kafka for Pulsar, Redis for Cosmos DB | Direct Kafka clients couple code to infrastructure; Dapr enables portability and testability |

## Phase 0: Research & Clarifications

*Status: COMPLETE*

### Research Findings

#### Event Schemas (Kafka Topic Designs)

**Task Events Topic** (`task-events`):
```json
{
  "event_id": "uuid",
  "event_type": "task-created | task-updated | task-completed",
  "timestamp": "2026-02-03T10:30:00Z",
  "version": "1.0",
  "task_id": "uuid",
  "user_id": "uuid",
  "source_service": "task-api",
  "payload": {
    "title": "string",
    "description": "string",
    "status": "pending | completed",
    "due_date": "2026-02-10T17:00:00Z or null",
    "priority": "High | Medium | Low",
    "tags": ["work", "urgent"],
    "recurring_rule": "FREQ=WEEKLY;BYDAY=MO or null",
    "reminder_settings": { "lead_time_hours": [24, 168] }
  }
}
```

**Reminders Topic** (`reminders`):
```json
{
  "event_id": "uuid",
  "event_type": "reminder-scheduled | reminder-triggered",
  "timestamp": "2026-02-03T10:30:00Z",
  "version": "1.0",
  "task_id": "uuid",
  "user_id": "uuid",
  "reminder_id": "uuid",
  "scheduled_for": "2026-02-09T17:00:00Z",
  "lead_time_hours": 24
}
```

**Task Updates Topic** (`task-updates`):
- Same schema as task-events, published for WebSocket broadcast (real-time sync)
- Used exclusively for client synchronization across devices

#### Dapr Component Configuration

**Pub/Sub Component** (task-pubsub):
- Name: task-pubsub
- Type: pubsub.apache.kafka
- Metadata:
  - brokers: kafka:9092 (or Redpanda Cloud URL)
  - consumerGroup: task-service
  - version: 3.x

**State Store Component** (statestore):
- Name: statestore
- Type: state.redis
- Metadata:
  - redisHost: redis:6379
  - redisPassword: (from K8s Secret)
  - logLevel: info

**Secrets Component** (kubernetes):
- Name: kubernetes
- Type: secretstores.kubernetes
- Used for: DB_URL, API_KEYS, JWT_SECRET

**Jobs Component** (reminder-jobs):
- Type: output.binding.cron (or builtin.binding.jobs)
- Used by: reminder service to schedule HTTP callbacks to reminder handler

#### Technology Choices

- **RRULE Library**: `icalendar` + `rrule` (Python) for recurrence calculations
- **Dapr SDK**: `dapr-python` for Python, built on HTTP/gRPC
- **Event Serialization**: JSON with versioning field for schema evolution
- **Kafka Topic Retention**: 30 days (log.retention.ms)
- **Container Registry**: Docker Hub (can be Azure ACR, Google GCR, Oracle OCIR)

---

## Phase 1: Design & Contracts

*Status: IN PROGRESS*

### Data Model (data-model.md)

#### Task Entity
```
Task:
  id: UUID (primary key)
  user_id: UUID (foreign key → User)
  title: str (required, max 255)
  description: str (optional)
  status: Enum(pending, completed) default=pending
  due_date: DateTime (optional, nullable)
  priority: Enum(High, Medium, Low) default=Medium
  tags: List[str] (JSON array, searchable)
  recurring_rule: str (RRULE format, optional, nullable)
  reminder_settings: JSON { lead_time_hours: [int], ... }
  created_at: DateTime (auto-generated)
  updated_at: DateTime (auto-updated)
  completed_at: DateTime (optional, set when status→completed)
  
Validations:
  - title length: 1–255 characters
  - due_date must be future date (if set)
  - recurring_rule must be valid RFC 5545 RRULE
  - reminder_settings.lead_time_hours: each must be 0–720 hours (30 days)
```

#### Reminder Entity
```
Reminder:
  id: UUID (primary key)
  task_id: UUID (foreign key → Task)
  user_id: UUID (foreign key → User)
  reminder_time: DateTime (when reminder should trigger)
  lead_time_hours: int (how many hours before due_date)
  status: Enum(pending, delivered, dismissed) default=pending
  delivered_at: DateTime (optional, set when status→delivered)
  created_at: DateTime (auto-generated)
  
Validations:
  - reminder_time must be before task due_date
  - lead_time_hours must be 0–720
```

#### Event Entity (for audit trail, optional persistent storage)
```
Event:
  id: UUID (primary key)
  event_id: str (UUID from Kafka, unique)
  event_type: str (task-created, task-updated, etc.)
  task_id: UUID
  user_id: UUID
  payload: JSON (full event data)
  timestamp: DateTime
  source_service: str (task-api, recurring-worker, etc.)
  created_at: DateTime (when stored locally)
  
Purpose: Optional event log for debugging, replay, and compliance auditing
```

#### Database Migrations

Migration 1: Add new columns to Task table
```sql
ALTER TABLE task ADD COLUMN due_date TIMESTAMP NULL;
ALTER TABLE task ADD COLUMN priority VARCHAR(10) DEFAULT 'Medium';
ALTER TABLE task ADD COLUMN tags JSON DEFAULT '[]';
ALTER TABLE task ADD COLUMN recurring_rule VARCHAR(255) NULL;
ALTER TABLE task ADD COLUMN reminder_settings JSON DEFAULT '{}';
ALTER TABLE task ADD COLUMN completed_at TIMESTAMP NULL;

CREATE INDEX idx_task_due_date ON task(due_date);
CREATE INDEX idx_task_priority ON task(priority);
CREATE INDEX idx_task_tags ON task USING GIN(tags);
```

Migration 2: Create Reminder table
```sql
CREATE TABLE reminder (
  id UUID PRIMARY KEY,
  task_id UUID NOT NULL REFERENCES task(id),
  user_id UUID NOT NULL,
  reminder_time TIMESTAMP NOT NULL,
  lead_time_hours INTEGER NOT NULL,
  status VARCHAR(20) DEFAULT 'pending',
  delivered_at TIMESTAMP NULL,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_reminder_task_id ON reminder(task_id);
CREATE INDEX idx_reminder_user_id ON reminder(user_id);
CREATE INDEX idx_reminder_time ON reminder(reminder_time);
```

### API Contracts (contracts/task-api.openapi.yaml)

#### REST Endpoints

**Create Task**
- POST /tasks
- Request body: { title, description, due_date?, priority?, tags?, recurring_rule?, reminder_settings? }
- Response: 201 { task_id, created_at, ... }
- Dapr calls: `POST localhost:3500/v1.0/publish/task-pubsub/task-events` (publish task-created event)

**List Tasks** (with filtering, sorting, pagination)
- GET /tasks?filter_priority=High&filter_due_date_start=2026-02-03&filter_due_date_end=2026-02-10&filter_tags=work&search=meeting&sort_by=due_date&sort_order=asc&limit=20&offset=0
- Response: 200 { items: [Task, ...], total_count, page, limit, offset }
- Database query: SELECT * FROM task WHERE user_id=? AND (filters) AND (search matches title/description) ORDER BY ? LIMIT ? OFFSET ?

**Get Task**
- GET /tasks/{task_id}
- Response: 200 { task_id, title, due_date, priority, tags, recurring_rule, reminder_settings, ... }

**Update Task**
- PUT /tasks/{task_id}
- Request body: { title?, description?, due_date?, priority?, tags?, recurring_rule?, reminder_settings? }
- Response: 200 { task }
- Dapr calls: `POST localhost:3500/v1.0/publish/task-pubsub/task-events` (publish task-updated event)

**Complete Task**
- PATCH /tasks/{task_id}/complete
- Response: 200 { task, completed_at }
- Dapr calls: `POST localhost:3500/v1.0/publish/task-pubsub/task-events` (publish task-completed event)

**Delete Task**
- DELETE /tasks/{task_id}
- Response: 204 No Content
- Dapr calls: `POST localhost:3500/v1.0/publish/task-pubsub/task-events` (publish task-deleted event)

### Quickstart Guide (quickstart.md)

#### Local Development (Minikube)

1. **Install prerequisites**
   ```bash
   brew install minikube kubectl helm dapr
   ```

2. **Start Minikube**
   ```bash
   minikube start --memory 4096 --cpus 2
   minikube addons enable ingress
   ```

3. **Install Dapr**
   ```bash
   dapr init -k
   kubectl wait --for=condition=ready pod -l app=dapr-operator -n dapr-system --timeout=300s
   ```

4. **Install Kafka (Redpanda)**
   ```bash
   helm repo add redpanda https://charts.redpanda.com
   helm install redpanda redpanda/redpanda -n kafka --create-namespace
   ```

5. **Deploy application stack via Helm**
   ```bash
   helm install todo-app ./helm/todo-app --values ./helm/todo-app/values-minikube.yaml
   ```

6. **Wait for all pods**
   ```bash
   kubectl get pods --watch
   ```

7. **Access frontend**
   ```bash
   kubectl port-forward svc/todo-app-frontend 3000:3000
   # Open http://localhost:3000
   ```

#### Cloud Deployment (AKS)

1. **Provision AKS cluster**
   ```bash
   az aks create --resource-group myResourceGroup --name myCluster --node-count 3 --vm-set-type VirtualMachineScaleSets
   ```

2. **Get credentials**
   ```bash
   az aks get-credentials --resource-group myResourceGroup --name myCluster
   ```

3. **Install Dapr**
   ```bash
   dapr init -k
   ```

4. **Deploy Kafka (Redpanda Cloud or Strimzi)**
   ```bash
   # Option A: Managed Redpanda Cloud (configure endpoint in values.yaml)
   # Option B: Strimzi self-hosted
   helm repo add strimzi https://strimzi.io/charts
   helm install kafka strimzi/strimzi-kafka-operator -n kafka
   ```

5. **Deploy application**
   ```bash
   helm install todo-app ./helm/todo-app --values ./helm/todo-app/values-aks.yaml
   ```

6. **Get load balancer IP**
   ```bash
   kubectl get svc todo-app-frontend
   # Access via public IP
   ```

---

## Phase 2: Implementation Strategy

*Status: DEFERRED TO /sp.tasks*

### Task Breakdown (will be generated by /sp.tasks)

Phase 2 will create `tasks.md` with prioritized, sequenced tasks:

1. **Infrastructure Setup Tasks**
   - Create Dockerfile for backend, frontend, recurring-worker, notification-service
   - Create Kubernetes manifests for deployments, services, config maps
   - Create Dapr component configurations (pubsub, statestore, secrets)
   - Create Helm charts for all services

2. **Database Tasks**
   - Create Alembic migration for Task table (due_date, priority, tags, recurring_rule, reminder_settings)
   - Create Alembic migration for Reminder table
   - Create SQLModel entities with validators

3. **Backend API Tasks**
   - Implement Task model with new fields
   - Implement GET /tasks with filter/search/sort query parameters
   - Implement POST /tasks with new fields
   - Implement PATCH /tasks/{id}/complete

4. **Event Publishing Tasks**
   - Implement Dapr HTTP client for Pub/Sub
   - Publish task-created, task-updated, task-completed events to task-events topic
   - Publish task-updated events to task-updates topic for WebSocket

5. **Recurring Task Worker Tasks**
   - Implement Dapr Pub/Sub subscriber for task-created events
   - Implement RRULE calculation for next recurrence
   - Implement auto-creation of next recurring task
   - Publish recurring-task-scheduled event

6. **Reminder Service Tasks**
   - Implement Dapr Jobs API for scheduling reminders
   - Implement reminder trigger handler
   - Publish reminder-triggered events
   - Implement reminder status persistence

7. **Frontend Tasks**
   - Add TaskForm component with due_date, priority, tags, recurring_rule inputs
   - Add TaskList with filter, search, sort UI
   - Implement WebSocket client for real-time sync
   - Subscribe to task-updates Kafka topic (via backend WebSocket endpoint)

8. **CI/CD Tasks**
   - Create GitHub Actions workflow for building Docker images
   - Create GitHub Actions workflow for deploying to cloud via Helm
   - Implement smoke tests for post-deployment validation

9. **Testing Tasks**
   - Integration tests for Dapr Pub/Sub
   - Unit tests for recurring task logic (RRULE)
   - Contract tests for event schemas
   - E2E tests for Minikube deployment

10. **Documentation Tasks**
    - Create MINIKUBE_SETUP.md with step-by-step guide
    - Create CLOUD_DEPLOYMENT.md for AKS/GKE/OKE
    - Create EVENT_SCHEMAS.md with JSON examples
    - Create DAPR_COMPONENTS.md with configuration guide

---

## Design Decisions & Rationale

| Decision | Rationale | Trade-offs |
|----------|-----------|-----------|
| Dapr Pub/Sub over direct Kafka | Constitution mandates; enables infrastructure swapping | Small overhead of HTTP calls to sidecar vs. direct client |
| Helm umbrella chart over individual manifests | Single deployment command, versioning, reusability | Added complexity of Helm templating |
| Recurring tasks as separate worker service | Independent scaling, decouples from request path | Additional service to monitor and maintain |
| WebSocket for real-time sync vs. polling | Reduces latency, saves bandwidth | Requires WebSocket infrastructure, connection management |
| PostgreSQL + Redis + Kafka | Industry-standard, battle-tested, multi-cloud | Adds operational complexity (3 stateful services) |
| Event retention 30 days | Enough for replay, debugging, and compliance | Kafka storage cost; can be reduced to 7 days if needed |

---

## Risk Analysis

| Risk | Impact | Mitigation |
|------|--------|-----------|
| Dapr sidecars fail to inject in Kubernetes | Services can't communicate with Dapr, events not published | Test sidecar injection in Minikube first; validate K8s RBAC |
| Kafka unavailable | Event publishing fails, recurring tasks don't trigger | Implement event buffering in DLQ; circuit breaker pattern |
| Database migration fails | Downtime, data inconsistency | Test migrations on staging cluster first; rollback plan |
| WebSocket connection drops | Clients miss real-time updates | Implement reconnection logic with exponential backoff |
| Secrets exposed in logs | Security breach | Scan logs in CI/CD; mask sensitive data; use K8s Secrets only |

---

## Deliverables

- ✅ data-model.md: Entity definitions, relationships, validations
- ✅ contracts/: OpenAPI schemas for REST endpoints
- ✅ quickstart.md: Local (Minikube) and cloud (AKS) deployment guides
- ⏳ tasks.md: Generated by /sp.tasks (Phase 2)
- ⏳ research.md: (Phase 0 complete; findings embedded above)

---

**Next Step**: Run `/sp.tasks` to generate implementation tasks.md with detailed, sequenced work items.
