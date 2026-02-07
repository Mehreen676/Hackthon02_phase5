---
id: 1
title: Phase V Constitution - Event-Driven Cloud-Native Todo
stage: constitution
date: 2026-02-03
surface: agent
model: claude-haiku-4-5-20251001
feature: none
branch: master
user: architect
command: /sp.constitution
labels: ["architecture","dapr","kubernetes","event-driven","phase-v"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests: []
---

## Prompt

Phase V Constitution: The Evolution of Todo - Advanced Cloud Native Deployment
1. Project Vision & Objective
"From Monolith to Distributed Intelligence"

The objective of Phase V is to transform the Todo application into a production-grade, event-driven, and cloud-native distributed system. We are moving beyond simple CRUD operations to an architecture that leverages asynchronous messaging, state management, and distributed runtime capabilities to achieve scalability, resilience, and intelligence.

2. Core Architectural Principles
This phase mandates a shift from direct dependencies to abstracted, event-driven communication.

Event-Driven Architecture (EDA): Services communicate asynchronously via events (Kafka) rather than synchronous REST calls where possible (e.g., notifications, audit logs).
Infrastructure Abstraction: Use Dapr as the sidecar to abstract infrastructure concerns (Pub/Sub, State Store, Secrets). The application code must remain agnostic of the underlying infrastructure (e.g., no direct Kafka client libraries in app logic; use Dapr HTTP/gRPC APIs).
Cloud-Native First: The application is designed to run on Kubernetes (K8s) and scale horizontally. Statelessness is enforced for the API services.
AI-Native Operations: Utilize AIOps tools (kubectl-ai, kagent) and Spec-Driven Blueprints for deployment and infrastructure management.
3. Technology Mandates
You are strictly required to use the following stack. No manual coding is allowed; all implementation must be generated via Claude Code based on this constitution.

3.1 Core Stack
Orchestration: Kubernetes (Minikube for local, AKS/GKE/Oracle OKE for Cloud).
Event Streaming: Apache Kafka (Redpanda Cloud or Strimzi Self-Hosted).
Distributed Runtime: Dapr (Full implementation: Pub/Sub, State Management, Service Invocation, Secrets, Bindings).
CI/CD: GitHub Actions.
3.2 Dapr Building Blocks
Pub/Sub: For Kafka integration (Topics: task-events, reminders, task-updates).
State: For conversation state management (alternative to direct DB hits for caching).
Bindings (Jobs API): For scheduling reminder triggers (replacing cron polling).
Secrets: For managing API keys and DB credentials securely.
4. Functional Scope
The application must support the following feature sets defined by the User Stories.

4.1 Advanced Level (Must Implement)
Recurring Tasks: Auto-reschedule repeating tasks (e.g., "weekly meeting") triggered by Kafka events.
Due Dates & Reminders: Set deadlines; schedule reminders via Dapr Jobs API and send notifications via Kafka events.
Real-time Sync: Use Kafka task-updates topic + WebSocket service to sync data across multiple clients instantly.
4.2 Intermediate Level (Must Implement)
Priorities & Tags/Categories: High/Medium/Low, Work/Home labels.
Search & Filter: Keyword search, filter by status/priority/date.
Sort Tasks: Reorder by due date, priority, or alphabetically.
5. Infrastructure & Deployment Requirements
5.1 Local Deployment (Minikube)
Deploy the entire stack (Frontend, ChatAPI, Notification Service, Kafka) on Minikube.
Configure Dapr sidecars for all microservices.
Validate inter-service communication via Dapr Service Invocation.
5.2 Cloud Deployment (Target: AKS, GKE, or Oracle OKE)
Cluster: Provision a managed K8s cluster (AKS/GKE/OKE).
Dapr Integration: Install Dapr on the cloud cluster.
Kafka: Deploy self-hosted (Strimzi) or connect to managed Redpanda Cloud.
CI/CD Pipeline: Establish a GitHub Actions workflow that automatically builds Docker images and pushes updates to the cluster upon merge to main.
6. Development Workflow (The "Agentic Dev Stack")
As an Architect, you must not write syntax. You must refine the spec.

Write Spec: Define the feature in /specs/.
Generate Plan: Ask Claude Code to create an implementation plan.
Refine Constitution: If a technical decision needs to change (e.g., switching from Kafka to RabbitMQ), update this document first.
Implement: Use Claude Code to generate Dockerfiles, Kubernetes Manifests, Helm Charts, and Application Code.
Deploy: Use kubectl-ai or kagent to apply configurations.
7. Specific Architecture Constraints
No Direct Kafka Dependencies: Application code must call localhost:3500 (Dapr sidecar) to publish/subscribe, not the Kafka broker URL directly.
No Cron Polling: Reminders must use the Dapr Jobs API (scheduled callbacks) rather than a polling service that checks the database every minute.
Stateless Services: The Chat API and Task Service must store conversation state in Dapr State Store or the Database, not in local memory.
Security: All sensitive data (DB URL, API Keys) must be injected via Kubernetes Secrets or Dapr Secret Store. No hardcoded credentials.
8. Submission Checklist
To be compliant with this constitution, the submission must include:

 Public GitHub Repo with Dapr configuration files (components/).
 Helm Charts for deployment.
 CI/CD Workflow file (.github/workflows/).
 Working Cloud Deployment URL (AKS/GKE/Oracle).
 Specs for Recurring Tasks and Event-Driven Logic.

## Response snapshot

Updated constitution at `.specify/memory/constitution.md` with complete Phase V vision. Filled 7 core principles (Event-Driven Architecture, Infrastructure Abstraction via Dapr, Cloud-Native First, AI-Native Operations, No Direct External Dependencies, Stateless Services, Security-First). Added 8 major sections: Technology Mandates, Functional Scope (advanced + intermediate), Infrastructure & Deployment, Development Workflow, Architecture Constraints, and Submission Checklist. Version bumped: 1.0.0 → 1.1.0 (MINOR: comprehensive first concrete constitution with architecture mandates).

## Outcome

- ✅ Impact: Constitution now operationalizes Phase V vision; sets technology stack (K8s, Dapr, Kafka), functional requirements (recurring tasks, real-time sync, reminders), and deployment targets (Minikube, AKS/GKE/OKE). Provides architectural guardrails (no direct Kafka, stateless services, Dapr abstraction).
- 🧪 Tests: Constitution is a governance artifact; no automated tests. Compliance validated through: code review (no hardcoded secrets, Dapr calls), PR gating rules, and deployment validation.
- 📁 Files: Modified `.specify/memory/constitution.md` (692 lines, full spec with sync impact report header)
- 🔁 Next prompts: Run `/sp.specify` to create feature specs aligned with functional scope; `/sp.plan` for Dapr architecture; `/sp.adr` for event schema and service boundaries decisions
- 🧠 Reflection: Constitution provides clear, testable constraints (no direct Kafka, Dapr-first, stateless). Templates (spec, plan, tasks) require review to align functional scope and deployment/infrastructure task categorization.

## Evaluation notes (flywheel)

- Failure modes observed: Templates may require updates to reflect Dapr/infrastructure task categories
- Graders run and results (PASS/FAIL): Placeholder validation (PASS), version bump reasoning (PASS), dates ISO format (PASS), no unexplained bracket tokens (PASS)
- Prompt variant (if applicable): None; first iteration
- Next experiment: After template review, create feature spec for Recurring Tasks (first advanced-level requirement) and validate spec/plan alignment with constitution constraints
