# GitHub Secrets Configuration

This document lists all required GitHub Secrets for the CI/CD pipeline.

## Overview

The CI/CD pipeline requires secrets for:
- Docker Hub authentication
- Oracle Cloud Infrastructure Registry (OCIR) authentication
- Kubernetes cluster access (staging and production)
- Application secrets (database, JWT, API keys)

## Required Secrets

### Container Registry Secrets

#### Docker Hub
- **DOCKER_USERNAME**: Your Docker Hub username
- **DOCKER_PASSWORD**: Your Docker Hub password or access token

**Setup:**
```bash
# Generate Docker Hub access token at: https://hub.docker.com/settings/security
# Add to GitHub: Settings > Secrets and variables > Actions > New repository secret
```

#### Oracle Cloud Infrastructure Registry (OCIR)
- **OCIR_REGION**: OCI region (e.g., `us-ashburn-1`, `us-phoenix-1`)
- **OCIR_TENANCY**: OCI tenancy namespace
- **OCIR_REPO**: Repository name in OCIR (e.g., `todo-app`)
- **OCIR_USERNAME**: OCIR username format: `<tenancy-namespace>/<oci-username>`
- **OCIR_AUTH_TOKEN**: OCI auth token

**Setup:**
```bash
# 1. Get tenancy namespace
oci iam tenancy get --tenancy-id <tenancy-ocid> | jq -r '.data."object-storage-namespace"'

# 2. Generate auth token
# OCI Console > User Settings > Auth Tokens > Generate Token

# 3. OCIR username format
# <tenancy-namespace>/<oci-username>
# Example: mytenancy/john.doe@example.com

# 4. Add to GitHub Secrets
```

### Kubernetes Cluster Access

#### Staging Cluster
- **KUBECONFIG_STAGING**: Base64-encoded kubeconfig for staging cluster

**Setup:**
```bash
# 1. Get kubeconfig for staging cluster
kubectl config view --minify --flatten > staging-kubeconfig.yaml

# 2. Base64 encode
cat staging-kubeconfig.yaml | base64 -w 0 > staging-kubeconfig-base64.txt

# 3. Copy content and add to GitHub Secrets as KUBECONFIG_STAGING
cat staging-kubeconfig-base64.txt

# 4. Clean up
rm staging-kubeconfig.yaml staging-kubeconfig-base64.txt
```

#### Production Cluster
- **KUBECONFIG_PRODUCTION**: Base64-encoded kubeconfig for production cluster

**Setup:**
```bash
# 1. Get kubeconfig for production cluster
oci ce cluster create-kubeconfig \
  --cluster-id <cluster-ocid> \
  --file production-kubeconfig.yaml \
  --region us-ashburn-1 \
  --token-version 2.0.0

# 2. Base64 encode
cat production-kubeconfig.yaml | base64 -w 0 > production-kubeconfig-base64.txt

# 3. Copy content and add to GitHub Secrets as KUBECONFIG_PRODUCTION
cat production-kubeconfig-base64.txt

# 4. Clean up
rm production-kubeconfig.yaml production-kubeconfig-base64.txt
```

### Application Secrets

#### Staging Environment
- **DATABASE_URL**: PostgreSQL connection string for staging
- **JWT_SECRET**: JWT signing secret for staging
- **GROQ_API_KEY**: Groq API key for AI chatbot
- **BETTER_AUTH_SECRET**: Better Auth secret for staging

**Format:**
```bash
DATABASE_URL=postgresql://user:password@host:5432/dbname
JWT_SECRET=your-random-secret-key-min-32-chars
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxx
BETTER_AUTH_SECRET=your-better-auth-secret-key
```

#### Production Environment
- **DATABASE_URL_PROD**: PostgreSQL connection string for production
- **JWT_SECRET_PROD**: JWT signing secret for production
- **BETTER_AUTH_SECRET_PROD**: Better Auth secret for production

**Note:** Use the same GROQ_API_KEY for both environments.

**Setup:**
```bash
# Generate secure random secrets
openssl rand -base64 32

# Add to GitHub Secrets
```

## GitHub Environments

The pipeline uses GitHub Environments for deployment protection.

### Create Environments

1. Go to: `Settings > Environments`
2. Create the following environments:

#### staging
- **Protection rules**: None (auto-deploy)
- **Environment secrets**: None (uses repository secrets)

#### production-approval
- **Protection rules**:
  - Required reviewers: Add team members who can approve production deployments
  - Wait timer: 0 minutes
- **Environment secrets**: None

#### production
- **Protection rules**:
  - Required reviewers: Add team members
  - Wait timer: 0 minutes
- **Environment secrets**: None (uses repository secrets)
- **Deployment branches**: Only `main` and tags matching `v*.*.*`

#### staging-rollback
- **Protection rules**: Required reviewers (for rollback approval)

#### production-rollback
- **Protection rules**: Required reviewers (for rollback approval)

## Adding Secrets to GitHub

### Via GitHub UI

