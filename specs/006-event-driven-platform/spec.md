# Feature Specification: Cloud-Native Event-Driven Todo Chatbot Platform

**Feature Branch**: `006-event-driven-platform`
**Created**: 2026-02-12
**Status**: Draft
**Input**: User description: "Cloud-Native Event-Driven Todo Chatbot Platform with Kafka, Dapr, Kubernetes, and CI/CD - Transform the Todo Chatbot from a single-service app into a production-grade, event-driven, microservices architecture that runs locally on Minikube and in cloud Kubernetes (OKE), using Kafka + Dapr + CI/CD + Monitoring + Observability."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Advanced Task Management Features (Priority: P1)

Users need to manage tasks with advanced features including recurring tasks, due dates, reminders, priorities, tags, search, filtering, and sorting to organize their work effectively.

**Why this priority**: Core product functionality that directly delivers user value. Without these features, the system remains a basic todo app. These features are essential for demonstrating the event-driven architecture's ability to handle complex business logic.

**Independent Test**: Can be fully tested by creating tasks with various attributes (due dates, priorities, tags), setting up recurring tasks, and verifying search/filter/sort functionality works correctly. Delivers immediate value to users managing their tasks.

**Acceptance Scenarios**:

1. **Given** a user is logged in, **When** they create a task with a due date of "next Friday", **Then** the system parses the natural language date and stores the correct due date
2. **Given** a user creates a recurring task with rule "every Monday", **When** the task is completed, **Then** a new instance is automatically created for the next Monday
3. **Given** a user has multiple tasks, **When** they search for "meeting", **Then** all tasks containing "meeting" in title or description are displayed
4. **Given** a user has tasks with different priorities, **When** they filter by "high priority", **Then** only high-priority tasks are shown
5. **Given** a user has tasks with various due dates, **When** they sort by "due date ascending", **Then** tasks are ordered from earliest to latest due date
6. **Given** a user sets a reminder for a task, **When** the reminder time arrives, **Then** the user receives a notification
7. **Given** a user adds tags to tasks, **When** they filter by a specific tag, **Then** only tasks with that tag are displayed

---

### User Story 2 - Event-Driven Architecture with Real-Time Updates (Priority: P1)

Users need to see real-time updates across all their devices when tasks are created, updated, or completed, ensuring consistency and immediate feedback.

**Why this priority**: Demonstrates the core architectural transformation to event-driven microservices. This is the foundation for all other infrastructure improvements and is critical for hackathon evaluation.

**Independent Test**: Can be fully tested by opening the app in two browser windows, making changes in one window, and verifying updates appear instantly in the other window. Delivers immediate value through real-time synchronization.

**Acceptance Scenarios**:

1. **Given** a user has the app open in two browser tabs, **When** they create a task in tab 1, **Then** the task appears in tab 2 within 2 seconds without refresh
2. **Given** a user completes a task in the mobile view, **When** they switch to desktop view, **Then** the task shows as completed without manual refresh
3. **Given** a task is updated by the chatbot, **When** the user is viewing the task list, **Then** the update appears in real-time
4. **Given** a recurring task instance is created automatically, **When** the user is viewing their task list, **Then** the new task appears without refresh
5. **Given** a reminder notification is triggered, **When** the user has the app open, **Then** they see an in-app notification immediately

---

### User Story 3 - Local Development Environment (Minikube) (Priority: P1)

Developers need to run the entire event-driven system locally on Minikube with a single command, including all microservices, Kafka, Dapr, and the database.

**Why this priority**: Essential for development workflow and demonstrates reproducibility. Without local deployment, developers cannot iterate on features or test the full system. Critical for hackathon judges to evaluate the system.

**Independent Test**: Can be fully tested by running `helm install` on a clean Minikube cluster and verifying all pods reach Running state, health checks pass, and the application is accessible via browser. Delivers immediate value by enabling local development.

**Acceptance Scenarios**:

1. **Given** a developer has Minikube running, **When** they run `helm install todo-app ./charts/todo-app -f values-dev.yaml`, **Then** all pods (frontend, backend, task-service, recurring-service, notification-service, audit-service, websocket-service, Kafka, Dapr sidecars) reach Running state within 2 minutes
2. **Given** all pods are running, **When** the developer accesses `http://todo-app.local` in their browser, **Then** the application loads and is fully functional
3. **Given** the system is running locally, **When** the developer creates a task via the chatbot, **Then** events flow through Kafka and all services process them correctly
4. **Given** a pod crashes, **When** Kubernetes restarts it, **Then** the service reconnects to Kafka and resumes processing without data loss
5. **Given** the developer scales a service to 2 replicas, **When** events are published, **Then** both replicas process events without duplication

