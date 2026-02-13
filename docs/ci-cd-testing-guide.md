# CI/CD Pipeline Testing Guide

This guide provides step-by-step instructions for testing the CI/CD pipeline (Tasks T122-T125).

## Prerequisites

Before testing, ensure:
1. All GitHub Secrets are configured (see [github-secrets.md](./github-secrets.md))
2. GitHub Environments are set up (staging, production, production-approval)
3. Kubernetes clusters are accessible (staging and production)
4. Dapr is initialized on both clusters

## Test 1: Full Pipeline Test (T122)

**Objective:** Test the complete CI/CD pipeline by pushing a commit to main branch

### Steps

1. **Create a test change:**
```bash
cd /mnt/d/AI/Q-4-Hackathon-2/Phase-V

# Make a small change (e.g., update README)
echo "# CI/CD Pipeline Test - $(date)" >> README.md

# Commit and push
git add README.md
git commit -m "Test CI/CD pipeline

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>"
git push origin 006-event-driven-platform
```

2. **Monitor the pipeline:**
```bash
# Watch workflow execution
gh run watch

# Or view in browser
# Go to: https://github.com/<your-repo>/actions
```

3. **Expected results:**
- Lint job completes successfully (~2 min)
- Test job completes successfully (~2 min)
- Build job completes successfully (~5 min)
- Deploy-staging job completes successfully (~5 min)
- Integration-test job completes successfully (~2 min)
- Total time: ~15-20 minutes

4. **Verify in GitHub Actions UI:**
- All jobs show green checkmarks
- Build summary shows all 7 services built
- Staging deployment summary shows all pods running

### Success Criteria
- ✅ Pipeline completes without errors
- ✅ All jobs pass
- ✅ No manual intervention required for staging

---

## Test 2: Image Build Performance (T123)

**Objective:** Verify images are built and pushed within 5 minutes

### Steps

1. **Trigger a build:**
```bash
# Push a commit (from Test 1) or manually trigger
gh workflow run build-and-deploy.yml -f environment=staging -f version=v1.0.0-test
```

2. **Monitor build job timing:**
```bash
# Watch the build job
gh run watch

# Or check timing in GitHub Actions UI
# Go to Actions > Select run > Click "Build Images" job
```

3. **Check build logs:**
```bash
# Get the run ID
RUN_ID=$(gh run list --workflow=build-and-deploy.yml --limit 1 --json databaseId --jq '.[0].databaseId')

# View build job logs
gh run view $RUN_ID --log | grep -A 5 "Build and push"
```

4. **Verify images in registries:**
```bash
# Check Docker Hub
docker pull <your-dockerhub-username>/todo-task-service:latest
docker pull <your-dockerhub-username>/todo-frontend:latest

# Check OCIR
docker pull <region>.ocir.io/<tenancy>/<repo>/todo-task-service:latest
```

### Success Criteria
- ✅ Build job completes in < 5 minutes (with cache)
- ✅ All 7 images successfully pushed to Docker Hub
- ✅ All 7 images successfully pushed to OCIR
- ✅ Images tagged with commit SHA and version
- ✅ Trivy security scans complete

### Performance Benchmarks
- **First build (no cache):** 8-10 minutes
- **Cached build:** 3-5 minutes
- **Target:** < 5 minutes (cached)

---

## Test 3: Automatic Staging Deployment (T124)

**Objective:** Verify staging deployment completes automatically after successful build

### Steps

1. **Trigger deployment:**
```bash
# Push to main branch (or merge PR)
git checkout main
git pull origin main
git merge 006-event-driven-platform
git push origin main
```

2. **Monitor staging deployment:**
```bash
# Watch workflow
gh run watch

# Monitor pods in staging cluster
kubectl config use-context staging
watch kubectl get pods -n staging
```

3. **Verify deployment:**
```bash
# Check all pods are running
kubectl get pods -n staging -l app.kubernetes.io/instance=todo-app-staging

# Expected output: All pods in Running state with 2/2 READY
# NAME                                    READY   STATUS    RESTARTS   AGE
# todo-app-chat-api-xxx                   2/2     Running   0          2m
# todo-app-task-service-xxx               2/2     Running   0          2m
# todo-app-recurring-service-xxx          2/2     Running   0          2m
# todo-app-notification-service-xxx       2/2     Running   0          2m
# todo-app-audit-service-xxx              2/2     Running   0          2m
# todo-app-websocket-service-xxx          2/2     Running   0          2m
# todo-app-frontend-xxx                   2/2     Running   0          2m
```

