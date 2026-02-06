# Kubernetes Deployment Guide

## Overview

This guide provides step-by-step instructions for deploying the Todo AI Chatbot application to a local Kubernetes cluster using Minikube and Helm.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Docker Desktop** (28.2.2 or later)
- **Minikube** (1.38.0 or later)
- **Helm** (3.20.0 or later)
- **kubectl** (1.35.0 or later)

### Verify Prerequisites

```bash
docker --version
minikube version
helm version
kubectl version --client
```

## Quick Start (5 Minutes)

### 1. Start Minikube

```bash
minikube start --memory=3072 --cpus=4 --driver=docker
```

**Note:** If you have limited system memory (< 8GB), use 3GB as shown above.

### 2. Configure Docker Environment

```bash
eval $(minikube docker-env)
```

This configures your shell to use Minikube's Docker daemon.

### 3. Build Docker Images

```bash
# Build frontend image
docker build -t todo-frontend:latest frontend/

# Build backend image
docker build -t todo-backend:latest backend/
```

**Expected build times:**
- Frontend: ~2-3 minutes
- Backend: ~2-3 minutes

### 4. Create Kubernetes Secret

```bash
kubectl create secret generic todo-app-secrets \
  --from-literal=DATABASE_URL='postgresql://postgres:postgres@todo-app-postgres:5432/todo' \
  --from-literal=JWT_SECRET='development-secret-min-32-characters-long-change-in-prod' \
  --from-literal=GROQ_API_KEY='gsk_development_key_placeholder'
```

### 5. Deploy with Helm

```bash
helm install todo-app charts/todo-app -f charts/todo-app/values-dev.yaml
```

### 6. Verify Deployment

```bash
kubectl get pods -l "app.kubernetes.io/instance=todo-app"
```

Wait until all pods show `1/1 Running` status (typically 30-60 seconds).

### 7. Access the Application

Open two separate terminals:

**Terminal 1 - Frontend:**
```bash
kubectl port-forward svc/todo-app-frontend 3000:3000
```

**Terminal 2 - Backend:**
```bash
kubectl port-forward svc/todo-app-backend 8000:8000
```

Then open in your browser:
- **Frontend UI:** http://localhost:3000
- **Backend API:** http://localhost:8000/docs

---

## Detailed Deployment Steps

### Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    Minikube Cluster                     │
│                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   Frontend   │  │   Backend    │  │  PostgreSQL  │ │
│  │  (Next.js)   │  │  (FastAPI)   │  │   Database   │ │
│  │              │  │              │  │              │ │
│  │  Port: 3000  │  │  Port: 8000  │  │  Port: 5432  │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
│         │                  │                  │         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   Service    │  │   Service    │  │   Service    │ │
│  │  ClusterIP   │  │  ClusterIP   │  │  ClusterIP   │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### Step 1: Environment Setup

#### 1.1 Start Minikube

```bash
minikube start --memory=3072 --cpus=4 --driver=docker
```

**Troubleshooting:**
- If you get memory allocation errors, reduce to `--memory=2048`
- If Docker driver fails, try `--driver=virtualbox` or `--driver=hyperkit`

#### 1.2 Verify Minikube Status

```bash
minikube status
```

Expected output:
```
minikube
type: Control Plane
host: Running
kubelet: Running
apiserver: Running
kubeconfig: Configured
```

#### 1.3 Configure kubectl Context

```bash
kubectl config use-context minikube
kubectl cluster-info
```

### Step 2: Build Docker Images

#### 2.1 Configure Docker Environment

```bash
eval $(minikube docker-env)
```

**Important:** This command must be run in every new terminal session where you want to build images for Minikube.

#### 2.2 Build Frontend Image

```bash
cd frontend
docker build -t todo-frontend:latest .
cd ..
```

**Dockerfile highlights:**
- Multi-stage build (3 stages)
- Node.js 20 (required for Next.js 16)
- Standalone output mode
- Non-root user (uid 1001)
- Final image size: ~207MB

#### 2.3 Build Backend Image

