# Kubernetes Deployment Quick Reference

## 🚀 Starting the Application

### 1. Start Minikube
```bash
minikube start --memory=3072 --cpus=4
```

### 2. Verify Deployment Status
```bash
kubectl get pods -l "app.kubernetes.io/instance=todo-app"
```

Expected output: All pods should show `1/1 Running`

### 3. Access the Application

**Option A: Port Forwarding (Recommended)**

Terminal 1 - Frontend:
```bash
kubectl port-forward svc/todo-app-frontend 3000:3000
```

Terminal 2 - Backend:
```bash
kubectl port-forward svc/todo-app-backend 8000:8000
```

Then access:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs

**Option B: Minikube Service**
```bash
minikube service todo-app-frontend --url
minikube service todo-app-backend --url
```

## 🔍 Monitoring & Debugging

### View Logs
```bash
# Frontend logs
kubectl logs -l app.kubernetes.io/component=frontend --tail=50 -f

# Backend logs
kubectl logs -l app.kubernetes.io/component=backend --tail=50 -f

# PostgreSQL logs
kubectl logs -l app.kubernetes.io/component=postgres --tail=50 -f
```

### Check Pod Status
```bash
# All pods
kubectl get pods -l "app.kubernetes.io/instance=todo-app" -o wide

# Describe specific pod (for troubleshooting)
kubectl describe pod <pod-name>

# Get pod events
kubectl get events --sort-by=.metadata.creationTimestamp
```

### Test Health Endpoints
```bash
# Frontend health
kubectl run test-pod --image=curlimages/curl:latest --rm -it --restart=Never -- \
  curl -s http://todo-app-frontend:3000/api/health

# Backend health
kubectl run test-pod --image=curlimages/curl:latest --rm -it --restart=Never -- \
  curl -s http://todo-app-backend:8000/health
```

## ⚙️ Managing the Deployment

### Scale Services
```bash
# Scale frontend to 3 replicas
kubectl scale deployment/todo-app-frontend --replicas=3

# Scale backend to 2 replicas
kubectl scale deployment/todo-app-backend --replicas=2

# Verify scaling
kubectl get pods -l "app.kubernetes.io/instance=todo-app"
```

### Update Configuration
```bash
# Edit values and upgrade
helm upgrade todo-app charts/todo-app -f charts/todo-app/values-dev.yaml

# Check upgrade status
helm status todo-app

# View upgrade history
helm history todo-app
```

### Rollback Deployment
```bash
# Rollback to previous version
helm rollback todo-app

# Rollback to specific revision
helm rollback todo-app 1
```

### Restart Pods
```bash
# Restart all pods (rolling restart)
kubectl rollout restart deployment/todo-app-frontend
kubectl rollout restart deployment/todo-app-backend

# Delete specific pod (will auto-recreate)
kubectl delete pod <pod-name>
```

## 🗄️ Database Management

### Access PostgreSQL
```bash
# Connect to PostgreSQL pod
kubectl exec -it deployment/todo-app-postgres -- psql -U postgres -d todo

# Run SQL commands
kubectl exec -it deployment/todo-app-postgres -- \
  psql -U postgres -d todo -c "SELECT * FROM users;"
```

### Backup Database
```bash
# Dump database
kubectl exec deployment/todo-app-postgres -- \
  pg_dump -U postgres todo > backup.sql

# Restore database
kubectl exec -i deployment/todo-app-postgres -- \
  psql -U postgres todo < backup.sql
```

## 🔧 Troubleshooting

### Pod Not Starting
```bash
# Check pod status and events
kubectl describe pod <pod-name>

# Check logs for errors
kubectl logs <pod-name> --previous

# Check resource constraints
kubectl top pods
```

### Image Pull Issues
```bash
# Verify images exist in Minikube
minikube ssh "docker images | grep todo"

# Rebuild images if needed
eval $(minikube docker-env)
docker build -t todo-frontend:latest frontend/
docker build -t todo-backend:latest backend/
```

