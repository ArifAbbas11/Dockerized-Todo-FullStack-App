# Research: Cloud-Native Event-Driven Todo Chatbot Platform

**Feature**: 006-event-driven-platform
**Date**: 2026-02-12
**Purpose**: Document architectural decisions and research findings for Phase V transformation

## Overview

This document captures the research and architectural decisions made during the planning phase for transforming the Phase IV containerized monolith into a Phase V event-driven microservices platform. Each decision includes options considered, tradeoffs analyzed, and rationale for the final choice.

## Architectural Decisions

### Decision 1: Event Broker - Kafka vs Redpanda

**Options Considered**:

| Option | Pros | Cons |
|--------|------|------|
| **Apache Kafka** | Industry standard, mature ecosystem, extensive documentation, proven at scale, wide tooling support | Heavy resource requirements, complex setup, JVM dependency, slower startup |
| **Redpanda** | Kafka-compatible API, C++ implementation (faster, lower memory), simpler deployment, faster startup, no JVM/Zookeeper | Newer project, smaller community, less mature tooling, fewer managed service options |
| **RabbitMQ** | Lightweight, easy setup, good for simple pub/sub | Not designed for event streaming, no log retention, different paradigm |

**Decision**: **Use Redpanda for local development (Minikube), Kafka for production (OKE)**

**Rationale**:
- Redpanda is Kafka-compatible, so application code works with both
- Redpanda's lower resource footprint is ideal for local Minikube environments (developer laptops)
- Kafka's maturity and managed service availability (Oracle Streaming Service, Confluent Cloud) make it better for production
- Dapr Pub/Sub abstraction makes the swap transparent to application code (just change Dapr component YAML)
- This approach demonstrates infrastructure portability (a key Phase V goal)

**Implementation Notes**:
- Dapr Pub/Sub component configured with `type: pubsub.kafka` (works with both Kafka and Redpanda)
- Local: Redpanda deployed in Minikube via Helm chart
- Cloud: Use Oracle Streaming Service (Kafka-compatible) or self-managed Kafka cluster
- Event retention: 7 days (configurable)
- Replication factor: 1 (local), 3 (production)

---

### Decision 2: Cloud Platform - Oracle Kubernetes Engine (OKE)

**Options Considered**:

| Option | Pros | Cons |
|--------|------|------|
| **Oracle Kubernetes Engine (OKE)** | Managed Kubernetes, Oracle Cloud integration, free tier available, good for hackathon demo | Less popular than AWS/GCP/Azure, smaller ecosystem |
| **AWS EKS** | Most popular, extensive ecosystem, mature managed services | More expensive, complex IAM, vendor lock-in |
| **GCP GKE** | Excellent Kubernetes integration, good developer experience | Expensive, vendor lock-in |
| **Azure AKS** | Good Windows integration, enterprise features | Complex networking, vendor lock-in |

**Decision**: **Oracle Kubernetes Engine (OKE)**

**Rationale**:
- Specified in hackathon requirements (Phase V targets OKE)
- Managed Kubernetes service reduces operational complexity
- Oracle Cloud free tier enables cost-effective demo deployment
- Oracle Streaming Service provides managed Kafka-compatible event streaming
- Demonstrates cloud-native portability (same Helm charts work on any Kubernetes)

**Implementation Notes**:
- OKE cluster: 3 nodes, 2 vCPUs + 8GB RAM each (minimum)
- Node pool autoscaling: 3-10 nodes
- Oracle Container Registry (OCIR) for Docker images
- Oracle Streaming Service for Kafka (optional, can use self-managed)
- Load Balancer for Ingress

---

### Decision 3: Database - Neon Serverless PostgreSQL

**Options Considered**:

| Option | Pros | Cons |
|--------|------|------|
| **Neon Serverless PostgreSQL** | Already configured (Phase IV), serverless scaling, generous free tier, PostgreSQL compatibility | External dependency, network latency, limited control |
| **PostgreSQL in Kubernetes** | Full control, no external dependency, lower latency | Requires StatefulSet, complex backup/HA, resource intensive |
| **Redis** | Fast, simple, good for caching | Not suitable for primary persistent storage, no complex queries |
| **Oracle Autonomous Database** | Managed, enterprise features, Oracle Cloud integration | Expensive, overkill for hackathon, vendor lock-in |

**Decision**: **Continue using Neon Serverless PostgreSQL**

**Rationale**:
- Already configured and working from Phase IV
- Serverless scaling handles variable load automatically
- Generous free tier (sufficient for hackathon demo)
- PostgreSQL compatibility with SQLModel ORM
- Reduces infrastructure complexity (no need to manage database in Kubernetes)
- Connection pooling already configured (pool_size=10, max_overflow=20)