```bash
cd backend
docker build -t todo-backend:latest .
cd ..
```

**Dockerfile highlights:**
- Multi-stage build (2 stages)
- Python 3.11
- Global package installation
- Non-root user (uid 1001)
- Health check included
- Final image size: ~258MB

#### 2.4 Verify Images

```bash
minikube ssh "docker images | grep todo"
```

Expected output:
```
todo-frontend:latest    <image-id>    207MB
todo-backend:latest     <image-id>    258MB
```

### Step 3: Configure Secrets

#### 3.1 Review Environment Variables

Check `.env.example` for required variables:

```bash
cat .env.example
```

#### 3.2 Create Kubernetes Secret

For **development**:
```bash
kubectl create secret generic todo-app-secrets \
  --from-literal=DATABASE_URL='postgresql://postgres:postgres@todo-app-postgres:5432/todo' \
  --from-literal=JWT_SECRET='development-secret-min-32-characters-long-change-in-prod' \
  --from-literal=GROQ_API_KEY='gsk_development_key_placeholder'
```

For **production** (use real values):
```bash
kubectl create secret generic todo-app-secrets \
  --from-literal=DATABASE_URL='postgresql://user:password@neon-host:5432/dbname?sslmode=require' \
  --from-literal=JWT_SECRET='<generate-secure-random-string-min-32-chars>' \
  --from-literal=GROQ_API_KEY='<your-real-groq-api-key>'
```

#### 3.3 Verify Secret

```bash
kubectl get secret todo-app-secrets
kubectl describe secret todo-app-secrets
```

### Step 4: Deploy with Helm

#### 4.1 Validate Helm Chart

```bash
helm lint charts/todo-app
```

Expected output: `1 chart(s) linted, 0 chart(s) failed`

#### 4.2 Install Helm Release

For **development**:
```bash
helm install todo-app charts/todo-app -f charts/todo-app/values-dev.yaml
```

For **production**:
```bash
helm install todo-app charts/todo-app -f charts/todo-app/values-prod.yaml
```

#### 4.3 Verify Installation

```bash
helm status todo-app
helm list
```

### Step 5: Verify Deployment

#### 5.1 Check Pod Status

```bash
kubectl get pods -l "app.kubernetes.io/instance=todo-app"
```

Wait until all pods show `1/1 Running`:
```
NAME                                 READY   STATUS    RESTARTS   AGE
todo-app-backend-xxx                 1/1     Running   0          60s
todo-app-frontend-xxx                1/1     Running   0          60s
todo-app-postgres-xxx                1/1     Running   0          60s
```

#### 5.2 Check Services

```bash
kubectl get services -l "app.kubernetes.io/instance=todo-app"
```

Expected output:
```
NAME                TYPE        CLUSTER-IP       PORT(S)
todo-app-backend    ClusterIP   10.xxx.xxx.xxx   8000/TCP
todo-app-frontend   ClusterIP   10.xxx.xxx.xxx   3000/TCP
todo-app-postgres   ClusterIP   10.xxx.xxx.xxx   5432/TCP
```

#### 5.3 Test Health Endpoints

```bash
# Test frontend health
kubectl run test-pod --image=curlimages/curl:latest --rm -it --restart=Never -- \
  curl -s http://todo-app-frontend:3000/api/health

# Test backend health
kubectl run test-pod --image=curlimages/curl:latest --rm -it --restart=Never -- \
  curl -s http://todo-app-backend:8000/health
```

Expected responses:
```json
{"status":"healthy","timestamp":"2026-02-06T..."}
{"status":"healthy","message":"Todo API is running"}
```

### Step 6: Access the Application

#### 6.1 Port Forwarding (Recommended)

Open two separate terminals:

**Terminal 1:**
```bash
kubectl port-forward svc/todo-app-frontend 3000:3000
```

**Terminal 2:**
```bash
kubectl port-forward svc/todo-app-backend 8000:8000
```

#### 6.2 Access in Browser

