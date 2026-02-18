<!--
Sync Impact Report:
- Version: 3.0.0 → 4.0.0 (MAJOR architectural transformation to event-driven microservices)
- Rationale: MAJOR version bump due to backward-incompatible architectural changes:
  - Communication paradigm shift: Direct HTTP/REST → Event-driven Pub/Sub (Kafka/Dapr)
  - Infrastructure abstraction: Direct SDKs → Dapr building blocks (mandatory)
  - Service architecture: Coupled services → Loosely coupled event-driven microservices
  - Deployment model: Manual/semi-automated → Fully automated CI/CD (GitHub Actions)
  - Environment parity: Local-only → Local (Minikube) + Cloud (OKE) with identical architecture
  - Observability: Basic health checks → Production-grade monitoring, logging, metrics
  - Scaling: Manual → Horizontal autoscaling with HPA
- Modified Principles:
  - "Container-First Architecture" → Enhanced with Dapr sidecar requirements
  - "Infrastructure as Code" → Enhanced with CI/CD automation and multi-environment support
  - "Stateless Backend Architecture" → Enhanced with external state stores (Dapr)
  - "Security by Default" → Enhanced with secrets management and HTTPS-only
  - "Health and Observability" → Expanded to production-grade observability requirements
- Added Principles:
  - Principle II: Event-Driven by Default (Kafka/Dapr Pub/Sub for async communication)
  - Principle IV: Loose Coupling (no direct service dependencies)
  - Principle V: Replaceable Infrastructure (Dapr abstraction for portability)
  - Principle VIII: Automation Over Manual Ops (CI/CD, no manual deployments)
  - Principle X: Local → Cloud Parity (same architecture Minikube to OKE)
- Reorganized Principles (renumbered):
  - Former Principle I (Natural Language First) → Remains Principle I (application layer)
  - Former Principle II (Agentic Design) → Removed (Phase V focuses on infrastructure)
  - Former Principle III (Stateless Backend) → Enhanced as Principle III
  - Former Principle IV (Tool-Driven Actions) → Removed (Phase V focuses on infrastructure)
  - Former Principle V (Security by Default) → Enhanced as Principle VI
  - Former Principle VI (Spec-Driven Reproducibility) → Enhanced as Principle VII
  - Former Principle VII (Graceful Error Handling) → Removed (covered in observability)
  - Former Principle VIII (Container-First) → Enhanced with Dapr as new structure
  - Former Principle IX (Infrastructure as Code) → Enhanced as Principle IX
  - Former Principle X (Reproducible Deployments) → Enhanced as Principle VII
  - Former Principle XI (AI-Assisted DevOps) → Removed (Phase V focuses on production patterns)
  - Former Principle XII (Health and Observability) → Enhanced as Principle XII
- Technology Stack Changes:
  - Added: Dapr 1.12+, Kafka/Redpanda, GitHub Actions, Oracle Kubernetes Engine (OKE)
  - Added: Helm multi-environment support (values-dev.yaml, values-prod.yaml)
  - Maintained: FastAPI, Next.js, Neon PostgreSQL, Better Auth, Docker, Kubernetes, Helm
  - Removed: Gordon, kubectl-ai, kagent (AI DevOps tools - Phase IV specific)
- Templates Status:
  ✅ spec-template.md - Compatible, event-driven specs follow same structure
  ✅ tasks-template.md - Compatible, infrastructure tasks follow same breakdown
  ✅ plan-template.md - Compatible, constitution check reflects new principles
  ⚠ May need event schema documentation template
  ⚠ May need Dapr component specification template
- Follow-up TODOs:
  - Create event schema documentation template
  - Create Dapr component specification template
  - Document CI/CD pipeline patterns and GitHub Actions workflows
  - Document Kafka topic naming conventions and event schemas
  - Update quickstart.md with Dapr setup and event-driven patterns
-->

# Cloud-Native Event-Driven Todo Chatbot Platform - Phase V Constitution

## Core Principles

### I. Cloud-Native First

