# Frontend Dockerfile Specification

**Service**: Next.js Frontend
**Base Image**: node:18-alpine
**Build Strategy**: Multi-stage (3 stages)
**Target Size**: < 150MB

## Dockerfile Structure

### Stage 1: Dependencies

**Purpose**: Install all dependencies (including devDependencies)

```dockerfile
FROM node:18-alpine AS deps
WORKDIR /app

# Install dependencies for native modules
RUN apk add --no-cache libc6-compat

# Copy package files
COPY package.json package-lock.json ./

# Install dependencies
RUN npm ci
```

**Key Points**:
- Use `npm ci` for reproducible builds (uses package-lock.json)
- Install libc6-compat for compatibility with some npm packages
- Only copy package files to leverage Docker layer caching

### Stage 2: Builder

**Purpose**: Build Next.js application

```dockerfile
FROM node:18-alpine AS builder
WORKDIR /app

# Copy dependencies from deps stage
COPY --from=deps /app/node_modules ./node_modules

# Copy application source
COPY . .

# Set environment for build
ENV NEXT_TELEMETRY_DISABLED 1

# Build application
RUN npm run build
```

**Key Points**:
- Copy node_modules from deps stage (avoid reinstalling)
- Disable Next.js telemetry for privacy
- Build creates `.next` directory with optimized production build

### Stage 3: Runner (Production)

**Purpose**: Minimal production runtime

```dockerfile
FROM node:18-alpine AS runner
WORKDIR /app

# Set production environment
ENV NODE_ENV production
ENV NEXT_TELEMETRY_DISABLED 1

# Create non-root user
RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs

# Copy necessary files from builder
COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

# Switch to non-root user
USER nextjs

# Expose port
EXPOSE 3000

# Set port environment variable
ENV PORT 3000

# Start application
CMD ["node", "server.js"]
```

**Key Points**:
- Use non-root user for security
- Copy only production artifacts (public, standalone, static)
- Standalone mode creates self-contained server.js
- Expose port 3000 (Next.js default)

## Required Configuration

### next.config.js

```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone', // Enable standalone build
  // ... other config
};

module.exports = nextConfig;
```

**Critical**: `output: 'standalone'` is required for Docker deployment. This creates a minimal server.js with only necessary dependencies.

### .dockerignore

```
node_modules
.next
.git
.gitignore
README.md
.env
.env.local
.env.*.local
npm-debug.log*
yarn-debug.log*
yarn-error.log*
.DS_Store
*.pem
```

**Purpose**: Exclude unnecessary files from build context (faster builds, smaller context)

## Environment Variables

### Build-time Variables

- `NEXT_TELEMETRY_DISABLED=1`: Disable telemetry
- `NODE_ENV=production`: Production mode

### Runtime Variables

- `NEXT_PUBLIC_API_URL`: Backend API URL (e.g., `http://todo-backend:8000`)
- `PORT`: Server port (default: 3000)

**Note**: `NEXT_PUBLIC_*` variables must be set at build time (baked into client bundle). For Kubernetes, set in Deployment env vars before building.

## Health Check Endpoint

### Implementation

Create `app/api/health/route.ts`:

```typescript
export async function GET() {
  return Response.json(
    { status: 'healthy', timestamp: new Date().toISOString() },
    { status: 200 }
  );
}
```

**Endpoint**: `/api/health`
**Response**: 200 OK with JSON body
**Purpose**: Kubernetes liveness and readiness probes

## Build Commands

### Local Build (for testing)

```bash
cd frontend
docker build -t todo-frontend:latest .
```

### Minikube Build (for deployment)

```bash
# Set Docker environment to Minikube
eval $(minikube docker-env)

# Build in Minikube's Docker daemon
cd frontend
docker build -t todo-frontend:latest .
```

### Test Container Locally

```bash
docker run -p 3000:3000 \
  -e NEXT_PUBLIC_API_URL=http://localhost:8000 \
  todo-frontend:latest
```

## Optimization Strategies

### Image Size Reduction

- **Multi-stage builds**: Exclude build tools and devDependencies (saves ~400MB)
- **Alpine base**: Minimal Linux distribution (saves ~800MB vs node:18)
- **Standalone output**: Only necessary dependencies (saves ~200MB)
- **Expected size**: 120-150MB (vs 1GB+ for single-stage build)

### Build Speed Optimization

- **Layer caching**: Copy package.json before source code
- **npm ci**: Faster than npm install for CI/CD
- **Minimal context**: .dockerignore excludes unnecessary files

### Security Hardening

- **Non-root user**: Run as nextjs user (UID 1001)
- **Minimal base**: Alpine has fewer vulnerabilities
- **No secrets**: Environment variables only, no hardcoded credentials

## Troubleshooting

### Build Failures

**Issue**: `npm ci` fails with "package-lock.json not found"
**Solution**: Ensure package-lock.json is committed to Git

**Issue**: Build fails with "Cannot find module"
**Solution**: Check that all dependencies are in package.json

### Runtime Failures

**Issue**: Container exits immediately
**Solution**: Check logs with `docker logs <container-id>`

**Issue**: Health check fails
**Solution**: Verify `/api/health` endpoint exists and returns 200

### Performance Issues

**Issue**: Slow startup time
**Solution**: Ensure standalone mode is enabled in next.config.js

**Issue**: Large image size
**Solution**: Verify multi-stage build is working (check intermediate stages)

## Gordon Integration

### Generate Dockerfile

```bash
gordon generate dockerfile for nextjs app
```

### Optimize Existing Dockerfile

```bash
gordon optimize frontend/Dockerfile
```

### Lint for Best Practices

```bash
gordon lint frontend/Dockerfile
```

**Expected Suggestions**:
- Use specific version tags (not `latest`)
- Add HEALTHCHECK instruction
- Minimize layers
- Use .dockerignore

## Validation Checklist

- [ ] Dockerfile builds successfully
- [ ] Image size < 150MB
- [ ] Container starts in < 30 seconds
- [ ] Health endpoint returns 200 OK
- [ ] Application accessible on port 3000
- [ ] No hardcoded secrets in image
- [ ] Non-root user configured
- [ ] .dockerignore excludes unnecessary files
- [ ] Standalone mode enabled in next.config.js

## Next Steps

1. Implement Dockerfile in `frontend/Dockerfile`
2. Update `next.config.js` with standalone output
3. Create `.dockerignore` file
4. Implement health check endpoint
5. Build and test locally
6. Build in Minikube for Kubernetes deployment
