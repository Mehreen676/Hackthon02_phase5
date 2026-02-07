# Quickstart Guide: Phase V - Advanced Cloud Deployment

**Feature**: Phase V Specification | **Created**: 2026-02-03

## Local Development (Minikube)

This guide walks through setting up the entire Phase V stack (frontend, backend, Kafka, Dapr, PostgreSQL, Redis) on Minikube.

### Prerequisites

- **Docker Desktop** or equivalent container runtime
- **Minikube** 1.28+
- **kubectl** 1.24+
- **Helm** 3.10+
- **Dapr CLI** 1.12+
- **4GB RAM** available for Minikube
- **Python 3.11+** (for backend development)
- **Node.js 18+** (for frontend development)

### Installation (macOS with Homebrew)

```bash
# Install prerequisites
brew install minikube kubectl helm python@3.11 node

# Install Dapr CLI
curl -fsSL https://raw.githubusercontent.com/dapr/cli/master/install/install.sh | /bin/bash

# Verify installations
minikube version
kubectl version --client
helm version
dapr --version
```

### Step 1: Start Minikube Cluster

```bash
# Start Minikube with sufficient resources
minikube start \
  --memory 4096 \
  --cpus 2 \
  --disk-size 20GB \
  --driver docker \
  --kubernetes-version 1.28

# Enable Ingress addon (for frontend access)
minikube addons enable ingress

# Verify cluster is running
kubectl cluster-info
kubectl get nodes
```

**Expected output**:
```
NAME       STATUS   ROLES           AGE   VERSION
minikube   Ready    control-plane   2m    v1.28.0
```

### Step 2: Install Dapr Control Plane

```bash
# Initialize Dapr in Kubernetes
dapr init -k --runtime-version 1.12.0

# Wait for Dapr system pods to be ready
kubectl wait --for=condition=ready pod \
  -l app=dapr-operator \
  -n dapr-system \
  --timeout=300s

# Verify Dapr installation
kubectl get pods -n dapr-system
dapr status -k
```

**Expected pods**:
- dapr-operator
- dapr-sentry
- dapr-placement
- dapr-sidecar-injector

### Step 3: Install Kafka (Redpanda)

```bash
# Add Redpanda Helm repo
helm repo add redpanda https://charts.redpanda.com
helm repo update

# Install Redpanda (Kafka-compatible)
helm install redpanda redpanda/redpanda \
  --namespace kafka \
  --create-namespace \
  --values - << EOF
image:
  repository: redpandadata/redpanda
  tag: v23.3.0

resources:
  requests:
    cpu: 100m
    memory: 256Mi

storage:
  size: 5Gi

replicas: 1
EOF

# Wait for Redpanda to be ready
kubectl wait --for=condition=ready pod \
  -l app.kubernetes.io/instance=redpanda \
  -n kafka \
  --timeout=300s

# Verify Kafka is running
kubectl get pods -n kafka
```

**Expected pods**: 1x redpanda pod, 1x console pod (optional)

### Step 4: Install PostgreSQL & Redis

```bash
# Create postgres namespace
kubectl create namespace data

# Install PostgreSQL via Helm (bitnami chart)
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo update

helm install postgres bitnami/postgresql \
  --namespace data \
  --set auth.password=todoadmin \
  --set primary.persistence.size=5Gi

# Install Redis via Helm
helm install redis bitnami/redis \
  --namespace data \
  --set auth.password=redispass \
  --set replica.persistence.size=2Gi \
  --set master.persistence.size=2Gi

# Wait for services
kubectl wait --for=condition=ready pod \
  -l app.kubernetes.io/name=postgresql \
  -n data \
  --timeout=300s

kubectl wait --for=condition=ready pod \
  -l app.kubernetes.io/name=redis \
  -n data \
  --timeout=300s

# Verify databases are running
kubectl get pods -n data
```

### Step 5: Create Dapr Component Configurations

```bash
# Create Dapr namespace
kubectl create namespace dapr-components

# Create Dapr Pub/Sub component (Kafka via Redpanda)
kubectl apply -f - << 'EOF'
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: task-pubsub
  namespace: dapr-components
spec:
  type: pubsub.apache.kafka
  version: v1
  metadata:
  - name: brokers
    value: "redpanda.kafka.svc.cluster.local:9092"
  - name: consumerGroup
    value: "task-service"
  - name: version
    value: "3.x"
EOF

# Create Dapr State Store component (Redis)
kubectl apply -f - << 'EOF'
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: statestore
  namespace: dapr-components
spec:
  type: state.redis
  version: v1
  metadata:
  - name: redisHost
    value: "redis-master.data.svc.cluster.local:6379"
  - name: redisPassword
    secretKeyRef:
      name: redis
      key: redis-password
EOF

# Create Dapr Secrets component (Kubernetes Secrets)
kubectl apply -f - << 'EOF'
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kubernetes
  namespace: dapr-components
spec:
  type: secretstores.kubernetes
  version: v1
EOF

# Verify components are registered
kubectl get components -n dapr-components
```

