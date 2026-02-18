# Implementation Plan: Cloud-Native Event-Driven Todo Chatbot Platform

**Branch**: `006-event-driven-platform` | **Date**: 2026-02-12 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/006-event-driven-platform/spec.md`

**Note**: This plan transforms the Phase IV containerized monolith into a Phase V event-driven microservices architecture with Kafka, Dapr, Kubernetes, and full CI/CD automation.

## Summary

Transform the Todo Chatbot from a single-service Docker application into a production-grade, distributed, event-driven, cloud-native platform running on Kubernetes with Dapr runtime abstraction, Kafka event streaming, automated CI/CD pipelines, and comprehensive observability. The system must be deployable with a single command to both local Minikube and cloud Oracle Kubernetes Engine (OKE) with identical architecture and zero manual operations.

**Primary Requirement**: Implement 7 microservices (Chat API, Task Service, Recurring Task Service, Notification Service, Audit Service, WebSocket Sync Service, Frontend) communicating via Kafka events through Dapr Pub/Sub, with advanced task features (recurring tasks, due dates, reminders, priorities, tags, search/filter/sort), real-time updates, and full deployment automation.

**Technical Approach**: Iterative phased delivery (Foundation → Events → Dapr → Local → Cloud → CI/CD → Observability → Hardening) with each phase independently testable and deployable. Use specialized agents for domain-specific implementation (kafka-event-architect, dapr-infra-abstractor, local-k8s-deployer, k8s-prod-deploy, cicd-pipeline-architect, observability-engineer, advanced-todo-features).

## Technical Context

**Language/Version**:
- Backend: Python 3.11+ (FastAPI 0.109+)
- Frontend: TypeScript/JavaScript (Next.js 16+, React 19)
- Infrastructure: YAML (Kubernetes manifests, Helm charts, Dapr components)

**Primary Dependencies**:
- **Backend**: FastAPI, SQLModel, psycopg2-binary, python-jose (JWT), passlib (bcrypt), Dapr SDK (optional)
- **Frontend**: Next.js, React, Better Auth, @chatscope/chat-ui-kit-react, Tailwind CSS
- **Infrastructure**: Kubernetes 1.25+, Helm 3.x, Dapr 1.12+, Kafka/Redpanda, Docker
- **CI/CD**: GitHub Actions
- **Observability**: Prometheus (metrics), structured JSON logs

**Storage**:
- **Primary**: Neon Serverless PostgreSQL (persistent data - tasks, users, conversations)
- **Transient**: Dapr state store backed by Redis (optional, for session state)
- **Events**: Kafka/Redpanda (event streaming, 7-day retention)

**Testing**:
- **Backend**: pytest (unit, integration)
- **Frontend**: Jest, React Testing Library (unit, component)
- **System**: Kubernetes smoke tests (pod health, event flow, scaling)
- **CI/CD**: Automated pipeline tests

**Target Platform**:
- **Local**: Minikube on Docker Desktop (Linux/macOS/Windows WSL2)
- **Cloud**: Oracle Kubernetes Engine (OKE) on Oracle Cloud Infrastructure
- **Container Runtime**: Docker (local), containerd (OKE)

**Project Type**: Distributed microservices web application (frontend + multiple backend services)

**Performance Goals**:
- API latency: <500ms p95 for synchronous endpoints
- Event processing: <500ms from publish to consumer processing
- Event throughput: 1000 events/second without message loss
- Startup time: <60 seconds from pod creation to readiness
- Real-time updates: <2 seconds from event to UI update

**Constraints**:
- Stateless services only (no in-memory session state)
- Event-driven communication only (no direct HTTP between services except via Dapr)
- Dapr abstraction mandatory (no direct Kafka/Redis clients in application code)
- Single-command deployment (helm install only, no manual kubectl)
- Zero manual operations (CI/CD fully automated)
- Local-to-cloud parity (same Helm charts, different values.yaml)

**Scale/Scope**:
- **Users**: 10,000 concurrent users (target)
- **Services**: 7 microservices + Kafka + Dapr sidecars
- **Events**: 1000 events/second sustained
- **Replicas**: 1 replica local, 2-10 replicas cloud (autoscaling)
- **Codebase**: ~15,000 LOC (backend + frontend + infrastructure)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

[Gates determined based on constitution file]

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
# [REMOVE IF UNUSED] Option 1: Single project (DEFAULT)
src/
├── models/
├── services/
├── cli/
└── lib/

tests/
├── contract/
├── integration/
└── unit/

# [REMOVE IF UNUSED] Option 2: Web application (when "frontend" + "backend" detected)
backend/
├── src/
│   ├── models/
│   ├── services/
│   └── api/
└── tests/

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   └── services/
└── tests/

# [REMOVE IF UNUSED] Option 3: Mobile + API (when "iOS/Android" detected)
api/
└── [same as backend above]

ios/ or android/
└── [platform-specific structure: feature modules, UI flows, platform tests]
```

