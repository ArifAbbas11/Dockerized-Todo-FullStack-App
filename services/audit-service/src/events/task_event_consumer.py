"""
Task Event Consumer for Audit Service

Consumes all task events and logs them to audit trail.
"""

import logging
from typing import Dict, Any
from sqlmodel import Session

from ..services.audit_logger import AuditLoggerService
from ..database import get_session

logger = logging.getLogger(__name__)


class TaskEventConsumer:
    """
    Consumes task events for audit logging.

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

    async def handle_task_event(self, event_data: Dict[str, Any], session: Session):
        """
        Handle any task event by logging it to audit trail.

        Implements idempotency: duplicate events are ignored.

        Args:
            event_data: Complete event data
            session: Database session
        """
        try:
            # Check idempotency using event_id
            from ..services.idempotency import IdempotencyStore
            idempotency = IdempotencyStore(session, "audit-service")

            event_id = event_data["event_id"]
            if idempotency.is_processed(event_id):
                logger.info(
                    f"Duplicate event {event_id} ignored (already audited)",
                    extra={
                        "event_id": event_id,
                        "event_type": event_data["event_type"]
                    }
                )
                return

            # Process event
            audit_logger = AuditLoggerService(session)
            audit_log = audit_logger.log_event(event_data)

            # Mark as processed
            from uuid import UUID
            user_id = UUID(event_data["user_id"]) if event_data.get("user_id") else None
            idempotency.mark_processed(
                event_id=event_id,
                event_type=event_data["event_type"],
                user_id=user_id
            )

            logger.info(
                f"Audited {event_data['event_type']} event",
                extra={
                    "event_id": event_data["event_id"],
                    "event_type": event_data["event_type"],
                    "audit_log_id": str(audit_log.id)
                }
            )

        except Exception as e:
            logger.error(
                f"Failed to audit event: {str(e)}",
                extra={
                    "event_id": event_data.get("event_id"),
                    "event_type": event_data.get("event_type"),
                    "error": str(e)
                },
                exc_info=True
            )
            raise


# Factory function for creating handlers
def create_task_event_handlers(session_factory):
    """
    Create event handlers for task events.

    Args:
        session_factory: Function that returns a database session

    Returns:
        Dict of event_type -> handler function
    """
    consumer = TaskEventConsumer()
    handlers = {}

    for event_type in consumer.event_types:
        async def handler(event_data: Dict[str, Any], et=event_type):
            session = next(session_factory())
            try:
                await consumer.handle_task_event(event_data, session)
            finally:
                session.close()

        handlers[event_type] = handler

    return handlers
