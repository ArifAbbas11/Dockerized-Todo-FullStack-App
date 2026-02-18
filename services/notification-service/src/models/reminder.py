from sqlmodel import SQLModel, Field
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional
from enum import Enum

class ReminderStatus(str, Enum):
    """Reminder status types"""
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"

class Reminder(SQLModel, table=True):
    """Reminder entity - owned by notification-service"""
    __tablename__ = "reminders"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(index=True, nullable=False)
    task_id: UUID = Field(index=True, nullable=False)

    # Reminder scheduling
    reminder_time: datetime = Field(nullable=False, index=True)
    message: Optional[str] = Field(default=None)
    notification_sent: bool = Field(default=False, index=True)
    sent_at: Optional[datetime] = Field(default=None)
    status: Optional[str] = Field(default="pending")

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "task_id": "789e0123-e45b-67c8-d901-234567890abc",
                "reminder_time": "2026-02-15T09:00:00Z"
            }
        }

class ReminderCreate(SQLModel):
    """Schema for creating a new reminder"""
    task_id: UUID
    reminder_time: datetime

    def validate_future_time(self):
        """Validate reminder_time is in the future"""
        from datetime import timezone
        now = datetime.now(timezone.utc)
        # Make reminder_time timezone-aware if it isn't already
        reminder_time = self.reminder_time
        if reminder_time.tzinfo is None:
            reminder_time = reminder_time.replace(tzinfo=timezone.utc)

        if reminder_time <= now:
            raise ValueError("reminder_time must be in the future")
        return self

class ReminderUpdate(SQLModel):
    """Schema for updating an existing reminder"""
    reminder_time: Optional[datetime] = None
    notification_sent: Optional[bool] = None

class ReminderResponse(SQLModel):
    """Schema for reminder responses"""
    id: UUID
    user_id: UUID
    task_id: UUID
    reminder_time: datetime
    notification_sent: bool
    sent_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