The system MUST be designed to run inside Kubernetes. No local-only or single-machine assumptions are permitted. All services MUST be containerized, orchestrated, and deployable to both local (Minikube) and cloud (Oracle Kubernetes Engine) environments with identical architecture.

**Cloud-Native Requirements**:
- All services run in Docker containers with Kubernetes orchestration
- Deployments defined in Helm charts with environment-specific values
- No assumptions about local filesystem, single-node deployment, or persistent local state
- Services MUST be horizontally scalable (multiple replicas)
- Configuration externalized via environment variables and Kubernetes ConfigMaps/Secrets
- Health checks (liveness/readiness probes) required for all services
- Resource limits (CPU, memory) defined for all containers

**Kubernetes Standards**:
- Deployments for stateless services
- StatefulSets for stateful services (if required)
- Services for internal communication (ClusterIP)
- Ingress for external access with TLS termination
- ConfigMaps for non-sensitive configuration
- Secrets for sensitive data (credentials, API keys, JWT secrets)
- Horizontal Pod Autoscaler (HPA) for automatic scaling

**Rationale**: Cloud-native architecture ensures portability, scalability, and resilience. Kubernetes provides standardized orchestration across local development and production cloud environments.

### II. Event-Driven by Default

Services MUST communicate through events (Pub/Sub) for asynchronous operations. Direct service-to-service HTTP calls are FORBIDDEN except for synchronous queries via Dapr service invocation. All task operations MUST emit events. Event consumers MUST be idempotent and handle retries safely.

**Event-Driven Requirements**:
- All task mutations (create, update, delete, complete) emit events to Kafka topics
- Services subscribe to events via Dapr Pub/Sub (not direct Kafka clients)
- Events are immutable and include: user_id, timestamp, event_type, payload
- Events are JSON-serializable and backward-compatible
- Consumers MUST be idempotent (processing same event twice has no side effects)
- Consumers MUST handle retries and dead-letter queues for failed events

**Communication Patterns**:
- **Async (Preferred)**: Pub/Sub via Dapr → Kafka for task operations, notifications, analytics
- **Sync (Limited)**: Dapr service invocation for queries (e.g., "get task by ID")
- **Forbidden**: Direct HTTP calls between services, hardcoded service URLs

**Event Schema Standards**:
- Events MUST include: `event_id`, `event_type`, `user_id`, `timestamp`, `payload`
- Event types follow naming convention: `<entity>.<action>` (e.g., `task.created`, `task.completed`)
- Payload MUST be JSON-serializable
- Schema changes MUST be backward-compatible (additive only)

**Rationale**: Event-driven architecture enables loose coupling, independent scaling, and asynchronous workflows. Pub/Sub decouples producers from consumers, allowing services to evolve independently.

### III. Stateless Services

All services MUST be stateless. No in-memory session storage, conversation caching, or local state is permitted. State MUST be stored externally in databases, Dapr state stores, or Kafka. Services MUST support horizontal scaling without session affinity. Pod restarts MUST NOT break functionality.

**Stateless Requirements**:
- No in-memory state shared across requests
- No local file storage (use external storage or databases)
- No sticky sessions or session affinity
- Conversation history stored in database (not in-memory)
- Dapr state store for transient state (if needed)
- Kafka for event sourcing and event replay

**Horizontal Scaling**:
- Services MUST work correctly with multiple replicas
- Load balancing across replicas MUST NOT require session affinity
- State MUST be externalized to allow any replica to handle any request
- Kubernetes HPA can scale replicas based on CPU/memory usage

**Rationale**: Stateless services enable horizontal scaling, simplify deployment, and ensure resilience. Pod restarts and scaling operations do not affect functionality.

### IV. Loose Coupling

No service may directly depend on another service's internal implementation. Services communicate only through events (Pub/Sub) or Dapr service invocation. No shared databases between services. No hardcoded service URLs or direct HTTP calls.

