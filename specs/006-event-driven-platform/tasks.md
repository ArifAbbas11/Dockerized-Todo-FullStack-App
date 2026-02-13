# Tasks: Cloud-Native Event-Driven Todo Chatbot Platform

**Input**: Design documents from `/specs/006-event-driven-platform/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Tests are NOT explicitly requested in the specification, so test tasks are omitted per template guidelines.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Microservices**: `services/<service-name>/src/`
- **Frontend**: `frontend/`
- **Infrastructure**: `charts/todo-app/`, `dapr-components/`
- **CI/CD**: `.github/workflows/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create microservices directory structure (services/chat-api, services/task-service, services/recurring-service, services/notification-service, services/audit-service, services/websocket-service)
- [X] T002 [P] Create Dockerfile for each service in services/*/Dockerfile
- [X] T003 [P] Create requirements.txt for each Python service in services/*/requirements.txt
- [X] T004 [P] Create base FastAPI app structure for each service in services/*/src/main.py
- [X] T005 Create Helm chart directory structure in charts/todo-app/
- [X] T006 [P] Create Chart.yaml and base values.yaml in charts/todo-app/
- [X] T007 [P] Create values-dev.yaml for Minikube in charts/todo-app/values-dev.yaml
- [X] T008 [P] Create values-prod.yaml for OKE in charts/todo-app/values-prod.yaml
- [X] T009 Create Dapr components directory in dapr-components/
- [X] T010 [P] Create .env.example with all required secrets

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T011 Configure database connection pooling in services/*/src/database.py
- [X] T012 [P] Implement JWT authentication middleware in services/*/src/middleware/auth.py
- [X] T013 [P] Create base SQLModel entities (User) in services/chat-api/src/models/user.py
- [X] T014 [P] Implement health check endpoints in services/*/src/api/health.py
- [X] T015 [P] Configure structured JSON logging in services/*/src/logging_config.py
- [X] T016 [P] Create Dapr Pub/Sub component YAML in dapr-components/pubsub-kafka.yaml
- [X] T017 [P] Create Dapr state store component YAML in dapr-components/statestore-redis.yaml
- [X] T018 [P] Create Dapr secrets component YAML in dapr-components/secrets-kubernetes.yaml
- [X] T019 Create base Helm templates for deployments in charts/todo-app/templates/*/deployment.yaml
- [X] T020 [P] Create base Helm templates for services in charts/todo-app/templates/*/service.yaml
- [X] T021 [P] Create Kubernetes Secret template in charts/todo-app/templates/secret.yaml
- [X] T022 [P] Create ConfigMap template in charts/todo-app/templates/configmap.yaml

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Advanced Task Management Features (Priority: P1) 🎯 MVP

**Goal**: Implement recurring tasks, due dates, reminders, priorities, tags, search, filter, and sort functionality

**Independent Test**: Create tasks with various attributes (due dates, priorities, tags), set up recurring tasks, verify search/filter/sort works correctly

### Implementation for User Story 1

- [X] T023 [P] [US1] Add priority, category, tags, parent_task_id, recurrence_rule_id columns to tasks table migration in services/task-service/src/migrations/
- [X] T024 [P] [US1] Update Task model with new fields in services/task-service/src/models/task.py
- [X] T025 [P] [US1] Create RecurrenceRule model in services/recurring-service/src/models/recurrence_rule.py
- [X] T026 [P] [US1] Create Reminder model in services/notification-service/src/models/reminder.py
- [X] T027 [US1] Implement natural language date parsing service in services/task-service/src/services/date_parser.py
- [X] T028 [US1] Update task creation endpoint to support new fields in services/task-service/src/api/tasks.py
- [X] T029 [US1] Implement search functionality in services/task-service/src/services/search.py
- [X] T030 [US1] Implement filter functionality (priority, tags, due_date, category) in services/task-service/src/services/filter.py
- [X] T031 [US1] Implement sort functionality (due_date, priority, created_at, title) in services/task-service/src/services/sort.py
- [X] T032 [US1] Create recurrence rule creation endpoint in services/recurring-service/src/api/recurrence.py
- [X] T033 [US1] Implement recurrence logic (daily, weekly, monthly) in services/recurring-service/src/services/recurrence_engine.py
- [X] T034 [US1] Create reminder creation endpoint in services/notification-service/src/api/reminders.py
- [X] T035 [US1] Implement Dapr Jobs API integration for reminders in services/notification-service/src/scheduler/reminder_scheduler.py
- [X] T036 [US1] Update frontend task form to support new fields in frontend/components/tasks/TaskForm.tsx
- [X] T037 [US1] Add search bar component in frontend/components/tasks/SearchBar.tsx
- [X] T038 [US1] Add filter controls component in frontend/components/tasks/FilterControls.tsx
- [X] T039 [US1] Add sort controls component in frontend/components/tasks/SortControls.tsx
- [X] T040 [US1] Update task list to display priorities and tags in frontend/components/tasks/TaskList.tsx

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Event-Driven Architecture with Real-Time Updates (Priority: P1)

**Goal**: Implement event publishing, Kafka integration, event consumers, and real-time WebSocket updates

**Independent Test**: Open app in two browser windows, make changes in one, verify updates appear instantly in the other

### Implementation for User Story 2

- [X] T041 [P] [US2] Define event schemas in specs/006-event-driven-platform/contracts/events/ (already created)
- [X] T042 [P] [US2] Create event publisher utility in services/task-service/src/events/publisher.py
- [X] T043 [US2] Publish task.created event in task creation endpoint in services/task-service/src/api/tasks.py
- [X] T044 [US2] Publish task.updated event in task update endpoint in services/task-service/src/api/tasks.py
- [X] T045 [US2] Publish task.completed event in task completion endpoint in services/task-service/src/api/tasks.py
- [X] T046 [US2] Publish task.deleted event in task deletion endpoint in services/task-service/src/api/tasks.py
- [X] T047 [P] [US2] Create event consumer base class in services/*/src/events/consumer.py
- [X] T048 [P] [US2] Implement audit-service event consumer in services/audit-service/src/events/task_event_consumer.py
- [X] T049 [P] [US2] Create AuditLog model in services/audit-service/src/models/audit_log.py
- [X] T050 [US2] Implement audit logging service in services/audit-service/src/services/audit_logger.py
- [X] T051 [P] [US2] Implement recurring-service event consumer for task.completed in services/recurring-service/src/events/task_completed_consumer.py
- [X] T052 [US2] Implement new task instance generation in services/recurring-service/src/services/instance_generator.py
- [X] T053 [P] [US2] Implement notification-service event consumer for task.created in services/notification-service/src/events/task_created_consumer.py
- [X] T054 [US2] Implement automatic reminder scheduling in services/notification-service/src/services/auto_scheduler.py
- [X] T055 [P] [US2] Implement websocket-service event consumer for all task events in services/websocket-service/src/events/task_event_consumer.py
- [X] T056 [US2] Implement WebSocket connection management in services/websocket-service/src/services/connection_manager.py
- [X] T057 [US2] Implement WebSocket broadcast service in services/websocket-service/src/services/broadcaster.py
- [X] T058 [US2] Create WebSocket endpoint in services/websocket-service/src/api/websocket.py
- [X] T059 [US2] Implement WebSocket client in frontend/lib/websocket.ts
- [X] T060 [US2] Connect WebSocket client to task list component in frontend/components/tasks/TaskList.tsx
- [X] T061 [US2] Add real-time update handling in frontend task state management in frontend/lib/taskStore.ts
- [X] T062 [US2] Implement idempotency checks using event_id in all event consumers

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently with real-time updates

