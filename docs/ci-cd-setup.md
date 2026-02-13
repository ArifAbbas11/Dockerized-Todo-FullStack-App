# CI/CD Setup Guide

Complete guide for setting up and using the automated CI/CD pipeline for the Todo App event-driven platform.

## Overview

The CI/CD pipeline automates:
- Building Docker images for all 7 services
- Pushing images to Docker Hub and OCIR
- Deploying to staging automatically
- Deploying to production with manual approval
- Rolling back failed deployments automatically
- Security scanning with Trivy

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     GitHub Actions Pipeline                  │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  1. Lint & Validate → 2. Test → 3. Build Images             │
│                                      ↓                        │
│                              4. Push to Registries           │
│                                      ↓                        │
│                          5. Deploy to Staging                │
│                                      ↓                        │
│                       6. Integration Tests                   │
│                                      ↓                        │
│                    7. Manual Approval Gate                   │
│                                      ↓                        │
│                      8. Deploy to Production                 │
│                                      ↓                        │
│                         9. Health Checks                     │
│                                      ↓                        │
│                    ✅ Success / ❌ Rollback                  │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## Prerequisites

### 1. GitHub Repository Setup

Ensure your repository has:
- Main branch protection enabled
- GitHub Actions enabled
- Environments configured (staging, production, production-approval)

### 2. Required Secrets

Configure all secrets listed in [github-secrets.md](./github-secrets.md):

**Container Registries:**
- DOCKER_USERNAME, DOCKER_PASSWORD
- OCIR_REGION, OCIR_TENANCY, OCIR_REPO, OCIR_USERNAME, OCIR_AUTH_TOKEN

**Kubernetes Clusters:**
- KUBECONFIG_STAGING
- KUBECONFIG_PRODUCTION

**Application Secrets:**
- DATABASE_URL, DATABASE_URL_PROD
- JWT_SECRET, JWT_SECRET_PROD
- GROQ_API_KEY
- BETTER_AUTH_SECRET, BETTER_AUTH_SECRET_PROD

### 3. Kubernetes Clusters

Ensure you have:
- Staging cluster (Minikube or cloud)
- Production cluster (OKE or other cloud provider)
- Dapr initialized on both clusters
- Helm 3.x installed

## Workflows

### 1. build-images.yml

**Purpose:** Build and push Docker images for all services

**Triggers:**
- Called by main workflow
- Manual dispatch

**What it does:**
- Builds 7 Docker images (6 microservices + frontend)
- Tags with commit SHA and semantic version
- Pushes to Docker Hub and OCIR
- Caches layers for faster builds
- Scans images for vulnerabilities with Trivy
- Uploads scan results to GitHub Security

**Duration:** ~5 minutes (with caching)

### 2. deploy-staging.yml

**Purpose:** Deploy to staging environment

**Triggers:**
- Called by main workflow after successful build
- Manual dispatch

**What it does:**
- Configures kubectl for staging cluster
- Creates/updates Kubernetes secrets
- Deploys with Helm (atomic, auto-cleanup on fail)
- Waits for all pods to be ready
- Runs smoke tests
- Verifies health endpoints

**Duration:** ~3-5 minutes

### 3. deploy-production.yml

**Purpose:** Deploy to production with approval

**Triggers:**
- Called by main workflow after staging tests pass
- Manual dispatch

**What it does:**
- Waits for manual approval
- Backs up current deployment
- Configures kubectl for production cluster
- Creates/updates Kubernetes secrets
- Deploys with Helm (rolling update, atomic)
- Verifies deployment health
- Runs production smoke tests
- Monitors stability for 2 minutes
- **Automatically rolls back on failure**

**Duration:** ~10-15 minutes (including approval wait)

### 4. build-and-deploy.yml

**Purpose:** Main orchestration workflow

**Triggers:**
- Push to main branch
- Push tags matching v*.*.*
- Pull requests to main
- Manual dispatch

**What it does:**
- Runs lint and validation
- Runs tests
- Builds images (on push/dispatch only)
- Deploys to staging (on main branch)
- Runs integration tests
- Deploys to production (on tags or manual)
- Generates pipeline summary

**Duration:** ~15-20 minutes (full pipeline)

### 5. rollback.yml

