<!--
Sync Impact Report:
- Version: 2.0.0 → 3.0.0 (Major architectural shift to containerized Kubernetes deployment)
- Rationale: MAJOR version bump due to backward-incompatible infrastructure changes:
  - Deployment paradigm shift: Cloud platforms (Vercel/Hugging Face) → Local Kubernetes (Minikube)
  - New infrastructure layer: Docker containers + Kubernetes orchestration + Helm charts
  - New operational model: Serverless → Container-based with manual scaling
  - New tooling: Gordon (Docker AI), kubectl-ai, kagent for AI-assisted DevOps
  - Infrastructure as Code: All deployments defined in Helm charts
  - Reproducibility requirement: Entire system rebuildable from scratch
- Modified Principles:
  - "Stateless Backend Architecture" → Enhanced with Kubernetes pod restart requirements
  - "Spec-Driven Reproducibility" → Enhanced with infrastructure reproducibility
  - "Security by Default" → Enhanced with Kubernetes Secrets and cluster security
- Added Principles:
  - Principle VIII: Container-First Architecture (Docker, buildable images)
  - Principle IX: Infrastructure as Code (Helm charts, no manual kubectl edits)
  - Principle X: Reproducible Deployments (scriptable, rebuildable from scratch)
  - Principle XI: AI-Assisted DevOps (Gordon, kubectl-ai, kagent)
  - Principle XII: Health and Observability (liveness/readiness probes, logs)
- Maintained Principles:
  - Natural Language First (application layer unchanged)
  - Agentic Design (application layer unchanged)
  - Tool-Driven Actions (application layer unchanged)
  - Security by Default (enhanced for Kubernetes)
  - Graceful Error Handling (application layer unchanged)
- Removed Sections:
  - OpenAI Agents SDK references (Phase III used Groq LLM, not OpenAI)
  - Cloud deployment specific requirements (Vercel, Hugging Face Spaces)
- Technology Stack Changes:
  - Added: Docker Desktop, Minikube, Helm, Gordon, kubectl-ai, kagent
  - Maintained: FastAPI, SQLModel, Neon PostgreSQL, Better Auth, Next.js
  - Removed: OpenAI ChatKit (Phase III uses Next.js frontend)
- Templates Status:
  ✅ spec-template.md - Compatible, infrastructure specs can follow same structure
  ✅ tasks-template.md - Compatible, infrastructure tasks follow same breakdown
  ✅ plan-template.md - Compatible, constitution check will reflect new principles
  ⚠ May need new templates for Dockerfile specifications and Helm chart definitions
- Follow-up TODOs:
  - Consider creating Dockerfile specification template
  - Consider creating Helm chart specification template
  - Update quickstart.md with Minikube setup and deployment instructions
  - Document Gordon, kubectl-ai, and kagent usage patterns
-->

# AI-Powered Todo Chatbot Constitution - Phase IV: Cloud-Native Deployment

## Core Principles

### I. Natural Language First

Users MUST manage tasks through natural conversation, not traditional forms or UI controls. The system MUST interpret user intent from conversational input and execute appropriate actions through AI agents. All task operations MUST be accessible via natural language commands.

**Conversational Requirements**:
- Users express intent in plain English (e.g., "Add a task to buy groceries")
- AI agent interprets intent and selects appropriate MCP tools
- System responds with friendly, conversational feedback
- No forms, buttons, or traditional CRUD interfaces required
- Conversation history provides context for follow-up requests

**Rationale**: Natural language interfaces reduce friction and make task management more intuitive. Users should interact with the system as they would with a human assistant, not navigate complex UIs.

### II. Agentic Design

AI agents MUST use MCP (Model Context Protocol) tools for ALL task operations. Agents MUST NOT directly access the database or perform operations outside the defined tool set. Tool selection MUST be driven by user intent interpretation, not hardcoded logic.

**Agent Requirements**:
- Groq LLM (llama-3.3-70b-versatile) handles conversation and tool orchestration
- MCP tools provide standardized interfaces for task operations (create, read, update, delete, list, complete)
- Agents select tools based on user intent analysis
- Tool calls MUST be logged and returned in API responses
- Agent behavior MUST follow defined specification for consistency

