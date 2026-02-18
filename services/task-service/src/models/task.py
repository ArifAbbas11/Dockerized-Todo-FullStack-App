from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List
from enum import Enum

class PriorityEnum(str, Enum):
    """Task priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class Task(SQLModel, table=True):
    """Task entity - owned by task-service"""
    __tablename__ = "tasks"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(index=True, nullable=False)
    title: str = Field(max_length=500, nullable=False)
    description: Optional[str] = Field(default=None, max_length=5000)
    is_completed: bool = Field(default=False, index=True)

    # Advanced features
    due_date: Optional[datetime] = Field(default=None, index=True)
    priority: Optional[str] = Field(default=None, max_length=20, index=True)
    category: Optional[str] = Field(default=None, max_length=100, index=True)
    tags: List[str] = Field(default_factory=list, sa_column=Column(JSON))
    parent_task_id: Optional[UUID] = Field(default=None, foreign_key="tasks.id", index=True)
    recurrence_rule_id: Optional[UUID] = Field(default=None, index=True)

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "due_date": "2026-02-15T18:00:00Z",
                "priority": "medium",
                "category": "shopping",
                "tags": ["home", "errands"]
            }
        }

class TaskCreate(SQLModel):
    """Schema for creating a new task"""
    title: str = Field(max_length=500, min_length=1)
    description: Optional[str] = Field(default=None, max_length=5000)
    due_date: Optional[datetime] = None
    priority: Optional[PriorityEnum] = None
    category: Optional[str] = Field(default=None, max_length=100)
    tags: List[str] = Field(default_factory=list, max_items=10)
    parent_task_id: Optional[UUID] = None
    recurrence_rule_id: Optional[UUID] = None

class TaskUpdate(SQLModel):
    """Schema for updating an existing task"""
    title: Optional[str] = Field(default=None, max_length=500, min_length=1)
    description: Optional[str] = Field(default=None, max_length=5000)
    is_completed: Optional[bool] = None
    due_date: Optional[datetime] = None
    priority: Optional[PriorityEnum] = None
    category: Optional[str] = Field(default=None, max_length=100)
    tags: Optional[List[str]] = Field(default=None, max_items=10)
    parent_task_id: Optional[UUID] = None
    recurrence_rule_id: Optional[UUID] = None

class TaskResponse(SQLModel):
    """Schema for task responses"""
    id: UUID
    user_id: UUID
    title: str
    description: Optional[str]
    is_completed: bool
    due_date: Optional[datetime]
    priority: Optional[str]
    category: Optional[str]
    tags: List[str]
    parent_task_id: Optional[UUID]
    recurrence_rule_id: Optional[UUID]
    created_at: datetime
    updated_at: datetime
