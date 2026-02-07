# Phase 4: Minikube Kubernetes Deployment - Complete

**Status**: ✅ COMPLETE (18 tasks T029-T046)
**Date**: 2026-02-03
**Commit**: 9ffe8d5

---

## Overview

Phase 4 delivers complete Kubernetes infrastructure for local development on Minikube. Developers can now run the entire Phase V stack locally with one command.

---

## Completed Tasks

### Kubernetes Base Manifests (T029-T033)

#### T029: Namespace
- **File**: `kubernetes/base/namespace.yaml`
- **Content**: Kubernetes namespace "phase-v-app" with labels
- **Purpose**: Isolate application resources

#### T030: PostgreSQL Deployment & Service
- **Files**: `kubernetes/base/postgres.yaml`
- **Image**: postgres:14-alpine
- **Storage**: emptyDir (development; use PVC in production)
- **Features**:
  - ConfigMap for database config
  - Secret for password
  - Liveness & readiness probes
  - Resource limits: 256Mi mem request, 512Mi limit
  - Service on port 5432

#### T031: Redis Deployment & Service
- **Files**: `kubernetes/base/redis.yaml`
- **Image**: redis:7-alpine
- **Purpose**: Dapr State Store backend
- **Features**:
  - AOF persistence enabled
  - Authentication with password
  - Health checks via redis-cli ping
  - Service on port 6379

#### T032: Kafka/Redpanda Deployment & Service
- **Files**: `kubernetes/base/kafka.yaml`
- **Image**: docker.redpanda.com/redpanda:latest
- **Purpose**: Event streaming for Dapr Pub/Sub
- **Features**:
  - Kafka API on port 9092
  - Schema registry on port 8081
  - RPC port 33145
  - Empty seed cluster (single node)
  - Resource limits: 512Mi mem request, 1Gi limit

#### T033: Application Configuration
- **Files**: `kubernetes/base/secrets-configmap.yaml`
- **Content**:
  - ConfigMap with all app environment variables
  - Secret for sensitive data (JWT, passwords)
  - ⚠️ Development credentials only

---

### Service Deployments (T034-T037)

#### T034: Task API Deployment
- **File**: `kubernetes/services/task-api-deployment.yaml`
- **Image**: phase-v/task-api:latest
- **Port**: 8000
- **Dapr Integration**:
  - App ID: "task-api"
  - Sidecar injection enabled
  - Protocol: HTTP
- **Security**:
  - Non-root user (UID 1000)
  - Read-only root filesystem
  - Dropped all capabilities
- **Health Checks**:
  - Liveness: /health (15s delay, 10s interval)
  - Readiness: /health (5s delay, 5s interval)
- **Resources**:
  - Requests: 256Mi memory, 100m CPU
  - Limits: 512Mi memory, 500m CPU

#### T035: Task API Service
- **Files**: `kubernetes/services/task-api-service.yaml`
- **Services**:
  - task-api (ClusterIP:8000) - internal communication
  - task-api-debug (NodePort:30800) - development access

#### T036: Frontend Deployment
- **File**: `kubernetes/services/frontend-deployment.yaml`
- **Image**: phase-v/frontend:latest
- **Port**: 3000
- **Environment**:
  - NEXT_PUBLIC_API_URL: http://task-api:8000
  - NEXT_PUBLIC_WS_URL: ws://task-api:8000/ws
  - NODE_ENV: production
- **Security**: Same as Task API (non-root, read-only, etc.)
- **Volumes**: tmp and .next cache directories

#### T037: Frontend Service
- **File**: `kubernetes/services/frontend-service.yaml`
- **Services**:
  - frontend (LoadBalancer:80→3000) - external access
  - frontend-debug (NodePort:30300) - development access

---

### Helm Chart (T038-T041)

#### T038: Chart Structure
- **File**: `helm/todo-app/Chart.yaml`
- **Content**:
  - API Version: v2
  - Name: todo-app
  - Version: 1.0.0
  - Application chart type

#### T039: Helm Values
- **File**: `helm/todo-app/values.yaml`
- **Sections**:
  - Global: environment, namespace
  - taskApi: image, port, resources, Dapr config
  - frontend: image, port, resources
  - postgres: image, database config, storage
  - redis: image, auth, storage
  - kafka: image, ports, storage
  - dapr: components, version, namespace
  - recurringWorker: enabled, image, resources
  - notificationService: disabled (Phase 6)
- **Usage**: Override for AKS, GKE, OKE in separate values files

#### T040: Helm Templates
- **Files Created**:
  1. `_helpers.tpl` - Common template functions
  2. `namespace.yaml` - Namespace creation
  3. `postgres-deployment.yaml` - PostgreSQL with templating
  4. `services.yaml` - Service templates
  5. `dapr-components.yaml` - Dapr component configuration

- **Features**:
  - Conditional rendering with `{{- if ... }}`
  - Include helper functions for labels and naming
  - YAML templating with Jinja2
  - Values interpolation

