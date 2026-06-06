---
title: RIG App Studio — Full Production Build Blueprint (Scalable Architecture & DevOps Capabilities)
tags:
  - "DevOps"
  - "RIG App Studio"
  - "Production Architecture"
createdAt: Thu Jun 04 2026 14:54:54 GMT-0600 (Mountain Daylight Time)
updatedAt: Thu Jun 04 2026 14:54:55 GMT-0600 (Mountain Daylight Time)
---


A complete capabilities map for turning **RIG App Studio** into a platform that can build, deploy, and operate scalable production applications. Every section is derived from the *DevOps from Zero to Hero* lifecycle (Plan → Code → Build → Test → Release → Deploy → Operate → Monitor) and translated into concrete features RIG App Studio should support.



---


## 1. The Production Stack (Baseline RIG must support)
Mirror the proven, modern stack so every app RIG generates is production-ready by default:

| Layer | Tool | Purpose |
| --- | --- | --- |
| Runtime/API | Node.js + Express | Backend API foundation |
| Database | Postgres via **Neon DB** (serverless) | Cloud-native, works locally too |
| ORM | **Drizzle ORM** | Type-safe DB queries |
| Validation | **Zod** | Request/schema validation |
| Logging | **Winston** | Structured logging |
| Security | **Arcjet** | Real-time bot/spam/abuse protection + rate limiting |
| Containerization | **Docker** (multi-stage) | Consistent dev + prod environments |
| Orchestration | **Kubernetes** | Scale & self-heal containers |
| Testing | **Jest** + **Supertest** | Unit + HTTP/integration tests |
| CI/CD | **GitHub Actions** | Automated build, test, deploy |
| Code quality | ESLint + Prettier | Clean, maintainable code |

**RIG capability:** scaffold any new project with this stack pre-wired — controllers, routes, services, utils, middleware, and config folders — plus absolute imports configured in `package.json` so the codebase scales cleanly from day one.



---


## 2. Scalable Project Architecture (must-have for RIG-generated apps)
Enforce **separation of concerns** so AI agents and humans can extend apps without breaking them:

- **Controllers** — handle logging, validation, request/response shaping
- **Services** — handle database logic only
- **Routes** — map endpoints to controllers
- **Models** — schema definitions (Drizzle)
- **Middleware** — auth, role-based access, security
- **Config / Utils** — environment + shared helpers
Use absolute imports (`#config/*`, `#controllers/*`, `#services/*`, etc.) defined under an `imports` object in `package.json`. A clean, scalable codebase like this also lets AI agents implement new features more reliably.



---


## 3. Version Control & Collaboration (Plan → Code)
- Git as the backbone: every change is commit → push → pipeline trigger.
- Enforce **branching strategies**, **PR review requirements**, **auto-linting**, and **security scans** as automated rules of the road.
- Infrastructure also lives in Git (TF/YAML files) — change a line, commit, push, and infra updates automatically.
**RIG capability:** built-in Git workflows, PR templates, and policy gates per project.



---


## 4. CI/CD Pipelines (Build → Test → Release → Deploy)
A pipeline automates everything from `git push` to production: `npm install` → `npm test` → `docker build` → `kubectl apply`. Use **GitHub Actions** (deeply integrated, no extra setup).

Pipeline stages to support:

1. **CI (Continuous Integration)** — run unit, integration, end-to-end, and security tests on every push; pipeline stops on failure.
2. **Build** — produce a Docker image (raw code → runs anywhere).
3. **Release** — version, tag, and push the artifact to a registry (Docker Hub / Nexus) so the exact tested build is the one deployed.
4. **CD (Continuous Deployment)** — auto-deploy to staging/production once tests pass.
**RIG capability:** a "Build & Push Docker Image" action that regenerates and repushes an image on every code change, keeping Kubernetes clusters pointed at the correct version. Alternatives to offer: Jenkins, GitLab CI/CD, CircleCI, Azure DevOps.



---


## 5. Containerization with Docker
- **Images** = lightweight standalone executable packages (code + everything needed to run). **Containers** = running instances; spin up as many as you want from one image.
- **Multi-stage Dockerfile** for both production and development.
- **Docker Compose** to define/manage multi-container apps (services, networks, volumes) via one YAML file.
- **Volumes** for persistent data shared between container and host.
- Automate all Docker commands via a **bash deploy script** (`deploy.sh`): use `set -e` to exit on failure, define API name, username, and image variables — turning repeated manual steps into one command.


---


## 6. Kubernetes Orchestration & Horizontal Scaling
Kubernetes schedules, scales, self-heals, and load-balances containers across machines. Core concepts RIG must expose:

