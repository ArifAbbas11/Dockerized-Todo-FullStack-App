"""
Recurring Service

Handles recurring task generation and scheduling.
Consumes task.completed events to generate new instances based on recurrence rules.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import os

from .api import recurrence, health, metrics
from .middleware.correlation import CorrelationIdMiddleware
from .middleware.metrics import MetricsMiddleware
from .logging_config import setup_logging
from .database import get_session
from .events.task_completed_consumer import create_task_completed_handler

# Setup logging
setup_logging(service_name="recurring-service", log_level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Recurring Service",
    description="Recurring task generation and scheduling",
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

# Register routers
app.include_router(recurrence.router)
app.include_router(health.router)
app.include_router(metrics.router)

# Create event handlers
task_completed_handler = create_task_completed_handler(get_session)

# Dapr subscription endpoint
@app.get("/dapr/subscribe")
async def dapr_subscribe():
    """
    Dapr subscription endpoint.
    Returns list of topics this service subscribes to.
    """
    subscriptions = [
        {
            "pubsubname": "pubsub-kafka",
            "topic": "task.completed",
            "route": "/events/task.completed"
        }
    ]

    logger.info("Dapr subscription request - subscribed to task.completed")
    return subscriptions

# Event handler endpoint
@app.post("/events/task.completed")
async def handle_task_completed(cloud_event: dict):
    """
    Handle task.completed events from Dapr.

    Generates new task instances for recurring tasks.
    """
    try:
        # Extract event data from CloudEvents format
        event_data = cloud_event.get("data", {})
        event_id = event_data.get("event_id")

        if not event_id:
            logger.error(f"Event missing event_id: {cloud_event}")
            return {"status": "error", "message": "Missing event_id"}

        # Process event
        await task_completed_handler(event_data)

        logger.info(
            f"Successfully processed task.completed event {event_id}",
            extra={"event_id": event_id}
        )

        return {"status": "success"}

    except Exception as e:
        logger.error(
            f"Error processing task.completed event: {str(e)}",
            extra={"error": str(e)},
            exc_info=True
        )
        return {"status": "error", "message": str(e)}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "recurring-service",
        "status": "running",
        "version": "1.0.0"
    }

@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    logger.info("Recurring service starting up")
    logger.info("Subscribed to task.completed events")

@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler"""
    logger.info("Recurring service shutting down")
