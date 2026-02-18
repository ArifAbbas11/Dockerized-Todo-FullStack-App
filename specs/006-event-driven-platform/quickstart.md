# Quickstart: Cloud-Native Event-Driven Todo Chatbot Platform

**Feature**: 006-event-driven-platform
**Date**: 2026-02-12
**Purpose**: Quick deployment guide for local (Minikube) and cloud (OKE) environments

## Prerequisites

### Required Tools

- **Docker Desktop**: Latest stable version
- **Minikube**: v1.32+ (for local Kubernetes)
- **kubectl**: v1.25+ (Kubernetes CLI)
- **Helm**: v3.x (Kubernetes package manager)
- **Dapr CLI**: v1.12+ (for local Dapr development)
- **Git**: For cloning repository

### Optional Tools

- **k9s**: Terminal UI for Kubernetes (recommended for monitoring)
- **kubectx/kubens**: Context and namespace switching
- **stern**: Multi-pod log tailing

### Installation Commands

```bash
# macOS (via Homebrew)
brew install docker minikube kubectl helm dapr/tap/dapr-cli k9s

# Linux
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
curl -fsSL https://raw.githubusercontent.com/dapr/cli/master/install/install.sh | /bin/bash

# Windows (via Chocolatey)
choco install docker-desktop minikube kubernetes-cli kubernetes-helm dapr-cli
```

## Local Deployment (Minikube)

### Step 1: Start Minikube

```bash
# Start Minikube with sufficient resources
minikube start --cpus=4 --memory=8192 --disk-size=20g --driver=docker

# Enable required addons
minikube addons enable ingress
minikube addons enable metrics-server

# Verify cluster is running
kubectl cluster-info
kubectl get nodes
```

### Step 2: Initialize Dapr

```bash
# Initialize Dapr in Kubernetes mode
dapr init --kubernetes --wait

# Verify Dapr installation
dapr status -k

# Expected output:
#   NAME                   NAMESPACE    HEALTHY  STATUS   REPLICAS  VERSION  AGE  CREATED
#   dapr-sidecar-injector  dapr-system  True     Running  1         1.12.0   30s  2026-02-12 10:00.00
#   dapr-sentry            dapr-system  True     Running  1         1.12.0   30s  2026-02-12 10:00.00
#   dapr-operator          dapr-system  True     Running  1         1.12.0   30s  2026-02-12 10:00.00
#   dapr-placement         dapr-system  True     Running  1         1.12.0   30s  2026-02-12 10:00.00
```

### Step 3: Configure Environment

```bash
# Clone repository
git clone <repository-url>
cd Phase-V

# Copy environment template
cp .env.example .env

# Edit .env with your values
# Required: DATABASE_URL, JWT_SECRET, GROQ_API_KEY, BETTER_AUTH_SECRET
nano .env

# Create Kubernetes secret from .env
kubectl create secret generic todo-app-secrets --from-env-file=.env
```

### Step 4: Deploy Application

```bash
# Build Docker images (Minikube uses local Docker daemon)
eval $(minikube docker-env)
docker-compose build

# Install Helm chart with dev values
helm install todo-app ./charts/todo-app -f ./charts/todo-app/values-dev.yaml

# Wait for pods to be ready (may take 2-3 minutes)
kubectl wait --for=condition=ready pod -l app=todo-app --timeout=300s

# Check pod status
kubectl get pods
```

### Step 5: Access Application

```bash
# Get Minikube IP
minikube ip

# Add to /etc/hosts (or C:\Windows\System32\drivers\etc\hosts on Windows)
echo "$(minikube ip) todo-app.local" | sudo tee -a /etc/hosts

# Access application
open http://todo-app.local

# Or use port-forward
kubectl port-forward svc/todo-app-frontend 3000:3000
open http://localhost:3000
```

### Step 6: Verify Deployment

