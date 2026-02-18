from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List
from enum import Enum

class FrequencyEnum(str, Enum):
    """Recurrence frequency types"""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"

class RecurrencePattern(str, Enum):
    """Recurrence pattern types (alias for FrequencyEnum)"""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"

class RecurrenceRule(SQLModel, table=True):
    """RecurrenceRule entity - owned by recurring-service"""
    __tablename__ = "recurrence_rules"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(index=True, nullable=False)
    task_id: UUID = Field(unique=True, nullable=False)

    # Recurrence pattern
    frequency: str = Field(max_length=20, nullable=False)
    interval: int = Field(default=1, ge=1)  # Every N days/weeks/months
    days_of_week: Optional[List[int]] = Field(default=None, sa_column=Column(JSON))  # For weekly: [0-6]
    day_of_month: Optional[int] = Field(default=None, ge=1, le=31)  # For monthly: 1-31

    # End condition
    end_date: Optional[datetime] = Field(default=None)

    # Tracking
    last_generated_at: Optional[datetime] = Field(default=None)

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "task_id": "789e0123-e45b-67c8-d901-234567890abc",
                "frequency": "weekly",
                "interval": 1,
                "days_of_week": [1, 3, 5]  # Monday, Wednesday, Friday
            }
        }

class RecurrenceRuleCreate(SQLModel):
    """Schema for creating a new recurrence rule"""
    task_id: UUID
    frequency: FrequencyEnum
    interval: int = Field(default=1, ge=1)
    days_of_week: Optional[List[int]] = Field(default=None, max_items=7)
    day_of_month: Optional[int] = Field(default=None, ge=1, le=31)
    end_date: Optional[datetime] = None

    def validate_days_of_week(self):
        """Validate days_of_week are in range 0-6"""
        if self.days_of_week:
            if not all(0 <= day <= 6 for day in self.days_of_week):
                raise ValueError("days_of_week must be integers between 0 and 6")
        return self

class RecurrenceRuleUpdate(SQLModel):
    """Schema for updating an existing recurrence rule"""
    frequency: Optional[FrequencyEnum] = None
    interval: Optional[int] = Field(default=None, ge=1)
    days_of_week: Optional[List[int]] = Field(default=None, max_items=7)
    day_of_month: Optional[int] = Field(default=None, ge=1, le=31)
    end_date: Optional[datetime] = None

class RecurrenceRuleResponse(SQLModel):
    """Schema for recurrence rule responses"""
    id: UUID
    user_id: UUID
    task_id: UUID
    frequency: str
    interval: int
    days_of_week: Optional[List[int]]
    day_of_month: Optional[int]
    end_date: Optional[datetime]
    last_generated_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
