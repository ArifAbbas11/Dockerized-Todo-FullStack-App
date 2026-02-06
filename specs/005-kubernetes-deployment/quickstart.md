# Quickstart: Deploy Todo AI Chatbot on Minikube

**Target**: Local Kubernetes deployment using Minikube
**Time**: ~15 minutes (first-time setup)
**Prerequisites**: Docker Desktop, Minikube, Helm, kubectl

## Prerequisites

### Required Software

| Tool | Version | Installation |
|------|---------|--------------|
| Docker Desktop | Latest | https://www.docker.com/products/docker-desktop |
| Minikube | 1.32+ | https://minikube.sigs.k8s.io/docs/start/ |
| Helm | 3.x | https://helm.sh/docs/intro/install/ |
| kubectl | 1.28+ | https://kubernetes.io/docs/tasks/tools/ |

### Verify Installation

```bash
# Check Docker
docker --version
# Expected: Docker version 24.0.0 or higher

# Check Minikube
minikube version
# Expected: minikube version: v1.32.0 or higher

# Check Helm
helm version
# Expected: version.BuildInfo{Version:"v3.x.x"}

# Check kubectl
kubectl version --client
# Expected: Client Version: v1.28.0 or higher
```

## Step 1: Start Minikube

### Start Cluster

```bash
# Start Minikube with recommended resources
minikube start --cpus=4 --memory=8192 --driver=docker

# Verify cluster is running
minikube status
```

**Expected Output**:
```
minikube
type: Control Plane
host: Running
kubelet: Running
apiserver: Running
kubeconfig: Configured
```

### Configure kubectl

```bash
# Set kubectl context to Minikube
kubectl config use-context minikube

# Verify connection
kubectl get nodes
```

**Expected Output**:
```
NAME       STATUS   ROLES           AGE   VERSION
minikube   Ready    control-plane   1m    v1.28.3
```

## Step 2: Build Docker Images

### Set Docker Environment

```bash
# Point Docker CLI to Minikube's Docker daemon
eval $(minikube docker-env)

# Verify Docker environment
docker ps
# Should show Minikube's containers
```

**Important**: This command must be run in every new terminal session. Images built in this environment are available to Minikube.

### Build Frontend Image

```bash
# Navigate to frontend directory
cd frontend

# Build image
docker build -t todo-frontend:latest .

# Verify image
docker images | grep todo-frontend
```

**Expected Output**:
```
todo-frontend   latest   abc123def456   1 minute ago   145MB
```

**Build Time**: ~3-5 minutes (first build)

### Build Backend Image

```bash
# Navigate to backend directory
cd ../backend

# Build image
docker build -t todo-backend:latest .

# Verify image
docker images | grep todo-backend
```

**Expected Output**:
```
todo-backend   latest   def456ghi789   1 minute ago   195MB
```

**Build Time**: ~2-4 minutes (first build)

## Step 3: Prepare Secrets

### Create .env File

```bash
# Navigate to project root
cd ..

# Create .env file from example
cp .env.example .env

# Edit .env with your values
nano .env
```

### Required Environment Variables

```bash
# Database (Neon PostgreSQL)
DATABASE_URL=postgresql://user:password@host.region.neon.tech/dbname?sslmode=require

# JWT Authentication
JWT_SECRET=your-secure-random-string-min-32-chars

# Groq API
GROQ_API_KEY=gsk_your_groq_api_key_here
```

**Generate JWT Secret**:
```bash
# Generate secure random string
openssl rand -base64 32
```

## Step 4: Deploy with Helm

### Install Helm Chart

```bash
# Navigate to project root
cd /path/to/project

# Install chart with secrets
helm install todo-app ./charts/todo-app \
  --set secrets.databaseUrl="$(grep DATABASE_URL .env | cut -d '=' -f2-)" \
  --set secrets.jwtSecret="$(grep JWT_SECRET .env | cut -d '=' -f2-)" \
  --set secrets.groqApiKey="$(grep GROQ_API_KEY .env | cut -d '=' -f2-)"
```

