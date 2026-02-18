"""
Dapr subscription endpoint for notification-service.
Receives task events and schedules reminders automatically.
"""

from fastapi import APIRouter, Request, HTTPException
from typing import Dict, Any
import logging
from ..services.auto_scheduler import AutoScheduler
from ..services.idempotency import IdempotencyService

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
auto_scheduler = AutoScheduler()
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
        }
    ]
    logger.info(f"Dapr subscriptions registered: {len(subscriptions)} topics")
    return subscriptions


@router.post("/events/task-created")
async def handle_task_created(request: Request):
    """
    Handle task.created events from Dapr.
    Automatically schedules reminders for tasks with due dates.
    """
    try:
        event_data = await request.json()
        logger.info(f"Received task.created event: {event_data}")

        # Extract event details
        data = event_data.get("data", {})
        event_id = data.get("event_id")
        task_id = data.get("task_id")
        user_id = data.get("user_id")
        due_date = data.get("due_date")

        # Check idempotency
        if await idempotency_service.is_processed(event_id):
            logger.info(f"Event {event_id} already processed, skipping")
            return {"status": "success", "message": "Already processed"}

        # Schedule automatic reminders if task has due date
        if due_date:
            logger.info(f"Scheduling automatic reminders for task {task_id}")
            reminders = await auto_scheduler.schedule_reminders(
                task_id=task_id,
                user_id=user_id,
                due_date=due_date,
                task_title=data.get("title", "Untitled Task")
            )
            logger.info(f"Scheduled {len(reminders)} reminders for task {task_id}")
        else:
            logger.info(f"Task {task_id} has no due date, skipping reminder scheduling")
            reminders = []

        # Mark as processed
        await idempotency_service.mark_processed(event_id)

        logger.info(f"Successfully processed task.created event: {event_id}")
        return {
            "status": "success",
            "reminders_scheduled": len(reminders)
        }

    except Exception as e:
        logger.error(f"Error processing task.created event: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/events/task-updated")
async def handle_task_updated(request: Request):
    """
    Handle task.updated events from Dapr.
    Updates or reschedules reminders if due date changed.
    """
    try:
        event_data = await request.json()
        logger.info(f"Received task.updated event: {event_data}")

        # Extract event details
        data = event_data.get("data", {})
        event_id = data.get("event_id")
        task_id = data.get("task_id")
        user_id = data.get("user_id")
        due_date = data.get("due_date")
        previous_due_date = data.get("previous_due_date")

        # Check idempotency
        if await idempotency_service.is_processed(event_id):
            logger.info(f"Event {event_id} already processed, skipping")
            return {"status": "success", "message": "Already processed"}

        # Reschedule reminders if due date changed
        if due_date != previous_due_date:
            logger.info(f"Due date changed for task {task_id}, rescheduling reminders")

            # Cancel existing reminders
            await auto_scheduler.cancel_reminders(task_id=task_id)

            # Schedule new reminders if new due date exists
            if due_date:
                reminders = await auto_scheduler.schedule_reminders(
                    task_id=task_id,
                    user_id=user_id,
                    due_date=due_date,
                    task_title=data.get("title", "Untitled Task")
                )
                logger.info(f"Rescheduled {len(reminders)} reminders for task {task_id}")
            else:
                logger.info(f"Task {task_id} due date removed, reminders cancelled")
                reminders = []
        else:
            logger.info(f"Due date unchanged for task {task_id}, no action needed")
            reminders = []

        # Mark as processed
        await idempotency_service.mark_processed(event_id)

        logger.info(f"Successfully processed task.updated event: {event_id}")
        return {
            "status": "success",
            "reminders_updated": len(reminders)
        }

    except Exception as e:
        logger.error(f"Error processing task.updated event: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
