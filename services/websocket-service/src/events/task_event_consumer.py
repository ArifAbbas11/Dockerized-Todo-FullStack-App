"""
Task Event Consumer for WebSocket Service

Consumes all task events and broadcasts them to connected WebSocket clients.
"""

import logging
from typing import Dict, Any

from ..services.broadcaster import get_broadcaster

logger = logging.getLogger(__name__)


class TaskEventConsumer:
    """
    Consumes task events for real-time broadcasting.

    Subscribed events:
    - task.created
    - task.updated
    - task.completed
    - task.deleted
    """

    def __init__(self):
        self.event_types = [
            "task.created",
            "task.updated",
            "task.completed",
            "task.deleted"
        ]
        self.broadcaster = get_broadcaster()

    async def handle_task_event(self, event_data: Dict[str, Any]):
        """
        Handle any task event by broadcasting to WebSocket clients.

        Args:
            event_data: Complete event data
        """
        try:
            await self.broadcaster.broadcast_task_event(event_data)

            logger.info(
                f"Broadcasted {event_data['event_type']} event via WebSocket",
                extra={
                    "event_id": event_data["event_id"],
                    "event_type": event_data["event_type"],
                    "user_id": event_data["user_id"]
                }
            )

        except Exception as e:
            logger.error(
                f"Failed to broadcast event: {str(e)}",
                extra={
                    "event_id": event_data.get("event_id"),
                    "event_type": event_data.get("event_type"),
                    "error": str(e)
                },
                exc_info=True
            )
            raise


def create_task_event_handlers():
    """
    Create event handlers for task events.

    Returns:
        Dict of event_type -> handler function
    """
    consumer = TaskEventConsumer()
    handlers = {}

    for event_type in consumer.event_types:
        async def handler(event_data: Dict[str, Any], et=event_type):
            await consumer.handle_task_event(event_data)

        handlers[event_type] = handler

    return handlers