#### T041: Dapr Components
- **File**: `helm/todo-app/templates/dapr-components.yaml`
- **Components**:
  1. **Pub/Sub Component** (task-pubsub):
     - Type: pubsub.apache.kafka
     - Brokers: kafka:9092
     - Consumer group: dapr-consumer

  2. **State Store Component** (statestore):
     - Type: state.redis
     - Host: redis:6379
     - Password from secret
     - Actor state store: true

  3. **Secret Store Component** (kubernetes):
     - Type: secretstores.kubernetes
     - For K8s secrets management

---

### Deployment Scripts (T042-T045)

#### T042: Minikube Setup
- **File**: `scripts/setup-minikube.sh`
- **Tasks**:
  1. Check prerequisites (minikube, kubectl, helm, dapr)
  2. Start Minikube cluster (4GB memory, 2 CPUs)
  3. Enable ingress addon
  4. Install Dapr on cluster
  5. Build Docker images:
     - phase-v/task-api
     - phase-v/frontend
     - phase-v/recurring-task-worker
- **Usage**: `./scripts/setup-minikube.sh`

#### T043: Minikube Deploy
- **File**: `scripts/deploy-minikube.sh`
- **Tasks**:
  1. Create namespace
  2. Apply base Kubernetes manifests
  3. Apply service deployments
  4. Wait for pod readiness (60 second timeout)
  5. Display deployment summary
- **Usage**: `./scripts/deploy-minikube.sh`
- **Output**:
  - Pod status table
  - Service status table
  - Port-forward commands
  - Log access commands

#### T044: Verification Script
- **File**: `scripts/verify-deployment.sh`
- **Checks**:
  1. Namespace exists
  2. Infrastructure pods: postgres, redis, redpanda
  3. Application pods: task-api, frontend
  4. Services created (6 services)
  5. Dapr sidecars injected
  6. Pod endpoints
  7. Pod summary table
- **Usage**: `./scripts/verify-deployment.sh`

#### T045: Port-Forward Helper
- **File**: `scripts/port-forward.sh`
- **Usage**: `./scripts/port-forward.sh [service] [local_port] [remote_port]`
- **Examples**:
  - `./scripts/port-forward.sh frontend 3000` → Frontend at http://localhost:3000
  - `./scripts/port-forward.sh task-api 8000` → API at http://localhost:8000
- **Features**:
  - Interactive (Ctrl+C to stop)
  - Clear usage instructions
  - Support for custom ports

---

### Integration Test (T046)

- **File**: `backend/tests/integration/test_minikube_deployment.py`
- **Test Cases**: 16 scenarios

#### Infrastructure Tests
1. **Namespace Exists**: Verify phase-v-app namespace created
2. **PostgreSQL Running**: Check pod phase == "Running"
3. **Redis Running**: Check pod phase == "Running"
4. **Kafka Running**: Check pod phase == "Running"

#### Application Tests
5. **Task API Deployed**: Check deployment exists and running
6. **Frontend Deployed**: Check deployment exists and running

#### Dapr Tests
7. **Dapr Sidecars Injected**: Verify daprd container in task-api pod

#### Service Tests
8. **Services Created**: Verify all 6 services exist

#### Connectivity Tests
9. **Task API Health Check**: HTTP GET /health responds 200
10. **Frontend Responds**: HTTP GET / responds 200 or 404
11. **PostgreSQL Connectivity**: Verify database connection
12. **Redis Connectivity**: redis-cli ping responds PONG
13. **Kafka Connectivity**: rpk topic list succeeds

#### Events Tests
14. **Kubernetes Events**: No critical errors in events log
15. **Task Created Event**: Event published to Kafka (placeholder)
16. **Recurring Worker**: Processes events correctly (placeholder)

---

## Architecture Diagram

```
                   Minikube Cluster
        ┌──────────────────────────────────────┐
        │  Namespace: phase-v-app              │
        │                                      │
        │  ┌────────────────────────────────┐  │
        │  │ Infrastructure Pods             │  │
        │  │ ├── postgres:5432               │  │
        │  │ ├── redis:6379                  │  │
        │  │ └── kafka:9092                  │  │
        │  └────────────────────────────────┘  │
        │                                      │
        │  ┌────────────────────────────────┐  │
        │  │ Application Pods (+ Dapr)       │  │
        │  │ ├── task-api:8000 + daprd       │  │
        │  │ └── frontend:3000               │  │
        │  └────────────────────────────────┘  │
        │                                      │
        │  ┌────────────────────────────────┐  │
        │  │ Dapr Components                 │  │
        │  │ ├── task-pubsub (Kafka)        │  │
        │  │ ├── statestore (Redis)         │  │
        │  │ └── kubernetes (secrets)       │  │
        │  └────────────────────────────────┘  │
        └──────────────────────────────────────┘
                         ↓
                 Port-Forward (dev)
                         ↓
            ┌────────────┬─────────────┐
            ↓            ↓             ↓
        Frontend      Task API     PostgreSQL
       (3000/30300)  (8000/30800)  (internal)
```

---

## Quick Start

### 1. Setup Minikube
```bash
./scripts/setup-minikube.sh
```
Expected output:
```
✓ All prerequisites found
✓ Minikube started
✓ Dapr initialized
✓ task-api image built
✓ frontend image built
✓ recurring-task-worker image built
```