1. Navigate to your repository
2. Go to `Settings > Secrets and variables > Actions`
3. Click `New repository secret`
4. Enter secret name and value
5. Click `Add secret`

### Via GitHub CLI

```bash
# Install GitHub CLI
brew install gh  # macOS
# or download from https://cli.github.com/

# Authenticate
gh auth login

# Add secrets
gh secret set DOCKER_USERNAME --body "your-username"
gh secret set DOCKER_PASSWORD --body "your-password"
gh secret set OCIR_REGION --body "us-ashburn-1"
gh secret set OCIR_TENANCY --body "your-tenancy"
gh secret set OCIR_REPO --body "todo-app"
gh secret set OCIR_USERNAME --body "tenancy/username"
gh secret set OCIR_AUTH_TOKEN --body "your-auth-token"

# Add kubeconfig secrets (from base64 files)
gh secret set KUBECONFIG_STAGING < staging-kubeconfig-base64.txt
gh secret set KUBECONFIG_PRODUCTION < production-kubeconfig-base64.txt

# Add application secrets
gh secret set DATABASE_URL --body "postgresql://..."
gh secret set JWT_SECRET --body "$(openssl rand -base64 32)"
gh secret set GROQ_API_KEY --body "gsk_..."
gh secret set BETTER_AUTH_SECRET --body "$(openssl rand -base64 32)"

# Production secrets
gh secret set DATABASE_URL_PROD --body "postgresql://..."
gh secret set JWT_SECRET_PROD --body "$(openssl rand -base64 32)"
gh secret set BETTER_AUTH_SECRET_PROD --body "$(openssl rand -base64 32)"
```

## Verifying Secrets

After adding all secrets, verify they are configured:

```bash
# List all secrets
gh secret list

# Expected output:
# BETTER_AUTH_SECRET          Updated 2026-02-13
# BETTER_AUTH_SECRET_PROD     Updated 2026-02-13
# DATABASE_URL                Updated 2026-02-13
# DATABASE_URL_PROD           Updated 2026-02-13
# DOCKER_PASSWORD             Updated 2026-02-13
# DOCKER_USERNAME             Updated 2026-02-13
# GROQ_API_KEY                Updated 2026-02-13
# JWT_SECRET                  Updated 2026-02-13
# JWT_SECRET_PROD             Updated 2026-02-13
# KUBECONFIG_PRODUCTION       Updated 2026-02-13
# KUBECONFIG_STAGING          Updated 2026-02-13
# OCIR_AUTH_TOKEN             Updated 2026-02-13
# OCIR_REGION                 Updated 2026-02-13
# OCIR_REPO                   Updated 2026-02-13
# OCIR_TENANCY                Updated 2026-02-13
# OCIR_USERNAME               Updated 2026-02-13
```

## Security Best Practices

1. **Rotate secrets regularly**: Change secrets every 90 days
2. **Use least privilege**: Grant minimal permissions to service accounts
3. **Audit access**: Review who has access to secrets
4. **Never commit secrets**: Use `.gitignore` to exclude `.env` files
5. **Use environment-specific secrets**: Different secrets for staging and production
6. **Monitor usage**: Check GitHub Actions logs for unauthorized access attempts

## Troubleshooting

### Docker Hub Authentication Failed
```bash
# Verify credentials
docker login -u $DOCKER_USERNAME -p $DOCKER_PASSWORD

# Check if token has expired
# Generate new token at: https://hub.docker.com/settings/security
```

### OCIR Authentication Failed
```bash
# Verify OCIR credentials
docker login <region>.ocir.io -u <tenancy>/<username> -p <auth-token>

# Check auth token is valid
# Generate new token in OCI Console > User Settings > Auth Tokens
```

### Kubectl Authentication Failed
```bash
# Verify kubeconfig is valid
echo $KUBECONFIG_STAGING | base64 -d > /tmp/kubeconfig
export KUBECONFIG=/tmp/kubeconfig
kubectl cluster-info

# If expired, regenerate kubeconfig
oci ce cluster create-kubeconfig --cluster-id <cluster-ocid> --file kubeconfig.yaml
```

### Secret Not Found Error
```bash
# Verify secret exists
gh secret list | grep SECRET_NAME

# If missing, add it
gh secret set SECRET_NAME --body "value"
```

## Next Steps

After configuring all secrets:

1. Test the pipeline by pushing to main branch
2. Monitor the GitHub Actions workflow
3. Verify images are built and pushed
4. Verify staging deployment succeeds
5. Test production deployment with approval gate

## References

- [GitHub Actions Secrets Documentation](https://docs.github.com/en/actions/security-guides/encrypted-secrets)
- [Docker Hub Access Tokens](https://docs.docker.com/docker-hub/access-tokens/)
- [OCI Auth Tokens](https://docs.oracle.com/en-us/iaas/Content/Registry/Tasks/registrygettingauthtoken.htm)
- [Kubernetes Authentication](https://kubernetes.io/docs/reference/access-authn-authz/authentication/)