**Purpose:** Manual rollback workflow

**Triggers:**
- Manual dispatch only

**What it does:**
- Rolls back to previous Helm revision
- Verifies rollback success
- Runs health checks
- Monitors stability

**Duration:** ~5 minutes

## Usage

### Automatic Deployment (Staging)

Push to main branch triggers automatic staging deployment:

```bash
git checkout main
git pull origin main
git merge feature-branch
git push origin main
```

**Pipeline flow:**
1. Lint & Test (2 min)
2. Build Images (5 min)
3. Deploy to Staging (5 min)
4. Integration Tests (2 min)
5. ✅ Complete (~15 min total)

### Production Deployment (Manual Approval)

Create a version tag to trigger production deployment:

```bash
# Tag the release
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0
```

**Pipeline flow:**
1. Lint & Test (2 min)
2. Build Images (5 min)
3. Deploy to Staging (5 min)
4. Integration Tests (2 min)
5. ⏳ **Wait for Approval** (manual)
6. Deploy to Production (10 min)
7. ✅ Complete (~25 min + approval time)

**Approving production deployment:**
1. Go to Actions tab in GitHub
2. Click on the running workflow
3. Click "Review deployments"
4. Select "production-approval"
5. Click "Approve and deploy"

### Manual Deployment

Deploy specific version to specific environment:

```bash
# Via GitHub UI:
# 1. Go to Actions tab
# 2. Select "CI/CD Pipeline - Build and Deploy"
# 3. Click "Run workflow"
# 4. Select branch, environment, and version
# 5. Click "Run workflow"

# Via GitHub CLI:
gh workflow run build-and-deploy.yml \
  -f environment=staging \
  -f version=v1.0.0
```

### Rollback

Rollback to previous version:

```bash
# Via GitHub UI:
# 1. Go to Actions tab
# 2. Select "Rollback Deployment"
# 3. Click "Run workflow"
# 4. Select environment (staging/production)
# 5. Optionally specify revision number
# 6. Click "Run workflow"

# Via GitHub CLI:
gh workflow run rollback.yml \
  -f environment=production \
  -f revision=5  # Optional, defaults to previous
```

## Monitoring

### View Pipeline Status

```bash
# List recent workflow runs
gh run list --workflow=build-and-deploy.yml

# Watch a specific run
gh run watch <run-id>

# View logs
gh run view <run-id> --log
```

### View Deployment Status

```bash
# Staging
kubectl get pods -n staging -l app.kubernetes.io/instance=todo-app-staging

# Production
kubectl get pods -n production -l app.kubernetes.io/instance=todo-app-prod

# Helm releases
helm list -n staging
helm list -n production
```

### View Logs

```bash
# Service logs (staging)
kubectl logs -n staging -l app.kubernetes.io/name=task-service -c task-service -f

# Service logs (production)
kubectl logs -n production -l app.kubernetes.io/name=task-service -c task-service -f

# All services
stern -n staging todo-app
stern -n production todo-app
```

## Troubleshooting

### Build Failures

**Symptom:** Docker build fails

**Solutions:**
```bash
# Check Dockerfile syntax
docker build -t test ./services/task-service

# Check build logs in GitHub Actions
gh run view <run-id> --log | grep -A 20 "ERROR"

# Verify base images are accessible
docker pull python:3.11-slim
docker pull node:20-alpine
```

### Push Failures

**Symptom:** Cannot push to registry

**Solutions:**
```bash
# Verify Docker Hub credentials
docker login -u $DOCKER_USERNAME -p $DOCKER_PASSWORD

# Verify OCIR credentials
docker login us-ashburn-1.ocir.io -u tenancy/username -p auth-token

# Check GitHub Secrets are set
gh secret list | grep DOCKER
gh secret list | grep OCIR
```

### Deployment Failures

**Symptom:** Helm deployment fails

**Solutions:**
```bash
# Check Helm chart syntax
helm lint ./charts/todo-app

# Dry-run deployment
helm upgrade --install todo-app ./charts/todo-app \
  -f ./charts/todo-app/values-dev.yaml \
  --dry-run --debug

# Check cluster connectivity
kubectl cluster-info
kubectl get nodes

# Check secrets exist
kubectl get secret todo-app-secrets -n staging
kubectl get secret todo-app-secrets -n production

# View Helm release status
helm status todo-app-staging -n staging
helm status todo-app-prod -n production
```

