"""
Filter Service

Implements filtering functionality for tasks.
Supports filtering by priority, tags, due_date, category, and completion status.
"""

from typing import List, Optional
from sqlmodel import Session, select, and_, or_, col
from uuid import UUID
from datetime import datetime
from ..models.task import Task

class FilterService:
    """Service for filtering tasks"""

    @staticmethod
    def filter_tasks(
        session: Session,
        user_id: UUID,
        priority: Optional[str] = None,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        is_completed: Optional[bool] = None,
        due_before: Optional[datetime] = None,
        due_after: Optional[datetime] = None,
        has_due_date: Optional[bool] = None,
        parent_task_id: Optional[UUID] = None,
        limit: int = 100
    ) -> List[Task]:
        """
        Filter tasks by multiple criteria.

        Args:
            session: Database session
            user_id: User ID to filter by
            priority: Filter by priority (low, medium, high, urgent)
            category: Filter by category
            tags: Filter by tags (tasks must have at least one of these tags)
            is_completed: Filter by completion status
            due_before: Filter tasks due before this date
            due_after: Filter tasks due after this date
            has_due_date: Filter tasks that have/don't have a due date
            parent_task_id: Filter by parent task (subtasks)
            limit: Maximum number of results

        Returns:
            List of filtered tasks
        """
        conditions = [Task.user_id == user_id]

        # Priority filter
        if priority:
            conditions.append(Task.priority == priority)

        # Category filter
        if category:
            conditions.append(Task.category == category)

        # Completion status filter
        if is_completed is not None:
            conditions.append(Task.is_completed == is_completed)

        # Due date filters
        if due_before:
            conditions.append(Task.due_date < due_before)

        if due_after:
            conditions.append(Task.due_date > due_after)

        if has_due_date is not None:
            if has_due_date:
                conditions.append(Task.due_date.isnot(None))
            else:
                conditions.append(Task.due_date.is_(None))

        # Parent task filter
        if parent_task_id is not None:
            conditions.append(Task.parent_task_id == parent_task_id)

        # Build query
        statement = select(Task).where(and_(*conditions)).limit(limit)
        results = list(session.exec(statement).all())

        # Tag filter (post-query since we're using JSON array)
        if tags:
            tags_lower = [tag.lower() for tag in tags]
            results = [
                task for task in results
                if task.tags and any(
                    any(tag_lower in t.lower() for t in task.tags)
                    for tag_lower in tags_lower
                )
            ]

        return results[:limit]

    @staticmethod
    def get_overdue_tasks(
        session: Session,
        user_id: UUID,
        limit: int = 100
    ) -> List[Task]:
        """
        Get overdue tasks (due date in the past and not completed).

        Args:
            session: Database session
            user_id: User ID to filter by
            limit: Maximum number of results

        Returns:
            List of overdue tasks
        """
        now = datetime.utcnow()
        statement = select(Task).where(
            and_(
                Task.user_id == user_id,
                Task.is_completed == False,
                Task.due_date < now,
                Task.due_date.isnot(None)
            )
        ).limit(limit)

        return list(session.exec(statement).all())

    @staticmethod
    def get_upcoming_tasks(
        session: Session,
        user_id: UUID,
        days: int = 7,
        limit: int = 100
    ) -> List[Task]:
        """
        Get upcoming tasks (due within next N days).

        Args:
            session: Database session
            user_id: User ID to filter by
            days: Number of days to look ahead
            limit: Maximum number of results

        Returns:
            List of upcoming tasks
        """
        now = datetime.utcnow()
        future = now + timedelta(days=days)

        statement = select(Task).where(
            and_(
                Task.user_id == user_id,
                Task.is_completed == False,
                Task.due_date >= now,
                Task.due_date <= future,
                Task.due_date.isnot(None)
            )
        ).limit(limit)

        return list(session.exec(statement).all())


# Convenience functions
def filter_tasks(
    session: Session,
    user_id: UUID,
    **filters
) -> List[Task]:
    """Filter tasks by criteria"""
    return FilterService.filter_tasks(session, user_id, **filters)


def get_overdue_tasks(session: Session, user_id: UUID, limit: int = 100) -> List[Task]:
    """Get overdue tasks"""
    return FilterService.get_overdue_tasks(session, user_id, limit)


def get_upcoming_tasks(session: Session, user_id: UUID, days: int = 7, limit: int = 100) -> List[Task]:
    """Get upcoming tasks"""
    return FilterService.get_upcoming_tasks(session, user_id, days, limit)


# Import timedelta
from datetime import timedelta