4. **Test application functionality:**
```bash
# Port-forward to frontend
kubectl port-forward -n staging svc/todo-app-frontend 3000:3000 &

# Test health endpoint
curl http://localhost:3000

# Test API endpoints
curl http://localhost:3000/api/health

# Open in browser
open http://localhost:3000
```

5. **Verify smoke tests passed:**
```bash
# Check workflow logs
gh run view --log | grep -A 10 "Run smoke tests"

# Should show:
# ✅ Smoke test passed - Frontend is responding
# ✅ chat-api is healthy
# ✅ task-service is healthy
# ✅ recurring-service is healthy
# ✅ notification-service is healthy
# ✅ audit-service is healthy
# ✅ websocket-service is healthy
```

### Success Criteria
- ✅ Deployment triggered automatically after build
- ✅ No manual approval required
- ✅ All pods reach Running state within 5 minutes
- ✅ All health checks pass
- ✅ Smoke tests pass
- ✅ Application accessible and functional

---

## Test 4: Rollback Functionality (T125)

**Objective:** Test automatic rollback by deploying a broken image

### Steps

1. **Create a broken image:**
```bash
# Temporarily break a service (e.g., task-service)
cd services/task-service

# Backup current Dockerfile
cp Dockerfile Dockerfile.backup

# Create broken Dockerfile (invalid CMD)
cat > Dockerfile << 'EOF'
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser
EXPOSE 8001
# Broken command - will cause crash
CMD ["invalid-command-that-does-not-exist"]
EOF

# Commit and push
git add Dockerfile
git commit -m "Test rollback: Deploy broken image"
git push origin 006-event-driven-platform
```

2. **Monitor deployment failure:**
```bash
# Watch workflow
gh run watch

# Watch pods crash
kubectl get pods -n staging -l app.kubernetes.io/name=task-service -w
```

3. **Verify automatic rollback:**
```bash
# Check workflow logs
gh run view --log | grep -A 20 "Rollback on failure"

# Should show:
# ❌ Deployment verification failed - initiating rollback...
# Rolling back to revision X...
# ✅ Rollback completed
# ✅ Rollback verified - all pods ready
```

4. **Verify system is healthy after rollback:**
```bash
# Check pods are running with previous image
kubectl get pods -n staging -l app.kubernetes.io/instance=todo-app-staging

# All pods should be Running with previous image
kubectl describe pod <task-service-pod> -n staging | grep Image:

# Test application still works
curl http://localhost:3000/api/health
```

5. **Restore working Dockerfile:**
```bash
# Restore original Dockerfile
cd services/task-service
mv Dockerfile.backup Dockerfile

# Commit and push
git add Dockerfile
git commit -m "Restore working Dockerfile after rollback test"
git push origin 006-event-driven-platform
```

### Success Criteria
- ✅ Broken deployment detected within 2 minutes
- ✅ Automatic rollback triggered
- ✅ Rollback completes within 2 minutes
- ✅ System returns to healthy state
- ✅ No manual intervention required
- ✅ Application remains accessible during rollback

---

## Test 5: Production Deployment with Approval (Bonus)

**Objective:** Test production deployment with manual approval gate

### Steps

1. **Create a release tag:**
```bash
git checkout main
git pull origin main
git tag -a v1.0.0 -m "Release v1.0.0 - CI/CD Pipeline Complete"
git push origin v1.0.0
```

2. **Monitor pipeline:**
```bash
gh run watch
```

3. **Wait for approval gate:**
```bash
# Pipeline will pause at "Manual Approval Required" step
# Go to GitHub Actions UI
# Click "Review deployments"
# Select "production-approval"
# Click "Approve and deploy"
```

4. **Monitor production deployment:**
```bash
# Switch to production cluster
kubectl config use-context production

# Watch pods
watch kubectl get pods -n production
```