- **Frontend UI:** http://localhost:3000
- **Backend API Docs:** http://localhost:8000/docs
- **Backend OpenAPI:** http://localhost:8000/openapi.json

#### 6.3 Alternative: Minikube Service

```bash
# Get service URLs
minikube service todo-app-frontend --url
minikube service todo-app-backend --url
```

---

## Management Operations

### Viewing Logs

```bash
# Frontend logs
kubectl logs -l app.kubernetes.io/component=frontend --tail=50 -f

# Backend logs
kubectl logs -l app.kubernetes.io/component=backend --tail=50 -f

# PostgreSQL logs
kubectl logs -l app.kubernetes.io/component=postgres --tail=50 -f
```

### Scaling Services

```bash
# Scale frontend to 3 replicas
kubectl scale deployment/todo-app-frontend --replicas=3

# Scale backend to 2 replicas
kubectl scale deployment/todo-app-backend --replicas=2

# Verify scaling
kubectl get pods -l "app.kubernetes.io/instance=todo-app"
```

### Updating the Deployment

```bash
# Make changes to code
# Rebuild Docker images (remember to eval $(minikube docker-env))
docker build -t todo-frontend:latest frontend/
docker build -t todo-backend:latest backend/

# Restart deployments to use new images
kubectl rollout restart deployment/todo-app-frontend
kubectl rollout restart deployment/todo-app-backend

# Watch rollout status
kubectl rollout status deployment/todo-app-frontend
```

### Upgrading with Helm

```bash
# Make changes to Helm chart
# Upgrade release
helm upgrade todo-app charts/todo-app -f charts/todo-app/values-dev.yaml

# Verify upgrade
helm status todo-app
helm history todo-app
```

### Rolling Back

```bash
# Rollback to previous version
helm rollback todo-app

# Rollback to specific revision
helm rollback todo-app 1
```

---

## Troubleshooting

### Common Issues

#### Issue 1: Pods Not Starting

**Symptoms:**
```
NAME                     READY   STATUS             RESTARTS
todo-app-backend-xxx     0/1     CrashLoopBackOff   3
```

**Diagnosis:**
```bash
kubectl describe pod <pod-name>
kubectl logs <pod-name>
```

**Common causes:**
- Database connection failure → Check DATABASE_URL in secret
- Missing environment variables → Verify secret exists
- Image pull errors → Ensure images are built in Minikube's Docker

**Solution:**
```bash
# Verify secret
kubectl get secret todo-app-secrets
kubectl describe secret todo-app-secrets

# Verify images
minikube ssh "docker images | grep todo"

# Check logs for specific error
kubectl logs <pod-name> --previous
```

#### Issue 2: Port Forward Not Working

**Symptoms:**
```
curl: (7) Failed to connect to localhost port 3000
```

**Solution:**
```bash
# Kill existing port-forwards
pkill -f "kubectl port-forward"

# Restart port-forward
kubectl port-forward svc/todo-app-frontend 3000:3000

# Verify service exists
kubectl get svc todo-app-frontend
```

#### Issue 3: Images Not Found

**Symptoms:**
```
Failed to pull image "todo-frontend:latest": rpc error: code = Unknown
```

**Solution:**
```bash
# Ensure you're using Minikube's Docker daemon
eval $(minikube docker-env)

# Rebuild images
docker build -t todo-frontend:latest frontend/
docker build -t todo-backend:latest backend/

# Verify images exist
minikube ssh "docker images | grep todo"

# Restart deployment
kubectl rollout restart deployment/todo-app-frontend
```

#### Issue 4: Database Connection Errors

**Symptoms:**
```
psycopg2.OperationalError: connection to server at "localhost" failed
```

**Solution:**
```bash
# Check PostgreSQL pod is running
kubectl get pods -l app.kubernetes.io/component=postgres

# Check PostgreSQL logs
kubectl logs -l app.kubernetes.io/component=postgres

# Verify DATABASE_URL in secret
kubectl get secret todo-app-secrets -o jsonpath='{.data.DATABASE_URL}' | base64 -d

# Correct format for local PostgreSQL:
# postgresql://postgres:postgres@todo-app-postgres:5432/todo
```