---

### User Story 4 - Cloud Deployment (Oracle Kubernetes Engine) (Priority: P2)

Operations teams need to deploy the system to Oracle Kubernetes Engine (OKE) with production-grade configuration including autoscaling, TLS, and managed Kafka.

**Why this priority**: Demonstrates cloud-native portability and production readiness. While local deployment proves the architecture works, cloud deployment proves it scales and is production-ready.

**Independent Test**: Can be fully tested by running `helm install` on an OKE cluster with production values and verifying the system is accessible via public HTTPS URL, handles load, and autoscales correctly. Delivers value by enabling production deployment.

**Acceptance Scenarios**:

1. **Given** an OKE cluster is provisioned, **When** operations run `helm install todo-app ./charts/todo-app -f values-prod.yaml`, **Then** all services deploy with 2 replicas and reach Running state
2. **Given** the system is deployed to OKE, **When** users access the public HTTPS URL, **Then** the application loads with valid TLS certificate
3. **Given** the system is under load, **When** CPU usage exceeds 70%, **Then** Horizontal Pod Autoscaler scales services from 2 to 4 replicas automatically
4. **Given** load decreases, **When** CPU usage drops below 30%, **Then** HPA scales services back down to 2 replicas
5. **Given** a service pod fails, **When** Kubernetes detects the failure via liveness probe, **Then** the pod is restarted automatically and traffic is routed only to healthy pods

---

### User Story 5 - CI/CD Automation (Priority: P2)

Development teams need automated build, test, and deployment pipelines that trigger on every commit, ensuring consistent and reliable releases.

**Why this priority**: Eliminates manual deployment errors and enables rapid iteration. Essential for demonstrating DevOps best practices and automation-first approach.

**Independent Test**: Can be fully tested by pushing a commit to the main branch and verifying GitHub Actions builds Docker images, pushes to registry, and deploys to staging automatically. Delivers value by enabling continuous delivery.

**Acceptance Scenarios**:

1. **Given** a developer pushes code to the main branch, **When** the commit is pushed, **Then** GitHub Actions triggers a build pipeline within 30 seconds
2. **Given** the build pipeline runs, **When** Docker images are built, **Then** they are tagged with the commit SHA and pushed to Docker Hub
3. **Given** images are pushed successfully, **When** the deploy stage runs, **Then** Helm upgrades the staging environment with the new images
4. **Given** staging deployment succeeds, **When** a manual approval is granted, **Then** the production deployment proceeds
5. **Given** a deployment fails, **When** the pipeline detects the failure, **Then** the system automatically rolls back to the previous version via Helm
6. **Given** tests fail during the pipeline, **When** the failure is detected, **Then** the pipeline stops and does not deploy

---

### User Story 6 - Observability and Monitoring (Priority: P2)

Operations teams need comprehensive logging, metrics, and health monitoring to diagnose issues, track performance, and ensure system reliability.

**Why this priority**: Essential for production operations and incident response. Without observability, the system is a black box and issues cannot be diagnosed effectively.

**Independent Test**: Can be fully tested by triggering various scenarios (normal operations, errors, high load) and verifying logs are accessible via `kubectl logs`, metrics are exposed, and health probes work correctly. Delivers value by enabling operational visibility.

**Acceptance Scenarios**:

1. **Given** services are running, **When** operations run `kubectl logs <pod-name>`, **Then** structured JSON logs are displayed with timestamp, level, message, and context
2. **Given** a service encounters an error, **When** the error occurs, **Then** an ERROR-level log is written with full stack trace and context
3. **Given** services expose metrics endpoints, **When** operations access `/metrics`, **Then** Prometheus-compatible metrics are returned including request count, latency, and error rate
4. **Given** a service becomes unhealthy, **When** the liveness probe fails, **Then** Kubernetes restarts the pod automatically
5. **Given** a service is not ready to receive traffic, **When** the readiness probe fails, **Then** Kubernetes removes the pod from the load balancer
6. **Given** operations need to diagnose an issue, **When** they run `kubectl get events`, **Then** recent cluster events are displayed including pod starts, failures, and scaling events

---

### User Story 7 - Dapr Runtime Abstraction (Priority: P3)

