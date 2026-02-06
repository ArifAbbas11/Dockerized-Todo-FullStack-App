# Helm Chart Structure Specification

**Chart Name**: todo-app
**Chart Version**: 0.1.0
**App Version**: 1.0.0
**Description**: Helm chart for Todo AI Chatbot application

## Directory Structure

```
charts/todo-app/
├── Chart.yaml                    # Chart metadata
├── values.yaml                   # Default configuration values
├── templates/                    # Kubernetes resource templates
│   ├── _helpers.tpl             # Template helper functions
│   ├── frontend-deployment.yaml # Frontend Deployment
│   ├── frontend-service.yaml    # Frontend Service
│   ├── backend-deployment.yaml  # Backend Deployment
│   ├── backend-service.yaml     # Backend Service
│   ├── secrets.yaml             # Secrets (database, JWT, API keys)
│   ├── configmap.yaml           # ConfigMap (optional)
│   └── NOTES.txt                # Post-install instructions
└── .helmignore                   # Files to exclude from packaging
```

## Chart.yaml

```yaml
apiVersion: v2
name: todo-app
description: A Helm chart for Todo AI Chatbot application with Next.js frontend and FastAPI backend
type: application
version: 0.1.0
appVersion: "1.0.0"
keywords:
  - todo
  - chatbot
  - ai
  - nextjs
  - fastapi
maintainers:
  - name: Todo Team
    email: team@example.com
```

**Key Fields**:
- `apiVersion: v2`: Helm 3 chart
- `type: application`: Application chart (not library)
- `version`: Chart version (semantic versioning)
- `appVersion`: Application version (Docker image tag)

## values.yaml

```yaml
# Global configuration
nameOverride: ""
fullnameOverride: ""

# Frontend configuration
frontend:
  replicaCount: 1

  image:
    repository: todo-frontend
    tag: latest
    pullPolicy: Never  # Use local images for Minikube

  service:
    type: ClusterIP
    port: 3000

  resources:
    limits:
      cpu: 500m
      memory: 512Mi
    requests:
      cpu: 250m
      memory: 256Mi

  env:
    # NEXT_PUBLIC_API_URL is set in deployment template
    # to use backend service DNS name

# Backend configuration
backend:
  replicaCount: 1

  image:
    repository: todo-backend
    tag: latest
    pullPolicy: Never  # Use local images for Minikube

  service:
    type: ClusterIP
    port: 8000

  resources:
    limits:
      cpu: 1000m
      memory: 1Gi
    requests:
      cpu: 500m
      memory: 512Mi

  env:
    corsOrigins: "http://localhost:3000"
    logLevel: "INFO"
    environment: "development"

# Secrets (NOT stored in values.yaml - provided at install time)
# Use --set flags or separate secret creation
secrets:
  # databaseUrl: ""      # Provided via --set
  # jwtSecret: ""        # Provided via --set
  # groqApiKey: ""       # Provided via --set

# ConfigMap (optional non-sensitive configuration)
config:
  logLevel: "INFO"
  environment: "development"
```

**Key Sections**:
- **Global**: Chart-wide settings
- **Frontend**: Frontend-specific configuration
- **Backend**: Backend-specific configuration
- **Secrets**: Placeholder (values provided at install time)
- **Config**: Non-sensitive configuration

## templates/_helpers.tpl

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

**Purpose**: Reusable template functions for consistent naming and labeling

## templates/NOTES.txt

```
Thank you for installing {{ .Chart.Name }}!

Your release is named {{ .Release.Name }}.

To access the application:

1. Check pod status:
   kubectl get pods -l "app.kubernetes.io/instance={{ .Release.Name }}"

2. Access frontend via port-forward:
   kubectl port-forward svc/{{ include "todo-app.fullname" . }}-frontend 3000:3000

3. Access backend via port-forward:
   kubectl port-forward svc/{{ include "todo-app.fullname" . }}-backend 8000:8000

4. Or use minikube service:
   minikube service {{ include "todo-app.fullname" . }}-frontend

To check logs:
   kubectl logs -l "app.kubernetes.io/instance={{ .Release.Name }},app.kubernetes.io/component=frontend"
   kubectl logs -l "app.kubernetes.io/instance={{ .Release.Name }},app.kubernetes.io/component=backend"

To scale deployments:
   kubectl scale deployment {{ include "todo-app.fullname" . }}-frontend --replicas=3
   kubectl scale deployment {{ include "todo-app.fullname" . }}-backend --replicas=2

To upgrade the release:
   helm upgrade {{ .Release.Name }} ./charts/todo-app

To uninstall:
   helm uninstall {{ .Release.Name }}
```

**Purpose**: Post-install instructions displayed after `helm install`

