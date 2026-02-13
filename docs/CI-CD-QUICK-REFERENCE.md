# CI/CD Quick Reference

Quick commands and cheat sheet for the CI/CD pipeline.

## Pipeline Triggers

```bash
# Automatic triggers
git push origin main                    # → Staging deployment
git push origin v1.0.0                  # → Production deployment (with approval)

# Manual triggers
gh workflow run build-and-deploy.yml -f environment=staging -f version=v1.0.0
gh workflow run build-and-deploy.yml -f environment=production -f version=v1.0.0
gh workflow run rollback.yml -f environment=staging
```

## Monitoring

```bash
# Watch workflow
gh run watch

# List recent runs
gh run list --workflow=build-and-deploy.yml --limit 5

# View specific run
gh run view <run-id> --log

# View deployment status
kubectl get pods -n staging -l app.kubernetes.io/instance=todo-app-staging
kubectl get pods -n production -l app.kubernetes.io/instance=todo-app-prod

# View logs
kubectl logs -n staging -l app.kubernetes.io/name=task-service -f
stern -n staging todo-app
```

## Secrets Management

```bash
# List secrets
gh secret list

# Add secret
gh secret set SECRET_NAME --body "value"

# Update secret
gh secret set SECRET_NAME --body "new-value"

# Delete secret
gh secret delete SECRET_NAME
```

## Deployment Commands

```bash
# Check Helm releases
helm list -n staging
helm list -n production

# View Helm history
helm history todo-app-staging -n staging
helm history todo-app-prod -n production

# Manual rollback
helm rollback todo-app-staging <revision> -n staging
helm rollback todo-app-prod <revision> -n production

# Check deployment status
kubectl rollout status deployment/todo-app-task-service -n staging
kubectl rollout status deployment/todo-app-task-service -n production
```

## Debugging

```bash
# Describe pod
kubectl describe pod <pod-name> -n staging

# Get pod logs
kubectl logs <pod-name> -c <container-name> -n staging

# Get Dapr sidecar logs
kubectl logs <pod-name> -c daprd -n staging

# Get events
kubectl get events -n staging --sort-by='.lastTimestamp' | tail -20

# Port-forward to service
kubectl port-forward -n staging svc/todo-app-frontend 3000:3000

# Exec into pod
kubectl exec -it <pod-name> -c <container-name> -n staging -- /bin/bash
```

## Image Management

```bash
# Pull images
docker pull <username>/todo-task-service:latest
docker pull <region>.ocir.io/<tenancy>/<repo>/todo-task-service:latest

# List images
docker images | grep todo

# Remove old images
docker image prune -a
```

## Health Checks

```bash
# Check service health
kubectl exec -n staging <pod-name> -c <container-name> -- curl http://localhost:8000/health

# Check all services
for svc in chat-api task-service recurring-service notification-service audit-service websocket-service; do
  echo "Checking $svc..."
  kubectl exec -n staging $(kubectl get pod -n staging -l app.kubernetes.io/name=$svc -o jsonpath='{.items[0].metadata.name}') -c $svc -- curl -s http://localhost:8000/health
done
```

## Performance Metrics

```bash
# Check resource usage
kubectl top nodes
kubectl top pods -n staging
kubectl top pods -n production

# Check HPA status
kubectl get hpa -n production
kubectl describe hpa todo-app-task-service-hpa -n production
```

## Common Issues

### Build Fails
```bash
# Test locally
docker build -t test ./services/task-service

# Check logs
gh run view --log | grep -A 50 "Build and push"
```

### Deployment Fails
```bash
# Dry-run
helm upgrade --install todo-app ./charts/todo-app -f ./charts/todo-app/values-dev.yaml --dry-run --debug

# Check cluster
kubectl cluster-info
kubectl get nodes
```

### Pods Not Starting
```bash
# Check pod status
kubectl get pods -n staging

# Describe pod
kubectl describe pod <pod-name> -n staging

# Check logs
kubectl logs <pod-name> -c <container-name> -n staging
```

## Pipeline Status Badges

Add to README.md:

```markdown
![CI/CD Pipeline](https://github.com/<username>/<repo>/actions/workflows/build-and-deploy.yml/badge.svg)
![Build Images](https://github.com/<username>/<repo>/actions/workflows/build-images.yml/badge.svg)
```

## Useful Aliases

Add to ~/.bashrc or ~/.zshrc:

```bash
# GitHub Actions
alias ghr='gh run list --workflow=build-and-deploy.yml --limit 10'
alias ghw='gh run watch'
alias ghv='gh run view --log'

# Kubernetes
alias k='kubectl'
alias kgs='kubectl get pods -n staging'
alias kgp='kubectl get pods -n production'
alias kls='kubectl logs -n staging'
alias klp='kubectl logs -n production'

# Helm
alias hls='helm list -n staging'
alias hlp='helm list -n production'
alias hhs='helm history todo-app-staging -n staging'
alias hhp='helm history todo-app-prod -n production'
```

## Emergency Procedures

### Rollback Production Immediately
```bash
gh workflow run rollback.yml -f environment=production
# Or
helm rollback todo-app-prod -n production --wait
```

### Scale Down Service
```bash
kubectl scale deployment todo-app-task-service --replicas=0 -n production
```

### Delete Failed Pods
```bash
kubectl delete pod <pod-name> -n production --force --grace-period=0
```

### View Recent Failures
```bash
kubectl get events -n production --field-selector type=Warning --sort-by='.lastTimestamp'
```

## Documentation Links

- [Setup Guide](./ci-cd-setup.md)
- [Testing Guide](./ci-cd-testing-guide.md)
- [Secrets Configuration](./github-secrets.md)
- [Implementation Summary](./CI-CD-IMPLEMENTATION-SUMMARY.md)