**Loose Coupling Requirements**:
- Services own their data (no shared databases)
- Communication via events (Pub/Sub) or Dapr service invocation
- No direct HTTP calls between services (use Dapr)
- No hardcoded service URLs (use Dapr service names)
- Services can be deployed, scaled, and updated independently
- Service failures MUST NOT cascade (circuit breakers, retries, timeouts)

**Service Boundaries**:
- Each service has single responsibility (e.g., task management, notifications, analytics)
- Services own their data models and schemas
- Services expose well-defined APIs (events or Dapr endpoints)
- Services MUST NOT access other services' databases directly

**Rationale**: Loose coupling enables independent development, deployment, and scaling. Services can evolve without breaking dependencies. Failures are isolated and do not cascade.

### V. Replaceable Infrastructure

Kafka, databases, and secrets MUST be swappable without code changes. Dapr abstraction is MANDATORY for all infrastructure dependencies. No vendor-specific SDKs in application logic (e.g., no direct Kafka clients, no AWS SDK, no Azure SDK).

**Dapr Requirements (MANDATORY)**:
- All services MUST run with Dapr sidecar
- Pub/Sub via Dapr (not direct Kafka clients)
- State management via Dapr state stores (not direct Redis/database)
- Service invocation via Dapr (not direct HTTP)
- Secrets via Dapr secrets API (optional, Kubernetes Secrets also acceptable)
- Jobs API for scheduled tasks (Dapr cron jobs)

**Forbidden**:
- Direct Kafka clients in application code (use Dapr Pub/Sub)
- Direct Redis clients (use Dapr state store)
- Hardcoded connection strings (use Dapr components)
- Vendor-specific SDKs (AWS SDK, Azure SDK, GCP SDK)

**Portability Benefits**:
- Swap Kafka for RabbitMQ by changing Dapr component YAML (no code changes)
- Swap Redis for Memcached by changing Dapr state store component
- Swap local Kafka for managed Kafka (Confluent, AWS MSK) by updating component config
- Local development uses Redpanda, production uses managed Kafka

**Rationale**: Dapr provides infrastructure abstraction, enabling portability between local and cloud environments. Services are not locked to specific vendors or technologies.

### VI. Security by Default

JWT-based authentication MUST be enforced on all endpoints. User data isolation MUST be guaranteed. Secrets MUST be stored in Kubernetes Secrets (not ConfigMaps or environment variables in manifests). HTTPS MUST be used for all external endpoints. Principle of least privilege MUST be applied.

**Security Requirements**:
- JWT token verified on every request
- User ID extracted from token and passed to all operations
- All queries filtered by authenticated user_id (user isolation)
- Secrets stored in Kubernetes Secrets (DATABASE_URL, JWT_SECRET, GROQ_API_KEY)
- No credentials in Docker images or source code
- HTTPS-only for external endpoints (Ingress with TLS)
- Non-root containers (UID 1001)
- Read-only root filesystem where possible

**Forbidden**:
- Plaintext passwords in database
- Hardcoded API keys or secrets
- Public admin endpoints without authentication
- HTTP for external endpoints (HTTPS required)
- Running containers as root

**Rationale**: Security is non-negotiable for multi-user applications. JWT provides stateless authentication. Kubernetes Secrets provide secure configuration management.

### VII. Spec-Driven Development

Development MUST follow the Spec-Kit Plus workflow: Write spec → Generate plan → Break into tasks → Implement via Claude Code. No manual coding is permitted. All implementation decisions MUST be traceable to specification documents. No code without tasks. No tasks without plan. No plan without spec.

**Workflow Steps**:
1. `/sp.specify` - Create detailed feature specification with user stories and acceptance criteria
2. `/sp.plan` - Generate architectural plan including service boundaries, event schemas, Dapr components
3. `/sp.tasks` - Break down into testable, prioritized tasks (application + infrastructure)
4. Implement using specialized agents (see Agent Usage Rules below)
5. Document with PHRs and ADRs