## .helmignore

```
# Patterns to ignore when building packages
.git/
.gitignore
.DS_Store
*.swp
*.bak
*.tmp
*.orig
*~
.project
.idea/
*.tmproj
.vscode/
```

**Purpose**: Exclude files from Helm package

## Installation Commands

### Basic Installation

```bash
helm install todo-app ./charts/todo-app \
  --set secrets.databaseUrl="postgresql://user:pass@host/db" \
  --set secrets.jwtSecret="your-jwt-secret" \
  --set secrets.groqApiKey="your-groq-api-key"
```

### Installation with Custom Values

```bash
# Create custom values file
cat > custom-values.yaml <<EOF
frontend:
  replicaCount: 2
  resources:
    limits:
      cpu: 1000m
      memory: 1Gi

backend:
  replicaCount: 2
EOF

# Install with custom values
helm install todo-app ./charts/todo-app \
  -f custom-values.yaml \
  --set secrets.databaseUrl="..." \
  --set secrets.jwtSecret="..." \
  --set secrets.groqApiKey="..."
```

### Dry Run (Validate Templates)

```bash
helm install todo-app ./charts/todo-app --dry-run --debug \
  --set secrets.databaseUrl="test" \
  --set secrets.jwtSecret="test" \
  --set secrets.groqApiKey="test"
```

## Upgrade and Rollback

### Upgrade Release

```bash
# Update values.yaml or custom-values.yaml, then:
helm upgrade todo-app ./charts/todo-app

# Or with new values:
helm upgrade todo-app ./charts/todo-app \
  --set frontend.replicaCount=3
```

### Rollback Release

```bash
# Rollback to previous version
helm rollback todo-app

# Rollback to specific revision
helm rollback todo-app 2

# List revisions
helm history todo-app
```

## Validation and Testing

### Lint Chart

```bash
helm lint ./charts/todo-app
```

**Checks**:
- Chart.yaml validity
- Template syntax
- values.yaml structure
- Required fields

### Template Rendering

```bash
helm template todo-app ./charts/todo-app \
  --set secrets.databaseUrl="test" \
  --set secrets.jwtSecret="test" \
  --set secrets.groqApiKey="test" \
  > rendered.yaml
```

**Purpose**: Preview rendered Kubernetes manifests before installation

### Install with Debug

```bash
helm install todo-app ./charts/todo-app --debug \
  --set secrets.databaseUrl="..." \
  --set secrets.jwtSecret="..." \
  --set secrets.groqApiKey="..."
```

**Output**: Shows rendered templates and installation progress

## Customization Points

### Replica Count

```yaml
# values.yaml or --set flag
frontend:
  replicaCount: 3
backend:
  replicaCount: 2
```

### Resource Limits

```yaml
frontend:
  resources:
    limits:
      cpu: 1000m
      memory: 1Gi
    requests:
      cpu: 500m
      memory: 512Mi
```

### Image Tags

```yaml
frontend:
  image:
    tag: v1.2.3
backend:
  image:
    tag: v1.2.3
```

### Service Type

```yaml
frontend:
  service:
    type: NodePort  # or LoadBalancer for cloud
```

## Best Practices

### Naming Conventions

- Use `{{ include "todo-app.fullname" . }}` for resource names
- Add component label: `app.kubernetes.io/component: frontend`
- Use consistent labels across all resources

### Template Organization

- One resource per file (frontend-deployment.yaml, backend-deployment.yaml)
- Use _helpers.tpl for reusable functions
- Keep templates DRY (Don't Repeat Yourself)

### Values Structure

- Group related values (frontend.*, backend.*)
- Use sensible defaults
- Document required vs optional values

### Security

- Never commit secrets to values.yaml
- Use Kubernetes Secrets for sensitive data
- Provide secrets via --set flags or separate creation

## Troubleshooting

### Template Errors

```bash
# Validate syntax
helm lint ./charts/todo-app

# Render templates
helm template todo-app ./charts/todo-app
```

### Installation Failures

```bash
# Check Helm release status
helm status todo-app

# Check Kubernetes resources
kubectl get all -l "app.kubernetes.io/instance=todo-app"

# Check events
kubectl get events --sort-by='.lastTimestamp'
```

### Upgrade Failures

```bash
# Check diff before upgrade
helm diff upgrade todo-app ./charts/todo-app

# Rollback if upgrade fails
helm rollback todo-app
```

## Next Steps

1. Create Chart.yaml with metadata
2. Create values.yaml with default configuration
3. Create template files (Deployments, Services, Secrets)
4. Create _helpers.tpl with template functions
5. Create NOTES.txt with post-install instructions
6. Test with `helm lint` and `helm template`
7. Install on Minikube and verify
