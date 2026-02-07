🛠️ Skill 4: Kubernetes Helm Chart Generator
File: skills/phase5_helm_generator.skill
Maqsad: K8s deployment ke liye Helm charts banana.

Skill: Generate Phase 5 Helm Charts

Role: DevOps Engineer

Context:We need to deploy the complex stack (Frontend, Backend, Worker) to Kubernetes with Dapr.

Instructions:

Create a directory structure helm/todo-app/.
Generate Chart.yaml with metadata.
Generate values.yaml with configurable:
Image tags (frontend, backend, worker).
Replicas.
Service ports.
Create Kubernetes Deployment templates in templates/:
frontend-deployment.yaml: Next.js container + Dapr sidecar enabled.
backend-deployment.yaml: FastAPI container + Dapr sidecar enabled.
worker-deployment.yaml: Recurring worker container + Dapr sidecar enabled.
Ensure Dapr annotations are correct (dapr.io/enabled: "true", dapr.io/app-port: "8000").
Output:The complete Helm chart directory structure and YAML files.