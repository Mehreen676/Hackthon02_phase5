# Feature Specification: Phase V - Advanced Cloud Deployment

**Feature Branch**: `001-phase-v-deployment`
**Created**: 2026-02-03
**Status**: Draft
**Input**: Phase V Advanced Cloud Deployment with Dapr, Kubernetes, and Event-Driven Architecture

## User Scenarios & Testing *(mandatory)*

<!--
  IMPORTANT: User stories should be PRIORITIZED as user journeys ordered by importance.
  Each user story/journey must be INDEPENDENTLY TESTABLE - meaning if you implement just ONE of them,
  you should still have a viable MVP (Minimum Viable Product) that delivers value.
  
  Assign priorities (P1, P2, P3, etc.) to each story, where P1 is the most critical.
  Think of each story as a standalone slice of functionality that can be:
  - Developed independently
  - Tested independently
  - Deployed independently
  - Demonstrated to users independently
-->

### User Story 1 - Deploy Todo Application to Minikube Locally (Priority: P1)

As a developer, I want to deploy the entire Todo application stack (frontend, APIs, Kafka, Dapr) on Minikube so that I can test the event-driven architecture locally before pushing to cloud.

**Why this priority**: P1 is critical because developers need a working local environment to iterate on features, test Dapr components, and validate Kafka topics before cloud deployment. This is the foundation for all Phase V development.

**Independent Test**: Developers can run `kubectl apply -f k8s-manifest.yaml` on Minikube, verify all pods are running (`kubectl get pods`), and access the frontend via `localhost:3000`. The feature is fully tested by confirming inter-service communication works via Dapr Service Invocation and events flow through Kafka topics.

**Acceptance Scenarios**:

1. **Given** Minikube cluster is running with 4GB RAM and Dapr installed, **When** developer applies Kubernetes manifests, **Then** all services (frontend, backend API, notification service, PostgreSQL, Redis, Kafka/Redpanda) start successfully within 2 minutes
2. **Given** all services are running, **When** user accesses frontend at `localhost:3000` and creates a task, **Then** the task appears in the database and a `task-created` event is published to Kafka
3. **Given** frontend and Task API are running, **When** Task API receives a request to fetch tasks, **Then** it calls Dapr localhost:3500 service invocation endpoint (not direct HTTP), proving Dapr sidecar is active

---

### User Story 2 - Deploy to AKS/GKE/Oracle OKE Cloud (Priority: P1)

As a DevOps engineer, I want to deploy the Todo application to a managed Kubernetes cluster (AKS, GKE, or Oracle OKE) so that the application is available to end users in a production-grade environment with scalability, high availability, and security.

**Why this priority**: P1 is critical because Phase V's goal is cloud-native deployment. Without cloud deployment, the Dapr, Kubernetes, and infrastructure abstractions are untested at scale.

**Independent Test**: DevOps can run a Helm install for the entire stack on a cloud cluster, verify all pods reach "Running" state, and confirm the frontend URL is accessible. The feature is fully tested by running smoke tests that verify API endpoints respond, Dapr sidecars are injected, and tasks can be created via the UI.

**Acceptance Scenarios**:

1. **Given** cloud Kubernetes cluster is provisioned (AKS/GKE/Oracle OKE), **When** Helm charts are installed, **Then** all services deploy successfully with Dapr sidecars injected and all pods reach Ready state
2. **Given** services are deployed, **When** frontend is accessed via the cloud load balancer DNS, **Then** the UI loads and users can create, update, and delete tasks
3. **Given** task API and Kafka are deployed, **When** task is created, **Then** event is published to Kafka topic and notification service consumes it asynchronously

---

### User Story 3 - Create Recurring Tasks via Event-Driven Rescheduling (Priority: P2)

As a user, I want to create a recurring task (e.g., "weekly team meeting") so that a new task is automatically created on the next recurrence date without manual action.

**Why this priority**: P2 because this is an advanced feature that requires the event-driven architecture and background worker service to be functional. The P1 deployments are prerequisites.

**Independent Test**: User creates a task with `recurring_rule: "FREQ=WEEKLY;BYDAY=MO"` (every Monday), and a background worker service listens for `task-created` events, detects the recurring rule, and schedules a new task for the next Monday. Tested by verifying a new task appears in the database on the next occurrence date.

**Acceptance Scenarios**:

