# Tasks: Cloud-Native Deployment on Local Kubernetes

**Input**: Design documents from `/specs/005-kubernetes-deployment/`
**Prerequisites**: plan.md, spec.md, research.md, contracts/, quickstart.md

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `- [ ] [ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and prerequisite verification

- [ ] T001 Verify Docker Desktop is installed and running (version 24.0.0+)
- [ ] T002 Verify Minikube is installed (version 1.32.0+)
- [ ] T003 [P] Verify Helm is installed (version 3.x)
- [ ] T004 [P] Verify kubectl is installed (version 1.28.0+)
- [ ] T005 Start Minikube cluster with recommended resources (4 CPUs, 8GB memory)
- [ ] T006 Configure kubectl context to use Minikube
- [ ] T007 Set Docker environment to Minikube's Docker daemon using eval $(minikube docker-env)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T008 Create .env.example file in project root with required environment variables (DATABASE_URL, JWT_SECRET, GROQ_API_KEY)
- [ ] T009 [P] Verify backend health endpoint exists at src/api/health.py or src/main.py
- [ ] T010 [P] Create charts/ directory structure in project root
- [ ] T011 Update agent context with Docker, Kubernetes, and Helm technologies using .specify/scripts/bash/update-agent-context.sh

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Initial Containerization and Local Testing (Priority: P1) 🎯 MVP

**Goal**: Containerize frontend and backend services, build Docker images, and validate containers run locally with docker run

**Independent Test**: Both services start successfully with docker run, health endpoints return 200 OK, application functionality works in containers

### Frontend Containerization

- [ ] T012 [P] [US1] Update next.config.js to add output: 'standalone' for Docker deployment in frontend/next.config.js or frontend/next.config.ts
- [ ] T013 [P] [US1] Create frontend health check endpoint at frontend/app/api/health/route.ts
- [ ] T014 [US1] Create frontend Dockerfile with 3-stage multi-stage build in frontend/Dockerfile
- [ ] T015 [US1] Create frontend .dockerignore file to exclude node_modules, .next, .git, .env files in frontend/.dockerignore

### Backend Containerization

- [ ] T016 [P] [US1] Verify backend health endpoint exists and returns JSON with status field at backend/src/api/health.py or backend/src/main.py
- [ ] T017 [US1] Create backend Dockerfile with 2-stage multi-stage build in backend/Dockerfile
- [ ] T018 [US1] Create backend .dockerignore file to exclude __pycache__, venv, .git, .env files in backend/.dockerignore

### Local Image Builds and Testing

- [ ] T019 [US1] Build frontend Docker image with tag todo-frontend:latest in Minikube's Docker environment
- [ ] T020 [US1] Build backend Docker image with tag todo-backend:latest in Minikube's Docker environment
- [ ] T021 [US1] Test frontend container locally with docker run on port 3000 and verify health endpoint
- [ ] T022 [US1] Test backend container locally with docker run on port 8000 with environment variables and verify health endpoint
- [ ] T023 [US1] Verify frontend image size is under 150MB
- [ ] T024 [US1] Verify backend image size is under 200MB
- [ ] T025 [US1] Test full application functionality in containers (signup, signin, task creation, chatbot)

**Checkpoint**: At this point, both services run successfully in Docker containers with 100% feature parity

---

## Phase 4: User Story 2 - Kubernetes Deployment with Helm (Priority: P2)

**Goal**: Create Helm chart for Kubernetes deployment, deploy to Minikube, and verify application runs in cluster

**Independent Test**: helm install succeeds, all pods reach Running state, application accessible via port-forward or minikube service, 100% feature parity with containerized version

### Helm Chart Structure

- [ ] T026 [P] [US2] Create Chart.yaml with metadata (name: todo-app, version: 0.1.0, appVersion: 1.0.0) in charts/todo-app/Chart.yaml
- [ ] T027 [P] [US2] Create values.yaml with default configuration for frontend and backend in charts/todo-app/values.yaml
- [ ] T028 [P] [US2] Create _helpers.tpl with template helper functions in charts/todo-app/templates/_helpers.tpl
- [ ] T029 [P] [US2] Create .helmignore file in charts/todo-app/.helmignore

### Kubernetes Resource Templates

- [ ] T030 [P] [US2] Create frontend Deployment template with health probes and resource limits in charts/todo-app/templates/frontend-deployment.yaml
- [ ] T031 [P] [US2] Create frontend Service template with ClusterIP type in charts/todo-app/templates/frontend-service.yaml
- [ ] T032 [P] [US2] Create backend Deployment template with health probes and resource limits in charts/todo-app/templates/backend-deployment.yaml
- [ ] T033 [P] [US2] Create backend Service template with ClusterIP type in charts/todo-app/templates/backend-service.yaml
- [ ] T034 [P] [US2] Create Secrets template for database URL, JWT secret, and Groq API key in charts/todo-app/templates/secrets.yaml
- [ ] T035 [P] [US2] Create NOTES.txt with post-install instructions in charts/todo-app/templates/NOTES.txt

### Deployment and Validation

- [ ] T036 [US2] Validate Helm chart with helm lint ./charts/todo-app
- [ ] T037 [US2] Test template rendering with helm template todo-app ./charts/todo-app with test secrets
- [ ] T038 [US2] Create .env file from .env.example with actual credentials
- [ ] T039 [US2] Install Helm chart with helm install todo-app using secrets from .env file
- [ ] T040 [US2] Verify all pods reach Running state within 60 seconds using kubectl get pods
- [ ] T041 [US2] Verify health checks pass for both frontend and backend pods
- [ ] T042 [US2] Access frontend via kubectl port-forward on port 3000
- [ ] T043 [US2] Access backend via kubectl port-forward on port 8000
- [ ] T044 [US2] Test full application functionality in Kubernetes (signup, signin, task creation, chatbot)
- [ ] T045 [US2] Verify database connectivity from backend pods to Neon PostgreSQL
- [ ] T046 [US2] Verify service discovery works (frontend can reach backend via DNS)

**Checkpoint**: At this point, application is fully functional in Kubernetes with 100% feature parity

---

## Phase 5: User Story 3 - Scaling and Self-Healing (Priority: P3)

**Goal**: Validate stateless architecture by testing horizontal scaling, pod restart recovery, and Minikube restart recovery

**Independent Test**: Scaling replicas increases pod count within 30 seconds, deleted pods restart automatically within 30 seconds, application survives Minikube restart

### Horizontal Scaling Tests

- [ ] T047 [US3] Scale frontend deployment from 1 to 3 replicas using kubectl scale
- [ ] T048 [US3] Verify 3 frontend pods reach Running state within 30 seconds
- [ ] T049 [US3] Test load distribution across frontend replicas by making multiple requests
- [ ] T050 [US3] Scale backend deployment from 1 to 2 replicas using kubectl scale
- [ ] T051 [US3] Verify 2 backend pods reach Running state within 30 seconds
- [ ] T052 [US3] Test load distribution across backend replicas by making multiple API requests

### Pod Restart Recovery Tests

- [ ] T053 [US3] Delete one frontend pod using kubectl delete pod
- [ ] T054 [US3] Verify Kubernetes automatically creates replacement pod within 30 seconds
- [ ] T055 [US3] Verify application remains accessible during pod restart
- [ ] T056 [US3] Delete one backend pod using kubectl delete pod
- [ ] T057 [US3] Verify Kubernetes automatically creates replacement pod within 30 seconds
- [ ] T058 [US3] Verify API remains accessible during pod restart

### Minikube Restart Recovery Tests

- [ ] T059 [US3] Stop Minikube using minikube stop
- [ ] T060 [US3] Start Minikube using minikube start
- [ ] T061 [US3] Verify all pods automatically restart and reach Running state
- [ ] T062 [US3] Verify application functionality after Minikube restart (no data loss, full feature parity)

### Scaling Documentation

- [ ] T063 [US3] Document scaling procedures in DEPLOYMENT.md or README.md
- [ ] T064 [US3] Document recovery procedures in DEPLOYMENT.md or README.md

**Checkpoint**: At this point, stateless architecture is validated and system handles scaling and failures gracefully

---

## Phase 6: User Story 4 - AI-Assisted Operations (Priority: P4)

**Goal**: Enable AI-assisted DevOps operations using Gordon, kubectl-ai, and kagent for Dockerfile optimization, deployment management, and cluster diagnostics

**Independent Test**: Gordon successfully optimizes Dockerfiles, kubectl-ai successfully diagnoses pod issues, kagent successfully analyzes cluster health

### Gordon Integration (Docker AI)

- [ ] T065 [P] [US4] Use Gordon to analyze and optimize frontend/Dockerfile for best practices
- [ ] T066 [P] [US4] Use Gordon to analyze and optimize backend/Dockerfile for best practices
- [ ] T067 [P] [US4] Use Gordon to lint frontend/Dockerfile and address any warnings
- [ ] T068 [P] [US4] Use Gordon to lint backend/Dockerfile and address any warnings
- [ ] T069 [US4] Document Gordon usage patterns in DEPLOYMENT.md or README.md

### kubectl-ai Integration

- [ ] T070 [P] [US4] Test kubectl-ai for pod diagnostics on a running backend pod
- [ ] T071 [P] [US4] Test kubectl-ai for log analysis on backend pod logs
- [ ] T072 [P] [US4] Test kubectl-ai for resource recommendations for backend deployment
- [ ] T073 [US4] Document kubectl-ai usage patterns in DEPLOYMENT.md or README.md

### kagent Integration

- [ ] T074 [P] [US4] Test kagent for cluster health check
- [ ] T075 [P] [US4] Test kagent for pod diagnostics on a running pod
- [ ] T076 [P] [US4] Test kagent for performance analysis
- [ ] T077 [US4] Document kagent usage patterns in DEPLOYMENT.md or README.md

**Checkpoint**: At this point, AI tools successfully assist with Docker optimization, Kubernetes operations, and cluster diagnostics

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, validation, and final improvements

- [ ] T078 [P] Create comprehensive DEPLOYMENT.md with step-by-step deployment guide
- [ ] T079 [P] Update README.md with Kubernetes deployment section and quick start commands
- [ ] T080 [P] Verify all environment variables are documented in .env.example
- [ ] T081 Run complete deployment from scratch following quickstart.md to validate reproducibility
- [ ] T082 Verify full deployment completes in under 5 minutes from scratch
- [ ] T083 Verify container startup time is under 30 seconds for both services
- [ ] T084 Verify pod startup time is under 60 seconds for both services
- [ ] T085 [P] Add troubleshooting section to DEPLOYMENT.md with common issues and solutions
- [ ] T086 [P] Document offline deployment capability (works after initial image builds)
- [ ] T087 Verify no hardcoded secrets exist in Dockerfiles or Helm templates
- [ ] T088 Verify non-root users are configured in both Dockerfiles
- [ ] T089 Test helm upgrade workflow with updated values
- [ ] T090 Test helm rollback workflow
- [ ] T091 Verify helm uninstall cleanly removes all resources

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational completion
- **User Story 2 (Phase 4)**: Depends on User Story 1 completion (requires Docker images)
- **User Story 3 (Phase 5)**: Depends on User Story 2 completion (requires Kubernetes deployment)
- **User Story 4 (Phase 6)**: Depends on User Story 2 completion (can run in parallel with US3)
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Depends on User Story 1 (requires Docker images to exist)
- **User Story 3 (P3)**: Depends on User Story 2 (requires Kubernetes deployment to exist)
- **User Story 4 (P4)**: Depends on User Story 2 (requires Dockerfiles and Kubernetes deployment to exist) - Can run in parallel with US3

### Within Each User Story

**User Story 1 (Containerization)**:
- Frontend and backend containerization can proceed in parallel (T012-T015 and T016-T018)
- Image builds must happen after Dockerfiles are created (T019-T020 after T014, T017)
- Testing must happen after images are built (T021-T025 after T019-T020)

**User Story 2 (Kubernetes Deployment)**:
- Helm chart structure tasks can run in parallel (T026-T029)
- Kubernetes resource templates can run in parallel (T030-T035)
- Deployment and validation must happen sequentially (T036-T046)

**User Story 3 (Scaling)**:
- Horizontal scaling tests must run sequentially (T047-T052)
- Pod restart tests must run sequentially (T053-T058)
- Minikube restart tests must run sequentially (T059-T062)
- Documentation can run in parallel (T063-T064)

**User Story 4 (AI Operations)**:
- Gordon tasks can run in parallel (T065-T068)
- kubectl-ai tasks can run in parallel (T070-T072)
- kagent tasks can run in parallel (T074-T076)
- Documentation tasks can run in parallel (T069, T073, T077)

### Parallel Opportunities

**Phase 1 (Setup)**: T003, T004 can run in parallel

**Phase 2 (Foundational)**: T009, T010 can run in parallel

**Phase 3 (User Story 1)**:
- T012, T013 can run in parallel (frontend tasks)
- T016 can run in parallel with frontend tasks (backend task)
- T014, T015 can run together after T012, T013
- T017, T018 can run together after T016

**Phase 4 (User Story 2)**:
- T026, T027, T028, T029 can run in parallel (chart structure)
- T030, T031, T032, T033, T034, T035 can run in parallel (templates)

**Phase 6 (User Story 4)**:
- T065, T066, T067, T068 can run in parallel (Gordon)
- T070, T071, T072 can run in parallel (kubectl-ai)
- T074, T075, T076 can run in parallel (kagent)

**Phase 7 (Polish)**: T078, T079, T080, T085, T086 can run in parallel

---

## Parallel Example: User Story 1 (Containerization)

```bash
# Launch frontend containerization tasks together:
Task: "Update next.config.js to add output: 'standalone' in frontend/next.config.js"
Task: "Create frontend health check endpoint at frontend/app/api/health/route.ts"

