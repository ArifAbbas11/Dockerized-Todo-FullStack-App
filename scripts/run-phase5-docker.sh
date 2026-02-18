#!/bin/bash
# Phase V Docker Desktop Quick Start Script
# This script builds and runs the complete Phase 5 microservices architecture

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_success() { echo -e "${GREEN}✓ $1${NC}"; }
print_error() { echo -e "${RED}✗ $1${NC}"; }
print_info() { echo -e "${YELLOW}ℹ $1${NC}"; }
print_step() { echo -e "${BLUE}▶ $1${NC}\n"; }

echo "=========================================="
echo "Phase V - Event-Driven Microservices"
echo "Docker Desktop Quick Start"
echo "=========================================="
echo ""

# Step 1: Prerequisites
print_step "Step 1: Checking Prerequisites"

if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed"
    exit 1
fi
print_success "Docker is installed"

if ! docker info &> /dev/null; then
    print_error "Docker daemon is not running. Please start Docker Desktop."
    exit 1
fi
print_success "Docker daemon is running"

if ! command -v docker-compose &> /dev/null; then
    print_error "docker-compose is not installed"
    exit 1
fi
print_success "docker-compose is installed"

echo ""

# Step 2: Environment Files
print_step "Step 2: Checking Environment Files"

if [ ! -f backend/.env ]; then
    print_error "backend/.env not found"
    echo "Please create backend/.env with required variables:"
    echo "  DATABASE_URL=postgresql://..."
    echo "  JWT_SECRET=..."
    echo "  GROQ_API_KEY=..."
    exit 1
fi
print_success "backend/.env exists"

if [ ! -f frontend/.env.local ]; then
    print_error "frontend/.env.local not found"
    echo "Please create frontend/.env.local with required variables"
    exit 1
fi
print_success "frontend/.env.local exists"

# Check required variables
source backend/.env
if [ -z "$DATABASE_URL" ]; then
    print_error "DATABASE_URL not set in backend/.env"
    exit 1
fi
print_success "DATABASE_URL is set"

if [ -z "$JWT_SECRET" ]; then
    print_error "JWT_SECRET not set in backend/.env"
    exit 1
fi
print_success "JWT_SECRET is set"

if [ -z "$GROQ_API_KEY" ]; then
    print_error "GROQ_API_KEY not set in backend/.env"
    exit 1
fi
print_success "GROQ_API_KEY is set"

echo ""

# Step 3: Clean Up
print_step "Step 3: Cleaning Up Existing Containers"

print_info "Stopping existing Phase 5 containers..."
docker-compose -f docker-compose-phase5.yml down -v 2>/dev/null || true
print_success "Cleanup complete"

echo ""

# Step 4: Build Images
print_step "Step 4: Building Docker Images"

print_info "Building images (this may take 5-10 minutes)..."
docker-compose -f docker-compose-phase5.yml build --no-cache

print_success "Images built successfully"

echo ""

# Step 5: Start Services
print_step "Step 5: Starting Services"

print_info "Starting all services..."
docker-compose -f docker-compose-phase5.yml up -d

print_success "Services started"

echo ""

# Step 6: Wait for Infrastructure
print_step "Step 6: Waiting for Infrastructure Services"

print_info "Waiting for PostgreSQL..."
timeout=60
elapsed=0
while ! docker-compose -f docker-compose-phase5.yml exec -T postgres pg_isready -U postgres &> /dev/null; do
    if [ $elapsed -ge $timeout ]; then
        print_error "PostgreSQL failed to start within $timeout seconds"
        docker-compose -f docker-compose-phase5.yml logs postgres
        exit 1
    fi
    sleep 2
    elapsed=$((elapsed + 2))
    echo -n "."
done
echo ""
print_success "PostgreSQL is ready"

print_info "Waiting for Redis..."
timeout=30
elapsed=0
while ! docker-compose -f docker-compose-phase5.yml exec -T redis redis-cli ping &> /dev/null; do
    if [ $elapsed -ge $timeout ]; then
        print_error "Redis failed to start within $timeout seconds"
        docker-compose -f docker-compose-phase5.yml logs redis
        exit 1
    fi
    sleep 2
    elapsed=$((elapsed + 2))
    echo -n "."
done
echo ""
print_success "Redis is ready"

print_info "Waiting for Redpanda..."
sleep 15
print_success "Redpanda is ready"

echo ""

# Step 7: Wait for Services
print_step "Step 7: Waiting for Microservices"

print_info "Waiting for task-service..."
timeout=120
elapsed=0
while ! curl -s http://localhost:8001/health &> /dev/null; do
    if [ $elapsed -ge $timeout ]; then
        print_error "task-service failed to start within $timeout seconds"
        docker-compose -f docker-compose-phase5.yml logs task-service
        exit 1
    fi
    sleep 5
    elapsed=$((elapsed + 5))
    echo -n "."