```bash
# Check all pods are running
kubectl get pods

# Expected output:
#   NAME                                    READY   STATUS    RESTARTS   AGE
#   todo-app-chat-api-xxx                   2/2     Running   0          2m
#   todo-app-task-service-xxx               2/2     Running   0          2m
#   todo-app-recurring-service-xxx          2/2     Running   0          2m
#   todo-app-notification-service-xxx       2/2     Running   0          2m
#   todo-app-audit-service-xxx              2/2     Running   0          2m
#   todo-app-websocket-service-xxx          2/2     Running   0          2m
#   todo-app-frontend-xxx                   2/2     Running   0          2m
#   todo-app-redpanda-xxx                   1/1     Running   0          2m
#   todo-app-redis-xxx                      1/1     Running   0          2m

# Check services
kubectl get svc

# Check Dapr components
kubectl get components

# View logs
kubectl logs -l app=todo-app-task-service -c task-service -f

# Test event flow
kubectl logs -l app=todo-app-audit-service -c audit-service -f
# (Create a task in UI and watch events appear in audit logs)
```

## Cloud Deployment (Oracle Kubernetes Engine)

### Step 1: Provision OKE Cluster

```bash
# Using Oracle Cloud Console:
# 1. Navigate to Developer Services > Kubernetes Clusters (OKE)
# 2. Click "Create Cluster"
# 3. Choose "Quick Create" workflow
# 4. Configure:
#    - Name: todo-app-cluster
#    - Kubernetes Version: Latest stable
#    - Node Pool: 3 nodes, VM.Standard.E4.Flex (2 OCPUs, 8GB RAM each)
#    - Visibility: Public
# 5. Click "Create Cluster" and wait ~10 minutes

# Or using OCI CLI:
oci ce cluster create \
  --compartment-id <compartment-ocid> \
  --name todo-app-cluster \
  --kubernetes-version v1.28.2 \
  --vcn-id <vcn-ocid> \
  --service-lb-subnet-ids '["<subnet-ocid>"]'
```

### Step 2: Configure kubectl for OKE

```bash
# Get kubeconfig from OCI Console or CLI
oci ce cluster create-kubeconfig \
  --cluster-id <cluster-ocid> \
  --file $HOME/.kube/config \
  --region us-ashburn-1 \
  --token-version 2.0.0

# Verify connection
kubectl cluster-info
kubectl get nodes
```

### Step 3: Initialize Dapr on OKE

```bash
# Initialize Dapr in Kubernetes mode
dapr init --kubernetes --wait

# Verify Dapr installation
dapr status -k
```

### Step 4: Configure Container Registry (OCIR)

```bash
# Login to OCIR
docker login <region>.ocir.io
# Username: <tenancy-namespace>/<oci-username>
# Password: <auth-token>

# Build and push images
docker-compose build
docker tag phase-lv-backend:latest <region>.ocir.io/<tenancy>/<repo>/todo-chat-api:1.0.0
docker push <region>.ocir.io/<tenancy>/<repo>/todo-chat-api:1.0.0
# (Repeat for all services)

# Or use CI/CD pipeline (recommended)
```

### Step 5: Create Secrets

```bash
# Create secret from .env
kubectl create secret generic todo-app-secrets --from-env-file=.env

# For Oracle Streaming (Kafka), create additional secret
kubectl create secret generic kafka-secrets \
  --from-literal=oidcTokenEndpoint=<token-endpoint> \
  --from-literal=oidcClientID=<client-id> \
  --from-literal=oidcClientSecret=<client-secret>
```

### Step 6: Deploy Application

```bash
# Install Helm chart with production values
helm install todo-app ./charts/todo-app -f ./charts/todo-app/values-prod.yaml

# Wait for pods to be ready
kubectl wait --for=condition=ready pod -l app=todo-app --timeout=600s

# Check pod status
kubectl get pods
```

### Step 7: Configure Ingress and TLS

