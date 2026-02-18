"""
Task Created Event Consumer for Notification Service

Listens for task.created events and automatically schedules reminders
when tasks have due dates.
"""

import logging
from typing import Dict, Any
from uuid import UUID
from datetime import datetime
from sqlmodel import Session

from ..services.auto_scheduler import AutoSchedulerService
from ..database import get_session

logger = logging.getLogger(__name__)


class TaskCreatedConsumer:
    """
    Consumes task.created events to automatically schedule reminders.

    When a task with a due_date is created:
    1. Calculate appropriate reminder time (e.g., 1 hour before, 1 day before)
    2. Create reminder via Dapr Jobs API
    """

    async def handle_task_created(self, event_data: Dict[str, Any], session: Session):
        """
        Handle task.created event.

        Args:
            event_data: Event data containing:
                - event_id
                - event_type: "task.created"
                - user_id
                - payload:
                    - task_id
                    - title
                    - due_date (optional)
                    - priority
        """
        try:
            logger.info(
                f"TaskCreatedConsumer.handle_task_created called",
                extra={"event_id": event_data.get("event_id"), "event_data_keys": list(event_data.keys())}
            )

            payload = event_data.get("payload", {})
            due_date_str = payload.get("due_date")

            logger.info(
                f"Extracted payload - task_id: {payload.get('task_id')}, due_date: {due_date_str}, priority: {payload.get('priority')}",
                extra={"event_id": event_data.get("event_id")}
            )

            # Only process if task has due date
            if not due_date_str:
                logger.info(
                    f"Task {payload.get('task_id')} has no due date, skipping reminder scheduling",
                    extra={"event_id": event_data.get("event_id")}
                )
                return

            user_id = UUID(event_data["user_id"])
            task_id = UUID(payload["task_id"])
            due_date = datetime.fromisoformat(due_date_str.replace("Z", "+00:00"))
            priority = payload.get("priority")

            # Schedule reminders
            scheduler = AutoSchedulerService(session)
            reminders = await scheduler.schedule_automatic_reminders(
                user_id=user_id,
                task_id=task_id,
                task_title=payload["title"],
                due_date=due_date,
                priority=priority
            )

            if reminders:
                logger.info(
                    f"Scheduled {len(reminders)} automatic reminders for task {task_id}",
                    extra={
                        "event_id": event_data["event_id"],
                        "task_id": str(task_id),
                        "reminder_count": len(reminders)
                    }
                )
            else:
                logger.debug(
                    f"No reminders scheduled for task {task_id}",
                    extra={"event_id": event_data["event_id"]}
                )

        except Exception as e:
            logger.error(
                f"Error handling task.created event: {str(e)}",
                extra={
                    "event_id": event_data.get("event_id"),
                    "error": str(e)
                },
                exc_info=True
            )
            raise


def create_task_created_handler(session_factory):
    """
    Create handler for task.created events.

    Args:
        session_factory: Function that returns a database session

    Returns:
        Handler function
    """
    consumer = TaskCreatedConsumer()

    async def handler(event_data: Dict[str, Any]):
        session = next(session_factory())
        try:
            await consumer.handle_task_created(event_data, session)
        finally:
            session.close()

    return handler