**Implementation Notes**:
- Connection string stored in Kubernetes Secret
- All services connect to same Neon database (separate schemas per service if needed)
- Database migrations run automatically on service startup (Alembic)
- Connection pooling prevents connection exhaustion

---

### Decision 4: Helm Structure - Single Unified Chart

**Options Considered**:

| Option | Pros | Cons |
|--------|------|------|
| **Single unified chart** | Simpler deployment, single `helm install`, easier dependency management, consistent versioning | Larger chart, all services deployed together |
| **Multiple charts (one per service)** | Independent service deployment, smaller charts, flexible versioning | Complex dependency management, multiple `helm install` commands, harder to coordinate |
| **Umbrella chart + subcharts** | Balance of independence and coordination | More complex structure, harder to understand |

**Decision**: **Single unified Helm chart with all services**

**Rationale**:
- Aligns with "single-command deployment" requirement (helm install only)
- Simpler for hackathon demo (one command deploys everything)
- Easier to manage environment-specific values (values-dev.yaml, values-prod.yaml)
- Services are tightly coupled in this application (all part of same product)
- Can still enable/disable individual services via values.yaml flags if needed

**Implementation Notes**:
- Chart name: `todo-app`
- Chart version: semantic versioning (e.g., 1.0.0)
- Templates organized by service (templates/chat-api/, templates/task-service/, etc.)
- Shared templates for common resources (configmap.yaml, secret.yaml, hpa.yaml)
- Environment-specific values files:
  - `values.yaml`: Base values (defaults)
  - `values-dev.yaml`: Minikube overrides (1 replica, lower resources, local Kafka)
  - `values-prod.yaml`: OKE overrides (2+ replicas, higher resources, managed Kafka, TLS)

---

### Decision 5: Service Granularity - 7 Microservices

**Options Considered**:

| Option | Pros | Cons |
|--------|------|------|
| **7 microservices** (chat-api, task-service, recurring-service, notification-service, audit-service, websocket-service, frontend) | Clear separation of concerns, independent scaling, demonstrates microservices architecture | More complex, more containers, higher resource usage |
| **3 services** (frontend, backend, worker) | Simpler, fewer containers, lower resource usage | Less demonstration of microservices patterns, tighter coupling |
| **Monolith** (single backend) | Simplest, lowest resource usage | Doesn't meet Phase V requirements, no event-driven architecture |

**Decision**: **7 microservices**

**Rationale**:
- Demonstrates true microservices architecture (key Phase V goal)
- Each service has single responsibility (aligns with constitution)
- Independent scaling (e.g., scale task-service separately from notification-service)
- Clear event-driven patterns (services communicate only via events)
- Better for hackathon evaluation (shows architectural sophistication)
- Manageable complexity with Dapr abstraction and Helm charts

**Service Responsibilities**:
- **chat-api**: Chatbot interface, MCP tools, conversation management
- **task-service**: Task CRUD, search/filter/sort, business logic
- **recurring-service**: Recurring task generation, Dapr Jobs API
- **notification-service**: Reminder scheduling and delivery, Dapr Jobs API
- **audit-service**: Event logging, audit trail
- **websocket-service**: Real-time updates, WebSocket connections
- **frontend**: Next.js UI, Better Auth, API client

---

### Decision 6: Sync vs Async Boundaries

**Options Considered**:

| Pattern | Use Cases | Tradeoffs |
|---------|-----------|-----------|
| **Async (Pub/Sub)** | Task mutations, notifications, audit logging, recurring task generation | Eventual consistency, more complex debugging, better scalability |
| **Sync (Dapr service invocation)** | Queries (get task by ID), authentication checks | Immediate consistency, simpler debugging, tighter coupling |
| **Hybrid** | Async for writes, sync for reads | Best of both worlds, more complex architecture |

**Decision**: **Hybrid - Async for mutations, Sync for queries**

**Rationale**:
- **Async (Pub/Sub) for all mutations**:
  - Task create/update/delete/complete → publish events
  - Recurring task generation → consume task.completed events
  - Notifications → consume task.created/updated events
  - Audit logging → consume all events
  - WebSocket updates → consume all task events
- **Sync (Dapr service invocation) for queries**:
  - Get task by ID → direct call to task-service
  - List tasks → direct call to task-service
  - Authentication checks → direct call to chat-api
- **Rationale**: Mutations benefit from async (decoupling, scalability), queries need immediate results (user experience)

**Implementation Notes**:
- All events published via Dapr Pub/Sub (HTTP POST to `http://localhost:3500/v1.0/publish/pubsub-kafka/{topic}`)
- All queries via Dapr service invocation (HTTP GET to `http://localhost:3500/v1.0/invoke/{service-name}/method/{endpoint}`)
- Event consumers are idempotent (use event_id to detect duplicates)
- Queries include user_id for authorization

