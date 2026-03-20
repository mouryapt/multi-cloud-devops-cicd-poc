# multi-cloud-devops-cicd-poc

**Multi-Cloud DevOps CI/CD POC** — AWS / Azure / GCP

A proof-of-concept demonstrating production-grade DevOps practices across all three major cloud platforms (AWS, Azure, GCP), with unified Terraform IaC, CI/CD pipeline automation, and SQL/NoSQL database configuration for a digital marketing CRM use case.

---

## Overview

This POC simulates the infrastructure and pipeline patterns required for a cloud-native CRM system deployed across AWS, Azure, and GCP — matching the architecture needs of a digital marketing organisation running multi-cloud operations.

### What This Demonstrates

| Capability | Implementation |
|---|---|
| Multi-cloud IaC | Terraform modules for AWS, Azure, and GCP with unified variable patterns |
| CI/CD pipelines | Pipeline configurations for GitHub Actions (AWS), Azure Pipelines (Azure), and GCP Cloud Build |
| SQL databases | PostgreSQL (AWS RDS), Azure Database for PostgreSQL, GCP Cloud SQL — schema + migration tooling |
| NoSQL databases | DynamoDB (AWS), Cosmos DB (Azure), Firestore (GCP) — write/read pattern abstractions |
| Container deployment | Dockerfile + Kubernetes manifests for EKS, AKS, and GKE deployments |
| Cross-cloud monitoring | Unified health-check and alerting patterns across CloudWatch, Azure Monitor, GCP Ops Suite |
| Infrastructure validation | pytest-based test suite validating Terraform plans and cloud config logic |

---

## Repository Structure

```
multi-cloud-devops-cicd-poc/
├── terraform/
│   ├── aws/              # AWS VPC, EC2, RDS, DynamoDB, EKS modules
│   ├── azure/            # Azure Resource Group, AKS, PostgreSQL, Cosmos DB modules
│   └── gcp/              # GCP VPC, GKE, Cloud SQL, Firestore modules
├── cicd/
│   ├── github-actions/   # GitHub Actions workflow for AWS deployments
│   ├── azure-pipelines/  # Azure Pipelines YAML for Azure deployments
│   └── cloud-build/      # GCP Cloud Build config for GCP deployments
├── kubernetes/
│   ├── aws-eks/          # EKS deployment manifests
│   ├── azure-aks/        # AKS deployment manifests
│   └── gcp-gke/          # GKE deployment manifests
├── databases/
│   ├── sql/              # Schema definitions and migration scripts
│   └── nosql/            # NoSQL data model definitions
├── app/
│   └── crm_api/          # Sample CRM API application (Flask)
├── monitoring/
│   └── health_checks/    # Cross-cloud health check scripts
├── tests/                # pytest test suite (30+ tests)
├── Dockerfile
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Prerequisites

- Python 3.9+
- Terraform 1.5+
- Docker
- kubectl
- AWS CLI / Azure CLI / gcloud CLI (for live deployment)

---

## Running Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

Tests validate Terraform module structure, CI/CD pipeline YAML syntax, database schema logic, container configuration, and cross-cloud abstraction patterns — all without requiring live cloud credentials.

---

## Key Architecture Decisions

1. **Unified Terraform variable schema** — all three cloud provider modules accept the same variable names (`environment`, `region`, `db_name`, `cluster_size`) enabling consistent parameterisation
2. **Provider-agnostic CI/CD patterns** — each pipeline config follows the same stages: lint → test → build → push → deploy
3. **Database abstraction layer** — `databases/` contains a Python abstraction that routes SQL/NoSQL calls to the appropriate cloud provider backend
4. **CRM use case** — the sample app models a contact management system with user profiles (SQL) and interaction events (NoSQL) — representative of the digital marketing domain

---

## Cloud Architecture

```
Digital Marketing CRM — Multi-Cloud Architecture

  AWS                    Azure                   GCP
  ─────────────          ─────────────           ─────────────
  EKS (API)         →    AKS (Frontend)     →    GKE (Jobs)
  RDS PostgreSQL         Azure PostgreSQL         Cloud SQL
  DynamoDB               Cosmos DB               Firestore
  CloudWatch             Azure Monitor           GCP Operations
  GitHub Actions CI      Azure Pipelines CI      Cloud Build CI
```

---

## Author

Mourya Padmanabhuni — DevOps Engineer
GitHub: https://github.com/mouryapt
LinkedIn: https://www.linkedin.com/in/mourya-padmanabhuni/
