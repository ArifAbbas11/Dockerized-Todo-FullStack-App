# Backend Dockerfile Specification

**Service**: FastAPI Backend
**Base Image**: python:3.11-slim
**Build Strategy**: Multi-stage (2 stages)
**Target Size**: < 200MB

## Dockerfile Structure

### Stage 1: Builder

**Purpose**: Install dependencies with build tools

```dockerfile
FROM python:3.11-slim AS builder
WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies to user directory
RUN pip install --user --no-cache-dir -r requirements.txt
```

**Key Points**:
- Install gcc and libpq-dev for compiling psycopg2
- Use `--user` flag to install in /root/.local (easier to copy)
- Use `--no-cache-dir` to reduce image size
- Clean up apt lists to reduce layer size

### Stage 2: Runner (Production)

**Purpose**: Minimal production runtime

```dockerfile
FROM python:3.11-slim
WORKDIR /app

# Install runtime dependencies only
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Copy Python packages from builder
COPY --from=builder /root/.local /root/.local

# Copy application source
COPY . .

# Add local bin to PATH
ENV PATH=/root/.local/bin:$PATH

# Create non-root user
RUN useradd -m -u 1001 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# Start application
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Key Points**:
- Only install runtime dependencies (libpq5, not libpq-dev)
- Copy installed packages from builder stage
- Use non-root user for security
- Include HEALTHCHECK instruction (Docker-level health check)
- Expose port 8000 (FastAPI default)

## Required Configuration

### requirements.txt

Ensure all dependencies are listed:

```txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
sqlmodel==0.0.14
psycopg2-binary==2.9.9
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
groq==0.4.0
python-multipart==0.0.6
pydantic==2.5.3
pydantic-settings==2.1.0
```

**Note**: Use `psycopg2-binary` for easier installation (no compilation required)

### .dockerignore

```
__pycache__
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.venv/
pip-log.txt
pip-delete-this-directory.txt
.tox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
*.log
.git
.gitignore
.mypy_cache
.pytest_cache
.hypothesis
.env
.env.local
*.db
*.sqlite
.DS_Store
```

**Purpose**: Exclude unnecessary files from build context

## Environment Variables

### Runtime Variables (from Kubernetes Secrets)

- `DATABASE_URL`: PostgreSQL connection string
- `JWT_SECRET`: Secret for JWT token signing
- `GROQ_API_KEY`: Groq API key for LLM
- `CORS_ORIGINS`: Allowed CORS origins (comma-separated)

### Optional Variables

- `LOG_LEVEL`: Logging level (default: INFO)
- `ENVIRONMENT`: Environment name (default: production)

## Health Check Endpoint

### Implementation

Already exists in `src/api/health.py` or `src/main.py`:

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
async def health_check():
    """Health check endpoint for Kubernetes probes"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }
```

**Endpoint**: `/health`
**Response**: 200 OK with JSON body
**Purpose**: Kubernetes liveness and readiness probes + Docker HEALTHCHECK

### Enhanced Health Check (Optional)

```python
@app.get("/health")
async def health_check(db: Session = Depends(get_session)):
    """Health check with database connectivity test"""
    try:
        # Test database connection
        db.exec(text("SELECT 1"))
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "database": "disconnected",
                "error": str(e)
            }
        )
```

**Note**: Database check adds latency. Use simple version for probes, enhanced for monitoring.

## Build Commands

### Local Build (for testing)

```bash
cd backend
docker build -t todo-backend:latest .
```

### Minikube Build (for deployment)

```bash
# Set Docker environment to Minikube
eval $(minikube docker-env)

# Build in Minikube's Docker daemon
cd backend
docker build -t todo-backend:latest .
```

### Test Container Locally

```bash
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://user:pass@host/db" \
  -e JWT_SECRET="your-secret" \
  -e GROQ_API_KEY="your-key" \
  -e CORS_ORIGINS="http://localhost:3000" \
  todo-backend:latest
```

## Database Migrations