---

## Phase 5: User Story 7 - Dapr Runtime Abstraction (Priority: P3)

**Goal**: Replace direct Kafka/Redis calls with Dapr Pub/Sub and state store APIs

**Independent Test**: Verify all event publishing and state management works through Dapr sidecars without direct Kafka/Redis client code

### Implementation for User Story 7

- [X] T063 [P] [US7] Replace direct Kafka publisher with Dapr Pub/Sub HTTP API in services/task-service/src/events/publisher.py
- [X] T064 [P] [US7] Replace direct Kafka consumer with Dapr subscription endpoint in services/audit-service/src/api/dapr_subscribe.py
- [X] T065 [P] [US7] Replace direct Kafka consumer with Dapr subscription endpoint in services/recurring-service/src/api/dapr_subscribe.py
- [X] T066 [P] [US7] Replace direct Kafka consumer with Dapr subscription endpoint in services/notification-service/src/api/dapr_subscribe.py
- [X] T067 [P] [US7] Replace direct Kafka consumer with Dapr subscription endpoint in services/websocket-service/src/api/dapr_subscribe.py
- [X] T068 [P] [US7] Implement Dapr state store client for WebSocket connections in services/websocket-service/src/services/state_manager.py
- [X] T069 [P] [US7] Implement Dapr service invocation for task queries in services/chat-api/src/services/task_client.py
- [X] T070 [P] [US7] Add Dapr sidecar annotations to all deployment templates in charts/todo-app/templates/*/deployment.yaml
- [X] T071 [US7] Configure Dapr Pub/Sub component for local Redpanda in dapr-components/pubsub-kafka.yaml
- [X] T072 [US7] Configure Dapr Pub/Sub component for production Kafka in dapr-components/pubsub-kafka-prod.yaml
- [X] T073 [US7] Test swapping Kafka for Redpanda by changing Dapr component YAML only

**Checkpoint**: All services now use Dapr abstraction - infrastructure is swappable without code changes

---

## Phase 6: User Story 3 - Local Development Environment (Minikube) (Priority: P1)

**Goal**: Deploy entire system to Minikube with single helm install command

**Independent Test**: Run `helm install todo-app ./charts/todo-app -f values-dev.yaml` on clean Minikube cluster and verify all pods reach Running state

### Implementation for User Story 3

- [X] T074 [P] [US3] Create Redpanda deployment template in charts/todo-app/templates/kafka/redpanda-deployment.yaml
- [X] T075 [P] [US3] Create Redpanda service template in charts/todo-app/templates/kafka/redpanda-service.yaml
- [X] T076 [P] [US3] Create Redis deployment template in charts/todo-app/templates/redis/redis-deployment.yaml
- [X] T077 [P] [US3] Create Redis service template in charts/todo-app/templates/redis/redis-service.yaml
- [X] T078 [P] [US3] Create deployment templates for all services in charts/todo-app/templates/*/deployment.yaml
- [X] T079 [P] [US3] Create service templates for all services in charts/todo-app/templates/*/service.yaml
- [X] T080 [P] [US3] Create Ingress template for frontend in charts/todo-app/templates/frontend/ingress.yaml
- [X] T081 [P] [US3] Configure resource limits for dev environment in values-dev.yaml
- [X] T082 [P] [US3] Configure replica counts (1 replica) for dev environment in values-dev.yaml
- [X] T083 [P] [US3] Configure liveness probes for all services in deployment templates
- [X] T084 [P] [US3] Configure readiness probes for all services in deployment templates
- [X] T085 [US3] Create quickstart script for Minikube setup in scripts/setup-minikube.sh
- [ ] T086 [US3] Test full deployment to Minikube following quickstart.md
- [ ] T087 [US3] Verify all pods reach Running state within 2 minutes
- [ ] T088 [US3] Verify application is accessible at http://todo-app.local
- [ ] T089 [US3] Test event flow by creating task and checking audit logs
- [ ] T090 [US3] Test pod restart recovery

**Checkpoint**: System fully deployable to Minikube with single command

---

## Phase 7: User Story 4 - Cloud Deployment (Oracle Kubernetes Engine) (Priority: P2)

**Goal**: Deploy system to OKE with production configuration including autoscaling and TLS

**Independent Test**: Run `helm install todo-app ./charts/todo-app -f values-prod.yaml` on OKE cluster and verify system is accessible via public HTTPS URL

### Implementation for User Story 4

- [X] T091 [P] [US4] Configure resource limits for production in values-prod.yaml
- [X] T092 [P] [US4] Configure replica counts (2 replicas minimum) for production in values-prod.yaml
- [X] T093 [P] [US4] Create HPA templates for all services in charts/todo-app/templates/*/hpa.yaml
- [X] T094 [P] [US4] Configure HPA target CPU utilization (70%) in values-prod.yaml
- [X] T095 [P] [US4] Configure HPA min/max replicas (2-10) in values-prod.yaml
- [X] T096 [P] [US4] Update Ingress template to support TLS in charts/todo-app/templates/frontend/ingress.yaml
- [X] T097 [P] [US4] Configure cert-manager ClusterIssuer for Let's Encrypt in charts/todo-app/templates/cert-manager/cluster-issuer.yaml
- [X] T098 [P] [US4] Update Dapr Pub/Sub component for Oracle Streaming Service in dapr-components/pubsub-kafka-prod.yaml
- [X] T099 [P] [US4] Configure Oracle Streaming OIDC authentication in Kubernetes Secret
- [X] T100 [US4] Create OKE cluster provisioning documentation in docs/oke-setup.md
- [ ] T101 [US4] Test deployment to OKE following production deployment guide
- [ ] T102 [US4] Verify system is accessible via public HTTPS URL
- [ ] T103 [US4] Test autoscaling by generating load
- [ ] T104 [US4] Verify HPA scales services from 2 to 4+ replicas under load
- [ ] T105 [US4] Verify HPA scales services back down when load decreases