**Structure Decision**: [Document the selected structure and reference the real
directories captured above]

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |

[Gates determined based on constitution v4.0.0]

### Principle I: Cloud-Native First
✅ **PASS** - All services containerized with Kubernetes orchestration, Helm charts for deployment, health probes configured, resource limits defined, horizontal scaling supported.

### Principle II: Event-Driven by Default
✅ **PASS** - All task mutations emit events to Kafka via Dapr Pub/Sub, services communicate asynchronously, no direct HTTP calls between services.

### Principle III: Stateless Services
✅ **PASS** - All services stateless, state externalized to Neon PostgreSQL and Dapr state store, no in-memory session storage, supports horizontal scaling.

### Principle IV: Loose Coupling
✅ **PASS** - Services communicate only via events or Dapr service invocation, each service owns its data, no shared databases, independent deployability.

### Principle V: Replaceable Infrastructure
✅ **PASS** - Dapr abstraction mandatory for all infrastructure (Pub/Sub, state store, service invocation), no direct Kafka/Redis clients in application code, infrastructure swappable via Dapr component YAML changes.

### Principle VI: Security by Default
✅ **PASS** - JWT authentication enforced on all endpoints, user isolation via user_id filtering, secrets in Kubernetes Secrets, HTTPS for external endpoints, non-root containers.

### Principle VII: Spec-Driven Development
✅ **PASS** - Following Specify → Plan → Tasks → Implement workflow, all decisions traceable to spec, using specialized agents for implementation.

### Principle VIII: Reproducible Deployment
✅ **PASS** - Single-command deployment (helm install), no manual steps, scriptable setup, documented dependencies, system recovers after cluster recreation.

### Principle IX: Automation Over Manual Ops
✅ **PASS** - GitHub Actions CI/CD pipelines for build/test/deploy, no manual builds or deployments, Helm for all deployments, Infrastructure as Code only.

### Principle X: Local → Cloud Parity
✅ **PASS** - Same Helm charts for Minikube and OKE, same Docker images, same Dapr components, only values.yaml differences for environment-specific settings.

### Principle XI: Observability Built-In
✅ **PASS** - Health check endpoints on all services, structured JSON logs to stdout/stderr, Prometheus-compatible metrics endpoints, liveness/readiness probes configured.

### Principle XII: Performance Standards
✅ **PASS** - Startup time <60s, API latency <500ms p95, async event processing, horizontal scaling supported, no blocking operations in request path.

**Overall Status**: ✅ ALL GATES PASSED - No constitution violations. Plan fully compliant with Phase V principles.

## Project Structure

### Documentation (this feature)