**Tool Architecture**:
- MCP tools are the ONLY interface to task data
- Each tool has clear input/output contracts
- Tools handle validation, authorization, and database operations
- Tools return structured responses for agent interpretation
- No direct database writes outside MCP tools

**Rationale**: Tool-driven architecture ensures consistent behavior, enables observability, and maintains clear separation between AI reasoning and data operations. MCP provides standardization for tool interfaces.

### III. Stateless Backend Architecture

The backend server MUST hold no conversation state in memory. All conversation history MUST persist in the database. Each chat request MUST be self-contained with full conversation context. Server restarts and pod restarts MUST NOT break ongoing conversations.

**Stateless Requirements**:
- Chat endpoint receives full conversation history with each request
- Backend reconstructs context from database on every request
- No in-memory session storage or conversation caching
- Conversation history stored in database with user_id association
- Server can scale horizontally without session affinity
- Kubernetes pod restarts do not affect conversation continuity

**Request Cycle**:
1. Client sends message + conversation_id (or null for new conversation)
2. Backend loads conversation history from database
3. Backend sends history + new message to Groq LLM
4. Agent processes message, may call MCP tools
5. Backend saves updated conversation history to database
6. Backend returns agent response + tool call logs to client

**Rationale**: Stateless architecture enables horizontal scaling, simplifies deployment, and ensures conversation persistence across server and pod restarts. Critical for Kubernetes environments.

### IV. Tool-Driven Actions

All task operations MUST be executed through MCP tools. No direct database writes are permitted outside the tool layer. Tools MUST enforce authorization, validation, and business logic. Agent responses MUST reflect tool execution results.

**Tool Enforcement**:
- Create task → `create_task` MCP tool
- List tasks → `list_tasks` MCP tool
- Update task → `update_task` MCP tool
- Delete task → `delete_task` MCP tool
- Mark complete → `complete_task` MCP tool
- Complete all → `complete_all_tasks` MCP tool
- Delete all → `delete_all_tasks` MCP tool
- Show insights → `show_insights` MCP tool
- Suggest subtasks → `suggest_subtasks` MCP tool
- Tools validate input and check user ownership
- Tools return success/failure with descriptive messages
- Agent interprets tool results and responds conversationally

**Rationale**: Tool-driven architecture provides a single source of truth for operations, enables consistent authorization enforcement, and makes the system auditable and testable.

### V. Security by Default

JWT-based authentication MUST be enforced on all chat and tool endpoints. User data isolation MUST be guaranteed at the tool level. Conversation history MUST be filtered by authenticated user. Unauthorized requests MUST return 401 responses. Kubernetes Secrets MUST be used for sensitive configuration.

**Security Requirements**:
- JWT token verified on every chat request
- User ID extracted from token and passed to tools
- MCP tools filter all queries by authenticated user_id
- Conversation history isolated per user
- Tool calls include user context for authorization
- Invalid/expired tokens return 401 Unauthorized
- No cross-user data access permitted

**Kubernetes Security**:
- Secrets stored in Kubernetes Secrets (not ConfigMaps or environment variables in manifests)
- No credentials in Docker images or source code
- Database connection strings in Secrets
- JWT secrets in Secrets
- Groq API keys in Secrets
- Only internal cluster communication between services
- Minimal port exposure (only necessary ingress)

**Tool-Level Authorization**:
- Every MCP tool receives authenticated user_id
- Tools query database with WHERE user_id = {authenticated_user_id}
- Create operations automatically set user_id from token
- Update/Delete operations verify ownership before execution
- List operations return only current user's data

**Rationale**: Multi-user applications require strict security boundaries. Tool-level enforcement ensures no operation can bypass authorization checks. Kubernetes Secrets provide secure configuration management.

### VI. Spec-Driven Reproducibility

Development MUST follow the Spec-Kit Plus workflow: Write spec → Generate plan → Break into tasks → Implement via Claude Code. No manual coding is permitted. All implementation decisions MUST be traceable to specification documents. Infrastructure MUST be reproducible from specifications.

