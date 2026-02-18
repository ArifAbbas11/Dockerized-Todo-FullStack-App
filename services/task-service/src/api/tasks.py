"""
Task API Endpoints

Handles CRUD operations for tasks with advanced features.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from ..database import get_session
from ..models.task import Task, TaskCreate, TaskUpdate, TaskResponse
from ..services.date_parser import parse_date
from ..services.search import search_tasks, search_by_tag
from ..services.filter import filter_tasks, get_overdue_tasks, get_upcoming_tasks
from ..services.sort import sort_tasks, get_tasks_by_importance
from ..middleware.auth import get_current_user
from ..events.publisher import get_event_publisher

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", status_code=201)
async def create_task(
    task_data: TaskCreate,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """
    Create a new task with advanced features.

    Supports:
    - Due dates (absolute or natural language like "tomorrow", "next Friday")
    - Priorities (low, medium, high, urgent)
    - Categories
    - Tags (max 10)
    - Subtasks (parent_task_id)
    - Recurring tasks (recurrence_rule_id)
    """
    user_id = UUID(current_user["user_id"])

    # Validate parent task exists if provided
    if task_data.parent_task_id:
        parent_task = session.get(Task, task_data.parent_task_id)
        if not parent_task or parent_task.user_id != user_id:
            raise HTTPException(status_code=404, detail="Parent task not found")

    # Create task
    task = Task(
        user_id=user_id,
        title=task_data.title,
        description=task_data.description,
        due_date=task_data.due_date,
        priority=task_data.priority.value if task_data.priority else None,
        category=task_data.category,
        tags=task_data.tags,
        parent_task_id=task_data.parent_task_id,
        recurrence_rule_id=task_data.recurrence_rule_id
    )

    session.add(task)
    session.commit()
    session.refresh(task)

    # Publish task.created event
    publisher = get_event_publisher()
    publisher.publish_task_created(
        user_id=user_id,
        task_id=task.id,
        title=task.title,
        description=task.description,
        due_date=task.due_date,
        priority=task.priority,
        category=task.category,
        tags=task.tags,
        parent_task_id=task.parent_task_id,
        recurrence_rule_id=task.recurrence_rule_id
    )

    return {
        "data": {
            "task": TaskResponse.model_validate(task)
        },
        "message": "Task created successfully",
        "error": None
    }


@router.get("/", response_model=List[TaskResponse])
async def get_tasks(
    # Search parameters
    search: Optional[str] = Query(None, description="Search query"),
    tag: Optional[str] = Query(None, description="Filter by tag"),

    # Filter parameters
    priority: Optional[str] = Query(None, description="Filter by priority"),
    category: Optional[str] = Query(None, description="Filter by category"),
    is_completed: Optional[bool] = Query(None, description="Filter by completion status"),
    has_due_date: Optional[bool] = Query(None, description="Filter tasks with/without due date"),
    parent_task_id: Optional[UUID] = Query(None, description="Filter by parent task (subtasks)"),

    # Sort parameters
    sort_by: str = Query("created_at", description="Sort by field"),
    ascending: bool = Query(False, description="Sort ascending"),

    # Special filters
    overdue: bool = Query(False, description="Get overdue tasks only"),
    upcoming_days: Optional[int] = Query(None, description="Get tasks due in next N days"),
    by_importance: bool = Query(False, description="Sort by importance (priority + due date)"),

    # Pagination
    limit: int = Query(100, le=1000),

    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """
    Get tasks with advanced search, filter, and sort capabilities.

    Examples:
    - GET /tasks?search=groceries
    - GET /tasks?tag=urgent&priority=high
    - GET /tasks?sort_by=due_date&ascending=true
    - GET /tasks?overdue=true
    - GET /tasks?upcoming_days=7
    - GET /tasks?by_importance=true
    """
    user_id = UUID(current_user["user_id"])

    # Special filters take precedence
    if overdue:
        return get_overdue_tasks(session, user_id, limit)

    if upcoming_days:
        return get_upcoming_tasks(session, user_id, upcoming_days, limit)

    if by_importance:
        return get_tasks_by_importance(session, user_id, limit)

    # Search
    if search:
        return search_tasks(session, user_id, search, limit)

    if tag:
        return search_by_tag(session, user_id, tag, limit)

    # Filter
    if any([priority, category, is_completed is not None, has_due_date is not None, parent_task_id]):
        return filter_tasks(
            session,
            user_id,
            priority=priority,
            category=category,
            is_completed=is_completed,
            has_due_date=has_due_date,
            parent_task_id=parent_task_id,
            limit=limit
        )

    # Default: sort by specified field
    return sort_tasks(session, user_id, sort_by, ascending, limit)


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """Get a specific task by ID"""
    user_id = UUID(current_user["user_id"])

    task = session.get(Task, task_id)
    if not task or task.user_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")

    return task


@router.patch("/{task_id}")
async def update_task(
    task_id: UUID,
    task_data: TaskUpdate,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """Update a task"""
    user_id = UUID(current_user["user_id"])

    task = session.get(Task, task_id)
    if not task or task.user_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")

    # Update fields
    update_data = task_data.model_dump(exclude_unset=True)

    # Convert priority enum to string
    if "priority" in update_data and update_data["priority"]:
        update_data["priority"] = update_data["priority"].value

    # Track changes for event
    changes = {}
    for key, value in update_data.items():
        if hasattr(task, key) and getattr(task, key) != value:
            changes[key] = value
        setattr(task, key, value)

    task.updated_at = datetime.utcnow()

    session.add(task)
    session.commit()
    session.refresh(task)

    # Publish appropriate event
    publisher = get_event_publisher()

    # If task was marked as completed, publish task.completed event
    if "is_completed" in changes and changes["is_completed"] is True:
        publisher.publish_task_completed(
            user_id=user_id,
            task_id=task.id,
            title=task.title,
            recurrence_rule_id=task.recurrence_rule_id,
            completed_at=datetime.utcnow()
        )

    # Always publish task.updated event if there were changes
    if changes:
        publisher.publish_task_updated(
            user_id=user_id,
            task_id=task.id,
            changes=changes
        )

    return {
        "data": {
            "task": TaskResponse.model_validate(task)
        },
        "message": "Task updated successfully",
        "error": None
    }


@router.patch("/{task_id}/toggle")
async def toggle_task(
    task_id: UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """Toggle task completion status"""
    user_id = UUID(current_user["user_id"])

    task = session.get(Task, task_id)
    if not task or task.user_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")

    # Toggle completion status
    task.is_completed = not task.is_completed
    task.updated_at = datetime.utcnow()

    session.add(task)
    session.commit()
    session.refresh(task)

    # Publish appropriate event
    publisher = get_event_publisher()

    if task.is_completed:
        publisher.publish_task_completed(
            user_id=user_id,
            task_id=task.id,
            title=task.title,
            recurrence_rule_id=task.recurrence_rule_id,
            completed_at=datetime.utcnow()
        )

    # Always publish task.updated event
    publisher.publish_task_updated(
        user_id=user_id,
        task_id=task.id,
        changes={"is_completed": task.is_completed}
    )

    return {
        "data": {
            "task": TaskResponse.model_validate(task)
        },
        "message": "Task updated successfully",
        "error": None
    }


@router.delete("/{task_id}", status_code=204)
async def delete_task(
    task_id: UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """Delete a task"""
    user_id = UUID(current_user["user_id"])

    task = session.get(Task, task_id)
    if not task or task.user_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")

    # Store task info before deletion
    task_title = task.title

    session.delete(task)
    session.commit()

    # Publish task.deleted event
    publisher = get_event_publisher()
    publisher.publish_task_deleted(
        user_id=user_id,
        task_id=task_id,
        title=task_title
    )

    return None


@router.post("/parse-date")
async def parse_natural_language_date(
    text: str = Query(..., description="Natural language date expression"),
    current_user: dict = Depends(get_current_user)
):
    """
    Parse natural language date expression.

    Examples:
    - "tomorrow"
    - "next Friday"
    - "in 3 days"
    - "next week"
    """
    parsed_date = parse_date(text)

    if not parsed_date:
        raise HTTPException(status_code=400, detail="Could not parse date expression")

    return {
        "input": text,
        "parsed_date": parsed_date.isoformat(),
        "timestamp": parsed_date.timestamp()
    }