**Hierarchy**:
- Constitution > Specify > Plan > Tasks
- Constitution defines non-negotiable principles
- Spec defines user requirements and acceptance criteria
- Plan defines technical approach and architecture
- Tasks define implementation steps

**Rationale**: Reproducibility is critical for hackathon evaluation and team collaboration. Spec-driven development ensures systematic engineering practices and traceability.

### VIII. Reproducible Deployment

The entire system MUST be deployable from scratch with documented commands only. No manual steps, GUI interactions, or undocumented configuration are permitted. Deployment MUST be scriptable and automatable. Cluster recreation MUST NOT require manual intervention.

**Reproducibility Requirements**:
- System starts with: `minikube start` + `helm install` (local) or `helm install` (OKE)
- No manual kubectl commands required for initial deployment
- All dependencies documented (Docker, Minikube/OKE, Helm, kubectl, Dapr CLI)
- Environment setup scriptable (e.g., `setup.sh` for prerequisites)
- Database migrations run automatically on backend startup
- Secrets creation documented and scriptable
- Dapr components deployed automatically via Helm

**Deployment Script Standards**:
- Clear step-by-step instructions in README.md and QUICKSTART.md
- Scripts MUST be idempotent (safe to run multiple times)
- Error handling and validation in scripts
- Prerequisites checked before execution
- Rollback procedures documented

**Recovery Requirements**:
- System MUST recover after cluster deletion and recreation
- Pod restarts MUST NOT break functionality (stateless + external state)
- Scaling replicas MUST work without manual intervention
- Database connection MUST reconnect automatically after failures

**Rationale**: Reproducibility eliminates "works on my machine" problems. Documented, scriptable deployments enable team collaboration and production reliability.

### IX. Automation Over Manual Ops

CI/CD pipelines MUST automate build, test, and deployment. No manual builds, image tagging, or deployments are permitted. GitHub Actions MUST handle all automation. Helm MUST be used for deployments (no manual kubectl edits). Infrastructure as Code only.

**CI/CD Requirements**:
- GitHub Actions pipelines for build, test, push, deploy
- Automated Docker image builds on every commit
- Automated image push to container registry (Docker Hub, OCIR)
- Automated Helm deployment to staging/production
- Rollback capability via Helm history
- No manual builds or deployments

**Forbidden**:
- Manual `docker build` and `docker push` for production
- Manual `kubectl apply` or `kubectl edit` for production
- Manual image tagging or versioning
- GUI-based deployments (cloud consoles)

**GitHub Actions Workflow**:
1. Trigger: Push to main branch or pull request
2. Build: Docker images for backend and frontend
3. Test: Run unit tests and integration tests (if defined)
4. Push: Push images to container registry with version tags
5. Deploy: Helm upgrade to staging environment
6. Approval: Manual approval gate for production
7. Deploy: Helm upgrade to production environment

**Rationale**: Automation eliminates human error, ensures consistency, and enables rapid iteration. Every commit is reproducibly deployable.

### X. Local → Cloud Parity

The same architecture MUST work locally (Minikube) and in cloud (Oracle Kubernetes Engine). No environment-specific code or configuration logic. Only values.yaml differences for environment-specific settings (replicas, resources, ingress domains).

**Parity Requirements**:
- Same Helm charts for local and cloud (different values.yaml)
- Same Docker images for local and cloud
- Same Dapr components for local and cloud (different backing services)
- Same event schemas and service contracts
- Same security model (JWT, Secrets)

**Environment Differences (values.yaml only)**:
- **Local (Minikube)**: 1 replica, lower resources, local Kafka (Redpanda), NodePort/Ingress
- **Cloud (OKE)**: 2+ replicas, higher resources, managed Kafka, LoadBalancer/Ingress with TLS

**Dapr Component Portability**:
- Local: Dapr Pub/Sub → Redpanda (Kafka-compatible)
- Cloud: Dapr Pub/Sub → OCI Streaming (Kafka-compatible) or managed Kafka
- Application code unchanged (Dapr abstraction)

**Rationale**: Parity eliminates "works locally but not in production" issues. Developers can test production-like architecture locally.