### Automatic Migration on Startup

Add to `src/main.py`:

```python
from alembic import command
from alembic.config import Config

@app.on_event("startup")
async def run_migrations():
    """Run database migrations on startup"""
    try:
        alembic_cfg = Config("alembic.ini")
        command.upgrade(alembic_cfg, "head")
        logger.info("Database migrations completed successfully")
    except Exception as e:
        logger.error(f"Migration failed: {e}")
        # Don't fail startup - allow manual intervention
```

**Alternative**: Run migrations as init container in Kubernetes (more robust)

## Optimization Strategies

### Image Size Reduction

- **Multi-stage builds**: Exclude build tools (gcc, make) from final image (saves ~150MB)
- **Slim base**: python:3.11-slim vs python:3.11 (saves ~700MB)
- **psycopg2-binary**: Pre-compiled binary vs source compilation (saves build time)
- **Expected size**: 180-200MB (vs 1GB+ for single-stage build)

### Build Speed Optimization

- **Layer caching**: Copy requirements.txt before source code
- **pip --user**: Install to user directory (easier to copy between stages)
- **--no-cache-dir**: Don't cache pip downloads (smaller layers)

### Security Hardening

- **Non-root user**: Run as appuser (UID 1001)
- **Minimal base**: Slim image has fewer vulnerabilities
- **No secrets**: Environment variables only, no hardcoded credentials
- **Runtime dependencies only**: No build tools in final image

## Troubleshooting

### Build Failures

**Issue**: `psycopg2` compilation fails
**Solution**: Use `psycopg2-binary` instead of `psycopg2`

**Issue**: `gcc: command not found`
**Solution**: Install gcc in builder stage (already included in spec)

### Runtime Failures

**Issue**: Container exits with "ModuleNotFoundError"
**Solution**: Ensure all dependencies in requirements.txt

**Issue**: Database connection fails
**Solution**: Check DATABASE_URL format and network connectivity

**Issue**: Health check fails
**Solution**: Verify `/health` endpoint exists and returns 200

### Performance Issues

**Issue**: Slow startup time
**Solution**: Check database migrations (may take time on first run)

**Issue**: High memory usage
**Solution**: Adjust resource limits in Kubernetes Deployment

## Gordon Integration

### Generate Dockerfile

```bash
gordon generate dockerfile for fastapi app
```

### Optimize Existing Dockerfile

```bash
gordon optimize backend/Dockerfile
```

### Lint for Best Practices

```bash
gordon lint backend/Dockerfile
```

**Expected Suggestions**:
- Use specific version tags (not `latest`)
- Minimize layers (combine RUN commands)
- Use .dockerignore
- Add HEALTHCHECK instruction (already included)

## Validation Checklist

- [ ] Dockerfile builds successfully
- [ ] Image size < 200MB
- [ ] Container starts in < 30 seconds
- [ ] Health endpoint returns 200 OK
- [ ] Application accessible on port 8000
- [ ] Database connection works
- [ ] No hardcoded secrets in image
- [ ] Non-root user configured
- [ ] .dockerignore excludes unnecessary files
- [ ] HEALTHCHECK instruction included

## Comparison: psycopg2 vs psycopg2-binary

| Aspect | psycopg2 | psycopg2-binary |
|--------|----------|-----------------|
| Installation | Requires compilation | Pre-compiled binary |
| Build time | Slower (needs gcc) | Faster (no compilation) |
| Image size | Smaller (no binary) | Slightly larger |
| Compatibility | Better for production | Good for development/Docker |
| Recommendation | Production (bare metal) | Docker containers |

**Decision**: Use `psycopg2-binary` for Docker deployment (faster builds, simpler Dockerfile)

## Next Steps

1. Implement Dockerfile in `backend/Dockerfile`
2. Create `.dockerignore` file
3. Verify health check endpoint exists
4. Add migration logic to startup (optional)
5. Build and test locally
6. Build in Minikube for Kubernetes deployment