**Alternative (Manual Secret Creation)**:
```bash
# Create secret manually
kubectl create secret generic todo-app-secrets \
  --from-literal=database-url="$DATABASE_URL" \
  --from-literal=jwt-secret="$JWT_SECRET" \
  --from-literal=groq-api-key="$GROQ_API_KEY"

# Install chart without --set flags
helm install todo-app ./charts/todo-app
```

### Verify Deployment

```bash
# Check Helm release
helm status todo-app

# Check pods
kubectl get pods

# Wait for pods to be Running
kubectl wait --for=condition=Ready pod -l app.kubernetes.io/instance=todo-app --timeout=120s
```

**Expected Output**:
```
NAME                                  READY   STATUS    RESTARTS   AGE
todo-app-backend-7d9f8b5c6d-xyz12    1/1     Running   0          30s
todo-app-frontend-6c8d7b4a5e-abc34   1/1     Running   0          30s
```

## Step 5: Access Application

### Option 1: Port Forwarding (Recommended)

```bash
# Forward frontend port
kubectl port-forward svc/todo-app-frontend 3000:3000 &

# Forward backend port (optional, for direct API access)
kubectl port-forward svc/todo-app-backend 8000:8000 &

# Access application
open http://localhost:3000
```

### Option 2: Minikube Service

```bash
# Open frontend in browser
minikube service todo-app-frontend

# This will open the application in your default browser
```

### Option 3: Minikube Tunnel (LoadBalancer)

```bash
# Start tunnel (requires sudo)
minikube tunnel

# In another terminal, get external IP
kubectl get svc todo-app-frontend
```

## Step 6: Verify Functionality

### Health Checks

```bash
# Check backend health
curl http://localhost:8000/health

# Expected: {"status":"healthy","timestamp":"2026-02-04T..."}

# Check frontend health
curl http://localhost:3000/api/health

# Expected: {"status":"healthy","timestamp":"2026-02-04T..."}
```

### Test Chatbot

1. Open http://localhost:3000 in browser
2. Sign up or log in
3. Send a message: "Create a task to buy groceries"
4. Verify task is created
5. Send: "List my tasks"
6. Verify task appears in list

### Check Logs

```bash
# Backend logs
kubectl logs -l app.kubernetes.io/component=backend --tail=50

# Frontend logs
kubectl logs -l app.kubernetes.io/component=frontend --tail=50

# Follow logs in real-time
kubectl logs -l app.kubernetes.io/component=backend -f
```

## Common Operations

### Scale Deployments

```bash
# Scale frontend to 3 replicas
kubectl scale deployment todo-app-frontend --replicas=3

# Scale backend to 2 replicas
kubectl scale deployment todo-app-backend --replicas=2

# Verify scaling
kubectl get pods
```

### Update Application

```bash
# Rebuild images (in Minikube Docker environment)
eval $(minikube docker-env)
cd frontend && docker build -t todo-frontend:latest .
cd ../backend && docker build -t todo-backend:latest .

# Restart deployments to use new images
kubectl rollout restart deployment todo-app-frontend
kubectl rollout restart deployment todo-app-backend

# Watch rollout status
kubectl rollout status deployment todo-app-frontend
kubectl rollout status deployment todo-app-backend
```

### View Resources

```bash
# All resources
kubectl get all -l app.kubernetes.io/instance=todo-app

# Deployments
kubectl get deployments

# Services
kubectl get services

# Pods
kubectl get pods

# Secrets
kubectl get secrets
```

### Uninstall Application

```bash
# Uninstall Helm release
helm uninstall todo-app

# Verify removal
kubectl get all -l app.kubernetes.io/instance=todo-app
# Should return: No resources found
```

## Troubleshooting

### Pods Not Starting

**Check pod status**:
```bash
kubectl get pods
kubectl describe pod <pod-name>
```

**Common Issues**:
- **ImagePullBackOff**: Image not built in Minikube's Docker daemon
  - Solution: Run `eval $(minikube docker-env)` and rebuild images
