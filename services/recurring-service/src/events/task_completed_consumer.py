"""
Task Completed Event Consumer for Recurring Service

Listens for task.completed events and generates new task instances
when the completed task has a recurrence rule.
"""

import logging
from typing import Dict, Any
from uuid import UUID
from datetime import datetime
from sqlmodel import Session

from ..services.instance_generator import InstanceGeneratorService
from ..database import get_session

logger = logging.getLogger(__name__)


class TaskCompletedConsumer:
    """
    Consumes task.completed events to generate recurring task instances.

    When a task with a recurrence_rule_id is completed:
    1. Fetch the recurrence rule
    2. Calculate next occurrence date
    3. Create new task instance via task-service API
    """

    async def handle_task_completed(self, event_data: Dict[str, Any], session: Session):
        """
        Handle task.completed event.

        Args:
            event_data: Event data containing:
                - event_id
                - event_type: "task.completed"
                - user_id
                - payload:
                    - task_id
                    - title
                    - recurrence_rule_id (optional)
                    - completed_at
        """
        try:
            payload = event_data.get("payload", {})
            recurrence_rule_id = payload.get("recurrence_rule_id")

            # Only process if task has recurrence rule
            if not recurrence_rule_id:
                logger.debug(
                    f"Task {payload.get('task_id')} has no recurrence rule, skipping",
                    extra={"event_id": event_data["event_id"]}
                )
                return

            user_id = UUID(event_data["user_id"])
            task_id = UUID(payload["task_id"])
            recurrence_rule_id = UUID(recurrence_rule_id)

            # Generate next instance
            generator = InstanceGeneratorService(session)
            new_task = await generator.generate_next_instance(
                user_id=user_id,
                completed_task_id=task_id,
                recurrence_rule_id=recurrence_rule_id,
                completed_at=datetime.fromisoformat(payload["completed_at"].replace("Z", "+00:00"))
            )

            if new_task:
                logger.info(
                    f"Generated new task instance {new_task['id']} from recurrence rule {recurrence_rule_id}",
                    extra={
                        "event_id": event_data["event_id"],
                        "original_task_id": str(task_id),
                        "new_task_id": new_task["id"],
                        "recurrence_rule_id": str(recurrence_rule_id)
                    }
                )
            else:
                logger.warning(
                    f"Failed to generate new instance for recurrence rule {recurrence_rule_id}",
                    extra={
                        "event_id": event_data["event_id"],
                        "task_id": str(task_id)
                    }
                )

        except Exception as e:
            logger.error(
                f"Error handling task.completed event: {str(e)}",
                extra={
                    "event_id": event_data.get("event_id"),
                    "error": str(e)
                },
                exc_info=True
            )
            raise


def create_task_completed_handler(session_factory):
    """
    Create handler for task.completed events.

    Args:
        session_factory: Function that returns a database session

    Returns:
        Handler function
    """
    consumer = TaskCompletedConsumer()

    async def handler(event_data: Dict[str, Any]):
        session = next(session_factory())
        try:
            await consumer.handle_task_completed(event_data, session)
        finally:
            session.close()

    return handler
