"""
Idempotency Store

Provides persistent idempotency checking for event consumers.
In production, this should use Redis. For now, uses database.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID
from sqlmodel import SQLModel, Field, Session, select

logger = logging.getLogger(__name__)


class ProcessedEvent(SQLModel, table=True):
    """
    Record of processed events for idempotency.

    Stores event_id to prevent duplicate processing.
    """
    __tablename__ = "processed_events"

    event_id: str = Field(primary_key=True, max_length=255)
    event_type: str = Field(index=True, nullable=False)
    consumer_name: str = Field(index=True, nullable=False)
    processed_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    user_id: Optional[UUID] = Field(default=None, index=True)


class IdempotencyStore:
    """
    Manages idempotency checking for event consumers.

    Features:
    - Database-backed storage (use Redis in production)
    - Automatic cleanup of old records
    - Per-consumer tracking
    """

    def __init__(self, session: Session, consumer_name: str):
        self.session = session
        self.consumer_name = consumer_name
        self.retention_days = 7  # Keep records for 7 days

    def is_processed(self, event_id: str) -> bool:
        """
        Check if event has already been processed by this consumer.

        Args:
            event_id: Event ID to check

        Returns:
            True if already processed, False otherwise
        """
        try:
            statement = select(ProcessedEvent).where(
                ProcessedEvent.event_id == event_id,
                ProcessedEvent.consumer_name == self.consumer_name
            )
            result = self.session.exec(statement).first()
            return result is not None

        except Exception as e:
            logger.error(
                f"Error checking idempotency: {str(e)}",
                extra={
                    "event_id": event_id,
                    "consumer": self.consumer_name,
                    "error": str(e)
                },
                exc_info=True
            )
            # On error, assume not processed to avoid data loss
            return False

    def mark_processed(
        self,
        event_id: str,
        event_type: str,
        user_id: Optional[UUID] = None
    ) -> bool:
        """
        Mark event as processed.

        Args:
            event_id: Event ID
            event_type: Event type
            user_id: Optional user ID

        Returns:
            True if successfully marked, False otherwise
        """
        try:
            # Check if already exists (race condition protection)
            if self.is_processed(event_id):
                logger.warning(
                    f"Event {event_id} already marked as processed",
                    extra={
                        "event_id": event_id,
                        "consumer": self.consumer_name
                    }
                )
                return True

            # Create record
            record = ProcessedEvent(
                event_id=event_id,
                event_type=event_type,
                consumer_name=self.consumer_name,
                user_id=user_id
            )

            self.session.add(record)
            self.session.commit()

            logger.debug(
                f"Marked event {event_id} as processed",
                extra={
                    "event_id": event_id,
                    "event_type": event_type,
                    "consumer": self.consumer_name
                }
            )

            return True

        except Exception as e:
            logger.error(
                f"Error marking event as processed: {str(e)}",
                extra={
                    "event_id": event_id,
                    "consumer": self.consumer_name,
                    "error": str(e)
                },
                exc_info=True
            )
            self.session.rollback()
            return False

    def cleanup_old_records(self) -> int:
        """
        Remove old processed event records.

        Returns:
            Number of records deleted
        """
        try:
            cutoff = datetime.utcnow() - timedelta(days=self.retention_days)

            statement = select(ProcessedEvent).where(
                ProcessedEvent.consumer_name == self.consumer_name,
                ProcessedEvent.processed_at < cutoff
            )
            old_records = self.session.exec(statement).all()

            count = len(old_records)
            for record in old_records:
                self.session.delete(record)

            self.session.commit()

            if count > 0:
                logger.info(
                    f"Cleaned up {count} old idempotency records",
                    extra={
                        "consumer": self.consumer_name,
                        "count": count
                    }
                )

            return count

        except Exception as e:
            logger.error(
                f"Error cleaning up old records: {str(e)}",
                extra={
                    "consumer": self.consumer_name,
                    "error": str(e)
                },
                exc_info=True
            )
            self.session.rollback()
            return 0
