from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel
from .api import tasks, health, metrics, auth
from .middleware.correlation import CorrelationIdMiddleware
from .middleware.metrics import MetricsMiddleware
from .logging_config import setup_logging
from .database import engine
from .models.task import Task
from .models.user import User
import os

# Setup structured logging
setup_logging(service_name="task-service", log_level=os.getenv("LOG_LEVEL", "INFO"))

app = FastAPI(
    title="Task Service",
    description="Task CRUD operations and business logic",
    version="1.0.0"
)

# Add correlation ID middleware (first, so it runs for all requests)
app.add_middleware(CorrelationIdMiddleware)

# Add metrics middleware
app.add_middleware(MetricsMiddleware)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database initialization
@app.on_event("startup")
def on_startup():
    """Create database tables on startup"""
    SQLModel.metadata.create_all(engine)

# Register routers
app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(health.router)
app.include_router(metrics.router)

@app.get("/")
async def root():
    return {"service": "task-service", "status": "running"}