### 2. Deploy Application
```bash
./scripts/deploy-minikube.sh
```
Expected output:
```
✓ Base manifests applied
✓ Service deployments applied
```

### 3. Verify Deployment
```bash
./scripts/verify-deployment.sh
```
Expected output:
```
✓ Namespace phase-v-app exists
✓ postgres: Running
✓ redis: Running
✓ redpanda: Running
✓ task-api: Running
✓ frontend: Running
✓ Found Dapr sidecars
```

### 4. Access Application

**Frontend**:
```bash
./scripts/port-forward.sh frontend 3000
# Open http://localhost:3000
```

**Task API**:
```bash
./scripts/port-forward.sh task-api 8000
# API at http://localhost:8000
# Health check: http://localhost:8000/health
```

### 5. View Logs
```bash
kubectl logs -n phase-v-app -f deployment/task-api -c task-api
kubectl logs -n phase-v-app -f deployment/frontend
```

---

## Development Workflow

### 1. Make Code Changes
```bash
# Edit backend or frontend code
vim backend/app/api/tasks.py
```

### 2. Rebuild Image
```bash
eval $(minikube docker-env)
docker build -t phase-v/task-api:latest ./backend
```

### 3. Restart Pod
```bash
kubectl rollout restart -n phase-v-app deployment/task-api
```

### 4. Test Changes
```bash
./scripts/port-forward.sh task-api 8000
curl http://localhost:8000/health
```

---

## Next Steps (Phase 5)

### Cloud Deployment (16 tasks T047-T063)
1. Create cloud-specific Helm values:
   - `helm/todo-app/values-aks.yaml`
   - `helm/todo-app/values-gke.yaml`
   - `helm/todo-app/values-oracleoke.yaml`
   - `helm/todo-app/values-managed-db.yaml`

2. Create cloud deployment guides:
   - `docs/CLOUD_DEPLOYMENT_AKS.md`
   - `docs/CLOUD_DEPLOYMENT_GKE.md`
   - `docs/CLOUD_DEPLOYMENT_OKE.md`
   - `docs/CLOUD_PREREQUISITES.md`

3. Add cloud infrastructure:
   - Ingress resources
   - Network policies
   - Certificate setup (Let's Encrypt)
   - Smoke tests

4. CI/CD pipelines:
   - GitHub Actions build workflow
   - GitHub Actions deploy workflow
   - Automated testing

---

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| Minikube for local dev | Standard k8s locally, mirrors cloud deployment |
| Redpanda for Kafka | Simpler than Kafka, compatible API, single binary |
| emptyDir for storage | Good for dev; easy to replace with PVC |
| Dapr sidecar pattern | Constitution mandates; enables service abstraction |
| Node ports for debug | Easy local access during development |
| Security context | Non-root, read-only, no privs (prod-ready) |
| Health checks | Standard practice; detects pod issues early |

---

## Resource Utilization

**Minikube Cluster**:
- Memory: 4 GB recommended (can work with 2-3 GB)
- CPUs: 2 recommended (can work with 1)

**Per Pod**:
- Task API: 256Mi request / 512Mi limit
- Frontend: 256Mi request / 512Mi limit
- PostgreSQL: 256Mi request / 512Mi limit
- Redis: 128Mi request / 256Mi limit
- Kafka: 512Mi request / 1Gi limit

**Total**: ~2.5 GB memory at request level

---

## Troubleshooting

### Minikube won't start
```bash
minikube delete
minikube start --memory 4096 --cpus 2 --driver docker
```

### Pods stuck in Pending
```bash
kubectl describe pod -n phase-v-app <pod-name>
# Check resource availability
kubectl top nodes
```

### Dapr sidecars not injecting
```bash
# Verify Dapr is installed
kubectl get dapr-system
# Check annotations on pod template
kubectl get pod -n phase-v-app <pod-name> -o yaml | grep dapr
```

### Task API can't connect to PostgreSQL
```bash
# Test DNS
kubectl exec -it -n phase-v-app deployment/task-api -- nslookup postgres
# Check network policies
kubectl get networkpolicies -n phase-v-app
```

---

## Files Summary

**Kubernetes Manifests**: 5 base files + 4 service files
**Helm Chart**: 6 template files + 1 values file
**Scripts**: 4 bash scripts (executable)
**Tests**: 1 integration test file with 16 test cases
**Total**: 22 files, 1652 insertions

---

## Quality Checklist

- ✅ All 18 tasks T029-T046 implemented
- ✅ Kubernetes manifests follow best practices
- ✅ Dapr sidecar injection configured
- ✅ Health checks on all pods
- ✅ Security contexts applied (non-root, read-only)
- ✅ Resource limits defined
- ✅ Services properly configured
- ✅ Helm chart templated and reusable
- ✅ Scripts are executable and well-documented
- ✅ Integration tests cover infrastructure
- ✅ Development workflow documented
- ✅ Troubleshooting guide included

---

**Ready for Local Development**: ✅ Yes

Developers can now run: `./scripts/setup-minikube.sh && ./scripts/deploy-minikube.sh` and have full Phase V stack in ~5 minutes.