# Launch backend containerization task in parallel:
Task: "Verify backend health endpoint exists at backend/src/api/health.py"

# After health checks are ready, create Dockerfiles and .dockerignore files:
Task: "Create frontend Dockerfile in frontend/Dockerfile"
Task: "Create frontend .dockerignore in frontend/.dockerignore"
Task: "Create backend Dockerfile in backend/Dockerfile"
Task: "Create backend .dockerignore in backend/.dockerignore"
```

---

## Parallel Example: User Story 2 (Kubernetes Deployment)

```bash
# Launch all Helm chart structure tasks together:
Task: "Create Chart.yaml in charts/todo-app/Chart.yaml"
Task: "Create values.yaml in charts/todo-app/values.yaml"
Task: "Create _helpers.tpl in charts/todo-app/templates/_helpers.tpl"
Task: "Create .helmignore in charts/todo-app/.helmignore"

# Launch all Kubernetes resource templates together:
Task: "Create frontend Deployment template in charts/todo-app/templates/frontend-deployment.yaml"
Task: "Create frontend Service template in charts/todo-app/templates/frontend-service.yaml"
Task: "Create backend Deployment template in charts/todo-app/templates/backend-deployment.yaml"
Task: "Create backend Service template in charts/todo-app/templates/backend-service.yaml"
Task: "Create Secrets template in charts/todo-app/templates/secrets.yaml"
Task: "Create NOTES.txt in charts/todo-app/templates/NOTES.txt"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (verify prerequisites)
2. Complete Phase 2: Foundational (environment setup)
3. Complete Phase 3: User Story 1 (containerization)
4. **STOP and VALIDATE**: Test containers with docker run
5. Verify 100% feature parity with non-containerized version

