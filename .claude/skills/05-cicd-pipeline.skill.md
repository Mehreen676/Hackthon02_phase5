🛠️ Skill 5: CI/CD Pipeline (GitHub Actions)
File: skills/phase5_cicd_setup.skill
Maqsad: Automatic deployment setup karna.

Skill: Setup CI/CD for Cloud Deployment

Role: DevOps Specialist

Context:We need a GitHub Action workflow that builds Docker images and deploys to the cloud cluster.

Instructions:

Create .github/workflows/deploy-cloud.yml.
Trigger: Push to main branch.
Steps:
Checkout code.
Login to Docker Registry (use ghcr.io or dockerhub).
Build & Push images for frontend, backend, and worker.
Setup kubectl context for the cloud provider (use secrets).
Run helm upgrade --install command to update the release.
Ensure secrets for Kubeconfig are stored in GitHub Repo Secrets.
Output:The complete GitHub Actions YAML workflow file.