### XI. Observability Built-In

Every service MUST implement health check endpoints. Kubernetes liveness and readiness probes MUST be configured. Structured logs MUST be accessible via `kubectl logs`. Metrics MUST be exposed for monitoring. Silent failures are unacceptable.

**Health Check Requirements**:
- Backend MUST expose `/health` endpoint (returns 200 OK when healthy)
- Frontend MUST expose health check endpoint
- Liveness probes configured in Deployment manifests (restart on failure)
- Readiness probes configured in Deployment manifests (remove from load balancer on failure)
- Probes MUST fail fast (timeout < 5 seconds)

**Logging Requirements**:
- All services MUST log to stdout/stderr (captured by Kubernetes)
- Logs MUST be structured (JSON preferred) with: timestamp, level, message, context
- Log levels: ERROR, WARN, INFO, DEBUG
- Logs accessible via: `kubectl logs <pod-name>`
- Startup logs MUST indicate service readiness
- Error logs MUST include stack traces and context

**Metrics Requirements**:
- Services SHOULD expose Prometheus-compatible metrics endpoint (e.g., `/metrics`)
- Metrics include: request count, latency, error rate, resource usage
- Kubernetes metrics-server for pod resource usage (`kubectl top pods`)
- Events accessible via: `kubectl get events`

**Rationale**: Observability enables debugging, monitoring, and incident response. Health checks enable Kubernetes self-healing. Structured logs enable log aggregation and analysis.

### XII. Performance Standards

Services MUST start in under 60 seconds. API endpoints MUST respond in under 500ms average. Event processing MUST be asynchronous (no blocking in request path). Horizontal scaling MUST work without performance degradation.

**Performance Targets**:
- Startup time: < 60 seconds (from pod creation to readiness probe passing)
- API latency: < 500ms p95 for synchronous endpoints
- Event processing: Asynchronous (no blocking in request path)
- Throughput: Support horizontal scaling (2x replicas = 2x throughput)

**Performance Requirements**:
- No blocking operations in request path (use async event processing)
- Database queries optimized with indexes
- Connection pooling for database connections
- Caching where appropriate (with cache invalidation strategy)
- Resource limits prevent resource exhaustion

**Rationale**: Performance is critical for user experience and cost efficiency. Asynchronous event processing prevents request blocking. Horizontal scaling enables handling increased load.

## Technology Stack Constraints

The following technology stack is MANDATORY and MUST NOT be substituted:

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| **Application** | | | |
| Frontend | Next.js 16+ (App Router) | Latest stable | Web UI |
| Backend | Python FastAPI | 0.109+ | REST API |
| AI Framework | Groq API (llama-3.3-70b-versatile) | Latest | Chatbot |
| ORM | SQLModel | 0.0.14+ | Database ORM |
| Database | Neon Serverless PostgreSQL | Latest | Persistent storage |
| Authentication | Better Auth (JWT tokens) | Latest | User auth |
| **Infrastructure** | | | |
| Containerization | Docker Desktop | Latest stable | Local containers |
| Orchestration | Kubernetes (Minikube/OKE) | Latest stable | Container orchestration |
| Package Manager | Helm | 3.x | Kubernetes packaging |
| Runtime Abstraction | Dapr | 1.12+ | Infrastructure abstraction |
| Event Streaming | Kafka/Redpanda | Latest | Event bus |
| **CI/CD** | | | |
| CI/CD Platform | GitHub Actions | Latest | Automation |
| Container Registry | Docker Hub / OCIR | Latest | Image storage |
| Cloud Platform | Oracle Kubernetes Engine (OKE) | Latest | Production hosting |
| **Development** | | | |
| Development Tool | Claude Code + Spec-Kit Plus | Current | AI-assisted development |

**Application Constraints**:
- Backend MUST implement chat endpoint and MCP tools
- Chat endpoint MUST be stateless (no in-memory conversation state)
- Conversation history MUST persist in database with user_id association
- All task operations MUST emit events to Kafka via Dapr Pub/Sub
- Environment variables MUST be used for all configuration
- CORS MUST be configured to allow frontend-backend communication