- **CrashLoopBackOff**: Application error on startup
  - Solution: Check logs with `kubectl logs <pod-name>`
- **Pending**: Insufficient resources
  - Solution: Increase Minikube resources or reduce pod resource requests

### Health Check Failures

**Check health endpoints**:
```bash
# From within cluster
kubectl run -it --rm debug --image=curlimages/curl --restart=Never -- \
  curl http://todo-app-backend:8000/health
```

**Common Issues**:
- **Connection refused**: Pod not ready yet (wait 30-60 seconds)
- **503 Service Unavailable**: Application error (check logs)
- **Timeout**: Health check taking too long (check probe configuration)

### Database Connection Failures

**Check backend logs**:
```bash
kubectl logs -l app.kubernetes.io/component=backend | grep -i database
```

**Common Issues**:
- **Connection refused**: Database URL incorrect
  - Solution: Verify DATABASE_URL in secret
- **SSL required**: Missing `?sslmode=require` in connection string
  - Solution: Add SSL mode to DATABASE_URL
- **Authentication failed**: Wrong credentials
  - Solution: Verify username/password in DATABASE_URL

### Service Discovery Issues

**Test DNS resolution**:
```bash
kubectl run -it --rm debug --image=busybox --restart=Never -- \
  nslookup todo-app-backend
```

**Expected Output**:
```
Server:    10.96.0.10
Address 1: 10.96.0.10 kube-dns.kube-system.svc.cluster.local

Name:      todo-app-backend
Address 1: 10.100.200.50 todo-app-backend.default.svc.cluster.local
```

### Minikube Issues

**Restart Minikube**:
```bash
minikube stop
minikube start --cpus=4 --memory=8192
```

**Reset Minikube** (nuclear option):
```bash
minikube delete
minikube start --cpus=4 --memory=8192
# Rebuild images and redeploy
```

## AI-Assisted Operations

### Gordon (Docker AI)

```bash
# Optimize Dockerfiles
gordon optimize frontend/Dockerfile
gordon optimize backend/Dockerfile

# Lint for best practices
gordon lint frontend/Dockerfile
gordon lint backend/Dockerfile
```

### kubectl-ai

```bash
# Diagnose pod issues
kubectl-ai diagnose pod todo-app-backend-xyz

# Analyze logs
kubectl-ai logs todo-app-backend-xyz --analyze

# Get resource recommendations
kubectl-ai recommend resources for todo-app-backend
```

### kagent

```bash
# Check cluster health
kagent health check

# Diagnose pod
kagent diagnose pod todo-app-backend-xyz

# Analyze performance
kagent analyze performance
```

## Next Steps

1. **Test Scaling**: Scale replicas and verify load balancing
2. **Test Recovery**: Delete pods and verify automatic restart
3. **Test Updates**: Update code, rebuild images, and redeploy
4. **Monitor Logs**: Use `kubectl logs -f` to watch real-time logs
5. **Optimize Resources**: Adjust resource limits based on actual usage

## Quick Reference

### Essential Commands

```bash
# Start Minikube
minikube start --cpus=4 --memory=8192

# Set Docker environment
eval $(minikube docker-env)

# Build images
docker build -t todo-frontend:latest ./frontend
docker build -t todo-backend:latest ./backend

# Deploy
helm install todo-app ./charts/todo-app --set secrets.*=...

# Access
kubectl port-forward svc/todo-app-frontend 3000:3000

# Check status
kubectl get pods
kubectl logs -l app.kubernetes.io/component=backend

# Scale
kubectl scale deployment todo-app-frontend --replicas=3

# Uninstall
helm uninstall todo-app

# Stop Minikube
minikube stop
```

## Support

- **Helm Issues**: `helm status todo-app`, `helm history todo-app`
- **Kubernetes Issues**: `kubectl describe pod <pod-name>`, `kubectl get events`
- **Application Issues**: `kubectl logs <pod-name>`, check health endpoints
- **Minikube Issues**: `minikube logs`, `minikube status`