**Checkpoint**: System fully deployable to OKE with production-grade configuration

---

## Phase 8: User Story 5 - CI/CD Automation (Priority: P2)

**Goal**: Automate build, test, push, and deploy via GitHub Actions

**Independent Test**: Push commit to main branch and verify GitHub Actions builds images, pushes to registry, and deploys to staging automatically

### Implementation for User Story 5

- [X] T106 [P] [US5] Create GitHub Actions workflow for building Docker images in .github/workflows/build-images.yml
- [X] T107 [P] [US5] Configure Docker Hub authentication in GitHub Secrets
- [X] T108 [P] [US5] Configure OCIR authentication in GitHub Secrets
- [X] T109 [US5] Add image build steps for all services in build-images.yml
- [X] T110 [US5] Add image tagging with commit SHA in build-images.yml
- [X] T111 [US5] Add image push to Docker Hub in build-images.yml
- [X] T112 [US5] Add image push to OCIR in build-images.yml
- [X] T113 [P] [US5] Create GitHub Actions workflow for staging deployment in .github/workflows/deploy-staging.yml
- [X] T114 [US5] Configure kubectl authentication for staging cluster in GitHub Secrets
- [X] T115 [US5] Add Helm upgrade step for staging in deploy-staging.yml
- [X] T116 [US5] Add deployment verification step in deploy-staging.yml
- [X] T117 [P] [US5] Create GitHub Actions workflow for production deployment in .github/workflows/deploy-production.yml
- [X] T118 [US5] Configure manual approval gate for production in deploy-production.yml
- [X] T119 [US5] Add Helm upgrade step for production in deploy-production.yml
- [X] T120 [US5] Add rollback step on deployment failure in deploy-production.yml
- [X] T121 [P] [US5] Create main CI/CD workflow that orchestrates all steps in .github/workflows/build-and-deploy.yml
- [ ] T122 [US5] Test CI/CD pipeline by pushing commit to main branch
- [ ] T123 [US5] Verify images are built and pushed within 5 minutes
- [ ] T124 [US5] Verify staging deployment completes automatically
- [ ] T125 [US5] Test rollback functionality by deploying broken image

