# Infrastructure Specifications: Kubernetes Resources

**Feature**: Cloud-Native Deployment on Local Kubernetes
**Date**: 2026-02-04
**Purpose**: Define Kubernetes resource specifications for Deployments, Services, Secrets, and ConfigMaps

## Overview

This document specifies the Kubernetes resources required to deploy the Todo AI Chatbot application on Minikube. All resources are defined as Helm chart templates with configuration externalized in `values.yaml`.

## Frontend Deployment

### Resource Specification

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "todo-app.fullname" . }}-frontend
  labels:
    {{- include "todo-app.labels" . | nindent 4 }}
    app.kubernetes.io/component: frontend
spec:
  replicas: {{ .Values.frontend.replicaCount }}
  selector:
    matchLabels:
      {{- include "todo-app.selectorLabels" . | nindent 6 }}
      app.kubernetes.io/component: frontend
  template:
    metadata:
      labels:
        {{- include "todo-app.selectorLabels" . | nindent 8 }}
        app.kubernetes.io/component: frontend
    spec:
      containers:
      - name: frontend
        image: "{{ .Values.frontend.image.repository }}:{{ .Values.frontend.image.tag }}"
        imagePullPolicy: {{ .Values.frontend.image.pullPolicy }}
        ports:
        - name: http
          containerPort: 3000
          protocol: TCP
        env:
        - name: NEXT_PUBLIC_API_URL
          value: "http://{{ include "todo-app.fullname" . }}-backend:8000"
        - name: NODE_ENV
          value: "production"
        livenessProbe:
          httpGet:
            path: /api/health
            port: http
          initialDelaySeconds: 30
          periodSeconds: 10
          timeoutSeconds: 5
          failureThreshold: 3
        readinessProbe:
          httpGet:
            path: /api/health
            port: http
          initialDelaySeconds: 10
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 2
        resources:
          {{- toYaml .Values.frontend.resources | nindent 10 }}
```

### Configuration (values.yaml)

```yaml
frontend:
  replicaCount: 1
  image:
    repository: todo-frontend
    tag: latest
    pullPolicy: Never  # Local development
  resources:
    limits:
      cpu: 500m
      memory: 512Mi
    requests:
      cpu: 250m
      memory: 256Mi
```

### Key Design Decisions

- **Replicas**: Default 1, scalable via `kubectl scale` or values.yaml
- **Image**: Local build with `Never` pull policy for Minikube
- **Ports**: Container port 3000 (Next.js default)
- **Environment**: `NEXT_PUBLIC_API_URL` points to backend service via Kubernetes DNS
- **Health Probes**: Liveness (30s delay, 10s period) and Readiness (10s delay, 5s period)
- **Resources**: Conservative limits to run on standard development machines

## Backend Deployment

### Resource Specification

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "todo-app.fullname" . }}-backend
  labels:
    {{- include "todo-app.labels" . | nindent 4 }}
    app.kubernetes.io/component: backend
spec:
  replicas: {{ .Values.backend.replicaCount }}
  selector:
    matchLabels:
      {{- include "todo-app.selectorLabels" . | nindent 6 }}
      app.kubernetes.io/component: backend
  template:
    metadata:
      labels:
        {{- include "todo-app.selectorLabels" . | nindent 8 }}
        app.kubernetes.io/component: backend
    spec:
      containers:
      - name: backend
        image: "{{ .Values.backend.image.repository }}:{{ .Values.backend.image.tag }}"
        imagePullPolicy: {{ .Values.backend.image.pullPolicy }}
        ports:
        - name: http
          containerPort: 8000
          protocol: TCP
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: {{ include "todo-app.fullname" . }}-secrets
              key: database-url
        - name: JWT_SECRET
          valueFrom:
            secretKeyRef:
              name: {{ include "todo-app.fullname" . }}-secrets
              key: jwt-secret
        - name: GROQ_API_KEY
          valueFrom:
            secretKeyRef:
              name: {{ include "todo-app.fullname" . }}-secrets
              key: groq-api-key
        - name: CORS_ORIGINS
          value: "http://localhost:3000,http://{{ include "todo-app.fullname" . }}-frontend:3000"
        livenessProbe:
          httpGet:
            path: /health
            port: http
          initialDelaySeconds: 30
          periodSeconds: 10
          timeoutSeconds: 5
          failureThreshold: 3
        readinessProbe:
          httpGet:
            path: /health
            port: http
          initialDelaySeconds: 10
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 2
        resources:
          {{- toYaml .Values.backend.resources | nindent 10 }}
```