---

### Decision 7: Autoscaling Strategy - HPA with CPU/Memory Metrics

**Options Considered**:

| Strategy | Pros | Cons |
|----------|------|------|
| **Horizontal Pod Autoscaler (HPA) - CPU/Memory** | Built into Kubernetes, simple configuration, works out of the box | Reactive (scales after load increases), limited metrics |
| **HPA - Custom Metrics (Kafka lag)** | Proactive scaling based on event queue depth | Requires metrics-server and custom metrics API, more complex |
| **KEDA (Kubernetes Event-Driven Autoscaling)** | Event-driven scaling, supports Kafka lag, more sophisticated | Additional component, more complex setup |
| **Manual scaling** | Simple, predictable | No automatic response to load changes |

**Decision**: **HPA with CPU/Memory metrics**

**Rationale**:
- Built into Kubernetes (no additional components)
- Simple configuration (just add HPA resource to Helm chart)
- Sufficient for hackathon demo (demonstrates autoscaling capability)
- Can upgrade to KEDA later if needed (Dapr integrates well with KEDA)
- Metrics-server already available in most Kubernetes clusters

**Implementation Notes**:
- HPA configured for each service deployment
- Target CPU utilization: 70% (scale up when exceeded)
- Target memory utilization: 80% (scale up when exceeded)
- Min replicas: 1 (local), 2 (production)
- Max replicas: 3 (local), 10 (production)
- Scale-up: Add 1 replica when threshold exceeded for 30 seconds
- Scale-down: Remove 1 replica when below threshold for 5 minutes

---

### Decision 8: Secrets Management - Kubernetes Secrets

**Options Considered**:

| Option | Pros | Cons |
|--------|------|------|
| **Kubernetes Secrets** | Built into Kubernetes, simple, no additional components | Base64 encoded (not encrypted at rest by default), limited access control |
| **Dapr Secrets API** | Abstraction layer, supports multiple backends (Kubernetes, Vault, AWS Secrets Manager) | Additional configuration, not necessary for simple use case |
| **HashiCorp Vault** | Enterprise-grade, encrypted at rest, fine-grained access control, audit logging | Complex setup, additional component, overkill for hackathon |
| **Oracle Vault** | Oracle Cloud integration, managed service | Vendor lock-in, additional cost |

**Decision**: **Kubernetes Secrets (with optional Dapr Secrets API)**

**Rationale**:
- Kubernetes Secrets are sufficient for hackathon demo
- No additional components required
- Simple configuration (just create Secret resource in Helm chart)
- Can upgrade to Dapr Secrets API later for multi-cloud portability
- Secrets encrypted at rest if cluster configured with encryption provider

**Implementation Notes**:
- Secrets stored in Kubernetes Secret resource (secret.yaml in Helm chart)
- Secrets mounted as environment variables in pods
- Secrets include: DATABASE_URL, JWT_SECRET, GROQ_API_KEY, BETTER_AUTH_SECRET
- Secrets created via `kubectl create secret` or Helm chart
- Secrets not committed to Git (use `.env.example` for template)
- Optional: Configure Dapr Secrets component to use Kubernetes Secrets backend

---

### Decision 9: Observability Stack - Kubernetes Native (Logs + Metrics)

**Options Considered**:

| Stack | Pros | Cons |
|-------|------|------|
| **Kubernetes native (kubectl logs + metrics-server)** | No additional components, simple, sufficient for demo | Limited features, no log aggregation, no dashboards |
| **ELK Stack (Elasticsearch, Logstash, Kibana)** | Powerful log aggregation, search, visualization | Heavy resource usage, complex setup, overkill for hackathon |
| **Prometheus + Grafana** | Industry standard, powerful metrics and dashboards | Additional components, more complex setup |
| **Oracle Cloud Observability** | Managed service, Oracle Cloud integration | Vendor lock-in, additional cost |

**Decision**: **Kubernetes native (kubectl logs + metrics-server) with Prometheus-compatible metrics endpoints**

**Rationale**:
- Sufficient for hackathon demo (judges can use `kubectl logs` to see events)
- No additional components required (reduces complexity)
- Metrics-server provides basic resource metrics (`kubectl top pods`)
- Services expose Prometheus-compatible `/metrics` endpoints (future-proof)
- Can upgrade to Prometheus + Grafana later if needed

**Implementation Notes**:
- All services log to stdout/stderr (captured by Kubernetes)
- Structured JSON logs with timestamp, level, message, context, trace_id
- Health check endpoints: `/health` (returns 200 OK when healthy)
- Metrics endpoints: `/metrics` (Prometheus format, optional)
- Liveness probes: HTTP GET to `/health` (restart pod if fails)
- Readiness probes: HTTP GET to `/health` (remove from load balancer if fails)
- Logs accessible via: `kubectl logs <pod-name> -f`
- Metrics accessible via: `kubectl top pods`

