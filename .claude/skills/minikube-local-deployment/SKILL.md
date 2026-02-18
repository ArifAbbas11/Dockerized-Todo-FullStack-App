```yaml
---
name: minikube-local-deployment
description: Deploy full stack locally using Minikube including services, Dapr, and Kafka/Redpanda.
---

# Minikube Deployment Skill

## Instructions

1. Build Docker images
2. Apply Kubernetes manifests
3. Install Dapr
4. Deploy Kafka/Redpanda locally

## Steps
- minikube start
- dapr init -k
- kubectl apply -f k8s/
- verify pods healthy

## Must Deploy
- frontend
- backend
- notification service
- dapr sidecars
- kafka/redpanda

## Best Practices
- Use Helm charts
- Use namespaces
- Health checks required
