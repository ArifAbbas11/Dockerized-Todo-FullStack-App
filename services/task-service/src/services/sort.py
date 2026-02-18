"""
Sort Service

Implements sorting functionality for tasks.
Supports sorting by due_date, priority, created_at, updated_at, and title.
"""

from typing import List
from sqlmodel import Session, select, col
from uuid import UUID
from ..models.task import Task

class SortService:
    """Service for sorting tasks"""

    # Priority order mapping
    PRIORITY_ORDER = {
        'urgent': 4,
        'high': 3,
        'medium': 2,
        'low': 1,
        None: 0
    }

    @staticmethod
    def sort_tasks(
        session: Session,
        user_id: UUID,
        sort_by: str = 'created_at',
        ascending: bool = True,
        limit: int = 100
    ) -> List[Task]:
        """
        Sort tasks by specified field.

        Args:
            session: Database session
            user_id: User ID to filter by
            sort_by: Field to sort by (due_date, priority, created_at, updated_at, title)
            ascending: Sort in ascending order (True) or descending (False)
            limit: Maximum number of results

        Returns:
            List of sorted tasks
        """
        # Build base query
        statement = select(Task).where(Task.user_id == user_id)

        # Apply sorting
        if sort_by == 'due_date':
            # Put tasks without due dates at the end
            if ascending:
                statement = statement.order_by(
                    col(Task.due_date).asc().nullslast(),
                    col(Task.created_at).desc()
                )
            else:
                statement = statement.order_by(
                    col(Task.due_date).desc().nullslast(),
                    col(Task.created_at).desc()
                )

        elif sort_by == 'priority':
            # Custom priority sorting requires post-query processing
            statement = statement.order_by(col(Task.created_at).desc())
            results = list(session.exec(statement).all())
            return SortService._sort_by_priority(results, ascending)[:limit]

        elif sort_by == 'created_at':
            if ascending:
                statement = statement.order_by(col(Task.created_at).asc())
            else:
                statement = statement.order_by(col(Task.created_at).desc())

        elif sort_by == 'updated_at':
            if ascending:
                statement = statement.order_by(col(Task.updated_at).asc())
            else:
                statement = statement.order_by(col(Task.updated_at).desc())

        elif sort_by == 'title':
            if ascending:
                statement = statement.order_by(col(Task.title).asc())
            else:
                statement = statement.order_by(col(Task.title).desc())

        else:
            # Default to created_at descending
            statement = statement.order_by(col(Task.created_at).desc())

        statement = statement.limit(limit)
        return list(session.exec(statement).all())

    @staticmethod
    def _sort_by_priority(tasks: List[Task], ascending: bool = True) -> List[Task]:
        """
        Sort tasks by priority using custom order.

        Args:
            tasks: List of tasks to sort
            ascending: Sort in ascending order (low to urgent) or descending (urgent to low)

        Returns:
            Sorted list of tasks
        """
        def priority_key(task: Task):
            priority_value = SortService.PRIORITY_ORDER.get(task.priority, 0)
            return priority_value

        return sorted(tasks, key=priority_key, reverse=not ascending)

    @staticmethod
    def get_tasks_sorted_by_importance(
        session: Session,
        user_id: UUID,
        limit: int = 100
    ) -> List[Task]:
        """
        Get tasks sorted by importance (combination of priority and due date).

        Importance ranking:
        1. Urgent + overdue
        2. High + overdue
        3. Urgent + due soon
        4. High + due soon
        5. Medium + overdue
        6. Medium + due soon
        7. Low + overdue
        8. Low + due soon
        9. Everything else by created_at

        Args:
            session: Database session
            user_id: User ID to filter by
            limit: Maximum number of results

        Returns:
            List of tasks sorted by importance
        """
        from datetime import datetime, timedelta

        statement = select(Task).where(Task.user_id == user_id)
        tasks = list(session.exec(statement).all())

        now = datetime.utcnow()
        soon_threshold = now + timedelta(days=3)

        def importance_score(task: Task) -> tuple:
            """Calculate importance score for sorting"""
            priority_value = SortService.PRIORITY_ORDER.get(task.priority, 0)

            # Check if overdue or due soon
            is_overdue = task.due_date and task.due_date < now and not task.is_completed
            is_due_soon = task.due_date and now <= task.due_date <= soon_threshold and not task.is_completed

            # Calculate score (higher = more important)
            if is_overdue:
                urgency = 2
            elif is_due_soon:
                urgency = 1
            else:
                urgency = 0

            # Combine priority and urgency
            # Return tuple for sorting: (urgency, priority, -created_at_timestamp)
            # Negative timestamp so newer tasks come first within same priority/urgency
            return (
                -urgency,  # Negative so higher urgency comes first
                -priority_value,  # Negative so higher priority comes first
                -task.created_at.timestamp()  # Negative so newer comes first
            )

        sorted_tasks = sorted(tasks, key=importance_score)
        return sorted_tasks[:limit]


# Convenience functions
def sort_tasks(
    session: Session,
    user_id: UUID,
    sort_by: str = 'created_at',
    ascending: bool = True,
    limit: int = 100
) -> List[Task]:
    """Sort tasks by field"""
    return SortService.sort_tasks(session, user_id, sort_by, ascending, limit)


def get_tasks_by_importance(session: Session, user_id: UUID, limit: int = 100) -> List[Task]:
    """Get tasks sorted by importance"""
    return SortService.get_tasks_sorted_by_importance(session, user_id, limit)
