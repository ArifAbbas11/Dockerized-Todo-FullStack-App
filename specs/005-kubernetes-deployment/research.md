# Research: Docker, Kubernetes, and Helm Best Practices

**Feature**: Cloud-Native Deployment on Local Kubernetes
**Date**: 2026-02-04
**Purpose**: Research best practices for containerizing Next.js and FastAPI applications, deploying to Kubernetes with Helm

## 1. Multi-Stage Docker Builds for Next.js

### Decision
Use 3-stage build: dependencies → build → production runtime

### Rationale
- **Stage 1 (dependencies)**: Install all dependencies including devDependencies
- **Stage 2 (build)**: Build Next.js application with `next build`
- **Stage 3 (production)**: Copy only production artifacts and dependencies
- Reduces final image size by 60-80% compared to single-stage builds
- Separates build-time and runtime dependencies

### Implementation Pattern
```dockerfile
# Stage 1: Dependencies
FROM node:18-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

# Stage 2: Build
FROM node:18-alpine AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build

# Stage 3: Production
FROM node:18-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
EXPOSE 3000
CMD ["node", "server.js"]
```

### Alternatives Considered
- **Single-stage build**: Simpler but results in 500MB+ images (rejected - too large)
- **2-stage build**: Combines dependencies and build (rejected - still includes devDependencies)
- **Distroless images**: Smaller but harder to debug (rejected - overkill for local development)

### Key Configuration
- Use `output: 'standalone'` in next.config.js for optimized production builds
- Base image: `node:18-alpine` (40MB base vs 900MB for node:18)
- Only copy necessary files to final stage

## 2. Multi-Stage Docker Builds for FastAPI

### Decision
Use 2-stage build: dependencies → production runtime

### Rationale
- **Stage 1 (dependencies)**: Install Python dependencies with pip
- **Stage 2 (production)**: Copy only installed packages and application code
- Python doesn't require a separate build step like Next.js
- Reduces image size by excluding build tools (gcc, make, etc.)

### Implementation Pattern
```dockerfile
# Stage 1: Dependencies
FROM python:3.11-slim AS builder
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends gcc libpq-dev
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Production
FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libpq5 && rm -rf /var/lib/apt/lists/*
COPY --from=builder /root/.local /root/.local
COPY . .
ENV PATH=/root/.local/bin:$PATH
EXPOSE 8000
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Alternatives Considered
- **Single-stage build**: Simpler but includes build tools in final image (rejected - 200MB larger)
- **Alpine-based Python**: Smaller base but compilation issues with psycopg2 (rejected - compatibility)
- **Poetry for dependency management**: Better dependency resolution but adds complexity (deferred - not needed)

### Key Configuration
- Base image: `python:3.11-slim` (120MB vs 900MB for python:3.11)
- Install only runtime dependencies in final stage (libpq5 for PostgreSQL)
- Use `--user` flag for pip to install in user directory (easier to copy)

## 3. Health Check Endpoints

### Decision
Implement simple HTTP endpoints that return 200 OK when service is healthy

### Rationale
- Kubernetes liveness and readiness probes require HTTP endpoints
- Health checks should be fast (< 100ms) and not depend on external services
- Separate endpoints for liveness (is process alive?) and readiness (can accept traffic?)

### Frontend Health Check (Next.js)
```typescript
// app/api/health/route.ts
export async function GET() {
  return Response.json({ status: 'healthy' }, { status: 200 });
}
```

### Backend Health Check (FastAPI)
```python
# src/api/health.py
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

### Alternatives Considered
- **Database connection check**: More thorough but slower and creates dependency (rejected - probe timeout risk)
- **Detailed health metrics**: CPU, memory, etc. (deferred - not needed for Phase IV)
- **Third-party health check libraries**: Adds dependency (rejected - simple endpoint sufficient)

### Key Configuration
- Endpoint path: `/health` (standard convention)
- Response time: < 100ms (no database queries)
- HTTP status: 200 for healthy, 503 for unhealthy
- No authentication required (health checks bypass auth)

## 4. Kubernetes Liveness vs Readiness Probes

### Decision
Configure both liveness and readiness probes with different purposes and timings

### Rationale
- **Liveness probe**: Detects if container is alive (restarts if fails)
- **Readiness probe**: Detects if container can accept traffic (removes from service if fails)
- Different failure thresholds prevent restart loops

