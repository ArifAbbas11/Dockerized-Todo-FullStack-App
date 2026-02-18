"""
Audit Service

Logs all events to audit trail for compliance and debugging.
Consumes all task events from Kafka via Dapr Pub/Sub.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import os

from .api import health, metrics
from .middleware.correlation import CorrelationIdMiddleware
from .middleware.metrics import MetricsMiddleware
from .logging_config import setup_logging
from .database import get_session
from .events.task_event_consumer import create_task_event_handlers

# Setup logging
setup_logging(service_name="audit-service", log_level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Audit Service",
    description="Event logging and audit trail",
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
app.include_router(health.router)
app.include_router(metrics.router)

# Create event handlers
task_event_handlers = create_task_event_handlers(get_session)

# Dapr subscription endpoint
@app.get("/dapr/subscribe")
async def dapr_subscribe():
    """
    Dapr subscription endpoint.
    Returns list of topics this service subscribes to.
    """
    subscriptions = []
    for event_type in task_event_handlers.keys():
        subscriptions.append({
            "pubsubname": "pubsub-kafka",
            "topic": event_type,
            "route": f"/events/{event_type}"
        })

    logger.info(f"Dapr subscription request - subscribed to {len(subscriptions)} topics")
    return subscriptions

# Event handler endpoints
@app.post("/events/{event_type}")
async def handle_event(event_type: str, cloud_event: dict):
    """
    Handle incoming events from Dapr.

    Dapr sends events in CloudEvents format.
    """
    try:
        # Extract event data from CloudEvents format
        event_data = cloud_event.get("data", {})
        event_id = event_data.get("event_id")

        if not event_id:
            logger.error(f"Event missing event_id: {cloud_event}")
            return {"status": "error", "message": "Missing event_id"}

        # Get handler for this event type
        handler = task_event_handlers.get(event_type)
        if not handler:
            logger.warning(f"No handler for event type: {event_type}")
            return {"status": "error", "message": f"No handler for {event_type}"}

        # Process event
        await handler(event_data)

        logger.info(
            f"Successfully processed event {event_id}",
            extra={
                "event_id": event_id,
                "event_type": event_type
            }
        )

        return {"status": "success"}

    except Exception as e:
        logger.error(
            f"Error processing event: {str(e)}",
            extra={
                "event_type": event_type,
                "error": str(e)
            },
            exc_info=True
        )
        return {"status": "error", "message": str(e)}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "audit-service",
        "status": "running",
        "version": "1.0.0"
    }

@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    logger.info("Audit service starting up")
    logger.info(f"Subscribed to {len(task_event_handlers)} event types")

@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler"""
    logger.info("Audit service shutting down")