### Incremental Delivery

1. Complete Setup + Foundational → Prerequisites ready
2. Add User Story 1 → Test containers independently → Validate (MVP: Containerized app!)
3. Add User Story 2 → Test Kubernetes deployment → Validate (Kubernetes deployment!)
4. Add User Story 3 → Test scaling and recovery → Validate (Production-ready!)
5. Add User Story 4 → Test AI tools → Validate (AI-enhanced operations!)
6. Each story adds value without breaking previous stories

### Sequential Strategy (Recommended for Solo Developer)

1. Complete Setup + Foundational together
2. Complete User Story 1 (containerization) → Validate
3. Complete User Story 2 (Kubernetes deployment) → Validate
4. Complete User Story 3 (scaling) and User Story 4 (AI tools) in parallel → Validate
5. Complete Polish phase

---

## Success Metrics

- [ ] Frontend Dockerfile builds successfully in < 5 minutes
- [ ] Backend Dockerfile builds successfully in < 5 minutes
- [ ] Frontend image size < 150MB
- [ ] Backend image size < 200MB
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

---

## Notes

- [P] tasks = different files, no dependencies, can run in parallel
- [Story] label maps task to specific user story (US1, US2, US3, US4) for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- User Story 2 depends on User Story 1 (requires Docker images)
- User Story 3 depends on User Story 2 (requires Kubernetes deployment)
- User Story 4 can run in parallel with User Story 3 after User Story 2 is complete
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- All tasks include exact file paths for clarity
- No test tasks included (tests are optional and not requested in specification)