Developers need infrastructure abstraction via Dapr to ensure the system is portable across different Kafka implementations, state stores, and cloud providers without code changes.

**Why this priority**: Demonstrates architectural best practices and future-proofs the system. While not immediately visible to end users, it's critical for long-term maintainability and portability.

**Independent Test**: Can be fully tested by swapping Kafka for RabbitMQ (changing only Dapr component YAML) and verifying the application continues to work without code changes. Delivers value by enabling infrastructure flexibility.

**Acceptance Scenarios**:

1. **Given** services use Dapr Pub/Sub, **When** a task event is published, **Then** the event is sent to Kafka via Dapr sidecar without direct Kafka client code
2. **Given** services use Dapr state store, **When** transient state is saved, **Then** it is stored in Redis via Dapr without direct Redis client code
3. **Given** services use Dapr service invocation, **When** one service calls another, **Then** the call is routed through Dapr sidecars with automatic retries and circuit breaking
4. **Given** Dapr components are configured for local Kafka (Redpanda), **When** the system runs on Minikube, **Then** all Pub/Sub operations work correctly
5. **Given** Dapr components are reconfigured for managed Kafka, **When** the system runs on OKE, **Then** all Pub/Sub operations work without application code changes
6. **Given** Dapr Jobs API is configured, **When** a scheduled job is defined, **Then** it executes at the specified interval without custom cron logic

---

### Edge Cases

- What happens when Kafka is temporarily unavailable? (Services should queue events locally and retry with exponential backoff)
- How does the system handle duplicate events? (Consumers must be idempotent and use event IDs to detect duplicates)
- What happens when a recurring task rule is invalid? (System should validate rules and return clear error messages)
- How does the system handle clock skew across services? (Use UTC timestamps and allow reasonable time windows for event processing)
- What happens when a reminder notification fails to send? (System should retry with exponential backoff and log failures for manual review)
- How does the system handle database connection failures? (Services should implement connection pooling with automatic reconnection)
- What happens when a Dapr sidecar crashes? (Kubernetes should restart the sidecar automatically; application should handle temporary unavailability)
- How does the system handle schema evolution in events? (Events must be backward-compatible; consumers should ignore unknown fields)
- What happens when autoscaling reaches maximum replicas? (System should continue operating but may experience degraded performance; alerts should be triggered)
- How does the system handle partial failures in distributed transactions? (Use eventual consistency and compensating transactions; avoid distributed transactions where possible)

## Requirements *(mandatory)*

### Functional Requirements

**Advanced Task Features**:
- **FR-001**: System MUST support recurring tasks with rules (daily, weekly, monthly, custom intervals)
- **FR-002**: System MUST parse natural language dates for due dates (e.g., "tomorrow", "next Friday", "in 3 days")
- **FR-003**: System MUST automatically create new instances of recurring tasks when completed
- **FR-004**: System MUST support task priorities (low, medium, high, urgent)
- **FR-005**: System MUST support task tags (multiple tags per task)
- **FR-006**: System MUST support full-text search across task titles and descriptions
- **FR-007**: System MUST support filtering by priority, tags, due date, completion status
- **FR-008**: System MUST support sorting by due date, priority, creation date, title
- **FR-009**: System MUST support reminder notifications at specified times before due dates
- **FR-010**: System MUST trigger reminders automatically via scheduled jobs

**Event-Driven Architecture**:
- **FR-011**: System MUST publish events for all task mutations (create, update, delete, complete)
- **FR-012**: System MUST use Kafka topics for event distribution (task-events, reminders, task-updates)
- **FR-013**: System MUST implement event consumers that are idempotent
- **FR-014**: System MUST include event metadata (event_id, event_type, user_id, timestamp, payload)
- **FR-015**: System MUST support event replay for debugging and recovery
- **FR-016**: System MUST handle event processing failures with retries and dead-letter queues

**Microservices Architecture**:
- **FR-017**: System MUST separate concerns into independent services (Chat API, Task Service, Recurring Task Service, Notification Service, Audit Service, WebSocket Sync Service)
- **FR-018**: Services MUST communicate only via events (Pub/Sub) or Dapr service invocation
- **FR-019**: Services MUST be stateless and store state externally (database or Dapr state store)
- **FR-020**: Services MUST be independently deployable and scalable

