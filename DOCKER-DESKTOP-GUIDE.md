# Docker Desktop Deployment Guide

## ✅ What You Have Now

All Docker images and containers are now running on your **host Docker daemon** (not inside Minikube), making them fully visible in Docker Desktop.

## 📦 Images Available in Docker Desktop

Open Docker Desktop and go to the **Images** tab. You should see:

| Repository | Tag | Size | Created |
|------------|-----|------|---------|
| todo-frontend | latest | 293MB | About an hour ago |
| todo-backend | latest | 363MB | About an hour ago |
| postgres | 15-alpine | 392MB | 9 days ago |

## 🐳 Running Containers in Docker Desktop

Open Docker Desktop and go to the **Containers** tab. You should see:

| Name | Image | Status | Ports |
|------|-------|--------|-------|
| todo-frontend | todo-frontend:latest | Running | 0.0.0.0:3000->3000/tcp |
| todo-backend | todo-backend:latest | Running (healthy) | 0.0.0.0:8000->8000/tcp |
| todo-postgres | postgres:15-alpine | Running | 0.0.0.0:5432->5432/tcp |

### Container Details

**Frontend Container:**
- Name: `todo-frontend`
- Image: `todo-frontend:latest`
- Port: 3000 (mapped to host port 3000)
- Network: `todo-network`
- Environment Variables:
  - `NEXT_PUBLIC_API_URL=http://localhost:8000`
  - `NEXT_PUBLIC_JWT_SECRET=development-secret-min-32-characters-long-change-in-prod`
  - `BETTER_AUTH_SECRET=development-better-auth-secret-min-32-chars`

**Backend Container:**
- Name: `todo-backend`
- Image: `todo-backend:latest`
- Port: 8000 (mapped to host port 8000)
- Network: `todo-network`
- Health Check: ✅ Healthy
- Environment Variables:
  - `DATABASE_URL=postgresql://postgres:postgres@todo-postgres:5432/todo`
  - `JWT_SECRET=development-secret-min-32-characters-long-change-in-prod`
  - `GROQ_API_KEY=gsk_development_key_placeholder`
  - `JWT_ALGORITHM=HS256`
  - `JWT_EXPIRATION_HOURS=168`

**PostgreSQL Container:**
- Name: `todo-postgres`
- Image: `postgres:15-alpine`
- Port: 5432 (mapped to host port 5432)
- Network: `todo-network`
- Environment Variables:
  - `POSTGRES_USER=postgres`
  - `POSTGRES_PASSWORD=postgres`
  - `POSTGRES_DB=todo`

## 🌐 Access Your Application

### Frontend (User Interface)
```
http://localhost:3000
```
Open this URL in your browser to access the Todo application UI.

### Backend (API Documentation)
```
http://localhost:8000/docs
```
Open this URL to access the interactive API documentation (Swagger UI).

### Backend (Alternative API Documentation)
```
http://localhost:8000/redoc
```
Alternative API documentation interface (ReDoc).

### Health Check Endpoints

**Backend Health:**
```bash
curl http://localhost:8000/health
```
Expected response:
```json
{"status":"healthy","timestamp":"2026-02-06T09:50:49.353047+00:00","version":"2.0-rc.1"}
```

**Frontend Health:**
```bash
curl http://localhost:3000/api/health
```
Expected response:
```json
{"status":"healthy","timestamp":"2026-02-06T09:50:59.727Z"}
```

## 🎯 Using Docker Desktop UI

### View Container Logs

1. Open Docker Desktop
2. Go to **Containers** tab
3. Click on any container (todo-frontend, todo-backend, or todo-postgres)
4. Click the **Logs** tab to view real-time logs

### Start/Stop Containers

**Using Docker Desktop UI:**
1. Go to **Containers** tab
2. Hover over a container
3. Click the **Stop** button (⏸️) to stop
4. Click the **Start** button (▶️) to start

