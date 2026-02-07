# Phase V - Advanced Cloud Deployment

**Event-Driven, Cloud-Native Todo Application with Dapr Integration**

![Status](https://img.shields.io/badge/status-MVP--Foundation-blue)
![Phase](https://img.shields.io/badge/phase-1--2%20Setup%20%2B%20Foundation-brightgreen)

## 🎯 Overview

Phase V transforms the Todo application into a production-grade, event-driven, cloud-native distributed system. The architecture leverages asynchronous messaging, state management, and distributed runtime capabilities (Dapr) to achieve scalability, resilience, and infrastructure agnosticism.

### Key Principles

- **Event-Driven Architecture (EDA)**: Services communicate asynchronously via Kafka topics
- **Infrastructure Abstraction**: Dapr sidecars abstract infrastructure concerns (no direct Kafka/DB/secrets from app code)
- **Cloud-Native First**: Kubernetes-first deployment (Minikube locally, AKS/GKE/OKE in cloud)
- **Stateless Services**: All persistent state in PostgreSQL or Dapr State Store
- **Security-First**: Secrets injected via Kubernetes Secrets/Dapr Secret Store

## 🏗️ Architecture

### Services

```
┌─────────────────────────────────────────────┐
│ Frontend (Next.js)                          │
│ - Task CRUD UI                              │
│ - WebSocket real-time sync                  │
│ - Filter, search, sort                      │
└──────────────┬──────────────────────────────┘
               │
┌──────────────┴──────────────────────────────┐
│ Backend API (FastAPI + Dapr)                │
│ - Task operations                           │
│ - Event publishing (Dapr Pub/Sub)           │
│ - State management (Dapr State Store)       │
└──────────────┬──────────────────────────────┘
               │
     ┌─────────┼─────────┐
     │         │         │
┌────┴─┐  ┌───┴──┐  ┌──┴────┐
│ Task │  │Redis │  │Postgres│
│Events│  │State │  │  DB    │
│      │  │Store │  │        │
└──────┘  └──────┘  └────────┘
     │
┌────┴──────────────────────────┐
│ Kafka Topics                   │
│ - task-events                  │
│ - reminders                    │
│ - task-updates (real-time)     │
└────┬──────────────────────────┘
     │
┌────┴──────────────────────────┐
│ Worker Services                │
│ - Recurring Task Worker        │
│ - Notification Service         │
│ - WebSocket Sync Service       │
└────────────────────────────────┘
```

### Deployment Targets

- **Local**: Minikube (Docker + K8s)
- **Cloud**: AKS (Azure), GKE (Google), Oracle OKE

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+
- Node.js 18+
- Kubernetes (`kubectl`, `helm`, `minikube`)
- Dapr CLI

### Local Development (Docker Compose)

```bash
# Clone repository
git clone <repo-url>
cd phase-05

# Install dependencies
cd backend && pip install -r requirements.txt
cd ../frontend && npm install
cd ..

# Start stack with Docker Compose
docker-compose up -d

# Access services
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- PostgreSQL: localhost:5432
- Redis: localhost:6379
- Kafka: localhost:9092
```

### Minikube Deployment (Phase 3)

```bash
# Setup Minikube
minikube start --memory 4096 --cpus 2

# Install Dapr
dapr init -k

# Deploy with Helm
helm install todo-app ./helm/todo-app -f helm/values-minikube.yaml

# Access frontend
kubectl port-forward svc/todo-frontend 3000:3000
# Open http://localhost:3000
```

### Cloud Deployment (Phase 4+)

```bash
# AKS Example
az aks create --resource-group mygroup --name mycluster --node-count 3
az aks get-credentials --resource-group mygroup --name mycluster

# Deploy to cloud
helm install todo-app ./helm/todo-app -f helm/values-aks.yaml

# Get load balancer IP
kubectl get svc todo-frontend
```

## 📋 Project Structure

```
phase-05/
├── backend/                      # Python FastAPI application
│   ├── app/
│   │   ├── models/              # SQLModel entities (User, Task)
│   │   ├── api/                 # REST endpoints
│   │   ├── services/            # Business logic (Dapr client, event publishing)
│   │   ├── middleware/          # Error handling, logging
│   │   ├── db/                  # Database connection
│   │   └── main.py              # FastAPI application
│   ├── alembic/                 # Database migrations
│   ├── tests/                   # Unit, integration, contract tests
│   ├── requirements.txt          # Python dependencies
│   └── Dockerfile
│
├── frontend/                     # Next.js TypeScript application
│   ├── app/
│   │   ├── components/          # React components
│   │   ├── services/            # API client
│   │   └── layout.tsx           # Root layout
│   ├── tests/                   # Jest tests
│   ├── package.json
│   └── Dockerfile
│
├── workers/
│   ├── recurring-task-worker/   # Auto-create recurring tasks
│   └── notification-service/    # Send reminders
│
├── kubernetes/                  # K8s manifests
│   ├── base/                    # PostgreSQL, Redis, Kafka
│   ├── dapr/                    # Dapr component configs
│   └── services/                # Service deployments
│
├── helm/                        # Helm charts
│   └── todo-app/
│       ├── Chart.yaml
│       ├── values.yaml
│       ├── values-minikube.yaml
│       ├── values-aks.yaml
│       └── templates/
│
├── docs/                        # Documentation
│   ├── ARCHITECTURE.md
│   ├── EVENT_SCHEMAS.md
│   ├── DAPR_CONFIGURATION.md
│   └── QUICKSTART.md
│
└── docker-compose.yml           # Local development stack
```

## 📚 Features (User Stories)

### P1: Core Deployment (MVP)
- ✅ Deploy to Minikube locally
- ✅ Deploy to cloud (AKS/GKE/OKE)
- ✅ Basic task CRUD
- ✅ Event publishing via Dapr

### P2: Advanced Features
- ⏳ Recurring tasks (auto-reschedule via events)
- ⏳ Due dates & reminders (Dapr Jobs API)
- ⏳ Real-time sync (WebSocket + Kafka)

### P3: Polish
- ⏳ Search & filter tasks
- ⏳ Priority & tags
- ⏳ Sort by due date, priority, etc.

## 🔧 Key Technologies

| Component | Technology | Version |
|-----------|-----------|---------|
| Backend | Python + FastAPI | 3.11 / 0.104 |
| Frontend | TypeScript + Next.js | 5.3 / 14.0 |
| Database | PostgreSQL | 15 |
| Cache | Redis | 7 |
| Messaging | Kafka | 3.6 |
| Orchestration | Kubernetes | 1.28 |
| Service Mesh | Dapr | 1.12 |
| Container Registry | Docker | Latest |
| IaC | Helm | 3.10+ |
| CI/CD | GitHub Actions | Latest |

## 📖 Development Guide

### Backend Development

```bash
# Setup Python environment
cd backend
python -m venv venv
source venv/bin/activate  # macOS/Linux
# or venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start API server
uvicorn app.main:app --reload --port 8000
```

### Frontend Development

```bash
# Setup Node environment
cd frontend
npm install

# Start development server
npm run dev

# Open http://localhost:3000
```

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Revert last migration
alembic downgrade -1
```

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest tests/ -v --cov=app

# Frontend tests
cd frontend
npm test -- --coverage
```

## 🚢 Deployment

### To Minikube
```bash
bash scripts/setup-minikube.sh
bash scripts/deploy-minikube.sh
bash scripts/verify-deployment.sh
```

### To Cloud (AKS)
```bash
# Provision cluster
az aks create --resource-group mygroup --name mycluster

# Deploy
helm install todo-app ./helm/todo-app -f helm/values-aks.yaml

# Verify
kubectl rollout status deployment/todo-backend -n default
```

## 📊 Monitoring & Observability

- Structured JSON logging (python-json-logger)
- Kubernetes native observability (pods, services, events)
- Dapr sidecars expose metrics at port 9090

## 🔐 Security

- **Secrets**: Kubernetes Secrets via Dapr Secret Store
- **Network**: Kubernetes Network Policies
- **RBAC**: Service account per service
- **Audit**: Event logging for compliance

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines.

## 📝 License

[Your License Here]

## 🆘 Support

- API Docs: http://localhost:8000/docs (Swagger UI)
- Issues: GitHub Issues
- Discussions: GitHub Discussions

---

**Phase V Foundation Status**: ✅ Phase 1-2 Complete (Setup + Foundational Infrastructure)

Next: Phase 3 (Minikube Deployment) and Phase 4+ (Advanced Features)
