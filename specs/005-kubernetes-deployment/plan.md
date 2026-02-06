# Implementation Plan: Cloud-Native Deployment on Local Kubernetes

**Branch**: `005-kubernetes-deployment` | **Date**: 2026-02-04 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/005-kubernetes-deployment/spec.md`

## Summary

Transform the fully functional Phase III Todo AI Chatbot application into a containerized, Kubernetes-orchestrated system deployable on local Minikube. This involves creating Dockerfiles for Next.js frontend and FastAPI backend, building optimized Docker images with multi-stage builds, creating Helm charts for Kubernetes deployment, and enabling AI-assisted DevOps operations with Gordon, kubectl-ai, and kagent. The system must be reproducible from scratch using documented commands only, with all services stateless, health checks configured, and deployment working offline after initial image builds.

**Primary Requirement**: Containerize and orchestrate the existing Todo AI Chatbot application on local Kubernetes while maintaining 100% feature parity with the non-containerized version.

**Technical Approach**: Multi-stage Docker builds for optimized images → Local image builds with Docker Desktop → Helm charts for Infrastructure as Code → Minikube deployment with health probes → AI-assisted operations for optimization and troubleshooting.

## Technical Context

**Language/Version**:
- Frontend: TypeScript/JavaScript with Next.js 16+ (App Router)
- Backend: Python 3.11+
- Infrastructure: Docker 24+, Kubernetes 1.28+ (Minikube), Helm 3.x

**Primary Dependencies**:
- Frontend: Next.js 16+, React 18+, Better Auth (JWT), TailwindCSS
- Backend: FastAPI 0.109+, SQLModel 0.0.14+, psycopg2-binary 2.9+, python-jose 3.3+ (JWT), Groq SDK
- Infrastructure: Docker Desktop, Minikube, Helm 3.x, kubectl
- AI DevOps: Gordon (Docker AI), kubectl-ai, kagent

**Storage**:
- Database: Neon Serverless PostgreSQL (external, not containerized)
- Conversation history: PostgreSQL (conversations and messages tables)
- Task data: PostgreSQL (tasks table with user_id isolation)
- Configuration: Kubernetes Secrets (database credentials, JWT secrets, Groq API keys)

**Testing**:
- Container testing: `docker run` with health check validation
- Kubernetes testing: `kubectl get pods`, `kubectl logs`, health probe verification
- Integration testing: End-to-end chatbot functionality in Kubernetes environment
- Scaling testing: `kubectl scale deployment` with replica verification
- Recovery testing: Pod deletion and restart validation

**Target Platform**:
- Local development: Docker Desktop on WSL2 (Windows) or native (Linux/Mac)
- Orchestration: Minikube (single-node Kubernetes cluster)
- Image registry: Local Docker Desktop registry (no external registry required)

**Project Type**: Web application (frontend + backend)

**Performance Goals**:
- Docker image build time: < 5 minutes per service
- Container startup time: < 30 seconds
- Pod startup time: < 60 seconds
- Full deployment time: < 5 minutes from scratch
- Scaling time: < 30 seconds to add replicas
- Recovery time: < 30 seconds for pod restart

**Constraints**:
- Local deployment only (no cloud providers)
- Single-node Minikube cluster
- No CI/CD pipelines (manual deployment)
- No external image registry (local builds only)
- Database remains external (Neon Serverless)
- Must work offline after initial image builds
- No manual kubectl edits (Helm charts only)
- Startup time < 60 seconds per pod
- Stateless services (no in-memory state)

**Scale/Scope**:
- 2 services to containerize (frontend, backend)
- 2 Dockerfiles to create
- 1 unified Helm chart (or 2 separate charts)
- 4 Kubernetes resources minimum (2 Deployments, 2 Services)
- 3-5 Secrets/ConfigMaps for configuration
- 2 health check endpoints to implement
- 4 user stories (P1-P4 priority)
- 40 functional requirements across 6 categories

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle Compliance Analysis

| Principle | Status | Notes |
|-----------|--------|-------|
| **I. Natural Language First** | ✅ PASS | Application layer unchanged - chatbot functionality preserved in containers |
| **II. Agentic Design** | ✅ PASS | MCP tools and Groq LLM integration unchanged - containerization is transparent |
| **III. Stateless Backend Architecture** | ✅ PASS | **CRITICAL** - Stateless design enables Kubernetes pod restarts and scaling |
| **IV. Tool-Driven Actions** | ✅ PASS | MCP tools unchanged - containerization does not affect tool layer |
| **V. Security by Default** | ✅ PASS | JWT authentication preserved + Kubernetes Secrets for credentials |
| **VI. Spec-Driven Reproducibility** | ✅ PASS | **CORE REQUIREMENT** - Entire deployment reproducible from specs |
| **VII. Graceful Error Handling** | ✅ PASS | Error handling unchanged + container crash logging via kubectl logs |
| **VIII. Container-First Architecture** | ✅ PASS | **PRIMARY FOCUS** - Dockerfiles, multi-stage builds, health checks |
| **IX. Infrastructure as Code** | ✅ PASS | **PRIMARY FOCUS** - Helm charts, no manual kubectl edits |
| **X. Reproducible Deployments** | ✅ PASS | **PRIMARY FOCUS** - Scriptable deployment, documented commands |
| **XI. AI-Assisted DevOps** | ✅ PASS | **PRIMARY FOCUS** - Gordon, kubectl-ai, kagent integration |
| **XII. Health and Observability** | ✅ PASS | **PRIMARY FOCUS** - Health endpoints, liveness/readiness probes |

**Gate Result**: ✅ **PASS** - All 12 principles satisfied

**Critical Dependencies**:
- Principle III (Stateless Backend) is **CRITICAL** for Kubernetes deployment - enables pod restarts and horizontal scaling
- Principles VIII-XII are the **PRIMARY FOCUS** of this feature
- Principles I-VII are **PRESERVED** - application functionality unchanged

**Risk Assessment**:
- **LOW RISK**: Application layer unchanged (chatbot, MCP tools, authentication)
- **MEDIUM RISK**: Container configuration (environment variables, secrets management)
- **MEDIUM RISK**: Kubernetes networking (service discovery, DNS resolution)
- **LOW RISK**: Health checks (simple HTTP endpoints)

## Project Structure

### Documentation (this feature)

```text
specs/005-kubernetes-deployment/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output - Docker/Kubernetes/Helm best practices
├── infrastructure.md    # Phase 1 output - Kubernetes resource specifications
├── quickstart.md        # Phase 1 output - Deployment guide
├── contracts/           # Phase 1 output - Dockerfile and Helm chart specifications
│   ├── dockerfile-frontend.md
│   ├── dockerfile-backend.md
│   └── helm-chart-structure.md
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
# Web application structure (existing)
backend/
├── src/
│   ├── models/          # SQLModel models (existing)
│   ├── services/        # Business logic (existing)
│   ├── agents/          # Groq agent and MCP tools (existing)
│   ├── mcp_tools/       # MCP tool definitions (existing)
│   └── api/             # FastAPI endpoints (existing)
├── tests/               # Backend tests (existing)
├── requirements.txt     # Python dependencies (existing)
├── Dockerfile           # NEW - Backend container definition
└── .dockerignore        # NEW - Build context exclusions