**Using Command Line:**
```bash
# Stop all containers
docker stop todo-frontend todo-backend todo-postgres

# Start all containers
docker start todo-frontend todo-backend todo-postgres

# Restart all containers
docker restart todo-frontend todo-backend todo-postgres
```

### View Container Details

1. Open Docker Desktop
2. Go to **Containers** tab
3. Click on a container name
4. View tabs:
   - **Logs**: Real-time container logs
   - **Inspect**: Container configuration and metadata
   - **Stats**: CPU, memory, network, and disk usage
   - **Files**: Browse container filesystem

### Execute Commands in Containers

**Using Docker Desktop UI:**
1. Go to **Containers** tab
2. Click on a container
3. Click the **Terminal** tab
4. Run commands directly in the container

**Using Command Line:**
```bash
# Access backend container shell
docker exec -it todo-backend /bin/sh

# Access frontend container shell
docker exec -it todo-frontend /bin/sh

# Access PostgreSQL container shell
docker exec -it todo-postgres /bin/sh

# Run a specific command
docker exec todo-backend ls -la /app
```

## 🔧 Container Management Commands

### View Running Containers
```bash
docker ps
```

### View All Containers (including stopped)
```bash
docker ps -a
```

### View Container Logs
```bash
# View logs
docker logs todo-frontend
docker logs todo-backend
docker logs todo-postgres

# Follow logs in real-time
docker logs -f todo-frontend
docker logs -f todo-backend

# View last 50 lines
docker logs --tail 50 todo-backend
```

### Restart Containers
```bash
# Restart individual container
docker restart todo-backend

# Restart all containers
docker restart todo-frontend todo-backend todo-postgres
```

### Remove Containers
```bash
# Stop and remove containers
docker rm -f todo-frontend todo-backend todo-postgres

# Remove network
docker network rm todo-network
```

### View Images
```bash
# List all images
docker images

# List only todo images
docker images | grep todo
```

### Remove Images
```bash
# Remove specific image
docker rmi todo-frontend:latest
docker rmi todo-backend:latest

# Remove all unused images
docker image prune -a
```

## 🚀 Using Docker Compose (Recommended)

A `docker-compose.yml` file has been created for easier management.

### Start All Services
```bash
# Start all containers in detached mode
docker-compose up -d

# Start and view logs
docker-compose up
```

### Stop All Services
```bash
# Stop all containers
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

### View Logs
```bash
# View all logs
docker-compose logs

# Follow logs in real-time
docker-compose logs -f

# View specific service logs
docker-compose logs frontend
docker-compose logs backend
docker-compose logs postgres
```

### Restart Services
```bash
# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart backend
```

### Rebuild Images
```bash
# Rebuild all images
docker-compose build

# Rebuild specific service
docker-compose build backend

# Rebuild and start
docker-compose up -d --build
```

### View Service Status
```bash
docker-compose ps
```

## 🗄️ Database Management

### Connect to PostgreSQL

**Using Docker Desktop:**
1. Go to **Containers** tab
2. Click on `todo-postgres`
3. Click **Terminal** tab
4. Run: `psql -U postgres -d todo`

**Using Command Line:**
```bash
# Connect to PostgreSQL
docker exec -it todo-postgres psql -U postgres -d todo

# Run SQL query
docker exec -it todo-postgres psql -U postgres -d todo -c "SELECT * FROM users;"

# List all tables
docker exec -it todo-postgres psql -U postgres -d todo -c "\dt"
```

### Backup Database
```bash
# Create backup
docker exec todo-postgres pg_dump -U postgres todo > backup.sql

# Restore backup
docker exec -i todo-postgres psql -U postgres todo < backup.sql
```

### View Database Logs
```bash
docker logs todo-postgres
```

## 🔍 Troubleshooting

### Container Not Starting

**Check logs:**
```bash
docker logs todo-backend
docker logs todo-frontend
docker logs todo-postgres
```

**Check container status:**
```bash
docker ps -a
```

**Restart container:**
```bash
docker restart todo-backend
```

### Port Already in Use

If you get "port already in use" errors:

```bash
# Find process using port 3000
lsof -i :3000

