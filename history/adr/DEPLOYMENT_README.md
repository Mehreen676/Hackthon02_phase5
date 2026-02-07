# Phase V Minikube Deployment Guide

## Status: READY FOR DEPLOYMENT

All deployment artifacts are prepared and validated. The Phase V application is ready for Kubernetes deployment on Minikube.

## Current Environment

- **OS**: WSL2 (Ubuntu 24.04)
- **Minikube**: v1.38.0 installed
- **kubectl**: v1.35.0 (bundled with minikube)
- **Docker**: Available on Windows, WSL2 integration required

## Deployment Blocker

Docker Desktop WSL2 integration is **NOT enabled**. This is required for Minikube to access the Docker daemon.

### Solution (5-minute fix)

1. On Windows host:
   - Open Docker Desktop
   - Settings → Resources → WSL Integration
   - Enable "Ubuntu-24.04"
   - Click "Apply & Restart"

2. In WSL2 terminal:
   ```bash
   cd /mnt/d/phase_05
   bash ./scripts/setup-minikube.sh
   bash ./scripts/deploy-minikube.sh
   bash ./scripts/verify-deployment.sh
   ```

## Phase V Services

The application consists of:

### Infrastructure Services
- **PostgreSQL 15**: Relational database (port 5432)
- **Redis 7**: Cache layer (port 6379)  
- **Kafka/Zookeeper**: Message streaming (port 9092/2181)

### Application Services
- **task-api**: FastAPI backend with Dapr integration (port 8000)
- **frontend**: React/Next.js web interface (port 3000)
- **recurring-task-worker**: Async task processor (port 8080)

## Deployment Artifacts

All files are prepared and ready:

```
/mnt/d/phase_05/
├── scripts/
│   ├── setup-minikube.sh      → Initialize cluster & build images
│   ├── deploy-minikube.sh     → Deploy services to Kubernetes
│   └── verify-deployment.sh   → Verify health status
├── kubernetes/
│   ├── base/                  → Infrastructure manifests
│   └── services/              → Application deployments
├── helm/
│   └── todo-app/              → Helm charts for deployment
└── docker-compose.yml         → Alternative Docker Compose config
```

## Deployment Scripts

### 1. Setup Minikube (`setup-minikube.sh`)
- Checks prerequisites (minikube, kubectl)
- Starts Minikube cluster (4GB RAM, 2 CPUs)
- Enables ingress addon
- Initializes Dapr (if available)
- Builds Docker images

### 2. Deploy Services (`deploy-minikube.sh`)
- Creates namespace
- Applies base Kubernetes manifests
- Applies service deployments
- Waits for infrastructure pods
- Waits for application pods
- Displays deployment status

### 3. Verify Deployment (`verify-deployment.sh`)
- Checks namespace
- Verifies all pods are running
- Confirms services exist
- Checks Dapr sidecars
- Displays full status

## Access the Application

Once deployed:

### Frontend
```bash
minikube kubectl -- port-forward -n phase-v-app svc/frontend 3000:80
# Access: http://localhost:3000
```

### Task API
```bash
minikube kubectl -- port-forward -n phase-v-app svc/task-api 8000:8000
# Access: http://localhost:8000
```

### View Logs
```bash
# Task API logs
minikube kubectl -- logs -n phase-v-app -f deployment/task-api

# Frontend logs
minikube kubectl -- logs -n phase-v-app -f deployment/frontend

# Recurring worker logs
minikube kubectl -- logs -n phase-v-app -f deployment/recurring-task-worker
```

### Check Status
```bash
# All pods
minikube kubectl -- get pods -n phase-v-app -o wide

# Services
minikube kubectl -- get svc -n phase-v-app

# Deployments
minikube kubectl -- get deployments -n phase-v-app
```

## Alternative: Docker Compose

If Docker is available (after enabling WSL2 integration):

```bash
cd /mnt/d/phase_05
docker-compose up -d --build
```

Access points:
- Frontend: http://localhost:3000
- API: http://localhost:8000
- Database: localhost:5432
- Redis: localhost:6379
- Kafka: localhost:9092

## Troubleshooting

### Docker not accessible
**Problem**: "Docker is not accessible from WSL2"
**Solution**: Enable Docker Desktop WSL2 integration (see "Current Environment" section)

### Minikube fails to start
**Problem**: "Ensure your Docker is running and is healthy"
**Solution**: Verify Docker Desktop is running and WSL2 integration is enabled

### Pods not starting
**Problem**: Pods stuck in Pending/CrashLoopBackOff state
**Solution**: Check pod events and logs
```bash
minikube kubectl -- describe pod <pod-name> -n phase-v-app
minikube kubectl -- logs <pod-name> -n phase-v-app
```

### Services not accessible
**Problem**: Cannot connect to service ports
**Solution**: Use port-forward
```bash
minikube kubectl -- port-forward -n phase-v-app svc/<service> <port>
```

## Next Steps

1. **Enable Docker WSL2 Integration** (5 minutes on Windows host)
2. **Run setup script**: `bash ./scripts/setup-minikube.sh`
3. **Deploy services**: `bash ./scripts/deploy-minikube.sh`
4. **Verify deployment**: `bash ./scripts/verify-deployment.sh`
5. **Access applications**: Use port-forward commands above

## Documentation

- Deployment Report: `/tmp/DEPLOYMENT_REPORT.md`
- Prompt History Record: `history/prompts/001-phase-v-deployment/7-phase-v-minikube-deployment.misc.prompt.md`

---

**Created**: 2026-02-03  
**Status**: Ready for deployment  
**Estimated Time to Deployment**: 15-20 minutes (after Docker WSL2 setup)