```bash
# Get LoadBalancer IP
kubectl get svc todo-app-frontend

# Configure DNS (A record)
# Point your domain (e.g., todo.example.com) to LoadBalancer IP

# Install cert-manager for TLS (optional)
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.0/cert-manager.yaml

# Create ClusterIssuer for Let's Encrypt
kubectl apply -f - <<EOF
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-prod
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: your-email@example.com
    privateKeySecretRef:
      name: letsencrypt-prod
    solvers:
    - http01:
        ingress:
          class: nginx
EOF

# Update Ingress to use TLS
# (Edit values-prod.yaml and helm upgrade)
```

### Step 8: Verify Deployment

```bash
# Check all pods are running
kubectl get pods

# Check HPA (Horizontal Pod Autoscaler)
kubectl get hpa

# Access application
open https://todo.example.com

# Monitor with k9s
k9s
```

## Common Operations

### Scaling Services

```bash
# Manual scaling
kubectl scale deployment todo-app-task-service --replicas=3

# Check HPA status
kubectl get hpa

# Describe HPA
kubectl describe hpa todo-app-task-service-hpa
```

### Viewing Logs

```bash
# Single pod logs
kubectl logs <pod-name> -c <container-name> -f

# All pods for a service
kubectl logs -l app=todo-app-task-service -c task-service -f

# Using stern (multi-pod tailing)
stern todo-app-task-service

# Dapr sidecar logs
kubectl logs <pod-name> -c daprd -f
```

### Debugging

```bash
# Exec into pod
kubectl exec -it <pod-name> -c <container-name> -- /bin/bash

# Check Dapr components
kubectl get components

# Check Dapr configuration
kubectl get configuration

# Port-forward to service
kubectl port-forward svc/todo-app-task-service 8000:8000

# Check events
kubectl get events --sort-by='.lastTimestamp'

# Describe pod
kubectl describe pod <pod-name>
```

### Updating Deployment

```bash
# Update Helm chart
helm upgrade todo-app ./charts/todo-app -f ./charts/todo-app/values-prod.yaml

# Rollback if needed
helm rollback todo-app

# Check rollout status
kubectl rollout status deployment/todo-app-task-service

# Restart deployment
kubectl rollout restart deployment/todo-app-task-service
```

### Cleanup

```bash
# Uninstall Helm chart
helm uninstall todo-app

# Delete secrets
kubectl delete secret todo-app-secrets kafka-secrets

# Delete Dapr
dapr uninstall --kubernetes

# Stop Minikube (local only)
minikube stop
minikube delete
```

## Troubleshooting

### Pods Not Starting

```bash
# Check pod status
kubectl get pods

# Describe pod to see events
kubectl describe pod <pod-name>

# Check logs
kubectl logs <pod-name> -c <container-name>

# Common issues:
# - Image pull errors: Check image name and registry credentials
# - CrashLoopBackOff: Check application logs for errors
# - Pending: Check resource limits and node capacity
```

### Dapr Issues

```bash
# Check Dapr status
dapr status -k

# Check Dapr components
kubectl get components

# Check Dapr sidecar logs
kubectl logs <pod-name> -c daprd

# Common issues:
# - Component not found: Check component YAML is applied
# - Connection refused: Check Dapr sidecar is running
# - Authentication errors: Check secrets configuration
```

### Event Flow Issues

```bash
# Check Kafka/Redpanda is running
kubectl get pods -l app=redpanda

# Check Dapr Pub/Sub component
kubectl get component pubsub-kafka -o yaml

# Test event publishing
kubectl exec -it <pod-name> -c <container-name> -- curl -X POST http://localhost:3500/v1.0/publish/pubsub-kafka/task-events -d '{"test": "event"}'

# Check consumer logs
kubectl logs -l app=todo-app-audit-service -c audit-service -f
```

## Next Steps

1. Run `/sp.tasks` to generate implementation tasks
2. Implement Phase A: Service Foundation
3. Implement Phase B: Event-Driven Architecture
4. Implement Phase C: Dapr Integration
5. Test local deployment
6. Implement Phase D-H: Cloud, CI/CD, Observability, Hardening