5. **Verify production deployment:**
```bash
# Check all pods running
kubectl get pods -n production -l app.kubernetes.io/instance=todo-app-prod

# Check HPA is active
kubectl get hpa -n production

# Test application
curl https://todo.example.com/health
```

### Success Criteria
- ✅ Pipeline pauses for approval
- ✅ Deployment proceeds after approval
- ✅ Production deployment completes successfully
- ✅ All health checks pass
- ✅ HPA is configured and active
- ✅ Application accessible via HTTPS

---

## Test 6: Manual Rollback (Bonus)

**Objective:** Test manual rollback workflow

### Steps

1. **Trigger manual rollback:**
```bash
# Via GitHub CLI
gh workflow run rollback.yml -f environment=staging

# Or via GitHub UI:
# Actions > Rollback Deployment > Run workflow
```

2. **Monitor rollback:**
```bash
gh run watch

# Watch pods
kubectl get pods -n staging -w
```

3. **Verify rollback:**
```bash
# Check Helm history
helm history todo-app-staging -n staging

# Verify pods are running
kubectl get pods -n staging
```

### Success Criteria
- ✅ Rollback completes within 5 minutes
- ✅ All pods return to Running state
- ✅ Health checks pass
- ✅ Application functional

---

## Troubleshooting

### Pipeline Fails at Lint Stage
```bash
# Run linters locally
cd services/task-service
flake8 src/ --max-line-length=120
black --check src/
```

### Build Fails
```bash
# Test Docker build locally
docker build -t test ./services/task-service

# Check build logs
gh run view --log | grep -A 50 "Build and push"
```

### Deployment Fails
```bash
# Check Helm chart
helm lint ./charts/todo-app

# Dry-run deployment
helm upgrade --install todo-app ./charts/todo-app \
  -f ./charts/todo-app/values-dev.yaml \
  --dry-run --debug

# Check cluster
kubectl cluster-info
kubectl get nodes
```

### Pods Not Starting
```bash
# Describe pod
kubectl describe pod <pod-name> -n staging

# Check logs
kubectl logs <pod-name> -c <container-name> -n staging

# Check events
kubectl get events -n staging --sort-by='.lastTimestamp'
```

---

## Test Results Template

Use this template to document test results:

```markdown
## CI/CD Pipeline Test Results

**Date:** 2026-02-13
**Tester:** [Your Name]
**Branch:** 006-event-driven-platform

### T122: Full Pipeline Test
- [ ] Pipeline triggered successfully
- [ ] Lint job passed
- [ ] Test job passed
- [ ] Build job passed
- [ ] Deploy-staging job passed
- [ ] Total time: ___ minutes
- **Status:** ✅ PASS / ❌ FAIL
- **Notes:**

### T123: Image Build Performance
- [ ] Build completed in < 5 minutes
- [ ] All images pushed to Docker Hub
- [ ] All images pushed to OCIR
- [ ] Images tagged correctly
- [ ] Security scans completed
- **Build time:** ___ minutes
- **Status:** ✅ PASS / ❌ FAIL
- **Notes:**

### T124: Automatic Staging Deployment
- [ ] Deployment triggered automatically
- [ ] All pods reached Running state
- [ ] Health checks passed
- [ ] Smoke tests passed
- [ ] Application accessible
- **Deployment time:** ___ minutes
- **Status:** ✅ PASS / ❌ FAIL
- **Notes:**

### T125: Rollback Functionality
- [ ] Broken deployment detected
- [ ] Automatic rollback triggered
- [ ] Rollback completed successfully
- [ ] System returned to healthy state
- [ ] Application remained accessible
- **Rollback time:** ___ minutes
- **Status:** ✅ PASS / ❌ FAIL
- **Notes:**

### Overall Assessment
- **Total tests:** 4
- **Passed:** ___
- **Failed:** ___
- **Success rate:** ___%
- **Overall status:** ✅ PASS / ❌ FAIL
```

---

## Next Steps

After all tests pass:
1. Mark tasks T122-T125 as complete in tasks.md
2. Document any issues encountered and resolutions
3. Update CI/CD documentation with lessons learned
4. Set up monitoring and alerting (Prometheus, Grafana)
5. Configure Slack/email notifications for pipeline failures
6. Proceed to Phase 9: User Story 6 - Observability and Monitoring