### Service Not Accessible
```bash
# Check service endpoints
kubectl get endpoints

# Test service connectivity from inside cluster
kubectl run test-pod --image=curlimages/curl:latest --rm -it --restart=Never -- \
  curl -v http://todo-app-backend:8000/health
```

### Database Connection Issues
```bash
# Check PostgreSQL is running
kubectl get pods -l app.kubernetes.io/component=postgres

# Check database logs
kubectl logs -l app.kubernetes.io/component=postgres --tail=100

# Verify secret exists
kubectl get secret todo-app-secrets
kubectl describe secret todo-app-secrets
```

## 🧹 Cleanup

### Stop Application (Keep Data)
```bash
# Stop Minikube
minikube stop
```

### Remove Application (Keep Minikube)
```bash
# Uninstall Helm release
helm uninstall todo-app

# Verify removal
kubectl get all -l "app.kubernetes.io/instance=todo-app"
```

### Complete Cleanup
```bash
# Delete Minikube cluster
minikube delete

# Remove Docker images (optional)
docker rmi todo-frontend:latest todo-backend:latest
```

## 📊 Useful Commands

### View All Resources
```bash
# All resources for todo-app
kubectl get all -l "app.kubernetes.io/instance=todo-app"

# All resources in namespace
kubectl get all

# Helm releases
helm list
```

### Resource Usage
```bash
# Enable metrics server (if not enabled)
minikube addons enable metrics-server

# View resource usage
kubectl top pods
kubectl top nodes
```

### Configuration
```bash
# View ConfigMap
kubectl get configmap -l "app.kubernetes.io/instance=todo-app"
kubectl describe configmap <configmap-name>

# View Secrets (base64 encoded)
kubectl get secret todo-app-secrets -o yaml
```

## 🔐 Security Notes

### Update Secrets
```bash
# Delete old secret
kubectl delete secret todo-app-secrets

# Create new secret with updated values
kubectl create secret generic todo-app-secrets \
  --from-literal=DATABASE_URL='postgresql://user:pass@host:5432/db' \
  --from-literal=JWT_SECRET='your-new-secret-here' \
  --from-literal=GROQ_API_KEY='your-api-key-here'

# Restart pods to use new secret
kubectl rollout restart deployment/todo-app-backend
```

## 📝 Development Workflow

### Make Code Changes
```bash
# 1. Make changes to code
# 2. Rebuild Docker image
eval $(minikube docker-env)
docker build -t todo-frontend:latest frontend/
# or
docker build -t todo-backend:latest backend/

# 3. Restart deployment to use new image
kubectl rollout restart deployment/todo-app-frontend
# or
kubectl rollout restart deployment/todo-app-backend

# 4. Watch rollout status
kubectl rollout status deployment/todo-app-frontend
```

### Update Helm Chart
```bash
# 1. Make changes to charts/todo-app/
# 2. Validate chart
helm lint charts/todo-app

# 3. Upgrade release
helm upgrade todo-app charts/todo-app -f charts/todo-app/values-dev.yaml

# 4. Verify upgrade
helm status todo-app
kubectl get pods -l "app.kubernetes.io/instance=todo-app"
```

## 🎯 Quick Health Check
```bash
# One-liner to check everything
kubectl get pods,svc,deploy -l "app.kubernetes.io/instance=todo-app" && \
echo "---" && \
kubectl run test-pod --image=curlimages/curl:latest --rm -it --restart=Never -- \
  curl -s http://todo-app-frontend:3000/api/health
```

## 📚 Additional Resources

- Kubernetes Docs: https://kubernetes.io/docs/
- Helm Docs: https://helm.sh/docs/
- Minikube Docs: https://minikube.sigs.k8s.io/docs/
- FastAPI Docs: https://fastapi.tiangolo.com/
- Next.js Docs: https://nextjs.org/docs