**Dapr Integration**:
- **FR-021**: All services MUST run with Dapr sidecars
- **FR-022**: Services MUST use Dapr Pub/Sub for event publishing and subscription
- **FR-023**: Services MUST use Dapr state store for transient state management
- **FR-024**: Services MUST use Dapr service invocation for synchronous inter-service calls
- **FR-025**: Services MUST use Dapr Jobs API for scheduled tasks (recurring task generation, reminder triggers)
- **FR-026**: Services MUST access secrets via Dapr secrets API or Kubernetes Secrets

**Kubernetes Deployment**:
- **FR-027**: System MUST deploy to Minikube for local development
- **FR-028**: System MUST deploy to Oracle Kubernetes Engine (OKE) for production
- **FR-029**: All deployments MUST use Helm charts with environment-specific values
- **FR-030**: All services MUST have liveness and readiness probes configured
- **FR-031**: All services MUST have resource limits (CPU, memory) defined
- **FR-032**: System MUST support horizontal pod autoscaling based on CPU/memory usage

**CI/CD Automation**:
- **FR-033**: System MUST have GitHub Actions pipelines for build, test, push, deploy
- **FR-034**: Pipelines MUST build Docker images on every commit to main branch
- **FR-035**: Pipelines MUST push images to Docker Hub or OCIR with version tags
- **FR-036**: Pipelines MUST deploy to staging environment automatically
- **FR-037**: Pipelines MUST require manual approval for production deployment
- **FR-038**: Pipelines MUST support rollback via Helm history

**Observability**:
- **FR-039**: All services MUST log to stdout/stderr in structured JSON format
- **FR-040**: All services MUST expose health check endpoints (/health)
- **FR-041**: All services MUST expose Prometheus-compatible metrics endpoints (/metrics)
- **FR-042**: Logs MUST include timestamp, level, message, context, and trace IDs
- **FR-043**: Metrics MUST include request count, latency, error rate, and resource usage
- **FR-044**: System MUST support distributed tracing across services

**Security**:
- **FR-045**: All endpoints MUST enforce JWT authentication
- **FR-046**: All queries MUST filter by authenticated user_id (user isolation)
- **FR-047**: All secrets MUST be stored in Kubernetes Secrets (not ConfigMaps or environment variables in manifests)
- **FR-048**: External endpoints MUST use HTTPS with valid TLS certificates
- **FR-049**: Containers MUST run as non-root users

**Reliability**:
- **FR-050**: Services MUST reconnect to Kafka automatically after connection failures
- **FR-051**: Services MUST reconnect to database automatically after connection failures
- **FR-052**: System MUST recover correctly after pod restarts
- **FR-053**: System MUST handle partial failures gracefully without cascading failures

### Key Entities

- **Task**: Represents a todo item with attributes (title, description, due_date, priority, tags, is_completed, recurrence_rule, parent_task_id, user_id, created_at, updated_at)
- **RecurrenceRule**: Defines how a task repeats (frequency, interval, end_date, days_of_week, day_of_month)
- **Reminder**: Represents a scheduled notification for a task (task_id, reminder_time, notification_sent, user_id)
- **Event**: Represents a domain event (event_id, event_type, user_id, timestamp, payload, metadata)
- **Service**: Represents a microservice (Chat API, Task Service, Recurring Task Service, Notification Service, Audit Service, WebSocket Sync Service)
- **DaprComponent**: Represents a Dapr building block configuration (Pub/Sub, State Store, Service Invocation, Jobs API, Secrets)
- **KafkaTopic**: Represents an event stream (task-events, reminders, task-updates, audit-logs)

## Success Criteria *(mandatory)*

### Measurable Outcomes

**Functional Success**:
- **SC-001**: Users can create recurring tasks with natural language rules and new instances are generated automatically within 1 minute of completion
- **SC-002**: Users can set reminders and receive notifications within 30 seconds of the scheduled time
- **SC-003**: Users can search, filter, and sort tasks with results appearing in under 500ms
- **SC-004**: Users see real-time updates across devices within 2 seconds of changes without manual refresh
- **SC-005**: 95% of natural language date parsing succeeds correctly (e.g., "tomorrow", "next Friday")

**Event-Driven Architecture Success**:
- **SC-006**: All task mutations publish events to Kafka within 100ms
- **SC-007**: Event consumers process events within 500ms of publication
- **SC-008**: System handles 1000 events per second without message loss
- **SC-009**: Event consumers are idempotent (processing same event twice has no side effects)
- **SC-010**: System recovers from Kafka unavailability within 30 seconds of reconnection

