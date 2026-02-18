"""
Audit Logger Service

Handles logging of all events to the audit trail.
"""

import logging
from datetime import datetime
from uuid import UUID
from typing import Dict, Any
from sqlmodel import Session

from ..models.audit_log import AuditLog

logger = logging.getLogger(__name__)


class AuditLoggerService:
    """
    Service for logging events to audit trail.

    Ensures:
    - All events are persisted
    - No data loss
    - Fast writes (async where possible)
    - Queryable audit trail
    """

    def __init__(self, session: Session):
        self.session = session

    def log_event(self, event_data: Dict[str, Any]) -> AuditLog:
        """
        Log an event to the audit trail.

        Args:
            event_data: Complete event data including:
                - event_id
                - event_type
                - user_id
                - timestamp
                - payload
                - metadata (service, version)

        Returns:
            Created AuditLog entry
        """
        try:
            # Extract metadata
            metadata = event_data.get("metadata", {})

            # Create audit log entry
            audit_log = AuditLog(
                event_id=event_data["event_id"],
                event_type=event_data["event_type"],
                user_id=UUID(event_data["user_id"]),
                timestamp=datetime.fromisoformat(event_data["timestamp"].replace("Z", "+00:00")),
                payload=event_data.get("payload", {}),
                service=metadata.get("service", "unknown"),
                version=metadata.get("version", "unknown")
            )

            self.session.add(audit_log)
            self.session.commit()
            self.session.refresh(audit_log)

            logger.info(
                f"Logged event {audit_log.event_id} to audit trail",
                extra={
                    "event_id": audit_log.event_id,
                    "event_type": audit_log.event_type,
                    "user_id": str(audit_log.user_id)
                }
            )

            return audit_log

        except Exception as e:
            logger.error(
                f"Failed to log event to audit trail: {str(e)}",
                extra={
                    "event_id": event_data.get("event_id"),
                    "error": str(e)
                },
                exc_info=True
            )
            self.session.rollback()
            raise

    def get_user_audit_trail(
        self,
        user_id: UUID,
        limit: int = 100,
        event_type: str = None
    ) -> list[AuditLog]:
        """
        Get audit trail for a specific user.

        Args:
            user_id: User ID
            limit: Maximum number of entries
            event_type: Optional filter by event type

        Returns:
            List of audit log entries
        """
        from sqlmodel import select

        query = select(AuditLog).where(AuditLog.user_id == user_id)

        if event_type:
            query = query.where(AuditLog.event_type == event_type)

        query = query.order_by(AuditLog.timestamp.desc()).limit(limit)

        return list(self.session.exec(query).all())