- **Cluster** — control plane + worker nodes working as one system.
- **Pods** — smallest deployable unit (usually one container, own IP).
- **ReplicaSets** — keep N pods always running; if one dies, a new one spins up automatically.
- **Deployments** — manage ReplicaSets and enable **rolling updates** (no downtime). Declarative YAML: you describe *what* you want, not *how*.
- **Services** — stable endpoint (permanent IP/DNS) that routes + **load balances** traffic across pod replicas.
- **ConfigMaps & Secrets** — store config (e.g. DB URL) and credentials separately.
- **Health probes** — expose `/healthz` (liveness) and `/readyz` (readiness) endpoints so Kubernetes knows the app is alive and ready.
**Deploy flow:** `kubectl apply -f k8s/` reads the YAML → Deployment creates pods via ReplicaSet → Service sets up routing. Verify with `kubectl get pods -w` and `kubectl get services`.

**Scaling strategies to support:** rolling deployments, **blue-green deployments**, and **canary releases** (test new versions on a small subset of users first).

**Local-to-cloud path:** start with **Minikube** (single-node cluster) for dev/testing; alternatives are **kind** (great for CI/CD) and **K3s** (lightweight). Then replicate the same setup on a real cloud provider's clusters (multi-node) instead of Minikube.



---


## 7. Infrastructure as Code (IaC)
Describe servers, networks, and databases entirely in code, store in Git, review changes, and recreate any environment on demand — predictable and repeatable. If something goes down, rerun the code to rebuild from scratch.

- **Terraform** — general-purpose IaC in HCL across AWS, Azure, GCP (one workflow can create a K8s cluster in AWS, a DB in Azure, storage in GCP) — avoids vendor lock-in.
- **Helm** — package manager for Kubernetes; turns messy YAML into reusable, configurable templates.
- **Pulumi / AWS CloudFormation** — alternatives.
Start with Terraform (all clouds) + Helm (K8s deployments), then go deep on one cloud later.



---


## 8. Cloud Provider Strategy
Almost no company runs physical servers anymore — they rent from **AWS** (most common), **Azure**, or **GCP**. Don't master all three; pick one primary, get comfortable deploying apps, configuring networks, and managing storage. Switching later is easy once you know one well.

**RIG capability:** pluggable cloud targets so a project deploys to the chosen provider's managed Kubernetes service.



---


## 9. Security from Day One
- **Arcjet** middleware for real-time protection: rate limiting, bot detection, spam/abuse blocking.
- Apply **different rate limits per user role** via middleware.
- Log and block bot/rate-limit-exceeded requests, returning `403 Forbidden`.
- **Authentication + role-based access control (RBAC)** middleware so identity drives permissions (no sensitive data passed in the body).
- Security tests scan for vulnerable dependencies and insecure patterns inside the pipeline.


---


## 10. Testing
- **Jest** (~30M weekly downloads) for unit testing; install as dev dependency.
- **Supertest** for high-level HTTP testing while still allowing low-level access.
- Pipeline runs **unit → integration → end-to-end → security** tests; only a fully passing build is marked ready for release.


---


## 11. Operate & Monitor (the loop never stops)
**Operate:** monitor server health, scale horizontally on traffic spikes (e.g. Black Friday 2pm), scale down when idle (2am) to save costs, apply security patches, manage infra config — keeping systems resilient, stable, and performant.

**Monitor:** gather uptime, error rates, latency, CPU, *and* business metrics (orders, signups, revenue). Tools:

- **Sentry** — error + performance tracking (great starting point)
- **Prometheus + Grafana** — custom metrics & dashboards
- **ELK Stack / Datadog** — centralized logs
- **New Relic** — APM
- **PostHog** — product analytics & funnels
Insights loop back to the Plan stage → adjust priorities → cycle repeats. *The right setup means you know about problems before your users do.*



---


## 12. AI-Assisted Build Workflow (RIG's edge)
The course model: **you architect, AI implements.** Once you understand the *why* behind each concept, you turn it into a clear, detailed prompt and let AI agents (e.g. Warp) handle implementation — dockerization, CRUD, auth middleware — fast and correctly.

**RIG capability:** treat each blueprint section above as a promptable module. Because RIG generates a clean, scalable codebase (controllers/services/routes/utils), AI agents can extend it reliably. Iterate: generate a feature → run pipelines → adjust → test → repeat.



---


## RIG App Studio — Capability Checklist
- [ ] Stack scaffolding (Node/Express + Neon Postgres + Drizzle + Zod + Winston + Arcjet)
- [ ] Scalable folder architecture + absolute imports
- [ ] Git workflows, PR gates, auto-lint, security scans
- [ ] GitHub Actions CI/CD with build-and-push-image action
- [ ] Multi-stage Docker + Compose + automated deploy.sh
- [ ] Kubernetes manifests (Deployment, Service, ConfigMap, Secret, probes)
- [ ] Scaling: rolling / blue-green / canary
- [ ] Local K8s (Minikube/kind/K3s) → cloud cluster path
- [ ] IaC with Terraform + Helm, multi-cloud
- [ ] Pluggable cloud targets (AWS/Azure/GCP)
- [ ] Auth + RBAC + Arcjet security middleware
- [ ] Jest + Supertest test suite wired into pipeline
- [ ] Monitoring stack (Sentry/Prometheus/Grafana/Datadog/PostHog)
- [ ] AI prompt-module workflow per capability