**Deployment Success**:
- **SC-011**: System deploys to Minikube with single `helm install` command and all pods reach Running state within 2 minutes
- **SC-012**: System deploys to OKE with single `helm install` command and is accessible via public HTTPS URL within 5 minutes
- **SC-013**: System survives pod restarts without data loss or broken functionality
- **SC-014**: System scales from 2 to 10 replicas automatically under load and back down when load decreases

**CI/CD Success**:
- **SC-015**: GitHub Actions pipeline completes build, test, push, and deploy to staging within 10 minutes of commit
- **SC-016**: Failed deployments roll back automatically within 2 minutes
- **SC-017**: 100% of commits to main branch trigger automated pipeline execution
- **SC-018**: Zero manual steps required for staging deployment

**Observability Success**:
- **SC-019**: All services emit structured logs accessible via `kubectl logs` with timestamp, level, message, and context
- **SC-020**: All services expose health endpoints that respond within 1 second
- **SC-021**: All services expose metrics endpoints with request count, latency, and error rate
- **SC-022**: Operations can diagnose issues using logs and metrics without accessing service internals

**Reliability Success**:
- **SC-023**: System maintains 99.9% uptime during normal operations
- **SC-024**: System recovers from individual service failures within 30 seconds via Kubernetes self-healing
- **SC-025**: System handles database connection failures with automatic reconnection within 10 seconds
- **SC-026**: System processes events with at-least-once delivery guarantee (no message loss)

**Portability Success**:
- **SC-027**: Same Helm charts work on both Minikube and OKE with only values.yaml differences
- **SC-028**: Swapping Kafka for RabbitMQ requires only Dapr component YAML changes (no code changes)
- **SC-029**: Application code contains zero vendor-specific SDKs (AWS, Azure, GCP)
- **SC-030**: System runs identically on local and cloud environments (local-to-cloud parity)

## Scope *(mandatory)*

### In Scope

**Product Features**:
- Recurring tasks with flexible rules
- Due dates with natural language parsing
- Automated reminders
- Task priorities and tags
- Search, filter, and sort functionality
- Real-time updates across clients

**Architecture**:
- Event-driven microservices architecture
- Kafka for event streaming
- Dapr for infrastructure abstraction
- Stateless services with external state
- Loose coupling between services

**Infrastructure**:
- Kubernetes orchestration (Minikube + OKE)
- Helm charts for deployment
- Docker containers for all services
- Dapr sidecars for all services
- Kafka/Redpanda for event bus

**DevOps**:
- GitHub Actions CI/CD pipelines
- Automated build, test, push, deploy
- Staging and production environments
- Rollback capability

**Observability**:
- Structured logging to stdout/stderr
- Health check endpoints
- Prometheus-compatible metrics
- Kubernetes events and pod status

### Out of Scope

**Not Building**:
- Mobile native applications (iOS, Android)
- Enterprise SSO integration (SAML, LDAP)
- Multi-region high availability
- Vendor-specific cloud services (AWS Lambda, Azure Functions)
- Full SOC2 security compliance
- Advanced analytics and reporting dashboards
- Email/SMS notification delivery (reminders are in-app only)
- Multi-tenancy with organization hierarchies
- Advanced workflow automation (beyond recurring tasks)
- Integration with external calendar systems (Google Calendar, Outlook)

## Assumptions *(optional)*

- Users have modern web browsers (Chrome, Firefox, Safari, Edge - last 2 versions)
- Developers have Docker Desktop, Minikube, Helm, and kubectl installed locally
- OKE cluster is pre-provisioned with sufficient resources (8 vCPUs, 16GB RAM minimum)
- Neon PostgreSQL database is accessible from both Minikube and OKE
- GitHub repository has access to Docker Hub or OCIR for image storage
- Kafka/Redpanda is deployed as part of the Helm chart (not external managed service initially)
- Reminders are in-app notifications only (no email/SMS delivery)
- Natural language date parsing supports English only
- System operates in single timezone (UTC) for all timestamps
- Event retention in Kafka is 7 days (configurable)
- Maximum task title length is 500 characters
- Maximum task description length is 5000 characters
- Maximum tags per task is 10
- Recurring task rules support daily, weekly, monthly intervals (not yearly or custom complex rules initially)

## Dependencies *(optional)*

**External Services**:
- Neon Serverless PostgreSQL (already configured from Phase IV)
- Groq API for chatbot LLM (already configured from Phase III)
- Docker Hub or Oracle Cloud Infrastructure Registry (OCIR) for image storage
- GitHub for source control and CI/CD