**Workflow Steps**:
1. `/sp.specify` - Create detailed feature specification with conversational scenarios and infrastructure requirements
2. `/sp.plan` - Generate architectural plan including MCP tool definitions, agent behavior, and infrastructure design
3. `/sp.tasks` - Break down into testable, prioritized tasks (application + infrastructure)
4. Implement using specialized agents (auth-security, fastapi-backend-dev, neon-db-manager, nextjs-ui-builder)
5. Document with PHRs and ADRs

**Agent Usage**:
- `auth-security` for JWT authentication and user isolation
- `fastapi-backend-dev` for chat endpoint and MCP server implementation
- `neon-db-manager` for database schema and conversation storage
- `nextjs-ui-builder` for frontend components and pages
- General-purpose agent for Docker, Kubernetes, and Helm work

**Rationale**: Reproducibility is a core evaluation criterion for hackathon projects. The development process itself demonstrates systematic engineering practices. Infrastructure must be as reproducible as application code.

### VII. Graceful Error Handling

All errors MUST be handled gracefully with friendly, conversational responses. System failures MUST NOT expose technical details to users. Tool failures MUST be interpreted by the agent and communicated naturally. Conversation flow MUST continue even after errors. Container and pod failures MUST be logged and recoverable.

**Error Handling Requirements**:
- Tool failures return structured error messages
- Agent interprets errors and responds conversationally
- No stack traces or technical jargon in user-facing responses
- Validation errors explained in plain language
- System errors result in "I'm having trouble with that" style responses
- Conversation history preserved even when errors occur
- Container crashes logged via kubectl logs
- Pod restarts do not lose conversation state (stateless + database persistence)

**Example Error Responses**:
- Tool validation failure → "I couldn't add that task because the title is required."
- Authorization failure → "I can only show you your own tasks."
- System error → "I'm having trouble completing that request right now. Please try again."
- Database connection error → "I'm having trouble connecting to the database. Please try again in a moment."

**Rationale**: Conversational interfaces must maintain natural interaction even during failures. Technical errors should be logged but not exposed to users. Kubernetes environments require robust error recovery.

### VIII. Container-First Architecture

Every service MUST run in a Docker container. All services MUST have a Dockerfile. Images MUST be buildable with a single `docker build` command. No manual configuration or setup steps are permitted inside containers. Containers MUST be stateless and ephemeral.

**Container Requirements**:
- Frontend (Next.js) MUST have a Dockerfile
- Backend (FastAPI) MUST have a Dockerfile
- Images MUST be built locally (no external registries required for local deployment)
- Dockerfiles MUST use multi-stage builds where appropriate
- Base images MUST be official and version-pinned
- No hardcoded secrets or credentials in images
- Environment variables for all configuration
- Health check endpoints for liveness/readiness probes

**Image Build Standards**:
- Build command: `docker build -t <service-name>:<version> .`
- No manual file copying or configuration after build
- Dependencies installed during build (requirements.txt, package.json)
- Production-ready images (no development dependencies in final stage)
- Minimal image size (use alpine or slim base images where possible)

**Rationale**: Container-first architecture ensures consistency across environments, simplifies deployment, and enables Kubernetes orchestration. Buildable images guarantee reproducibility.

### IX. Infrastructure as Code

All Kubernetes deployments MUST be defined in Helm charts. No manual `kubectl` edits are permitted in the deployment workflow. All configuration MUST be in `values.yaml` or environment variables. Infrastructure MUST be version-controlled and reviewable.

**Helm Chart Requirements**:
- One Helm chart per service (frontend, backend) or unified chart
- Deployments, Services, Ingress, ConfigMaps, Secrets defined in templates
- Configuration externalized in `values.yaml`
- No hardcoded values in templates (use template variables)
- Chart versioning follows semantic versioning
- Chart MUST be installable with: `helm install <release-name> <chart-path>`
- Chart MUST be upgradeable with: `helm upgrade <release-name> <chart-path>`