**Infrastructure Constraints**:
- All services MUST run in Docker containers with Dapr sidecars
- Deployments MUST use Helm charts (not raw manifests only)
- Database remains Neon Serverless (external, not containerized)
- Kafka/Redpanda for event streaming (Redpanda for local, managed Kafka for cloud)
- Dapr components for Pub/Sub, state store, service invocation
- Secrets managed via Kubernetes Secrets
- Health checks (liveness/readiness probes) required

**CI/CD Constraints**:
- GitHub Actions for all automation (build, test, push, deploy)
- Docker images pushed to Docker Hub or Oracle Cloud Infrastructure Registry (OCIR)
- Helm deployments to Minikube (local) and OKE (cloud)
- No manual deployments or kubectl edits in production

**Rationale**: Technology stack specified by hackathon Phase V requirements. Event-driven architecture with Dapr abstraction enables cloud-native, portable, scalable systems.

## Development Workflow

### Spec-Driven Development Process

1. **Specification Phase** (`/sp.specify`)
   - Write user stories with priorities (P1, P2, P3)
   - Define acceptance criteria for each story
   - Define event schemas (event types, payloads)
   - Define service boundaries and responsibilities
   - Define Dapr components (Pub/Sub, state store)
   - Identify infrastructure requirements (Kafka topics, databases)

2. **Planning Phase** (`/sp.plan`)
   - Research event-driven patterns and Dapr integration
   - Design service architecture (microservices, event flows)
   - Design event schemas and topic naming conventions
   - Design Dapr component configurations
   - Design Kubernetes resources (Deployments, Services, Ingress)
   - Design Helm chart structure (templates, values.yaml)
   - Design CI/CD pipeline (GitHub Actions workflows)
   - Document in `plan.md`, `research.md`, `data-model.md`, `contracts/`, `infrastructure.md`

3. **Task Breakdown** (`/sp.tasks`)
   - Generate dependency-ordered task list
   - Include application tasks (chatbot features, event producers/consumers)
   - Include infrastructure tasks (Dapr components, Kafka topics, Helm charts, CI/CD)
   - Group tasks by user story for independent implementation
   - Mark parallel tasks with [P] flag
   - Include exact file paths in task descriptions
   - Output to `tasks.md`

4. **Implementation Phase**
   - Use specialized agents for each domain:
     - `kafka-event-architect` for event-driven workflows and Kafka integration
     - `dapr-infra-abstractor` for Dapr component configuration and infrastructure abstraction
     - `fastapi-backend-dev` for backend API and event producers/consumers
     - `nextjs-ui-builder` for frontend components and pages
     - `neon-db-manager` for database schema and migrations
     - `auth-security` for JWT authentication and security
     - `local-k8s-deployer` for Minikube deployment and local testing
     - `k8s-prod-deploy` for OKE deployment and production configuration
     - `cicd-pipeline-architect` for GitHub Actions workflows and automation
     - `observability-engineer` for logging, metrics, and monitoring
   - Implement tasks in priority order (P1 → P2 → P3)
   - Each user story MUST be independently testable
   - Commit after each completed task or logical group

5. **Containerization Phase**
   - Create Dockerfiles for frontend and backend (with Dapr sidecar support)
   - Build Docker images locally
   - Test containers individually (docker run)
   - Optimize images (multi-stage builds, minimal base images)
   - Document build commands

6. **Kubernetes Deployment Phase**
   - Create Helm chart structure
   - Define Kubernetes resources (Deployments with Dapr annotations, Services, ConfigMaps, Secrets)
   - Define Dapr components (Pub/Sub, state store, service invocation)
   - Configure health checks (liveness/readiness probes)
   - Test deployment on Minikube
   - Verify pod status, logs, and functionality
   - Document deployment commands

