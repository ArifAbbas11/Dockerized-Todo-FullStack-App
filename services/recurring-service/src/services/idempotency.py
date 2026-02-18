"""
Idempotency Store

Provides persistent idempotency checking for event consumers.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID
from sqlmodel import SQLModel, Field, Session, select

logger = logging.getLogger(__name__)


class ProcessedEvent(SQLModel, table=True):
    """Record of processed events for idempotency"""
    __tablename__ = "processed_events"

    event_id: str = Field(primary_key=True, max_length=255)
    event_type: str = Field(index=True, nullable=False)
    consumer_name: str = Field(index=True, nullable=False)
    processed_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    user_id: Optional[UUID] = Field(default=None, index=True)


class IdempotencyStore:
    """Manages idempotency checking for event consumers"""

    def __init__(self, session: Session, consumer_name: str):
        self.session = session
        self.consumer_name = consumer_name
        self.retention_days = 7

    def is_processed(self, event_id: str) -> bool:
        """Check if event has already been processed"""
        try:
            statement = select(ProcessedEvent).where(
                ProcessedEvent.event_id == event_id,
                ProcessedEvent.consumer_name == self.consumer_name
            )
            result = self.session.exec(statement).first()
            return result is not None
        except Exception as e:
            logger.error(f"Error checking idempotency: {str(e)}", exc_info=True)
            return False

    def mark_processed(
        self,
        event_id: str,
        event_type: str,
        user_id: Optional[UUID] = None
    ) -> bool:
        """Mark event as processed"""
        try:
            if self.is_processed(event_id):
                return True

            record = ProcessedEvent(
                event_id=event_id,
                event_type=event_type,
                consumer_name=self.consumer_name,
                user_id=user_id
            )

            self.session.add(record)
            self.session.commit()
            return True
        except Exception as e:
            logger.error(f"Error marking event as processed: {str(e)}", exc_info=True)
            self.session.rollback()
            return False
