"""
Audit Log Model

Stores all events for audit trail and compliance.
"""

from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON, Text
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, Dict, Any


class AuditLog(SQLModel, table=True):
    """
    Audit log entry for all system events.

    Stores complete event data for:
    - Compliance and regulatory requirements
    - Security auditing
    - Debugging and troubleshooting
    - Analytics and reporting
    """
    __tablename__ = "audit_logs"

    id: UUID = Field(default_factory=uuid4, primary_key=True)

    # Event identification
    event_id: str = Field(index=True, unique=True)
    event_type: str = Field(index=True)

    # Event context
    user_id: UUID = Field(index=True)
    timestamp: datetime = Field(index=True)

    # Event payload (full event data as JSON)
    payload: Dict[str, Any] = Field(sa_column=Column(JSON, nullable=False))

    # Metadata
    service: str = Field(index=True)
    version: str

    # Audit metadata
    logged_at: datetime = Field(default_factory=datetime.utcnow, index=True)

    class Config:
        json_schema_extra = {
            "example": {
                "event_id": "550e8400-e29b-41d4-a716-446655440000",
                "event_type": "task.created",
                "user_id": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2026-02-12T10:30:00Z",
                "payload": {
                    "task_id": "789e0123-e45b-67c8-d901-234567890abc",
                    "title": "Buy groceries"
                },
                "service": "task-service",
                "version": "1.0.0"
            }
        }


class AuditLogResponse(SQLModel):
    """Schema for audit log responses"""
    id: UUID
    event_id: str
    event_type: str
    user_id: UUID
    timestamp: datetime
    payload: Dict[str, Any]
    service: str
    version: str
    logged_at: datetime
