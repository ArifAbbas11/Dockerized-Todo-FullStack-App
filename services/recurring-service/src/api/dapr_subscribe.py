"""
Dapr subscription endpoint for recurring-service.
Receives task.completed events and generates new task instances for recurring tasks.
"""

from fastapi import APIRouter, Request, HTTPException
from typing import Dict, Any
import logging
from ..services.instance_generator import InstanceGenerator
from ..services.idempotency import IdempotencyService

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
instance_generator = InstanceGenerator()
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
            "topic": "task.completed",
            "route": "/events/task-completed"
        }
    ]
    logger.info(f"Dapr subscriptions registered: {len(subscriptions)} topics")
    return subscriptions


@router.post("/events/task-completed")
async def handle_task_completed(request: Request):
    """
    Handle task.completed events from Dapr.
    Generates next instance for recurring tasks.
    """
    try:
        event_data = await request.json()
        logger.info(f"Received task.completed event: {event_data}")

        # Extract event details
        data = event_data.get("data", {})
        event_id = data.get("event_id")
        task_id = data.get("task_id")
        user_id = data.get("user_id")

        # Check idempotency
        if await idempotency_service.is_processed(event_id):
            logger.info(f"Event {event_id} already processed, skipping")
            return {"status": "success", "message": "Already processed"}

        # Check if task has recurrence rule
        recurrence_rule_id = data.get("recurrence_rule_id")
        if not recurrence_rule_id:
            logger.info(f"Task {task_id} has no recurrence rule, skipping")
            await idempotency_service.mark_processed(event_id)
            return {"status": "success", "message": "No recurrence rule"}

        # Generate next task instance
        logger.info(f"Generating next instance for recurring task {task_id}")
        next_task = await instance_generator.generate_next_instance(
            task_id=task_id,
            recurrence_rule_id=recurrence_rule_id,
            user_id=user_id,
            completed_at=data.get("completed_at")
        )

        if next_task:
            logger.info(f"Successfully generated next task instance: {next_task.get('id')}")
        else:
            logger.info(f"No more instances to generate for task {task_id}")

        # Mark as processed
        await idempotency_service.mark_processed(event_id)

        logger.info(f"Successfully processed task.completed event: {event_id}")
        return {
            "status": "success",
            "next_task_id": next_task.get("id") if next_task else None
        }

    except Exception as e:
        logger.error(f"Error processing task.completed event: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