---

### Decision 10: Container Registry - Docker Hub (Local) + OCIR (Cloud)

**Options Considered**:

| Registry | Pros | Cons |
|----------|------|------|
| **Docker Hub** | Free public registry, widely used, simple | Rate limits, public images only (unless paid) |
| **Oracle Container Registry (OCIR)** | Oracle Cloud integration, private registry, no rate limits | Requires Oracle Cloud account, regional |
| **GitHub Container Registry (GHCR)** | GitHub integration, free for public repos, CI/CD friendly | Requires GitHub authentication |
| **Self-hosted registry** | Full control, no external dependency | Requires infrastructure, maintenance overhead |

**Decision**: **Docker Hub for local development, OCIR for production**

**Rationale**:
- Docker Hub is simple for local development and testing
- OCIR provides private registry for production images on Oracle Cloud
- CI/CD pipeline can push to both (Docker Hub for public demo, OCIR for production)
- No additional infrastructure required

**Implementation Notes**:
- Local development: Build images locally, no push required (Minikube uses local Docker daemon)
- CI/CD pipeline: Push images to Docker Hub and OCIR with version tags
- Image naming: `<registry>/<namespace>/<service>:<version>`
  - Docker Hub: `username/todo-chat-api:1.0.0`
  - OCIR: `<region>.ocir.io/<tenancy>/<repo>/todo-chat-api:1.0.0`
- Image tags: `latest` (dev), `<commit-sha>` (CI/CD), `<version>` (releases)

---

## Technology Stack Summary

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| **Application** | | | |
| Frontend | Next.js | 16+ | Web UI |
| Backend Services | FastAPI | 0.109+ | REST APIs |
| ORM | SQLModel | 0.0.14+ | Database ORM |
| Database | Neon PostgreSQL | Latest | Persistent storage |
| Authentication | Better Auth | Latest | JWT auth |
| AI | Groq API | Latest | Chatbot LLM |
| **Infrastructure** | | | |
| Container Runtime | Docker | Latest | Containerization |
| Orchestration | Kubernetes | 1.25+ | Container orchestration |
| Package Manager | Helm | 3.x | Kubernetes packaging |
| Runtime Abstraction | Dapr | 1.12+ | Infrastructure abstraction |
| Event Streaming | Redpanda/Kafka | Latest | Event bus |
| State Store | Redis | Latest | Dapr state store |
| **CI/CD** | | | |
| CI/CD Platform | GitHub Actions | Latest | Automation |
| Container Registry | Docker Hub / OCIR | Latest | Image storage |
| Cloud Platform | Oracle Kubernetes Engine | Latest | Production hosting |
| **Observability** | | | |
| Logging | Kubernetes logs | Native | Log collection |
| Metrics | metrics-server | Native | Resource metrics |
| Health Checks | HTTP endpoints | Custom | Liveness/readiness |

---

## Implementation Phases

### Phase A: Service Foundation
- Split monolith into 7 microservices
- Create Dockerfiles for each service
- Create base Helm chart structure
- Externalize configuration

### Phase B: Event-Driven Architecture
- Define event schemas
- Integrate Kafka/Redpanda
- Implement event publishers
- Implement event consumers
- Ensure idempotency

### Phase C: Dapr Integration
- Add Dapr sidecars to all services
- Configure Dapr Pub/Sub component
- Configure Dapr state store component
- Replace direct Kafka calls with Dapr Pub/Sub
- Replace direct HTTP calls with Dapr service invocation

### Phase D: Local Kubernetes Deployment
- Deploy to Minikube
- Configure health checks
- Configure resource limits
- Test scaling
- Test pod restarts

### Phase E: Cloud Kubernetes Deployment
- Provision OKE cluster
- Configure OCIR
- Deploy to OKE
- Configure Ingress with TLS
- Test autoscaling

### Phase F: CI/CD Automation
- Create GitHub Actions workflows
- Automate Docker image builds
- Automate image push to registries
- Automate Helm deployments
- Implement rollback strategy

### Phase G: Observability
- Implement structured logging
- Expose metrics endpoints
- Configure health checks
- Test failure scenarios
- Document troubleshooting

### Phase H: Hardening & Optimization
- Load testing
- Resource tuning
- Security audit
- Performance optimization
- Documentation

---

## Next Steps

1. Generate data-model.md with entity schemas
2. Generate contracts/ with event schemas and API contracts
3. Generate quickstart.md with deployment guide
4. Run `/sp.tasks` to break down into implementation tasks
5. Implement using specialized agents (kafka-event-architect, dapr-infra-abstractor, etc.)