### Configuration (values.yaml)

```yaml
backend:
  replicaCount: 1
  image:
    repository: todo-backend
    tag: latest
    pullPolicy: Never  # Local development
  resources:
    limits:
      cpu: 1000m
      memory: 1Gi
    requests:
      cpu: 500m
      memory: 512Mi
```

### Key Design Decisions

- **Replicas**: Default 1, scalable for load testing
- **Image**: Local build with `Never` pull policy
- **Ports**: Container port 8000 (FastAPI default)
- **Secrets**: Database URL, JWT secret, Groq API key from Kubernetes Secrets
- **CORS**: Configured for both localhost and Kubernetes service DNS
- **Health Probes**: Same timing as frontend
- **Resources**: Higher limits for AI processing (Groq API calls)

## Frontend Service

### Resource Specification

```yaml
apiVersion: v1
kind: Service
metadata:
  name: {{ include "todo-app.fullname" . }}-frontend
  labels:
    {{- include "todo-app.labels" . | nindent 4 }}
    app.kubernetes.io/component: frontend
spec:
  type: {{ .Values.frontend.service.type }}
  ports:
  - port: {{ .Values.frontend.service.port }}
    targetPort: http
    protocol: TCP
    name: http
  selector:
    {{- include "todo-app.selectorLabels" . | nindent 4 }}
    app.kubernetes.io/component: frontend
```

### Configuration (values.yaml)

```yaml
frontend:
  service:
    type: ClusterIP
    port: 3000
```

### Key Design Decisions

- **Type**: ClusterIP for internal communication (use port-forward or minikube service for external access)
- **Port**: 3000 (matches container port)
- **Selector**: Matches frontend deployment labels

## Backend Service

### Resource Specification

```yaml
apiVersion: v1
kind: Service
metadata:
  name: {{ include "todo-app.fullname" . }}-backend
  labels:
    {{- include "todo-app.labels" . | nindent 4 }}
    app.kubernetes.io/component: backend
spec:
  type: {{ .Values.backend.service.type }}
  ports:
  - port: {{ .Values.backend.service.port }}
    targetPort: http
    protocol: TCP
    name: http
  selector:
    {{- include "todo-app.selectorLabels" . | nindent 4 }}
    app.kubernetes.io/component: backend
```

### Configuration (values.yaml)

```yaml
backend:
  service:
    type: ClusterIP
    port: 8000
```

### Key Design Decisions

- **Type**: ClusterIP for internal communication
- **Port**: 8000 (matches container port)
- **DNS**: Accessible at `todo-backend:8000` from frontend

## Secrets

### Resource Specification

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: {{ include "todo-app.fullname" . }}-secrets
  labels:
    {{- include "todo-app.labels" . | nindent 4 }}
type: Opaque
data:
  database-url: {{ .Values.secrets.databaseUrl | b64enc | quote }}
  jwt-secret: {{ .Values.secrets.jwtSecret | b64enc | quote }}
  groq-api-key: {{ .Values.secrets.groqApiKey | b64enc | quote }}
```

### Configuration (NOT in values.yaml - provided at install time)

```bash
# Create secrets via --set flags
helm install todo-app ./charts/todo-app \
  --set secrets.databaseUrl="postgresql://..." \
  --set secrets.jwtSecret="your-jwt-secret" \
  --set secrets.groqApiKey="your-groq-api-key"