### Liveness Probe Configuration
```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 30  # Wait for startup
  periodSeconds: 10        # Check every 10 seconds
  timeoutSeconds: 5        # Timeout after 5 seconds
  failureThreshold: 3      # Restart after 3 failures
```

### Readiness Probe Configuration
```yaml
readinessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 10  # Shorter delay than liveness
  periodSeconds: 5         # Check more frequently
  timeoutSeconds: 3        # Shorter timeout
  failureThreshold: 2      # Remove from service faster
```

### Alternatives Considered
- **TCP socket probes**: Simpler but doesn't verify application health (rejected - less informative)
- **Exec probes**: Run command in container (rejected - HTTP probes are standard)
- **Same configuration for both**: Simpler but less flexible (rejected - different purposes)

### Key Configuration
- Liveness: Longer delays, fewer checks, higher failure threshold (avoid restart loops)
- Readiness: Shorter delays, more frequent checks, lower failure threshold (faster traffic removal)
- Both use same `/health` endpoint (application logic determines response)

## 5. Helm Chart Structure for Multi-Service Applications

### Decision
Use unified Helm chart with separate templates for each service

### Rationale
- Single chart simplifies deployment (`helm install` once)
- Shared configuration in `values.yaml`
- Service-specific overrides possible
- Easier to manage dependencies between services

### Chart Structure
```
charts/todo-app/
├── Chart.yaml              # Chart metadata
├── values.yaml             # Default configuration
├── templates/
│   ├── _helpers.tpl        # Template helpers
│   ├── frontend-deployment.yaml
│   ├── frontend-service.yaml
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml
│   ├── secrets.yaml
│   └── configmap.yaml
└── .helmignore
```

### Alternatives Considered
- **Separate charts per service**: More modular but harder to coordinate (rejected - overkill for 2 services)
- **Umbrella chart with subcharts**: Most flexible but complex (rejected - unnecessary complexity)
- **Raw Kubernetes manifests**: No templating or versioning (rejected - violates IaC principle)

### Key Configuration
- Chart.yaml: name, version, appVersion, description
- values.yaml: replicas, image tags, resource limits, environment variables
- Templates use `{{ .Values.* }}` for customization
- Helpers in _helpers.tpl for common labels and selectors

## 6. Kubernetes Secrets Management

### Decision
Use Kubernetes Secrets for sensitive data, referenced in Deployment env vars

### Rationale
- Secrets are base64-encoded and stored separately from ConfigMaps
- Can be created from files or literals
- Mounted as environment variables or files
- Not committed to version control (created during deployment)

### Secret Creation Pattern
```yaml
# templates/secrets.yaml
apiVersion: v1
kind: Secret
metadata:
  name: {{ include "todo-app.fullname" . }}-secrets
type: Opaque
data:
  database-url: {{ .Values.secrets.databaseUrl | b64enc | quote }}
  jwt-secret: {{ .Values.secrets.jwtSecret | b64enc | quote }}
  groq-api-key: {{ .Values.secrets.groqApiKey | b64enc | quote }}
```

### Secret Reference in Deployment
```yaml
env:
  - name: DATABASE_URL
    valueFrom:
      secretKeyRef:
        name: {{ include "todo-app.fullname" . }}-secrets
        key: database-url
```

### Alternatives Considered
- **ConfigMaps for secrets**: Not encrypted, visible in kubectl get (rejected - insecure)
- **External secret managers**: Vault, AWS Secrets Manager (rejected - overkill for local deployment)
- **Sealed Secrets**: Encrypted secrets in Git (deferred - not needed for Phase IV)

### Key Configuration
- Secrets NOT in values.yaml (values.yaml is version-controlled)
- Create secrets manually or via script before `helm install`
- Use `--set` flag: `helm install --set secrets.databaseUrl=...`
- Document required secrets in .env.example

## 7. Service Discovery in Kubernetes

### Decision
Use Kubernetes DNS for service-to-service communication

### Rationale
- Kubernetes automatically creates DNS entries for Services
- Format: `<service-name>.<namespace>.svc.cluster.local`
- Short form: `<service-name>` (within same namespace)
- No hardcoded IPs or external DNS required

### Frontend → Backend Communication
```typescript
// Frontend API client
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://todo-backend:8000';
```

### Service DNS Names
- Backend service: `todo-backend` (short form) or `todo-backend.default.svc.cluster.local` (FQDN)
- Frontend service: `todo-frontend` (short form) or `todo-frontend.default.svc.cluster.local` (FQDN)