7. **CI/CD Phase**
   - Create GitHub Actions workflows (.github/workflows/)
   - Configure build pipeline (Docker image builds)
   - Configure test pipeline (unit tests, integration tests)
   - Configure push pipeline (image push to registry)
   - Configure deploy pipeline (Helm upgrade to staging/production)
   - Test CI/CD pipeline with pull request
   - Document pipeline configuration

8. **Documentation Phase**
   - Create Prompt History Records (PHRs) for all significant work
   - Suggest ADRs for architectural decisions (event schemas, Dapr components, service boundaries)
   - Update README.md with setup instructions (Docker, Minikube, Dapr, Helm)
   - Update QUICKSTART.md with deployment procedures (start, stop, scale, troubleshoot)
   - Document event schemas and topic naming conventions
   - Document Dapr component configurations

### Agent Usage Rules

- **Event-driven workflows** → MUST use `kafka-event-architect` agent
- **Dapr component configuration** → MUST use `dapr-infra-abstractor` agent
- **Backend API and event producers/consumers** → MUST use `fastapi-backend-dev` agent
- **Frontend components and pages** → MUST use `nextjs-ui-builder` agent
- **Database schema and migrations** → MUST use `neon-db-manager` agent
- **Authentication and security** → MUST use `auth-security` agent
- **Minikube deployment** → MUST use `local-k8s-deployer` agent
- **OKE deployment** → MUST use `k8s-prod-deploy` agent
- **CI/CD pipelines** → MUST use `cicd-pipeline-architect` agent
- **Logging and monitoring** → MUST use `observability-engineer` agent

### Quality Gates

Before considering any phase complete:
- [ ] All placeholders in documents resolved
- [ ] Constitution principles verified
- [ ] No hardcoded secrets or API keys
- [ ] Event schemas documented and consistent
- [ ] Dapr components configured correctly
- [ ] User isolation enforced in all operations
- [ ] Conversation history persists correctly
- [ ] Stateless backend verified (pod restart doesn't break conversations)
- [ ] Events emitted for all task operations
- [ ] Event consumers are idempotent
- [ ] Dockerfiles exist for all services
- [ ] Docker images build successfully
- [ ] Dapr sidecars configured in Deployments
- [ ] Helm charts exist and are valid
- [ ] Deployment succeeds on Minikube
- [ ] Deployment succeeds on OKE
- [ ] Pods reach Running state
- [ ] Health checks pass (liveness/readiness probes)
- [ ] Services accessible via browser/API
- [ ] Chatbot fully functional inside cluster
- [ ] Events flow through Kafka correctly
- [ ] Scaling replicas works
- [ ] System recovers after pod restart
- [ ] CI/CD pipeline executes successfully
- [ ] Deployment reproducible from clean environment

## Governance

### Amendment Process

This constitution supersedes all other development practices. Amendments require:
1. Documented justification for the change
2. Impact analysis on existing specifications and code
3. Version bump following semantic versioning
4. Update to all dependent templates and documentation

### Versioning Policy

Constitution versions follow semantic versioning (MAJOR.MINOR.PATCH):
- **MAJOR**: Backward-incompatible changes (principle removal, technology stack change, architectural paradigm shift)
- **MINOR**: New principles added or existing principles materially expanded
- **PATCH**: Clarifications, wording improvements, typo fixes

### Compliance Review

All pull requests and code reviews MUST verify:
- Adherence to core principles
- Technology stack compliance
- Security requirements met
- Spec-driven workflow followed
- Proper agent usage for specialized tasks
- Event-driven architecture followed
- Dapr abstraction used for infrastructure
- Stateless services maintained
- Loose coupling preserved
- Infrastructure as Code principles met
- Reproducible deployment verified
- CI/CD automation implemented
- Observability requirements met

### Complexity Justification

Any deviation from simplicity principles MUST be justified in the implementation plan's Complexity Tracking section. Unjustified complexity will be rejected in code review.

**Version**: 4.0.0 | **Ratified**: 2026-01-14 | **Last Amended**: 2026-02-12