# Find process using port 8000
lsof -i :8000

# Kill process (replace PID with actual process ID)
kill -9 <PID>
```

### Cannot Connect to Backend

**Verify backend is running:**
```bash
docker ps | grep todo-backend
```

**Test backend health:**
```bash
curl http://localhost:8000/health
```

**Check backend logs:**
```bash
docker logs todo-backend
```

### Database Connection Issues

**Verify PostgreSQL is running:**
```bash
docker ps | grep todo-postgres
```

**Check PostgreSQL logs:**
```bash
docker logs todo-postgres
```

**Test database connection:**
```bash
docker exec -it todo-postgres psql -U postgres -d todo -c "SELECT 1;"
```

### Frontend Cannot Connect to Backend

**Check environment variables:**
```bash
docker exec todo-frontend env | grep NEXT_PUBLIC_API_URL
```

**Verify backend is accessible:**
```bash
curl http://localhost:8000/health
```

## 🧹 Cleanup

### Stop and Remove Everything

**Stop containers:**
```bash
docker stop todo-frontend todo-backend todo-postgres
```

**Remove containers:**
```bash
docker rm todo-frontend todo-backend todo-postgres
```

**Remove network:**
```bash
docker network rm todo-network
```

**Remove images (optional):**
```bash
docker rmi todo-frontend:latest todo-backend:latest postgres:15-alpine
```

**Using Docker Compose:**
```bash
# Stop and remove containers, networks
docker-compose down

# Stop and remove containers, networks, volumes
docker-compose down -v

# Stop and remove containers, networks, volumes, images
docker-compose down -v --rmi all
```

## 📊 Monitoring

### View Resource Usage

**Using Docker Desktop:**
1. Go to **Containers** tab
2. Click on a container
3. Click **Stats** tab to view CPU, memory, network, and disk usage

**Using Command Line:**
```bash
# View resource usage for all containers
docker stats

# View resource usage for specific containers
docker stats todo-frontend todo-backend todo-postgres
```

### View Network Information
```bash
# List networks
docker network ls

# Inspect todo-network
docker network inspect todo-network

# View containers in network
docker network inspect todo-network | grep Name
```

## 🔐 Security Notes

### Production Deployment

For production deployment, you should:

1. **Change all secrets:**
   - Generate new `JWT_SECRET` (min 32 characters)
   - Generate new `BETTER_AUTH_SECRET` (min 32 characters)
   - Use real `GROQ_API_KEY`
   - Change PostgreSQL password

2. **Use environment files:**
   ```bash
   # Create .env file
   DATABASE_URL=postgresql://user:password@host:5432/dbname
   JWT_SECRET=your-production-secret-here
   GROQ_API_KEY=your-real-api-key-here
   ```

3. **Enable HTTPS:**
   - Use reverse proxy (nginx, traefik)
   - Configure SSL certificates
   - Update CORS settings

4. **Use persistent volumes:**
   - Already configured in docker-compose.yml
   - Data persists across container restarts

5. **Implement monitoring:**
   - Set up logging aggregation
   - Configure health checks
   - Set up alerts

## 📚 Additional Resources

- **Docker Documentation:** https://docs.docker.com/
- **Docker Compose Documentation:** https://docs.docker.com/compose/
- **FastAPI Documentation:** https://fastapi.tiangolo.com/
- **Next.js Documentation:** https://nextjs.org/docs
- **PostgreSQL Documentation:** https://www.postgresql.org/docs/

## 🎉 Success!

Your Todo AI Chatbot application is now running on Docker Desktop with:
- ✅ All images visible in Docker Desktop
- ✅ All containers running and healthy
- ✅ Frontend accessible at http://localhost:3000
- ✅ Backend API accessible at http://localhost:8000
- ✅ PostgreSQL database running on port 5432
- ✅ Docker Compose configuration for easy management

You can now manage everything directly from Docker Desktop's UI or use the command-line tools provided in this guide.
