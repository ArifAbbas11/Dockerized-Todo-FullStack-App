"""
Notification Service

Handles reminder scheduling and delivery.
Consumes task.created events to automatically schedule reminders.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import os

from .api import reminders, health, metrics, delivery
from .middleware.correlation import CorrelationIdMiddleware
from .middleware.metrics import MetricsMiddleware
from .logging_config import setup_logging
from .database import get_session, init_db
from .events.task_created_consumer import create_task_created_handler
from .services.dapr_actor_config import configure_dapr_actors

# Setup logging
setup_logging(service_name="notification-service", log_level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Notification Service",
    description="Reminder scheduling and delivery",
    version="1.0.0"
)

# Configure Dapr actors for reminder scheduling
configure_dapr_actors(app)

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

# Register routers
app.include_router(reminders.router)
app.include_router(delivery.router)
app.include_router(health.router)
app.include_router(metrics.router)

# Create event handlers
task_created_handler = create_task_created_handler(get_session)

# Dapr subscription endpoint
@app.get("/dapr/subscribe")
async def dapr_subscribe():
    """
    Dapr subscription endpoint.
    Returns list of topics this service subscribes to.
    """
    subscriptions = [
        {
            "pubsubname": "pubsub-kafka-notification",
            "topic": "task.created",
            "route": "/events/task.created"
        }
    ]

    logger.info("Dapr subscription request - subscribed to task.created")
    return subscriptions

# Event handler endpoint
@app.post("/events/task.created")
async def handle_task_created(cloud_event: dict):
    """
    Handle task.created events from Dapr.

    Automatically schedules reminders for tasks with due dates.
    """
    try:
        # Extract event data from CloudEvents format
        event_data = cloud_event.get("data", {})
        event_id = event_data.get("event_id")

        if not event_id:
            logger.error(f"Event missing event_id: {cloud_event}")
            return {"status": "error", "message": "Missing event_id"}

        # Process event
        await task_created_handler(event_data)

        logger.info(
            f"Successfully processed task.created event {event_id}",
            extra={"event_id": event_id}
        )

        return {"status": "SUCCESS"}

    except Exception as e:
        logger.error(
            f"Error processing task.created event: {str(e)}",
            extra={"error": str(e)},
            exc_info=True
        )
        return {"status": "RETRY"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "notification-service",
        "status": "running",
        "version": "1.0.0"
    }

@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    logger.info("Notification service starting up")

    # Initialize database - create tables if they don't exist
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")

    logger.info("Subscribed to task.created events")

@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler"""
    logger.info("Notification service shutting down")