1. **Given** user creates a task with recurrence rule, **When** the recurrence date arrives, **Then** a new task is automatically created with the same title, description, and recurrence rule
2. **Given** a recurring task has been completed, **When** the recurrence date triggers a new task, **Then** the completed task remains marked as done and the new task is in "pending" state
3. **Given** user edits the recurrence rule on an existing recurring task, **When** the next recurrence date arrives, **Then** the new task reflects the updated rule

---

### User Story 4 - Set Due Dates and Receive Reminders (Priority: P2)

As a user, I want to set a due date on a task and receive a reminder 1 day before the due date so that I don't miss important deadlines.

**Why this priority**: P2 because reminders require the Dapr Jobs API and event-driven notification service, both dependent on Phase V infrastructure.

**Independent Test**: User sets a task due date and reminder threshold. Dapr Jobs API triggers a scheduled callback 1 day before the due date, which publishes a `reminder` event. Notification service consumes the event and stores a reminder in the database. Tested by verifying the reminder entry exists at the correct time.

**Acceptance Scenarios**:

1. **Given** task has a due date and reminder set, **When** the reminder time arrives, **Then** a reminder event is published to the `reminders` Kafka topic
2. **Given** notification service is consuming reminders, **When** a reminder event arrives, **Then** the user sees a notification and the reminder is recorded in the database
3. **Given** user sets multiple reminders (1 hour, 1 day, 1 week before), **When** each threshold is reached, **Then** separate reminder events are published and notifications delivered

---

### User Story 5 - Real-Time Sync Across Multiple Clients (Priority: P2)

As a user, I want changes made on one device to appear instantly on another device (e.g., completing a task on mobile shows it as done on desktop) so that I have a consistent view across all devices.

**Why this priority**: P2 because real-time sync leverages Kafka `task-updates` topic and WebSocket service, which are dependencies on core deployment infrastructure.

**Independent Test**: Two browser windows access the frontend. User completes a task in window 1; within 1 second, the task appears as completed in window 2 without page refresh. Tested by verifying the `task-updates` event reaches the WebSocket server and is broadcast to all connected clients.

**Acceptance Scenarios**:

1. **Given** two clients are connected via WebSocket, **When** user creates a task in client 1, **Then** the task appears in client 2's UI within 1 second
2. **Given** task is created and both clients are subscribed, **When** client 1 updates the task title, **Then** client 2 reflects the updated title in real-time
3. **Given** network latency exists, **When** both clients perform simultaneous updates to the same task, **Then** the last update wins and both clients converge on the same state

---

### User Story 6 - Search and Filter Tasks (Priority: P3)

As a user, I want to filter tasks by priority, due date, tags, and search by keywords so that I can quickly find the tasks I need to focus on.

**Why this priority**: P3 because search/filter is a nice-to-have enhancement that doesn't block the core deployment or event-driven features.

**Independent Test**: User navigates to task list, enters a search term or selects filter criteria, and the displayed tasks match the criteria. Tested by verifying the API query parameters are correctly passed to the database and results are filtered correctly.

**Acceptance Scenarios**:

1. **Given** multiple tasks with different priorities exist, **When** user filters by "High" priority, **Then** only high-priority tasks are displayed
2. **Given** tasks have due dates, **When** user filters by date range "Next 7 days", **Then** only tasks with due dates in that range appear
3. **Given** user searches for a keyword, **When** keyword matches task title or description, **Then** matching tasks appear in results

---

### Edge Cases