### Step 6: Create Application Secrets

```bash
# Create secret for database credentials
kubectl create secret generic todo-secrets \
  --from-literal=db-url=postgresql://postgres:todoadmin@postgres.data.svc.cluster.local:5432/todo_db \
  --from-literal=redis-password=redispass \
  -n default

# Verify secret
kubectl get secrets -n default
```

### Step 7: Build & Deploy Backend

```bash
# Point Docker to Minikube's Docker daemon
eval $(minikube docker-env)

# Build backend image in Minikube
cd backend
docker build -t todo-backend:latest .

# Create Kubernetes deployment for backend
kubectl apply -f - << 'EOF'
apiVersion: v1
kind: ConfigMap
metadata:
  name: backend-config
data:
  DATABASE_URL: "postgresql://postgres:todoadmin@postgres.data.svc.cluster.local:5432/todo_db"
  DAPR_PUBSUB_NAME: "task-pubsub"
  DAPR_STATE_STORE: "statestore"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: todo-backend
spec:
  replicas: 1
  selector:
    matchLabels:
      app: todo-backend
  template:
    metadata:
      labels:
        app: todo-backend
      annotations:
        dapr.io/enabled: "true"
        dapr.io/app-id: "todo-backend"
        dapr.io/app-port: "8000"
    spec:
      containers:
      - name: backend
        image: todo-backend:latest
        imagePullPolicy: Never
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: backend-config
        resources:
          requests:
            cpu: 100m
            memory: 256Mi
---
apiVersion: v1
kind: Service
metadata:
  name: todo-backend
spec:
  selector:
    app: todo-backend
  ports:
  - port: 8000
    targetPort: 8000
  type: ClusterIP
EOF

# Wait for backend to be ready
kubectl wait --for=condition=ready pod \
  -l app=todo-backend \
  --timeout=300s

# Verify backend is running
kubectl get pods
kubectl logs -f deployment/todo-backend
```

**Expected output**: FastAPI app running on 0.0.0.0:8000

### Step 8: Build & Deploy Frontend

```bash
# Build frontend image
cd frontend
docker build -t todo-frontend:latest .

# Create Kubernetes deployment for frontend
kubectl apply -f - << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: todo-frontend
spec:
  replicas: 1
  selector:
    matchLabels:
      app: todo-frontend
  template:
    metadata:
      labels:
        app: todo-frontend
    spec:
      containers:
      - name: frontend
        image: todo-frontend:latest
        imagePullPolicy: Never
        ports:
        - containerPort: 3000
        env:
        - name: NEXT_PUBLIC_API_URL
          value: "http://localhost:8000"
        resources:
          requests:
            cpu: 100m
            memory: 256Mi
---
apiVersion: v1
kind: Service
metadata:
  name: todo-frontend
spec:
  selector:
    app: todo-frontend
  ports:
  - port: 3000
    targetPort: 3000
  type: LoadBalancer
EOF

# Wait for frontend to be ready
kubectl wait --for=condition=ready pod \
  -l app=todo-frontend \
  --timeout=300s
```

### Step 9: Port Forward to Access Frontend Locally

```bash
# Forward frontend port
kubectl port-forward svc/todo-frontend 3000:3000 &

# Forward backend port (for direct API testing)
kubectl port-forward svc/todo-backend 8000:8000 &

# Access frontend at http://localhost:3000
open http://localhost:3000
```

### Step 10: Verify End-to-End

```bash
# 1. Check all pods are running
kubectl get pods

# 2. Check Dapr sidecars are injected
kubectl describe pod -l app=todo-backend | grep -A 20 "Containers:"

# 3. Create a task via API
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Task",
    "description": "Testing Phase V deployment",
    "priority": "High",
    "due_date": "2026-02-10T17:00:00Z"
  }'

# 4. Verify event was published to Kafka
kubectl exec -it deployment/redpanda -n kafka -- \
  rpk topic consume task-events --from-beginning --num 1

# 5. Check logs for event publishing
kubectl logs deployment/todo-backend | grep "task-created"
```

