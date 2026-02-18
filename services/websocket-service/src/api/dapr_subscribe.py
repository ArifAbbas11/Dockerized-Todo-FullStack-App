"""
Dapr subscription endpoint for websocket-service.
Receives all task events and broadcasts them to connected WebSocket clients.
"""

from fastapi import APIRouter, Request, HTTPException
from typing import Dict, Any
import logging
from ..services.broadcaster import Broadcaster
from ..services.connection_manager import ConnectionManager

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
broadcaster = Broadcaster()
connection_manager = ConnectionManager()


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
    """Handle task.created events and broadcast to WebSocket clients."""
    try:
        event_data = await request.json()
        logger.info(f"Received task.created event: {event_data}")

        data = event_data.get("data", {})
        user_id = data.get("user_id")

        # Broadcast to user's connected clients
        await broadcaster.broadcast_to_user(
            user_id=user_id,
            event_type="task.created",
            data=data
        )

        logger.info(f"Broadcasted task.created event to user {user_id}")
        return {"status": "success"}

    except Exception as e:
        logger.error(f"Error processing task.created event: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/events/task-updated")
async def handle_task_updated(request: Request):
    """Handle task.updated events and broadcast to WebSocket clients."""
    try:
        event_data = await request.json()
        logger.info(f"Received task.updated event: {event_data}")

        data = event_data.get("data", {})
        user_id = data.get("user_id")

        # Broadcast to user's connected clients
        await broadcaster.broadcast_to_user(
            user_id=user_id,
            event_type="task.updated",
            data=data
        )

        logger.info(f"Broadcasted task.updated event to user {user_id}")
        return {"status": "success"}

    except Exception as e:
        logger.error(f"Error processing task.updated event: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/events/task-completed")
async def handle_task_completed(request: Request):
    """Handle task.completed events and broadcast to WebSocket clients."""
    try:
        event_data = await request.json()
        logger.info(f"Received task.completed event: {event_data}")

        data = event_data.get("data", {})
        user_id = data.get("user_id")

        # Broadcast to user's connected clients
        await broadcaster.broadcast_to_user(
            user_id=user_id,
            event_type="task.completed",
            data=data
        )

        logger.info(f"Broadcasted task.completed event to user {user_id}")
        return {"status": "success"}

    except Exception as e:
        logger.error(f"Error processing task.completed event: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/events/task-deleted")
async def handle_task_deleted(request: Request):
    """Handle task.deleted events and broadcast to WebSocket clients."""
    try:
        event_data = await request.json()
        logger.info(f"Received task.deleted event: {event_data}")

        data = event_data.get("data", {})
        user_id = data.get("user_id")

        # Broadcast to user's connected clients
        await broadcaster.broadcast_to_user(
            user_id=user_id,
            event_type="task.deleted",
            data=data
        )

        logger.info(f"Broadcasted task.deleted event to user {user_id}")
        return {"status": "success"}

    except Exception as e:
        logger.error(f"Error processing task.deleted event: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