**No Manual kubectl Edits**:
- All changes MUST go through Helm chart updates
- No `kubectl edit` or `kubectl patch` in production workflow
- Debugging with `kubectl` is permitted (logs, describe, exec)
- AI tools (kubectl-ai, kagent) can assist with troubleshooting but not manual edits

**Configuration Management**:
- Environment-specific values in separate `values-<env>.yaml` files
- Secrets managed via Kubernetes Secrets (not in values.yaml)
- ConfigMaps for non-sensitive configuration
- Helm template functions for conditional logic

**Rationale**: Infrastructure as Code ensures reproducibility, enables version control, and prevents configuration drift. Helm provides standardized packaging and deployment for Kubernetes applications.

### X. Reproducible Deployments

The entire system MUST be deployable from scratch with documented commands only. No manual steps, GUI interactions, or undocumented configuration are permitted. Deployment MUST be scriptable and automatable. Cluster recreation MUST not require manual intervention.

**Reproducibility Requirements**:
- System starts with: `minikube start` + `helm install`
- No manual kubectl commands required for initial deployment
- All dependencies documented (Docker Desktop, Minikube, Helm, kubectl)
- Environment setup scriptable (e.g., `setup.sh` for prerequisites)
- Database migrations run automatically on backend startup
- Secrets creation documented and scriptable

**Deployment Script Standards**:
- Clear step-by-step instructions in README.md
- Scripts MUST be idempotent (safe to run multiple times)
- Error handling and validation in scripts
- Prerequisites checked before execution
- Rollback procedures documented

**Recovery Requirements**:
- System MUST recover after `minikube delete` + `minikube start`
- Pod restarts MUST not break functionality (stateless + database persistence)
- Scaling replicas MUST work without manual intervention
- Database connection MUST reconnect automatically after failures

**Rationale**: Reproducibility is critical for hackathon evaluation, team collaboration, and production reliability. Documented, scriptable deployments eliminate "works on my machine" problems.

### XI. AI-Assisted DevOps

AI tools MUST be used for Docker, Kubernetes, and Helm operations where appropriate. Gordon MUST assist with Dockerfile creation and optimization. kubectl-ai and kagent MUST assist with cluster management and troubleshooting. Manual YAML writing MUST be minimized.

**AI Tool Usage**:
- **Gordon (Docker AI)**: Dockerfile generation, image optimization, container troubleshooting
- **kubectl-ai**: Kubernetes resource management, debugging, log analysis
- **kagent**: Cluster diagnostics, pod troubleshooting, resource optimization
- **Claude Code**: Helm chart generation, infrastructure planning, documentation

**Gordon Usage Patterns**:
- Generate Dockerfiles: `gordon generate dockerfile for <service>`
- Optimize images: `gordon optimize <image-name>`
- Debug containers: `gordon debug <container-id>`
- Best practices: `gordon lint <dockerfile>`

**kubectl-ai Usage Patterns**:
- Diagnose issues: `kubectl-ai diagnose pod <pod-name>`
- Analyze logs: `kubectl-ai logs <pod-name> --analyze`
- Resource recommendations: `kubectl-ai recommend resources for <deployment>`
- Troubleshooting: `kubectl-ai troubleshoot <resource-type> <resource-name>`

**kagent Usage Patterns**:
- Cluster health: `kagent health check`
- Pod diagnostics: `kagent diagnose pod <pod-name>`
- Performance analysis: `kagent analyze performance`
- Resource optimization: `kagent optimize resources`

**Rationale**: AI-assisted DevOps accelerates development, reduces errors, and demonstrates modern tooling practices. AI tools provide expert guidance for complex Kubernetes operations.

### XII. Health and Observability

All services MUST implement health check endpoints. Kubernetes liveness and readiness probes MUST be configured. Logs MUST be accessible via `kubectl logs`. Pod status MUST be monitorable via `kubectl get pods`. No external observability stack required for Phase IV.

**Health Check Requirements**:
- Backend MUST expose `/health` endpoint (returns 200 OK when healthy)
- Frontend MUST expose health check endpoint
- Liveness probes configured in Deployment manifests
- Readiness probes configured in Deployment manifests
- Probes MUST fail fast (timeout < 5 seconds)
- Probes MUST not depend on external services (database checks optional)