### Troubleshooting

| Issue | Diagnosis | Solution |
|-------|-----------|----------|
| Pod crashes with "ImagePullBackOff" | Image not found in Minikube | Run `eval $(minikube docker-env)` before docker build |
| Dapr sidecar not injecting | Namespace not labeled | Label namespace: `kubectl label namespace default dapr.io/enabled=true` |
| "Connection refused" to backend | Service not ready | Check `kubectl logs deployment/todo-backend` for startup errors |
| PostgreSQL connection errors | Wrong credentials | Verify secret: `kubectl get secret todo-secrets -o yaml` |
| Kafka brokers not reachable | DNS issue | Test from pod: `kubectl run -it --rm debug --image=busybox -- wget -O- http://redpanda.kafka:9092/` |

---

## Cloud Deployment (Azure AKS)

### Prerequisites

- **Azure CLI** installed and authenticated (`az login`)
- **Azure subscription** with sufficient quota
- **Helm 3.10+**, **kubectl 1.24+**, **Dapr CLI 1.12+**

### Step 1: Provision AKS Cluster

```bash
# Set variables
RESOURCE_GROUP=phase5-rg
CLUSTER_NAME=phase5-cluster
LOCATION=eastus
NODE_COUNT=3

# Create resource group
az group create \
  --name $RESOURCE_GROUP \
  --location $LOCATION

# Create AKS cluster
az aks create \
  --resource-group $RESOURCE_GROUP \
  --name $CLUSTER_NAME \
  --node-count $NODE_COUNT \
  --vm-set-type VirtualMachineScaleSets \
  --load-balancer-sku standard \
  --enable-managed-identity \
  --network-plugin azure

# Get credentials
az aks get-credentials \
  --resource-group $RESOURCE_GROUP \
  --name $CLUSTER_NAME \
  --overwrite-existing

# Verify cluster access
kubectl cluster-info
```

### Step 2: Install Dapr on Cloud Cluster

```bash
# Initialize Dapr (same as Minikube)
dapr init -k --runtime-version 1.12.0

# Verify Dapr is running
kubectl get pods -n dapr-system
dapr status -k
```

### Step 3: Deploy Kafka (Strimzi Operator)

```bash
# Create Kafka namespace
kubectl create namespace kafka

# Install Strimzi operator
helm repo add strimzi https://strimzi.io/charts
helm repo update

helm install strimzi strimzi/strimzi-kafka-operator \
  --namespace kafka \
  --set replicas=3

# Create Kafka cluster
kubectl apply -f - << 'EOF'
apiVersion: kafka.strimzi.io/v1beta2
kind: Kafka
metadata:
  name: todo-kafka
  namespace: kafka
spec:
  kafka:
    version: 3.6.0
    replicas: 3
    resources:
      requests:
        memory: "512Mi"
        cpu: "100m"
      limits:
        memory: "1Gi"
        cpu: "500m"
    storage:
      type: persistent-claim
      size: 10Gi
    config:
      log.retention.hours: 720
  zookeeper:
    replicas: 3
    storage:
      type: persistent-claim
      size: 5Gi
  entityOperator:
    topicOperator: {}
    userOperator: {}
EOF

# Wait for Kafka cluster to be ready
kubectl wait --for=condition=ready kafka/todo-kafka -n kafka --timeout=600s

# Create topics
kubectl apply -f - << 'EOF'
apiVersion: kafka.strimzi.io/v1beta2
kind: KafkaTopic
metadata:
  name: task-events
  namespace: kafka
spec:
  partitions: 3
  replicas: 3
---
apiVersion: kafka.strimzi.io/v1beta2
kind: KafkaTopic
metadata:
  name: reminders
  namespace: kafka
spec:
  partitions: 1
  replicas: 3
---
apiVersion: kafka.strimzi.io/v1beta2
kind: KafkaTopic
metadata:
  name: task-updates
  namespace: kafka
spec:
  partitions: 3
  replicas: 3
EOF

# Verify topics are created
kubectl get kafkatopic -n kafka
```

### Step 4: Deploy PostgreSQL & Redis (Azure Managed Services)

**Option A: Use managed Azure Database for PostgreSQL + Azure Cache for Redis**