- What happens when Kafka broker is unavailable? (Services should queue events in a DLQ, not fail)
- How does the system handle duplicate events from Kafka? (Idempotent event handlers required)
- What happens if a user creates a task while offline on mobile? (Sync when network returns)
- How are recurring task dates calculated for timezones? (Use user's timezone preference stored in database)
- What if a reminder is missed because the notification service was down? (Reminders are persisted; catch-up delivery on service restart)
- What happens when two users modify the same task simultaneously? (Last-write-wins; conflict resolution recorded in audit log)

## Requirements *(mandatory)*

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right functional requirements.
-->

### Functional Requirements

#### Database Evolution

- **FR-001**: System MUST support a `due_date` field (DateTime, nullable) on Task entity
- **FR-002**: System MUST support a `priority` field (Enum: High, Medium, Low) on Task entity
- **FR-003**: System MUST support a `tags` field (JSON array of strings or separate Tag entity) on Task entity
- **FR-004**: System MUST support a `recurring_rule` field (RRULE string, RFC 5545 format) on Task entity for recurrence scheduling
- **FR-005**: System MUST support a `reminder_settings` field (JSON object with lead_time_hours array) on Task entity
- **FR-006**: System MUST add migration to PostgreSQL schema to support new columns without breaking existing data

#### API Changes (REST Endpoints)

- **FR-007**: Task create/update endpoint MUST accept `due_date`, `priority`, `tags`, and `recurring_rule` in request body
- **FR-008**: Task list endpoint MUST accept query parameters: `filter_priority` (High|Medium|Low), `filter_due_date_start`, `filter_due_date_end`, `filter_tags` (comma-separated), `search` (keyword), `sort_by` (title|due_date|priority|created_at), `sort_order` (asc|desc)
- **FR-009**: API MUST return paginated results with `limit` and `offset` query parameters (default limit: 20, max: 100)
- **FR-010**: Task retrieve endpoint MUST return all new fields including `due_date`, `priority`, `tags`, `recurring_rule`, and `reminder_settings`

#### Event-Driven Architecture

- **FR-011**: System MUST publish a `task-created` event to Kafka `task-events` topic when a task is created
- **FR-012**: System MUST publish a `task-updated` event to Kafka `task-events` topic when a task is modified
- **FR-013**: System MUST publish a `task-completed` event to Kafka `task-events` topic when a task is marked as done
- **FR-014**: System MUST publish events to Kafka `task-updates` topic with task state changes for real-time synchronization
- **FR-015**: System MUST publish a `reminder-scheduled` event to Kafka `reminders` topic when a reminder is set for a task
- **FR-016**: System MUST publish a `reminder-triggered` event to Kafka `reminders` topic when a reminder time is reached
- **FR-017**: Event payloads MUST include event ID, timestamp (ISO 8601), task ID, user ID, and event-specific data (schema provided in architecture section)
- **FR-018**: System MUST support event replay; all events MUST be persisted in Kafka with retention of at least 30 days

#### Dapr Integration

- **FR-019**: Pub/Sub component MUST abstract Kafka broker; application code calls `localhost:3500/v1.0/publish/task-pubsub/task-events` (HTTP) instead of direct Kafka client
- **FR-020**: State component MUST support storing conversation state with key-value pairs; accessed via `localhost:3500/v1.0/state/statestore`
- **FR-021**: Secrets component MUST inject database connection string and API keys as environment variables via Dapr Secret Store
- **FR-022**: Jobs/Bindings component MUST support scheduling reminder callbacks via Dapr HTTP API

#### Microservices Architecture

- **FR-023**: Recurring Task Worker service MUST consume `task-created` events from Kafka `task-events` topic
- **FR-024**: Worker MUST detect `recurring_rule` in task and calculate next recurrence date using RRULE library
- **FR-025**: Worker MUST publish a `recurring-task-scheduled` event when the next task is auto-created
- **FR-026**: Notification Service MUST consume `reminder-triggered` events and persist reminders with user
- **FR-027**: WebSocket Service MUST listen for `task-updates` events and broadcast them to all connected clients for real-time sync
- **FR-028**: All services MUST be stateless; no in-process state caching for persistent data

#### Infrastructure & Deployment

- **FR-029**: Helm charts MUST be provided for each service (frontend, task-api, notification-service, recurring-worker-service) in `helm/` directory
- **FR-030**: Dockerfiles MUST be provided for all services; images MUST be pushed to a container registry on build
- **FR-031**: Kubernetes manifests (or Helm templates) MUST configure Dapr sidecar injection for all services
- **FR-032**: Minikube deployment MUST include setup script that installs Dapr, Kafka, PostgreSQL, and Redis
- **FR-033**: Cloud deployment MUST support AKS (Azure), GKE (Google), and Oracle OKE; provider-specific documentation required
- **FR-034**: Persistent storage MUST be configured for PostgreSQL and Redis using cloud provider's managed storage or PersistentVolumeClaim

#### CI/CD Pipeline

- **FR-035**: GitHub Actions workflow MUST build Docker images on every push to `001-phase-v-deployment` branch
- **FR-036**: Workflow MUST push images to a container registry (Docker Hub, ACR, GCR, OCIR)
- **FR-037**: Workflow MUST run on merge to `main` to deploy to cloud cluster via Helm
- **FR-038**: Workflow MUST validate Kubernetes manifests and Dapr component configurations before deployment
- **FR-039**: Workflow MUST run smoke tests post-deployment to verify all services are running

### Key Entities

- **Task**: `id`, `title`, `description`, `status` (pending|completed), `due_date`, `priority` (High|Medium|Low), `tags` (array), `recurring_rule`, `reminder_settings`, `created_at`, `updated_at`, `user_id`
- **Reminder**: `id`, `task_id`, `user_id`, `reminder_time`, `lead_time_hours`, `status` (pending|delivered|dismissed), `created_at`
- **Event**: `event_id`, `event_type` (task-created|task-updated|task-completed|reminder-triggered), `task_id`, `user_id`, `payload` (JSON), `timestamp`, `source_service` (kafka topic)
- **User**: `id`, `email`, `timezone_preference`, `created_at` (scope: assumed existing from Phase I-IV)

## Success Criteria *(mandatory)*

<!--
  ACTION REQUIRED: Define measurable success criteria.
  These must be technology-agnostic and measurable.
-->

### Measurable Outcomes

- **SC-001**: Minikube deployment completes in under 5 minutes from running a setup script with all pods reaching "Running" state
- **SC-002**: Cloud deployment to AKS/GKE/Oracle OKE completes in under 15 minutes with Helm install
- **SC-003**: Task creation triggers a `task-created` event published to Kafka within 100ms of API response
- **SC-004**: Recurring task worker processes `task-created` events and creates next recurring task within 5 seconds of event publication
- **SC-005**: Reminder events are delivered to notification service within 1 second of scheduled reminder time
- **SC-006**: Real-time task updates propagate to connected WebSocket clients within 500ms of task modification
- **SC-007**: Search queries with filters return results in under 500ms for databases with up to 10,000 tasks
- **SC-008**: System supports 100 concurrent users without API latency degradation (p99 latency < 2 seconds for task list queries)
- **SC-009**: Event loss is zero; Kafka retention ensures events are available for at least 30 days for replay
- **SC-010**: Secrets are never logged or exposed in environment variable printouts; all sensitive data rotated every 90 days
- **SC-011**: 95% of smoke test assertions pass on cloud deployment within 2 minutes of pods reaching Running state
- **SC-012**: Application code contains zero direct Kafka broker calls or hardcoded infrastructure endpoints; 100% of calls go through Dapr sidecars

## Assumptions

- **A-001**: PostgreSQL 14+ and Redis 6+ are available and can be deployed alongside the application (via Helm or managed service)
- **A-002**: Container registry (Docker Hub, ACR, GCR, OCIR) is available for pushing images
- **A-003**: Kafka/Redpanda cluster is pre-provisioned (either managed Redpanda Cloud or Strimzi self-hosted on K8s)
- **A-004**: Developers have `kubectl`, `helm`, and `minikube` installed locally
- **A-005**: Cloud provider credentials (Azure, Google, Oracle) are configured in CI/CD environment
- **A-006**: Users have a timezone preference stored in the User entity (or assume UTC as default)
- **A-007**: Browser support for WebSockets is assumed for real-time sync feature
- **A-008**: RRULE parsing library (e.g., `rrule` for Python) is available as a dependency
- **A-009**: Dapr version 1.12+ is used with sidecars configured via Kubernetes annotations

## Constraints

- **C-001**: Application code MUST NOT directly instantiate Kafka producers/consumers; all Pub/Sub goes through Dapr HTTP/gRPC APIs at `localhost:3500`
- **C-002**: No cron-based polling for reminders; reminders MUST use Dapr Jobs API with HTTP callback triggers
- **C-003**: Task API and Notification Service MUST be stateless; all persistent state in PostgreSQL or Dapr State Store
- **C-004**: Database migrations MUST be backward-compatible; new columns must be nullable or have sensible defaults
- **C-005**: Event schemas MUST follow a defined format (JSON Schema) and be versioned for backward compatibility
- **C-006**: All sensitive configuration (DB URLs, API keys) MUST be injected via Kubernetes Secrets or Dapr Secret Store; NEVER hardcoded
- **C-007**: Kubernetes manifests MUST work with both Minikube (single-node) and multi-node cloud clusters