**Logging Requirements**:
- All services MUST log to stdout/stderr (captured by Kubernetes)
- Logs MUST be structured (JSON preferred) or human-readable
- Log levels: ERROR, WARN, INFO, DEBUG
- Logs accessible via: `kubectl logs <pod-name>`
- No log aggregation required (kubectl logs sufficient for Phase IV)

**Monitoring Requirements**:
- Pod status: `kubectl get pods`
- Resource usage: `kubectl top pods` (if metrics-server enabled)
- Events: `kubectl get events`
- Describe resources: `kubectl describe <resource-type> <resource-name>`
- No Prometheus/Grafana required for Phase IV

**Rationale**: Health checks enable Kubernetes self-healing. Logs provide debugging visibility. Basic observability is sufficient for local development and hackathon demonstration.

## Technology Stack Constraints

The following technology stack is MANDATORY and MUST NOT be substituted:

| Layer | Technology | Version |
|-------|-----------|---------|
| **Application** | | |
| Frontend | Next.js 16+ (App Router) | Latest stable |
| Backend | Python FastAPI | 0.109+ |
| AI Framework | Groq API (llama-3.3-70b-versatile) | Latest |
| ORM | SQLModel | 0.0.14+ |
| Database | Neon Serverless PostgreSQL | Latest |
| Authentication | Better Auth (JWT tokens) | Latest |
| **Infrastructure** | | |
| Containerization | Docker Desktop | Latest stable |
| Docker AI | Gordon | Latest |
| Orchestration | Kubernetes (Minikube) | Latest stable |
| Package Manager | Helm | 3.x |
| AI DevOps | kubectl-ai, kagent | Latest |
| **Development** | | |
| Development Tool | Claude Code + Spec-Kit Plus | Current |

**Application Constraints**:
- Backend MUST implement chat endpoint and MCP tools
- Chat endpoint MUST be stateless (no in-memory conversation state)
- MCP tools MUST match specification (9 tools: create, list, update, complete, complete_all, delete, delete_all, show_insights, suggest_subtasks)
- Conversation history MUST persist in database with user_id association
- Environment variables MUST be used for all configuration
- Database migrations MUST be version-controlled and reversible
- CORS MUST be configured to allow frontend-backend communication

**Infrastructure Constraints**:
- All services MUST run in Docker containers
- Deployments MUST use Helm charts (not raw manifests only)
- Database remains Neon Serverless (external, not containerized)
- Local deployment on Minikube only (no cloud provider)
- Images built locally (no external registry required)
- Secrets managed via Kubernetes Secrets
- Health checks (liveness/readiness probes) required

**Rationale**: Technology stack specified by hackathon Phase IV requirements. Containerization and Kubernetes orchestration are core to cloud-native architecture. AI-assisted DevOps tools demonstrate modern practices.

## Development Workflow

### Spec-Driven Development Process

1. **Specification Phase** (`/sp.specify`)
   - Write conversational scenarios (user says X, system does Y)
   - Define MCP tool specifications (inputs, outputs, behavior)
   - Define agent behavior specification (how to interpret intent)
   - Define infrastructure requirements (containers, Kubernetes resources, Helm charts)
   - Identify acceptance criteria for conversational interactions and deployment
   - Prioritize scenarios (P1, P2, P3)

2. **Planning Phase** (`/sp.plan`)
   - Research Groq LLM and MCP tool integration
   - Design conversation storage schema
   - Define MCP tool implementations
   - Design stateless chat endpoint architecture
   - Design Docker container architecture (Dockerfiles, multi-stage builds)
   - Design Kubernetes resources (Deployments, Services, Ingress, ConfigMaps, Secrets)
   - Design Helm chart structure (templates, values.yaml)
   - Document in `plan.md`, `research.md`, `data-model.md`, `contracts/`, `infrastructure.md`