```

### Key Design Decisions

- **Type**: Opaque (generic secret)
- **Encoding**: Base64 (automatic via b64enc)
- **Not in Git**: Secrets provided at deployment time, not in values.yaml
- **Keys**: database-url, jwt-secret, groq-api-key

## ConfigMap

### Resource Specification

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ include "todo-app.fullname" . }}-config
  labels:
    {{- include "todo-app.labels" . | nindent 4 }}
data:
  # Non-sensitive configuration
  LOG_LEVEL: {{ .Values.config.logLevel | quote }}
  ENVIRONMENT: {{ .Values.config.environment | quote }}
```

### Configuration (values.yaml)

```yaml
config:
  logLevel: "INFO"
  environment: "development"
```

### Key Design Decisions

- **Purpose**: Non-sensitive configuration only
- **Usage**: Can be mounted as files or environment variables
- **Optional**: Not required for Phase IV (all config via Secrets or env vars)

## Resource Limits and Requests

### Rationale

- **Requests**: Guaranteed resources (scheduler uses for placement)
- **Limits**: Maximum resources (container killed if exceeded)
- **Frontend**: Lower resources (static serving + client-side rendering)
- **Backend**: Higher resources (AI processing, database queries)

### Recommended Values

| Service | CPU Request | CPU Limit | Memory Request | Memory Limit |
|---------|-------------|-----------|----------------|--------------|
| Frontend | 250m | 500m | 256Mi | 512Mi |
| Backend | 500m | 1000m | 512Mi | 1Gi |

### Minikube Requirements

- **Minimum**: 2 CPUs, 4GB RAM
- **Recommended**: 4 CPUs, 8GB RAM
- **Command**: `minikube start --cpus=4 --memory=8192`

## Helm Template Helpers

### _helpers.tpl

```yaml
{{/*
Expand the name of the chart.
*/}}
{{- define "todo-app.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
*/}}
{{- define "todo-app.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
Create chart name and version as used by the chart label.
*/}}
{{- define "todo-app.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "todo-app.labels" -}}
helm.sh/chart: {{ include "todo-app.chart" . }}
{{ include "todo-app.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "todo-app.selectorLabels" -}}
app.kubernetes.io/name: {{ include "todo-app.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}
```

## Deployment Workflow

1. **Build Images**: `docker build` in Minikube's Docker daemon
2. **Create Secrets**: Provide via `--set` flags or separate `kubectl create secret`
3. **Install Chart**: `helm install todo-app ./charts/todo-app --set secrets.*=...`
4. **Verify Deployment**: `kubectl get pods`, `kubectl logs`, health checks
5. **Access Application**: `kubectl port-forward` or `minikube service`

## Scaling and Updates

### Horizontal Scaling

```bash
# Scale frontend
kubectl scale deployment todo-app-frontend --replicas=3

# Scale backend
kubectl scale deployment todo-app-backend --replicas=2
```

### Rolling Updates

```bash
# Update image tag in values.yaml, then:
helm upgrade todo-app ./charts/todo-app
```

### Rollback

```bash
# Rollback to previous release
helm rollback todo-app

# Rollback to specific revision
helm rollback todo-app 2
```

## Troubleshooting

### Pod Not Starting

```bash
# Check pod status
kubectl get pods

# Check pod events
kubectl describe pod <pod-name>

# Check logs
kubectl logs <pod-name>
```

### Health Check Failures

```bash
# Test health endpoint from within cluster
kubectl run -it --rm debug --image=curlimages/curl --restart=Never -- curl http://todo-backend:8000/health

# Check probe configuration
kubectl describe pod <pod-name> | grep -A 10 "Liveness\|Readiness"
```

### Service Discovery Issues

```bash
# Test DNS resolution
kubectl run -it --rm debug --image=busybox --restart=Never -- nslookup todo-backend

# Test service connectivity
kubectl run -it --rm debug --image=curlimages/curl --restart=Never -- curl http://todo-backend:8000/health
```

## Next Steps

1. Create Dockerfile specifications (contracts/dockerfile-*.md)
2. Create Helm chart structure specification (contracts/helm-chart-structure.md)
3. Create deployment quickstart guide (quickstart.md)
4. Implement Dockerfiles and Helm chart
5. Test deployment on Minikube