**Checkpoint**: Full CI/CD automation working end-to-end

---

## Phase 9: User Story 6 - Observability and Monitoring (Priority: P2)

**Goal**: Implement comprehensive logging, metrics, and health monitoring

**Independent Test**: Trigger various scenarios and verify logs are accessible via kubectl logs, metrics are exposed, and health probes work correctly

### Implementation for User Story 6

- [ ] T126 [P] [US6] Implement structured JSON logging in all services (already done in T015)
- [ ] T127 [P] [US6] Add correlation IDs to all logs in services/*/src/middleware/correlation.py
- [ ] T128 [P] [US6] Implement Prometheus metrics endpoint in services/*/src/api/metrics.py
- [ ] T129 [P] [US6] Add request count metrics to all endpoints
- [ ] T130 [P] [US6] Add request latency metrics to all endpoints
- [ ] T131 [P] [US6] Add error rate metrics to all endpoints
- [ ] T132 [P] [US6] Add custom business metrics (tasks created, events published, etc.)
- [ ] T133 [P] [US6] Implement health check logic in services/*/src/api/health.py (already done in T014)
- [ ] T134 [P] [US6] Add database connectivity check to health endpoint
- [ ] T135 [P] [US6] Add Kafka connectivity check to health endpoint
- [ ] T136 [US6] Configure liveness probes to call /health endpoint (already done in T083)
- [ ] T137 [US6] Configure readiness probes to call /health endpoint (already done in T084)
- [ ] T138 [US6] Create troubleshooting guide in docs/troubleshooting.md
- [ ] T139 [US6] Test log accessibility via kubectl logs
- [ ] T140 [US6] Test metrics endpoint accessibility
- [ ] T141 [US6] Test health probe behavior during failures
- [ ] T142 [US6] Verify Kubernetes restarts unhealthy pods automatically

**Checkpoint**: Full observability stack operational

---

## Phase 10: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T143 [P] Update README.md with architecture overview and deployment instructions
- [ ] T144 [P] Create architecture diagrams in docs/architecture.md
- [ ] T145 [P] Document event schemas in docs/event-schemas.md
- [ ] T146 [P] Create deployment guide in docs/deployment.md
- [ ] T147 [P] Add security hardening (non-root containers, read-only filesystems) in Dockerfiles
- [ ] T148 [P] Add resource optimization (reduce image sizes) in Dockerfiles
- [ ] T149 [P] Add code cleanup and refactoring across all services
- [ ] T150 Run full quickstart.md validation on clean Minikube cluster
- [ ] T151 Run full production deployment validation on OKE cluster
- [ ] T152 Perform load testing and verify autoscaling works correctly
- [ ] T153 Verify all success criteria from spec.md are met

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational phase completion
- **User Story 2 (Phase 4)**: Depends on Foundational phase completion, integrates with US1
- **User Story 7 (Phase 5)**: Depends on US2 completion (replaces direct Kafka calls with Dapr)
- **User Story 3 (Phase 6)**: Depends on US1, US2, US7 completion (deploys full system)
- **User Story 4 (Phase 7)**: Depends on US3 completion (same Helm charts, different values)
- **User Story 5 (Phase 8)**: Depends on US4 completion (automates deployment)
- **User Story 6 (Phase 9)**: Can start after Foundational, runs in parallel with other stories
- **Polish (Phase 10)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - Integrates with US1 but independently testable
- **User Story 7 (P3)**: Depends on US2 (replaces direct Kafka with Dapr)
- **User Story 3 (P1)**: Depends on US1, US2, US7 (deploys full system locally)
- **User Story 4 (P2)**: Depends on US3 (same architecture, cloud deployment)
- **User Story 5 (P2)**: Depends on US4 (automates cloud deployment)
- **User Story 6 (P2)**: Can run in parallel with other stories after Foundational

### Within Each User Story

- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members after Foundational phase

---

## Parallel Example: User Story 1

```bash
# Launch all models for User Story 1 together:
Task: "Add priority, category, tags columns to tasks table migration"
Task: "Create RecurrenceRule model in services/recurring-service/src/models/recurrence_rule.py"
Task: "Create Reminder model in services/notification-service/src/models/reminder.py"

# Launch all frontend components for User Story 1 together:
Task: "Add search bar component in frontend/components/tasks/SearchBar.tsx"
Task: "Add filter controls component in frontend/components/tasks/FilterControls.tsx"
Task: "Add sort controls component in frontend/components/tasks/SortControls.tsx"
```

---

## Implementation Strategy

### MVP First (User Stories 1-3 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Advanced features)
4. Complete Phase 4: User Story 2 (Event-driven architecture)
5. Complete Phase 5: User Story 7 (Dapr abstraction)
6. Complete Phase 6: User Story 3 (Minikube deployment)
7. **STOP and VALIDATE**: Test full system on Minikube
8. Demo to hackathon judges

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Advanced features working
3. Add User Story 2 → Test independently → Real-time updates working
4. Add User Story 7 → Test independently → Dapr abstraction complete
5. Add User Story 3 → Test independently → Minikube deployment working (MVP!)
6. Add User Story 4 → Test independently → OKE deployment working
7. Add User Story 5 → Test independently → CI/CD automation working
8. Add User Story 6 → Test independently → Observability complete
9. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Advanced features)
   - Developer B: User Story 2 (Event-driven architecture)
   - Developer C: User Story 6 (Observability)
3. After US1 and US2 complete:
   - Developer A: User Story 7 (Dapr abstraction)
   - Developer B: User Story 3 (Minikube deployment)
4. After US3 complete:
   - Developer A: User Story 4 (OKE deployment)
   - Developer B: User Story 5 (CI/CD automation)
5. Stories complete and integrate independently

---

## Task Summary

**Total Tasks**: 153 tasks
- Phase 1 (Setup): 10 tasks
- Phase 2 (Foundational): 12 tasks
- Phase 3 (US1 - Advanced Features): 18 tasks
- Phase 4 (US2 - Event-Driven): 22 tasks
- Phase 5 (US7 - Dapr Abstraction): 11 tasks
- Phase 6 (US3 - Minikube): 17 tasks
- Phase 7 (US4 - OKE): 15 tasks
- Phase 8 (US5 - CI/CD): 20 tasks
- Phase 9 (US6 - Observability): 17 tasks
- Phase 10 (Polish): 11 tasks

**Parallel Opportunities**: 89 tasks marked [P] can run in parallel within their phase

**MVP Scope** (Recommended for hackathon demo):
- Phase 1: Setup (10 tasks)
- Phase 2: Foundational (12 tasks)
- Phase 3: User Story 1 (18 tasks)
- Phase 4: User Story 2 (22 tasks)
- Phase 5: User Story 7 (11 tasks)
- Phase 6: User Story 3 (17 tasks)
- **Total MVP**: 90 tasks

**Full Implementation**:
- All 153 tasks for complete Phase V transformation

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- Use specialized agents for implementation:
  - `advanced-todo-features` for US1
  - `kafka-event-architect` for US2
  - `dapr-infra-abstractor` for US7
  - `local-k8s-deployer` for US3
  - `k8s-prod-deploy` for US4
  - `cicd-pipeline-architect` for US5
  - `observability-engineer` for US6