3. **Task Breakdown** (`/sp.tasks`)
   - Generate dependency-ordered task list
   - Include application tasks (chatbot features)
   - Include infrastructure tasks (Dockerfiles, Helm charts, deployment)
   - Group tasks by scenario for independent implementation
   - Mark parallel tasks with [P] flag
   - Include exact file paths in task descriptions
   - Output to `tasks.md`

4. **Implementation Phase**
   - Use specialized agents for each domain:
     - `auth-security` for JWT authentication
     - `fastapi-backend-dev` for chat endpoint and MCP tools
     - `neon-db-manager` for database schema and conversation storage
     - `nextjs-ui-builder` for frontend components and pages
     - General-purpose agent for Docker, Kubernetes, Helm work
   - Use AI DevOps tools:
     - Gordon for Dockerfile generation and optimization
     - kubectl-ai for Kubernetes resource management
     - kagent for cluster diagnostics and troubleshooting
   - Implement tasks in priority order (P1 → P2 → P3)
   - Each scenario MUST be independently testable
   - Commit after each completed task or logical group

5. **Containerization Phase**
   - Create Dockerfiles for frontend and backend
   - Build Docker images locally
   - Test containers individually (docker run)
   - Optimize images (multi-stage builds, minimal base images)
   - Document build commands

6. **Kubernetes Deployment Phase**
   - Create Helm chart structure
   - Define Kubernetes resources (Deployments, Services, ConfigMaps, Secrets)
   - Configure health checks (liveness/readiness probes)
   - Test deployment on Minikube
   - Verify pod status, logs, and functionality
   - Document deployment commands

7. **Documentation Phase**
   - Create Prompt History Records (PHRs) for all significant work
   - Suggest ADRs for architectural decisions (MCP tool design, agent behavior, infrastructure choices)
   - Update README.md with setup instructions (Docker, Minikube, Helm)
   - Document deployment procedures (start, stop, scale, troubleshoot)
   - Document AI tool usage (Gordon, kubectl-ai, kagent)

### Agent Usage Rules

- **Authentication work** → MUST use `auth-security` agent
- **Chat endpoint and MCP tools** → MUST use `fastapi-backend-dev` agent
- **Database schema and conversation storage** → MUST use `neon-db-manager` agent
- **Frontend components and pages** → MUST use `nextjs-ui-builder` agent
- **Docker, Kubernetes, Helm work** → Use general-purpose agent with clear scope
- **Cross-cutting concerns** → Use general-purpose agent with clear scope

### AI DevOps Tool Usage Rules

- **Dockerfile creation** → Use Gordon for generation and optimization
- **Kubernetes troubleshooting** → Use kubectl-ai for diagnostics and log analysis
- **Cluster management** → Use kagent for health checks and resource optimization
- **Helm chart generation** → Use Claude Code with clear specifications
- **Manual YAML writing** → Minimize; prefer AI-generated templates

### Quality Gates

Before considering any phase complete:
- [ ] All placeholders in documents resolved
- [ ] Constitution principles verified
- [ ] No hardcoded secrets or API keys
- [ ] MCP tool contracts documented and consistent
- [ ] User isolation enforced in all tools
- [ ] Conversation history persists correctly
- [ ] Stateless backend verified (server restart doesn't break conversations)
- [ ] Agent behavior follows specification
- [ ] Dockerfiles exist for all services
- [ ] Docker images build successfully
- [ ] Helm charts exist and are valid
- [ ] Deployment succeeds on Minikube
- [ ] Pods reach Running state
- [ ] Health checks pass (liveness/readiness probes)
- [ ] Services accessible via browser/API
- [ ] Chatbot fully functional inside cluster
- [ ] Scaling replicas works
- [ ] System recovers after pod restart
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
- MCP tools used for all task operations
- Stateless backend architecture maintained
- Container-first architecture followed
- Infrastructure as Code principles met
- Reproducible deployment verified
- AI DevOps tools used appropriately
- Health checks and observability implemented

### Complexity Justification

Any deviation from simplicity principles MUST be justified in the implementation plan's Complexity Tracking section. Unjustified complexity will be rejected in code review.

**Version**: 3.0.0 | **Ratified**: 2026-01-14 | **Last Amended**: 2026-02-04