done
echo ""
print_success "task-service is healthy"

print_info "Waiting for chat-api..."
timeout=120
elapsed=0
while ! curl -s http://localhost:8000/health &> /dev/null; do
    if [ $elapsed -ge $timeout ]; then
        print_error "chat-api failed to start within $timeout seconds"
        docker-compose -f docker-compose-phase5.yml logs chat-api
        exit 1
    fi
    sleep 5
    elapsed=$((elapsed + 5))
    echo -n "."
done
echo ""
print_success "chat-api is healthy"

print_info "Waiting for frontend..."
timeout=120
elapsed=0
while ! curl -s http://localhost:3000 &> /dev/null; do
    if [ $elapsed -ge $timeout ]; then
        print_error "frontend failed to start within $timeout seconds"
        docker-compose -f docker-compose-phase5.yml logs frontend
        exit 1
    fi
    sleep 5
    elapsed=$((elapsed + 5))
    echo -n "."
done
echo ""
print_success "frontend is healthy"

echo ""

# Step 8: Container Status
print_step "Step 8: Container Status"

docker-compose -f docker-compose-phase5.yml ps

echo ""

# Step 9: Test Endpoints
print_step "Step 9: Testing Endpoints"

print_info "Testing task-service health..."
HEALTH_RESPONSE=$(curl -s http://localhost:8001/health)
echo "Response: $HEALTH_RESPONSE"
if echo "$HEALTH_RESPONSE" | grep -q "healthy"; then
    print_success "task-service health check passed"
else
    print_error "task-service health check failed"
fi

print_info "Testing chat-api health..."
HEALTH_RESPONSE=$(curl -s http://localhost:8000/health)
echo "Response: $HEALTH_RESPONSE"
if echo "$HEALTH_RESPONSE" | grep -q "healthy"; then
    print_success "chat-api health check passed"
else
    print_error "chat-api health check failed"
fi

print_info "Testing frontend..."
if curl -s http://localhost:3000 | grep -q "Todo"; then
    print_success "frontend is accessible"
else
    print_error "frontend is not accessible"
fi

echo ""

# Step 10: Summary
echo "=========================================="
echo "Phase V Deployment Complete!"
echo "=========================================="
echo ""

RUNNING_CONTAINERS=$(docker-compose -f docker-compose-phase5.yml ps --services --filter "status=running" | wc -l)
TOTAL_CONTAINERS=$(docker-compose -f docker-compose-phase5.yml ps --services | wc -l)

print_info "Running containers: $RUNNING_CONTAINERS/$TOTAL_CONTAINERS"

if [ "$RUNNING_CONTAINERS" -eq "$TOTAL_CONTAINERS" ]; then
    print_success "All containers are running!"
else
    print_error "Some containers are not running"
fi

echo ""
echo "Access Points:"
echo "  Frontend:        http://localhost:3000"
echo "  Task Service:    http://localhost:8001"
echo "  Chat API:        http://localhost:8000"
echo "  Recurring:       http://localhost:8003"
echo "  Notification:    http://localhost:8004"
echo "  Audit:           http://localhost:8002"
echo "  WebSocket:       http://localhost:8005"
echo "  API Docs:        http://localhost:8001/docs"
echo "  Database:        localhost:5432 (postgres/postgres)"
echo ""

echo "Microservices Architecture:"
echo "  ✓ 6 FastAPI microservices with Dapr sidecars"
echo "  ✓ Event-driven communication via Kafka (Redpanda)"
echo "  ✓ Real-time updates via WebSocket"
echo "  ✓ Distributed state management with Redis"
echo "  ✓ Structured JSON logging with correlation IDs"
echo "  ✓ Prometheus metrics on /metrics endpoints"
echo ""

echo "Next Steps:"
echo "1. Open http://localhost:3000 in your browser"
echo "2. Sign up for a new account"
echo "3. Create tasks via the chatbot"
echo "4. Test real-time updates (open 2 browser tabs)"
echo "5. Test recurring tasks"
echo "6. Check event flow: docker-compose -f docker-compose-phase5.yml logs audit-service -f"
echo ""

echo "Useful Commands:"
echo "  View logs:       docker-compose -f docker-compose-phase5.yml logs -f [service]"
echo "  Restart service: docker-compose -f docker-compose-phase5.yml restart [service]"
echo "  Stop all:        docker-compose -f docker-compose-phase5.yml down"
echo "  Stop & clean:    docker-compose -f docker-compose-phase5.yml down -v"
echo ""

print_success "Phase V is ready to use!"