### Alternatives Considered
- **Hardcoded IPs**: Breaks when pods restart (rejected - not dynamic)
- **External DNS**: Requires additional setup (rejected - unnecessary for internal communication)
- **Service mesh**: Istio, Linkerd (rejected - overkill for Phase IV)

### Key Configuration
- Service name must match DNS name used in application code
- Use ClusterIP service type for internal communication
- Use NodePort or LoadBalancer for external access (or port-forward for local)

## 8. imagePullPolicy Configuration

### Decision
Use `imagePullPolicy: Never` for local development with Minikube

### Rationale
- Minikube uses local Docker daemon (via `eval $(minikube docker-env)`)
- `Never` ensures Kubernetes only uses locally built images
- Prevents attempts to pull from external registries
- Fails fast if image not built locally

### Configuration in Deployment
```yaml
spec:
  containers:
    - name: backend
      image: todo-backend:latest
      imagePullPolicy: Never  # Use local image only
```

### Alternatives Considered
- **Always**: Always pull from registry (rejected - no external registry for local dev)
- **IfNotPresent**: Pull if not cached (rejected - may try external registry)
- **Default (IfNotPresent)**: Kubernetes default (rejected - explicit is better)

### Key Configuration
- Build images in Minikube's Docker daemon: `eval $(minikube docker-env)`
- Use `latest` tag for development (or version tags for production)
- Document image build process before Helm install

## 9. Gordon, kubectl-ai, kagent Usage Patterns

### Gordon (Docker AI)

**Purpose**: Dockerfile generation, optimization, and troubleshooting

**Usage Patterns**:
```bash
# Generate Dockerfile
gordon generate dockerfile for nextjs app

# Optimize existing Dockerfile
gordon optimize Dockerfile

# Lint Dockerfile for best practices
gordon lint Dockerfile

# Debug container issues
gordon debug <container-id>
```

**When to Use**:
- Initial Dockerfile creation (generate template)
- Image size optimization (multi-stage build suggestions)
- Security scanning (vulnerability detection)
- Build troubleshooting (dependency issues)

### kubectl-ai

**Purpose**: Natural language Kubernetes operations

**Usage Patterns**:
```bash
# Diagnose pod issues
kubectl-ai diagnose pod todo-backend-xyz

# Analyze logs
kubectl-ai logs todo-backend-xyz --analyze

# Resource recommendations
kubectl-ai recommend resources for todo-backend

# Troubleshooting
kubectl-ai troubleshoot deployment todo-backend
```

**When to Use**:
- Pod failure diagnosis (CrashLoopBackOff, ImagePullBackOff)
- Log analysis (error pattern detection)
- Resource optimization (CPU/memory recommendations)
- Learning Kubernetes (natural language queries)

### kagent

**Purpose**: Cluster health monitoring and diagnostics

**Usage Patterns**:
```bash
# Cluster health check
kagent health check

# Pod diagnostics
kagent diagnose pod todo-backend-xyz

# Performance analysis
kagent analyze performance

# Resource optimization
kagent optimize resources
```

**When to Use**:
- Cluster health monitoring (overall status)
- Performance bottleneck identification
- Resource usage analysis
- Proactive issue detection

### Integration Strategy
- **Gordon**: Use during Dockerfile creation and optimization phase
- **kubectl-ai**: Use during deployment and troubleshooting
- **kagent**: Use for ongoing monitoring and optimization
- All tools are **optional** - system must work without them

## Summary of Decisions

| Area | Decision | Key Benefit |
|------|----------|-------------|
| Next.js Docker | 3-stage multi-stage build | 60-80% smaller images |
| FastAPI Docker | 2-stage multi-stage build | Excludes build tools from runtime |
| Health Checks | Simple HTTP endpoints (/health) | Fast, no external dependencies |
| Probes | Separate liveness and readiness | Different purposes, avoid restart loops |
| Helm Structure | Unified chart with separate templates | Single deployment, shared config |
| Secrets | Kubernetes Secrets with env vars | Secure, not in version control |
| Service Discovery | Kubernetes DNS (short names) | Automatic, no hardcoded IPs |
| imagePullPolicy | Never (local development) | Use local images only |
| AI Tools | Gordon, kubectl-ai, kagent | Optional productivity enhancers |

## Next Steps

1. Create infrastructure.md with Kubernetes resource specifications
2. Create contracts/ directory with Dockerfile and Helm chart specifications
3. Create quickstart.md with deployment guide
4. Update agent context with new technologies