frontend/
├── src/
│   ├── app/             # Next.js App Router pages (existing)
│   ├── components/      # React components (existing)
│   ├── lib/             # Utilities and types (existing)
│   └── services/        # API client (existing)
├── public/              # Static assets (existing)
├── tests/               # Frontend tests (existing)
├── package.json         # Node dependencies (existing)
├── next.config.js       # Next.js configuration (existing)
├── Dockerfile           # NEW - Frontend container definition
└── .dockerignore        # NEW - Build context exclusions

# Infrastructure (NEW)
charts/
└── todo-app/            # Helm chart for entire application
    ├── Chart.yaml       # Chart metadata
    ├── values.yaml      # Configuration values
    ├── templates/       # Kubernetes resource templates
    │   ├── frontend-deployment.yaml
    │   ├── frontend-service.yaml
    │   ├── backend-deployment.yaml
    │   ├── backend-service.yaml
    │   ├── secrets.yaml
    │   └── configmap.yaml
    └── .helmignore      # Helm packaging exclusions

# Documentation (NEW/UPDATED)
.env.example             # NEW - Environment variable template
DEPLOYMENT.md            # NEW - Deployment guide
README.md                # UPDATED - Add Kubernetes deployment section
```

**Structure Decision**: Web application structure with added infrastructure layer. Existing `backend/` and `frontend/` directories remain unchanged except for new Dockerfiles and .dockerignore files. New `charts/` directory contains Helm chart for Kubernetes deployment. This structure maintains separation between application code and infrastructure definitions, aligning with Infrastructure as Code principles.

## Complexity Tracking

> **No violations detected** - All constitution principles satisfied without exceptions.

This feature adds infrastructure complexity (Docker, Kubernetes, Helm) but does not violate constitution principles. The added complexity is:
- **Justified**: Required for Phase IV cloud-native deployment objectives
- **Bounded**: Limited to infrastructure layer, application code unchanged
- **Documented**: Helm charts provide Infrastructure as Code
- **Reproducible**: Entire deployment scriptable from documented commands

## Phase 0: Research & Best Practices

**Objective**: Research Docker, Kubernetes, and Helm best practices for Next.js and FastAPI applications. Resolve any unknowns about multi-stage builds, health checks, and Helm chart structure.

**Research Tasks**:
1. **Multi-stage Docker builds** for Next.js (production optimization)
2. **Multi-stage Docker builds** for FastAPI (minimal Python images)
3. **Health check endpoints** for Next.js and FastAPI
4. **Kubernetes liveness vs readiness probes** (configuration and timing)
5. **Helm chart structure** for multi-service applications
6. **Kubernetes Secrets** management for database credentials and JWT secrets
7. **Service discovery** in Kubernetes (DNS resolution between services)
8. **imagePullPolicy** configuration for local development
9. **Gordon, kubectl-ai, kagent** usage patterns and capabilities

**Output**: `research.md` with decisions, rationale, and alternatives for each research area.

## Phase 1: Infrastructure Design

**Objective**: Design Dockerfile specifications, Kubernetes resource definitions, and Helm chart structure. Document deployment procedures.

**Design Artifacts**:

1. **infrastructure.md**: Kubernetes resource specifications
   - Deployment specs (replicas, resource limits, health probes)
   - Service specs (ClusterIP, port mappings)
   - Secret specs (database credentials, JWT secrets, Groq API keys)
   - ConfigMap specs (non-sensitive configuration)

2. **contracts/dockerfile-frontend.md**: Frontend Dockerfile specification
   - Base image selection (node:18-alpine or similar)
   - Multi-stage build stages (dependencies, build, production)
   - Environment variable requirements
   - Health check endpoint implementation
   - Build optimization strategies

3. **contracts/dockerfile-backend.md**: Backend Dockerfile specification
   - Base image selection (python:3.11-slim or similar)
   - Multi-stage build stages (dependencies, production)
   - Environment variable requirements
   - Health check endpoint implementation (/health)
   - Build optimization strategies

4. **contracts/helm-chart-structure.md**: Helm chart specification
   - Chart.yaml metadata
   - values.yaml structure and defaults
   - Template organization
   - Secret and ConfigMap management
   - Customization points

5. **quickstart.md**: Deployment guide
   - Prerequisites (Docker Desktop, Minikube, Helm, kubectl)
   - Environment setup steps
   - Image build commands
   - Helm installation commands
   - Verification steps
   - Troubleshooting guide

**Agent Context Update**: Run `.specify/scripts/bash/update-agent-context.sh claude` to add Docker, Kubernetes, and Helm to active technologies.

## Phase 2: Task Breakdown

**Objective**: Generate dependency-ordered task list for implementation. This phase is executed by `/sp.tasks` command, NOT by `/sp.plan`.

**Expected Task Categories**:
1. **Containerization Tasks** (P1)
   - Create frontend Dockerfile
   - Create backend Dockerfile
   - Create .dockerignore files
   - Implement health check endpoints
   - Build and test Docker images locally

2. **Helm Chart Tasks** (P2)
   - Create Helm chart structure
   - Define Deployment templates
   - Define Service templates
   - Define Secret templates
   - Define ConfigMap templates
   - Create values.yaml with defaults

3. **Deployment Tasks** (P2)
   - Document prerequisites
   - Create .env.example
   - Test Minikube deployment
   - Verify pod status and logs
   - Test application functionality
   - Document deployment procedures

4. **Scaling and Recovery Tasks** (P3)
   - Test horizontal scaling
   - Test pod restart recovery
   - Test Minikube restart recovery
   - Document scaling procedures

5. **AI DevOps Tasks** (P4)
   - Document Gordon usage
   - Document kubectl-ai usage
   - Document kagent usage
   - Optimize Dockerfiles with Gordon

## Implementation Strategy

### Phased Rollout

**Phase 1: Containerization (P1 - Foundation)**
- Create Dockerfiles for frontend and backend
- Implement health check endpoints
- Build images locally
- Test containers with `docker run`
- **Success Criteria**: Both services run in containers and respond to health checks

**Phase 2: Kubernetes Deployment (P2 - Core)**
- Create Helm chart structure
- Define Kubernetes resources
- Deploy to Minikube
- Verify pod status and functionality
- **Success Criteria**: Application fully functional in Kubernetes with 100% feature parity

**Phase 3: Scaling and Recovery (P3 - Validation)**
- Test horizontal scaling
- Test pod restart recovery
- Test Minikube restart recovery
- **Success Criteria**: System handles scaling and failures gracefully

**Phase 4: AI DevOps (P4 - Enhancement)**
- Integrate Gordon for Dockerfile optimization
- Use kubectl-ai for cluster management
- Use kagent for diagnostics
- **Success Criteria**: AI tools successfully assist with operations

### Critical Path

```
Dockerfiles → Health Checks → Local Testing → Helm Charts → Minikube Deployment → Verification
```

**Blockers**:
- Dockerfiles must be complete before Helm charts (images must exist)
- Health checks must be implemented before Kubernetes deployment (probes require endpoints)
- Local testing must pass before Minikube deployment (validate containers work)

### Rollback Strategy

- **Docker build failures**: Fix Dockerfile, rebuild
- **Container startup failures**: Check environment variables, fix configuration
- **Helm install failures**: Validate chart with `helm lint`, fix templates
- **Pod failures**: Check logs with `kubectl logs`, fix application or configuration
- **Complete rollback**: `helm uninstall`, fix issues, redeploy

## Risk Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Docker build failures | HIGH | Use Gordon for Dockerfile generation, test builds incrementally |
| Environment variable misconfiguration | HIGH | Create .env.example, document all required variables |
| Database connection failures from containers | HIGH | Test connection from containers before Kubernetes deployment |
| Kubernetes networking issues | MEDIUM | Use standard service discovery patterns, test DNS resolution |
| Health check failures | MEDIUM | Implement simple HTTP endpoints, test locally first |
| Image size too large | LOW | Use multi-stage builds, alpine/slim base images |
| Minikube resource constraints | LOW | Document minimum resource requirements, test on standard hardware |

## Success Metrics

- [ ] Frontend Dockerfile builds successfully in < 5 minutes
- [ ] Backend Dockerfile builds successfully in < 5 minutes
- [ ] Containers start and reach healthy state in < 30 seconds
- [ ] Helm chart installs successfully on first attempt
- [ ] All pods reach Running state in < 60 seconds
- [ ] Application functionality 100% identical to non-containerized version
- [ ] Scaling from 1 to 3 replicas completes in < 30 seconds
- [ ] Pod restart recovery completes in < 30 seconds
- [ ] Full deployment from scratch completes in < 5 minutes
- [ ] System works offline after initial image builds
- [ ] Gordon successfully optimizes Dockerfiles
- [ ] kubectl-ai successfully manages deployments
- [ ] kagent successfully diagnoses cluster issues

## Next Steps

1. **Execute Phase 0**: Create `research.md` with Docker/Kubernetes/Helm best practices
2. **Execute Phase 1**: Create infrastructure design artifacts (infrastructure.md, contracts/, quickstart.md)
3. **Update Agent Context**: Run update-agent-context.sh to add new technologies
4. **Run `/sp.tasks`**: Generate dependency-ordered task list
5. **Begin Implementation**: Use specialized agents for each domain (general-purpose for infrastructure)

---

**Plan Status**:  Complete - Ready for Phase 0 research