#### Issue 5: Minikube Memory Issues

**Symptoms:**
```
The requested memory allocation of 8192MiB does not leave room for system overhead
```

**Solution:**
```bash
# Stop Minikube
minikube stop

# Start with less memory
minikube start --memory=3072 --cpus=4

# Or delete and recreate
minikube delete
minikube start --memory=3072 --cpus=4
```

### Debug Commands

```bash
# Get all resources
kubectl get all -l "app.kubernetes.io/instance=todo-app"

# Describe pod for detailed info
kubectl describe pod <pod-name>

# Get events
kubectl get events --sort-by=.metadata.creationTimestamp

# Check resource usage
kubectl top pods
kubectl top nodes

# Access pod shell
kubectl exec -it <pod-name> -- /bin/sh

# Test connectivity from inside cluster
kubectl run test-pod --image=curlimages/curl:latest --rm -it --restart=Never -- sh
```

---

## Cleanup

### Stop Application (Keep Data)

```bash
minikube stop
```

### Remove Application (Keep Minikube)

```bash
helm uninstall todo-app
kubectl delete secret todo-app-secrets
```

### Complete Cleanup

```bash
# Delete Minikube cluster
minikube delete

# Remove Docker images (optional)
docker rmi todo-frontend:latest todo-backend:latest
```

---

## Production Deployment Considerations

### Security

1. **Use Real Secrets:**
   - Generate strong JWT secret (min 32 characters)
   - Use real Groq API key
   - Use production database credentials

2. **Enable TLS:**
   - Configure Ingress with TLS certificates
   - Use cert-manager for automatic certificate management

3. **Network Policies:**
   - Restrict pod-to-pod communication
   - Limit external access

### High Availability

1. **Multiple Replicas:**
   ```yaml
   frontend:
     replicaCount: 3
   backend:
     replicaCount: 2
   ```

2. **Pod Disruption Budgets:**
   ```yaml
   podDisruptionBudget:
     enabled: true
     minAvailable: 1
   ```

3. **Resource Limits:**
   - Set appropriate CPU and memory limits
   - Configure autoscaling (HPA)

### Persistence

1. **Database Persistence:**
   - Use PersistentVolumeClaims for PostgreSQL
   - Configure backup strategy
   - Use managed database service (Neon) in production

2. **StatefulSets:**
   - Consider StatefulSet for PostgreSQL
   - Ensure proper volume management

### Monitoring

1. **Logging:**
   - Centralized logging (ELK, Loki)
   - Structured logging in applications

2. **Metrics:**
   - Prometheus for metrics collection
   - Grafana for visualization

3. **Alerting:**
   - Configure alerts for pod failures
   - Monitor resource usage

---

## Next Steps

1. **Test the Application:**
   - Create user accounts
   - Add tasks
   - Test AI chatbot functionality

2. **Customize Configuration:**
   - Modify Helm values for your needs
   - Adjust resource limits
   - Configure autoscaling

3. **Set Up CI/CD:**
   - Automate image builds
   - Automate deployments
   - Implement testing pipeline

4. **Production Deployment:**
   - Deploy to cloud Kubernetes (GKE, EKS, AKS)
   - Configure domain and TLS
   - Set up monitoring and alerting

---

## Additional Resources

- **Kubernetes Documentation:** https://kubernetes.io/docs/
- **Helm Documentation:** https://helm.sh/docs/
- **Minikube Documentation:** https://minikube.sigs.k8s.io/docs/
- **Docker Documentation:** https://docs.docker.com/
- **FastAPI Documentation:** https://fastapi.tiangolo.com/
- **Next.js Documentation:** https://nextjs.org/docs

---

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review logs: `kubectl logs <pod-name>`
3. Check pod status: `kubectl describe pod <pod-name>`
4. Refer to KUBERNETES.md for additional commands

---

**Last Updated:** 2026-02-06
**Version:** 1.0.0