```bash
# Create managed PostgreSQL
az postgres server create \
  --resource-group $RESOURCE_GROUP \
  --name phase5-postgres-$(date +%s) \
  --location $LOCATION \
  --admin-user postgres \
  --admin-password "$(openssl rand -base64 32)" \
  --sku-name B_Gen5_1 \
  --storage-size 51200

# Create managed Redis
az redis create \
  --resource-group $RESOURCE_GROUP \
  --name phase5-redis-$(date +%s) \
  --location $LOCATION \
  --sku Basic \
  --vm-size c0
```

**Option B: Deploy via Helm (if using self-managed)**

```bash
# (Same as Minikube)
helm install postgres bitnami/postgresql --namespace data
helm install redis bitnami/redis --namespace data
```

### Step 5: Deploy Application via Helm

```bash
# Create application namespace
kubectl create namespace todo-app

# Create Docker registry secret (if using private registry)
kubectl create secret docker-registry acr-secret \
  --docker-server=yourregistry.azurecr.io \
  --docker-username=username \
  --docker-password=password \
  -n todo-app

# Deploy via Helm (using cloud values)
helm install todo-app ./helm/todo-app \
  --namespace todo-app \
  --values ./helm/todo-app/values-aks.yaml \
  --set image.registry=yourregistry.azurecr.io \
  --set postgresql.auth.password=$(az postgres server show --resource-group $RESOURCE_GROUP --name phase5-postgres-xxx --query administratorLogin)

# Wait for deployment
kubectl wait --for=condition=ready pod \
  -l app=todo-app \
  -n todo-app \
  --timeout=600s

# Verify all pods are running
kubectl get pods -n todo-app
```

### Step 6: Get Frontend URL

```bash
# Get load balancer IP
kubectl get svc -n todo-app

# Wait for EXTERNAL-IP to be assigned (may take 1-2 minutes)
watch kubectl get svc -n todo-app

# Access frontend via public IP
# e.g., http://<EXTERNAL-IP>:3000
```

### Step 7: Run Smoke Tests

```bash
# Port forward to backend for testing
kubectl port-forward svc/todo-backend 8000:8000 -n todo-app &

# Test API health
curl http://localhost:8000/health

# Test create task
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Cloud Deployment Test",
    "priority": "High"
  }'

# Test list tasks
curl http://localhost:8000/tasks?filter_priority=High
```

### Cleanup

```bash
# Delete AKS cluster
az aks delete \
  --resource-group $RESOURCE_GROUP \
  --name $CLUSTER_NAME \
  --yes

# Delete resource group
az group delete \
  --resource-group $RESOURCE_GROUP \
  --yes
```

---

## GKE and Oracle OKE

Similar deployment steps apply to Google Cloud Platform (GKE) and Oracle Cloud Infrastructure (OKE). Key differences:

- **GKE**: Use `gcloud` CLI instead of `az`; Container Registry instead of ACR
- **Oracle OKE**: Use OCI CLI; OCI Registry for images; OCI Database for managed PostgreSQL/Redis

See [CLOUD_DEPLOYMENT.md](../../docs/CLOUD_DEPLOYMENT.md) for provider-specific instructions.

---

## Next Steps

1. **Run the application**: Access frontend at http://localhost:3000
2. **Create tasks**: Test creating tasks with due dates, priorities, tags
3. **Test event publishing**: Verify Kafka events are being published
4. **Test real-time sync**: Open two browser windows and verify real-time updates
5. **Deploy recurring tasks worker**: Run `/sp.tasks` to generate worker implementation tasks
6. **Deploy reminders service**: Implement Dapr Jobs API for reminder scheduling

---

## Monitoring & Debugging

### View Logs

```bash
# Backend logs
kubectl logs deployment/todo-backend -f

# Frontend logs
kubectl logs deployment/todo-frontend -f

# Dapr sidecar logs
kubectl logs deployment/todo-backend -c daprd -f
```

### Check Service Connectivity

```bash
# Test Dapr Pub/Sub
kubectl exec -it deployment/todo-backend -- \
  curl -X POST http://localhost:3500/v1.0/publish/task-pubsub/task-events \
  -H "Content-Type: application/json" \
  -d '{"event_type":"test"}'

# Test State Store
kubectl exec -it deployment/todo-backend -- \
  curl -X POST http://localhost:3500/v1.0/state/statestore \
  -H "Content-Type: application/json" \
  -d '[{"key":"test","value":"hello"}]'
```

### Monitor Kafka Topics

```bash
# Consume events in real-time
kubectl exec -it deployment/redpanda -n kafka -- \
  rpk topic consume task-events --follow
```

---

**For detailed architecture documentation**, see [plan.md](plan.md) and [data-model.md](data-model.md).