**Infrastructure**:
- Docker Desktop for local container runtime
- Minikube for local Kubernetes cluster
- Oracle Kubernetes Engine (OKE) for cloud deployment
- Helm 3.x for Kubernetes package management
- kubectl for Kubernetes CLI operations

**Runtime**:
- Dapr 1.12+ for infrastructure abstraction
- Kafka or Redpanda for event streaming
- Kubernetes 1.25+ for orchestration

**Development Tools**:
- Claude Code for AI-assisted development
- Spec-Kit Plus for spec-driven workflow
- Specialized agents (kafka-event-architect, dapr-infra-abstractor, local-k8s-deployer, k8s-prod-deploy, cicd-pipeline-architect, observability-engineer, advanced-todo-features)

## Risks *(optional)*

**Technical Risks**:
- **Risk**: Kafka message ordering not guaranteed across partitions
  - **Mitigation**: Use single partition per user or implement sequence numbers in events
- **Risk**: Dapr sidecar adds latency to service calls
  - **Mitigation**: Measure and optimize; use async events where possible
- **Risk**: Event-driven architecture increases complexity for debugging
  - **Mitigation**: Implement distributed tracing and correlation IDs
- **Risk**: Eventual consistency may confuse users
  - **Mitigation**: Provide clear UI feedback for async operations
- **Risk**: Minikube resource constraints on developer machines
  - **Mitigation**: Document minimum requirements; provide resource-optimized values.yaml

**Operational Risks**:
- **Risk**: CI/CD pipeline failures block deployments
  - **Mitigation**: Implement comprehensive testing and rollback automation
- **Risk**: Kafka cluster failures cause event loss
  - **Mitigation**: Configure replication factor 3; implement event replay
- **Risk**: Autoscaling too aggressive causes cost overruns
  - **Mitigation**: Set maximum replica limits; monitor costs
- **Risk**: Certificate expiration breaks HTTPS access
  - **Mitigation**: Use cert-manager for automatic renewal

**Timeline Risks**:
- **Risk**: Three-week timeline is aggressive for full implementation
  - **Mitigation**: Prioritize P1 user stories; defer P3 if needed
- **Risk**: Learning curve for Dapr and Kafka
  - **Mitigation**: Use specialized agents; follow documentation closely

## Notes *(optional)*

**Target Audience**:
- Hackathon judges evaluating cloud-native architecture and DevOps practices
- Cloud-native engineers learning event-driven patterns
- DevOps engineers learning Kubernetes and CI/CD automation
- AI agent developers learning multi-agent orchestration
- Students learning distributed systems and microservices

**Evaluation Criteria** (for hackathon judges):
- Architectural sophistication (event-driven, microservices, Dapr abstraction)
- Reproducibility (single-command deployment to Minikube and OKE)
- Automation (CI/CD pipelines, no manual steps)
- Observability (logs, metrics, health checks)
- Portability (local-to-cloud parity, infrastructure abstraction)
- Code quality (spec-driven development, agent-based implementation)

**Implementation Strategy**:
- Week 1: Advanced features + event-driven architecture (P1 user stories 1-2)
- Week 2: Dapr integration + Minikube deployment (P1 user story 3, P3 user story 7)
- Week 3: OKE deployment + CI/CD + Observability (P2 user stories 4-6)

**Agent Responsibilities**:
- `advanced-todo-features`: Implement recurring tasks, due dates, reminders, priorities, tags, search, filter, sort
- `kafka-event-architect`: Design event schemas, Kafka topics, producers, consumers
- `dapr-infra-abstractor`: Configure Dapr components (Pub/Sub, state store, service invocation, jobs API)
- `local-k8s-deployer`: Create Helm charts, deploy to Minikube, test locally
- `k8s-prod-deploy`: Deploy to OKE, configure autoscaling, TLS, managed services
- `cicd-pipeline-architect`: Create GitHub Actions workflows, automate build/test/deploy
- `observability-engineer`: Implement logging, metrics, health checks, monitoring

**Success Definition**:
The system is successful if a hackathon judge can:
1. Clone the repository
2. Run `minikube start && helm install todo-app ./charts/todo-app -f values-dev.yaml`
3. Access the application at `http://todo-app.local`
4. Create a recurring task via chatbot
5. Receive a reminder notification automatically
6. See real-time updates in a second browser window
7. Observe events flowing through Kafka via logs
8. Scale services and verify system continues working
9. Push a commit and watch CI/CD deploy automatically
10. Access the same system on OKE via public HTTPS URL
