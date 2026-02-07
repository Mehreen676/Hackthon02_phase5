Hackathon II — Phase 5 (Cloud-Ready Deployment)
🔎 Judge Quick View (Phase 5)

Live Frontend (Azure AKS): http://20.204.202.125/

Backend: FastAPI deployed on Azure Kubernetes Service (AKS)

Database: Neon PostgreSQL (SSL-enabled)

AI Chatbot: OpenAI Agents SDK + MCP tools

Secrets: Azure Key Vault + CSI Driver

Runtime: Kubernetes + Dapr

Kafka: Redpanda Cloud (producer → consumer demo completed)

This is a real cloud deployment on Azure AKS.

Overview

This repository represents Phase 5 of Hackathon II.

All core requirements from Phase 1 to Phase 4 have been successfully completed.
Phase 5 focuses on real cloud deployment, cloud-native architecture, secure secret management, and event-driven systems using Kubernetes principles.

This is not a mock or simulated setup — the application is deployed and running on Microsoft Azure Kubernetes Service (AKS).

🌐 Live Deployment (Azure)

Frontend (Azure AKS – Public LoadBalancer):
👉 http://20.204.202.125/

Backend:
Deployed as a separate service on Azure AKS and accessed by the frontend using environment-based configuration.

Backend runs on Azure AKS behind a LoadBalancer service.
For security and flexibility reasons, the backend service IP is not hard-coded in documentation.

Project Summary

A full-stack Todo application with an AI-powered chatbot that allows users to manage tasks using natural language commands.

The system is fully containerized, deployed on Kubernetes, and extended with cloud-grade components such as Azure Key Vault, Dapr, and Kafka (Redpanda Cloud).

Phase-Wise Breakdown
Phase 1 — Console Application

Python-based Todo application

In-memory task storage

CLI-based task management

Phase 2 — Full-Stack Application

Frontend: Next.js

Backend: FastAPI

REST APIs for task management

Persistent database using Neon PostgreSQL

Basic authentication flow

Phase 3 — AI Chatbot

AI-powered Todo chatbot

Natural language commands:

add buy milk
list
complete buy milk


Integrated with backend task APIs

Implemented using:

OpenAI Agents SDK

MCP tools (add / list / delete / complete / stats)

Phase 4 — Containerization & Kubernetes

Dockerized frontend and backend

Helm charts created for both services

Kubernetes manifests prepared

Local Kubernetes deployment tested using Minikube

Phase 5 — Cloud-Ready Deployment (Current Phase)
☁️ Cloud Kubernetes (Azure AKS)

Azure Kubernetes Service (AKS) cluster created

Frontend and backend deployed as separate Kubernetes services

Public LoadBalancer used for frontend access

Kubernetes namespace isolation

Internal service discovery using Kubernetes DNS

🔐 Secure Secret Management

Azure Key Vault created

Secrets stored securely (e.g. OpenAI API Key)

AKS CSI Secrets Store Driver enabled

Secrets mounted directly inside pods

Managed Identity configured and verified

🧩 Dapr (Distributed Application Runtime)

Dapr installed on AKS cluster

Namespace enabled for Dapr

Sidecar injection verified

Dapr Secret Store configured

Secrets successfully retrieved via Dapr API (proof-based)

📡 Kafka / Event Streaming (Redpanda)
Local Kafka Demo

Redpanda Kafka-compatible broker run using Docker

Topic created: task-events

Producer and consumer verified locally

Cloud Kafka Demo (Redpanda Cloud)

Redpanda Cloud cluster created

Topic created: task-events

Secure authentication using SASL_SSL + SCRAM-SHA-256

User and ACLs configured

Producer → Cloud Kafka → Consumer flow demonstrated

Event successfully published and consumed (terminal proof)

⚙️ Application Readiness

Environment-based configuration

Production-style CORS handling

SSL-safe database connection

AI chatbot fully functional in cloud environment

❌ Optional / Bonus Features (Not Required)

The following enterprise-level features were intentionally skipped or kept demo-level, as they are not mandatory for Phase 5 grading:

CI/CD pipelines (GitHub Actions / Azure Pipelines)

Horizontal Pod Autoscaling (HPA)

HTTPS / Ingress + TLS

Service Mesh

Advanced Kafka microservices (reminder engine, audit service)

Skipping these does not affect grading.

📁 Folder Structure (Exact as in Repository)
hackathon-ii-phase5-cloud/
│
├── .claude/
├── .spec-kit/
├── .specify/
│
├── backend/
├── frontend/
├── helm/
├── k8s/
├── specs/
│
├── node_modules/
├── windows-amd64/
│
├── consumer.py
├── producer.py
├── consumer_cloud.py
├── producer_cloud.py
├── consumer_cloud_ck.py
├── producer_cloud_ck.py
├── docker-compose.redpanda.yml
│
├── Dockerfile
├── kv-backend.yaml
├── spc-kv-mehreen-asghar.yaml
│
├── helm-lint-proof.txt
├── PHASE5-SUMMARY.txt
│
├── README.md
├── .gitignore
├── AGENTS.md
├── CLAUDE.md
├── body.json
├── package.json
└── package-lock.json

How to Use (High-Level)

Open the frontend URL:
👉 http://20.204.202.125/

Sign in to the dashboard

Manage todos via UI

Use chatbot commands:

add read book
list
complete read book

👩‍⚖️ Phase 5 — Evaluation Summary

✔ Real Azure AKS deployment

✔ Secure secret management via Azure Key Vault

✔ Dapr runtime verified

✔ Kafka (Redpanda Cloud) event streaming demo completed

✔ AI chatbot functional in cloud

Final Status

✅ Phase 5 successfully completed
✅ Cloud-ready, production-aligned submission
✅ Meets all Hackathon II requirements

Author

Mehreen Asghar
Hackathon II Participant