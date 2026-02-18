"""
Dapr subscription endpoint for audit-service.
Receives events from Dapr Pub/Sub and processes them.
"""

from fastapi import APIRouter, Request, HTTPException
from typing import Dict, Any
import logging
from ..services.audit_logger import AuditLogger
from ..services.idempotency import IdempotencyService

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
audit_logger = AuditLogger()
idempotency_service = IdempotencyService()


@router.get("/dapr/subscribe")
async def subscribe() -> list:
    """
    Dapr subscription endpoint.
    Returns list of topics this service subscribes to.
    """
    subscriptions = [
        {
            "pubsubname": "pubsub-kafka",
            "topic": "task.created",
            "route": "/events/task-created"
        },
        {
            "pubsubname": "pubsub-kafka",
            "topic": "task.updated",
            "route": "/events/task-updated"
        },
        {
            "pubsubname": "pubsub-kafka",
            "topic": "task.completed",
            "route": "/events/task-completed"
        },
        {
            "pubsubname": "pubsub-kafka",
            "topic": "task.deleted",
            "route": "/events/task-deleted"
        }
    ]
    logger.info(f"Dapr subscriptions registered: {len(subscriptions)} topics")
    return subscriptions


@router.post("/events/task-created")
async def handle_task_created(request: Request):
    """Handle task.created events from Dapr."""
    try:
        event_data = await request.json()
        logger.info(f"Received task.created event: {event_data}")

        # Extract event details
        data = event_data.get("data", {})
        event_id = data.get("event_id")

        # Check idempotency
        if await idempotency_service.is_processed(event_id):
            logger.info(f"Event {event_id} already processed, skipping")
            return {"status": "success", "message": "Already processed"}

        # Log to audit trail
        await audit_logger.log_event(
            event_type="task.created",
            event_data=data,
            user_id=data.get("user_id"),
            task_id=data.get("task_id")
        )

        # Mark as processed
        await idempotency_service.mark_processed(event_id)

        logger.info(f"Successfully processed task.created event: {event_id}")
        return {"status": "success"}

    except Exception as e:
        logger.error(f"Error processing task.created event: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/events/task-updated")
async def handle_task_updated(request: Request):
    """Handle task.updated events from Dapr."""
    try:
        event_data = await request.json()
        logger.info(f"Received task.updated event: {event_data}")

        data = event_data.get("data", {})
        event_id = data.get("event_id")

        if await idempotency_service.is_processed(event_id):
            logger.info(f"Event {event_id} already processed, skipping")
            return {"status": "success", "message": "Already processed"}

        await audit_logger.log_event(
            event_type="task.updated",
            event_data=data,
            user_id=data.get("user_id"),
            task_id=data.get("task_id")
        )

        await idempotency_service.mark_processed(event_id)

        logger.info(f"Successfully processed task.updated event: {event_id}")
        return {"status": "success"}

    except Exception as e:
        logger.error(f"Error processing task.updated event: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/events/task-completed")
async def handle_task_completed(request: Request):
    """Handle task.completed events from Dapr."""
    try:
        event_data = await request.json()
        logger.info(f"Received task.completed event: {event_data}")

        data = event_data.get("data", {})
        event_id = data.get("event_id")

        if await idempotency_service.is_processed(event_id):
            logger.info(f"Event {event_id} already processed, skipping")
            return {"status": "success", "message": "Already processed"}

        await audit_logger.log_event(
            event_type="task.completed",
            event_data=data,
            user_id=data.get("user_id"),
            task_id=data.get("task_id")
        )

        await idempotency_service.mark_processed(event_id)

        logger.info(f"Successfully processed task.completed event: {event_id}")
        return {"status": "success"}

    except Exception as e:
        logger.error(f"Error processing task.completed event: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/events/task-deleted")
async def handle_task_deleted(request: Request):
    """Handle task.deleted events from Dapr."""
    try:
        event_data = await request.json()
        logger.info(f"Received task.deleted event: {event_data}")

        data = event_data.get("data", {})
        event_id = data.get("event_id")

        if await idempotency_service.is_processed(event_id):
            logger.info(f"Event {event_id} already processed, skipping")
            return {"status": "success", "message": "Already processed"}

        await audit_logger.log_event(
            event_type="task.deleted",
            event_data=data,
            user_id=data.get("user_id"),
            task_id=data.get("task_id")
        )

        await idempotency_service.mark_processed(event_id)

        logger.info(f"Successfully processed task.deleted event: {event_id}")
        return {"status": "success"}

    except Exception as e:
        logger.error(f"Error processing task.deleted event: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