```text
specs/006-event-driven-platform/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output - architectural decisions
├── data-model.md        # Phase 1 output - entity schemas
├── quickstart.md        # Phase 1 output - deployment guide
├── contracts/           # Phase 1 output - API contracts and event schemas
│   ├── events/          # Event schemas (task.created, task.updated, etc.)
│   ├── api/             # REST API contracts (OpenAPI specs)
│   └── dapr/            # Dapr component configurations
├── checklists/          # Quality validation checklists
│   └── requirements.md  # Specification quality checklist (already created)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
# Microservices Architecture (Phase V)

services/
├── chat-api/                    # Chat API Service (FastAPI)
│   ├── src/
│   │   ├── main.py             # FastAPI app with Dapr integration
│   │   ├── models/             # SQLModel entities
│   │   ├── api/                # REST endpoints
│   │   ├── events/             # Event publishers (via Dapr)
│   │   └── mcp/                # MCP tools for chatbot
│   ├── Dockerfile
│   ├── requirements.txt
│   └── tests/
│
├── task-service/                # Task Service (FastAPI)
│   ├── src/
│   │   ├── main.py             # FastAPI app with Dapr integration
│   │   ├── models/             # Task entities
│   │   ├── api/                # Task CRUD endpoints
│   │   ├── events/             # Event publishers and consumers
│   │   └── services/           # Business logic (search, filter, sort)
│   ├── Dockerfile
│   ├── requirements.txt
│   └── tests/
│
├── recurring-service/           # Recurring Task Service (FastAPI)
│   ├── src/
│   │   ├── main.py             # FastAPI app with Dapr Jobs API
│   │   ├── models/             # Recurrence rules
│   │   ├── scheduler/          # Dapr Jobs API integration
│   │   ├── events/             # Event consumers (task.completed)
│   │   └── services/           # Recurrence logic
│   ├── Dockerfile
│   ├── requirements.txt
│   └── tests/
│
├── notification-service/        # Notification Service (FastAPI)
│   ├── src/
│   │   ├── main.py             # FastAPI app with Dapr integration
│   │   ├── models/             # Reminder entities
│   │   ├── scheduler/          # Dapr Jobs API for reminders
│   │   ├── events/             # Event consumers (task.created, task.updated)
│   │   └── services/           # Notification logic
│   ├── Dockerfile
│   ├── requirements.txt
│   └── tests/
│
├── audit-service/               # Audit Service (FastAPI)
│   ├── src/
│   │   ├── main.py             # FastAPI app with Dapr integration
│   │   ├── models/             # Audit log entities
│   │   ├── events/             # Event consumers (all events)
│   │   └── services/           # Audit logging
│   ├── Dockerfile
│   ├── requirements.txt
│   └── tests/
│
└── websocket-service/           # WebSocket Sync Service (FastAPI)
    ├── src/
    │   ├── main.py             # FastAPI WebSocket server
    │   ├── events/             # Event consumers (all task events)
    │   └── services/           # WebSocket broadcast
    ├── Dockerfile
    ├── requirements.txt
    └── tests/

frontend/                        # Frontend (Next.js 16)
├── app/                        # Next.js App Router
│   ├── (auth)/                 # Auth pages (login, signup)
│   ├── (dashboard)/            # Dashboard pages (tasks, chat)
│   └── api/                    # API routes (Better Auth)
├── components/                 # React components
│   ├── tasks/                  # Task list, task item, filters
│   ├── chat/                   # Chatbot interface
│   └── ui/                     # Shared UI components
├── lib/                        # Utilities
│   ├── api.ts                  # API client
│   ├── auth.ts                 # Auth utilities
│   └── websocket.ts            # WebSocket client
├── Dockerfile
├── package.json
└── tests/

backend/                         # Legacy backend (to be migrated)
├── src/                        # Existing FastAPI code
└── ...                         # (will be split into services/)

charts/                          # Helm charts
├── todo-app/                   # Main Helm chart
│   ├── Chart.yaml
│   ├── values.yaml             # Base values
│   ├── values-dev.yaml         # Minikube values
│   ├── values-prod.yaml        # OKE values
│   ├── templates/
│   │   ├── chat-api/           # Chat API deployment, service
│   │   ├── task-service/       # Task Service deployment, service
│   │   ├── recurring-service/  # Recurring Service deployment, service
│   │   ├── notification-service/ # Notification Service deployment, service
│   │   ├── audit-service/      # Audit Service deployment, service
│   │   ├── websocket-service/  # WebSocket Service deployment, service
│   │   ├── frontend/           # Frontend deployment, service, ingress
│   │   ├── kafka/              # Kafka/Redpanda deployment (dev only)
│   │   ├── redis/              # Redis deployment (Dapr state store)
│   │   ├── dapr-components/    # Dapr component configs
│   │   ├── configmap.yaml      # Non-sensitive config
│   │   ├── secret.yaml         # Sensitive config
│   │   └── hpa.yaml            # Horizontal Pod Autoscaler
│   └── ...
└── ...

dapr-components/                 # Dapr component definitions
├── pubsub-kafka.yaml           # Kafka Pub/Sub component
├── statestore-redis.yaml       # Redis state store component
├── secrets-kubernetes.yaml     # Kubernetes Secrets component
└── ...

.github/
└── workflows/
    ├── build-and-deploy.yml    # Main CI/CD pipeline
    ├── build-images.yml        # Docker image builds
    ├── deploy-staging.yml      # Staging deployment
    └── deploy-production.yml   # Production deployment

docs/                            # Documentation
├── architecture.md             # Architecture diagrams
├── event-schemas.md            # Event schema documentation
├── deployment.md               # Deployment guide
└── troubleshooting.md          # Troubleshooting guide
```

**Structure Decision**: Microservices architecture with 7 independent services (chat-api, task-service, recurring-service, notification-service, audit-service, websocket-service, frontend). Each service has its own Dockerfile, dependencies, and tests. Services communicate via Kafka events through Dapr Pub/Sub. Helm charts manage all deployments with environment-specific values files. CI/CD pipelines automate build, test, and deployment.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

**Status**: No violations - all constitution principles satisfied. No complexity justification required.

