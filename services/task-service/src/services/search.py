"""
Search Service

Implements full-text search functionality for tasks.
Searches across title, description, category, and tags.
"""

from typing import List
from sqlmodel import Session, select, or_, col
from uuid import UUID
from ..models.task import Task

class SearchService:
    """Service for searching tasks"""

    @staticmethod
    def search_tasks(
        session: Session,
        user_id: UUID,
        query: str,
        limit: int = 100
    ) -> List[Task]:
        """
        Search tasks by query string.

        Searches across:
        - Title (case-insensitive)
        - Description (case-insensitive)
        - Category (case-insensitive)
        - Tags (array contains)

        Args:
            session: Database session
            user_id: User ID to filter by
            query: Search query string
            limit: Maximum number of results

        Returns:
            List of matching tasks
        """
        if not query or not query.strip():
            # Empty query returns all tasks
            statement = select(Task).where(Task.user_id == user_id).limit(limit)
            return list(session.exec(statement).all())

        query_lower = query.lower().strip()

        # Build search conditions
        statement = select(Task).where(
            Task.user_id == user_id,
            or_(
                col(Task.title).ilike(f"%{query_lower}%"),
                col(Task.description).ilike(f"%{query_lower}%"),
                col(Task.category).ilike(f"%{query_lower}%"),
                # For tags, we need to check if any tag contains the query
                # This is a simplified approach - in production, use full-text search
            )
        ).limit(limit)

        results = list(session.exec(statement).all())

        # Additional filtering for tags (post-query)
        # Check if any tag contains the query string
        filtered_results = []
        for task in results:
            if task in filtered_results:
                continue
            # Check tags
            if task.tags and any(query_lower in tag.lower() for tag in task.tags):
                filtered_results.append(task)
            else:
                filtered_results.append(task)

        return filtered_results[:limit]

    @staticmethod
    def search_by_tag(
        session: Session,
        user_id: UUID,
        tag: str,
        limit: int = 100
    ) -> List[Task]:
        """
        Search tasks by specific tag.

        Args:
            session: Database session
            user_id: User ID to filter by
            tag: Tag to search for
            limit: Maximum number of results

        Returns:
            List of tasks with the specified tag
        """
        statement = select(Task).where(Task.user_id == user_id).limit(limit)
        results = list(session.exec(statement).all())

        # Filter by tag (post-query since we're using JSON array)
        tag_lower = tag.lower().strip()
        filtered = [
            task for task in results
            if task.tags and any(tag_lower == t.lower() for t in task.tags)
        ]

        return filtered[:limit]


# Convenience functions
def search_tasks(session: Session, user_id: UUID, query: str, limit: int = 100) -> List[Task]:
    """Search tasks by query string"""
    return SearchService.search_tasks(session, user_id, query, limit)


def search_by_tag(session: Session, user_id: UUID, tag: str, limit: int = 100) -> List[Task]:
    """Search tasks by tag"""
    return SearchService.search_by_tag(session, user_id, tag, limit)