### Pod Not Starting

**Symptom:** Pods stuck in Pending/CrashLoopBackOff

**Solutions:**
```bash
# Describe pod
kubectl describe pod <pod-name> -n staging

# Check logs
kubectl logs <pod-name> -c <container-name> -n staging

# Check events
kubectl get events -n staging --sort-by='.lastTimestamp' | tail -20

# Common issues:
# - Image pull errors: Check image name and registry credentials
# - Resource limits: Check node capacity
# - Config errors: Check environment variables and secrets
```

### Health Check Failures

**Symptom:** Health checks fail after deployment

**Solutions:**
```bash
# Test health endpoint directly
kubectl exec -n staging <pod-name> -c <container-name> -- \
  curl -v http://localhost:8000/health

# Check application logs
kubectl logs -n staging <pod-name> -c <container-name> --tail=100

# Check database connectivity
kubectl exec -n staging <pod-name> -c <container-name> -- \
  env | grep DATABASE_URL

# Verify Dapr sidecar is running
kubectl logs -n staging <pod-name> -c daprd
```

### Rollback Failures

**Symptom:** Rollback doesn't complete

**Solutions:**
```bash
# Check Helm history
helm history todo-app-prod -n production

# Manual rollback
helm rollback todo-app-prod <revision> -n production --wait

# Force delete stuck pods
kubectl delete pod <pod-name> -n production --force --grace-period=0

# Check for resource constraints
kubectl top nodes
kubectl top pods -n production
```

## Performance Optimization

### Build Time Optimization

Current optimizations:
- Docker layer caching (registry cache)
- Multi-stage builds for frontend
- Parallel service builds (matrix strategy)
- BuildKit enabled

**Expected build times:**
- First build: ~8-10 minutes
- Cached builds: ~3-5 minutes

### Deployment Time Optimization

Current optimizations:
- Atomic deployments (fail fast)
- Parallel pod rollout
- Readiness probes (don't wait for slow pods)
- Resource pre-allocation

**Expected deployment times:**
- Staging: ~3-5 minutes
- Production: ~8-10 minutes

## Security

### Image Scanning

All images are scanned with Trivy for:
- Critical vulnerabilities
- High severity issues
- Known CVEs

Results uploaded to GitHub Security tab.

### Secret Management

- Secrets stored in GitHub Secrets (encrypted)
- Secrets injected at runtime (never in images)
- Separate secrets for staging and production
- Regular rotation recommended (90 days)

### Access Control

- Production deployments require approval
- Rollbacks require approval
- RBAC configured on Kubernetes clusters
- Least privilege service accounts

## Best Practices

### Version Tagging

Use semantic versioning:
```bash
# Major release (breaking changes)
git tag -a v2.0.0 -m "Major release with breaking changes"

# Minor release (new features)
git tag -a v1.1.0 -m "Add new features"

# Patch release (bug fixes)
git tag -a v1.0.1 -m "Fix critical bug"
```

### Deployment Strategy

1. **Feature branches:** Develop and test locally
2. **Main branch:** Merge when ready, auto-deploy to staging
3. **Staging:** Test thoroughly, run integration tests
4. **Production:** Tag release, approve deployment
5. **Monitor:** Watch metrics and logs for issues
6. **Rollback:** If issues detected, rollback immediately

### Monitoring After Deployment

```bash
# Watch pod status
watch kubectl get pods -n production

# Monitor logs
stern -n production todo-app

# Check metrics
kubectl top pods -n production

# Test endpoints
curl https://todo.example.com/health
```

## Next Steps

1. Configure all GitHub Secrets (see [github-secrets.md](./github-secrets.md))
2. Set up GitHub Environments with approval rules
3. Test pipeline by pushing to main branch
4. Verify staging deployment succeeds
5. Create a version tag and test production deployment
6. Test rollback functionality
7. Set up monitoring and alerting (Prometheus, Grafana)

## References

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Helm Documentation](https://helm.sh/docs/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Docker Build Documentation](https://docs.docker.com/build/)
- [Trivy Security Scanner](https://aquasecurity.github.io/trivy/)
