"""
Instance Generator Service

Generates new task instances based on recurrence rules.
"""

import logging
import os
from typing import Dict, Any, Optional
from uuid import UUID
from datetime import datetime, timedelta
from sqlmodel import Session, select
import requests

from ..models.recurrence_rule import RecurrenceRule, RecurrencePattern

logger = logging.getLogger(__name__)

# Task service configuration
TASK_SERVICE_URL = os.getenv("TASK_SERVICE_URL", "http://localhost:8001")


class InstanceGeneratorService:
    """
    Generates new task instances based on recurrence rules.

    Responsibilities:
    - Calculate next occurrence date
    - Create new task via task-service API
    - Handle timezone conversions
    - Skip logic for holidays/weekends (future enhancement)
    """

    def __init__(self, session: Session):
        self.session = session

    async def generate_next_instance(
        self,
        user_id: UUID,
        completed_task_id: UUID,
        recurrence_rule_id: UUID,
        completed_at: datetime
    ) -> Optional[Dict[str, Any]]:
        """
        Generate next task instance based on recurrence rule.

        Args:
            user_id: User ID
            completed_task_id: ID of the completed task
            recurrence_rule_id: Recurrence rule ID
            completed_at: When the task was completed

        Returns:
            New task data if successful, None otherwise
        """
        try:
            # Fetch recurrence rule
            rule = self.session.get(RecurrenceRule, recurrence_rule_id)
            if not rule or rule.user_id != user_id:
                logger.error(f"Recurrence rule {recurrence_rule_id} not found")
                return None

            # Check if rule is still active
            if rule.end_date and completed_at >= rule.end_date:
                logger.info(f"Recurrence rule {recurrence_rule_id} has ended")
                return None

            # Calculate next occurrence
            next_due_date = self._calculate_next_occurrence(rule, completed_at)

            if not next_due_date:
                logger.warning(f"Could not calculate next occurrence for rule {recurrence_rule_id}")
                return None

            # Create new task via task-service API
            new_task = await self._create_task_instance(
                user_id=user_id,
                rule=rule,
                due_date=next_due_date,
                parent_task_id=completed_task_id
            )

            return new_task

        except Exception as e:
            logger.error(
                f"Error generating next instance: {str(e)}",
                extra={
                    "recurrence_rule_id": str(recurrence_rule_id),
                    "error": str(e)
                },
                exc_info=True
            )
            return None

    def _calculate_next_occurrence(
        self,
        rule: RecurrenceRule,
        from_date: datetime
    ) -> Optional[datetime]:
        """
        Calculate next occurrence date based on recurrence pattern.

        Args:
            rule: Recurrence rule
            from_date: Calculate from this date

        Returns:
            Next occurrence date
        """
        try:
            if rule.pattern == RecurrencePattern.DAILY:
                return from_date + timedelta(days=rule.interval)

            elif rule.pattern == RecurrencePattern.WEEKLY:
                return from_date + timedelta(weeks=rule.interval)

            elif rule.pattern == RecurrencePattern.MONTHLY:
                # Add months (approximate - use same day of month)
                next_month = from_date.month + rule.interval
                next_year = from_date.year + (next_month - 1) // 12
                next_month = ((next_month - 1) % 12) + 1

                # Handle day overflow (e.g., Jan 31 -> Feb 28)
                try:
                    return from_date.replace(year=next_year, month=next_month)
                except ValueError:
                    # Day doesn't exist in target month, use last day of month
                    import calendar
                    last_day = calendar.monthrange(next_year, next_month)[1]
                    return from_date.replace(year=next_year, month=next_month, day=last_day)

            elif rule.pattern == RecurrencePattern.YEARLY:
                return from_date.replace(year=from_date.year + rule.interval)

            else:
                logger.error(f"Unknown recurrence pattern: {rule.pattern}")
                return None

        except Exception as e:
            logger.error(f"Error calculating next occurrence: {str(e)}", exc_info=True)
            return None

    async def _create_task_instance(
        self,
        user_id: UUID,
        rule: RecurrenceRule,
        due_date: datetime,
        parent_task_id: UUID
    ) -> Optional[Dict[str, Any]]:
        """
        Create new task instance via task-service API.

        Args:
            user_id: User ID
            rule: Recurrence rule
            due_date: Due date for new task
            parent_task_id: ID of parent task

        Returns:
            Created task data
        """
        try:
            # Fetch original task to use as template
            from ..models.task import Task
            original_task = self.session.get(Task, rule.task_id)

            if not original_task:
                logger.error(f"Original task {rule.task_id} not found")
                return None

            # Prepare task data based on original task
            task_data = {
                "title": original_task.title,
                "description": original_task.description,
                "due_date": due_date.isoformat() + "Z",
                "priority": original_task.priority,
                "category": original_task.category,
                "tags": original_task.tags,
                "parent_task_id": str(parent_task_id),
                "recurrence_rule_id": str(rule.id)
            }

            # Call task-service API
            # Note: In production, use Dapr service invocation
            response = requests.post(
                f"{TASK_SERVICE_URL}/tasks",
                json=task_data,
                headers={
                    "Authorization": f"Bearer {self._get_service_token(user_id)}",
                    "Content-Type": "application/json"
                },
                timeout=5
            )

            if response.status_code == 201:
                new_task = response.json()
                logger.info(
                    f"Created new task instance {new_task['id']}",
                    extra={
                        "task_id": new_task["id"],
                        "recurrence_rule_id": str(rule.id),
                        "due_date": due_date.isoformat()
                    }
                )
                return new_task
            else:
                logger.error(
                    f"Failed to create task instance: {response.status_code} - {response.text}",
                    extra={
                        "status_code": response.status_code,
                        "response": response.text
                    }
                )
                return None

        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling task-service: {str(e)}", exc_info=True)
            return None

    def _get_service_token(self, user_id: UUID) -> str:
        """
        Get service-to-service authentication token.

        In production, this should use proper service authentication.
        For now, we'll use a simplified approach.
        """
        # TODO: Implement proper service-to-service auth
        # For now, return a placeholder that the task-service should accept
        return f"service-token-{user_id}"
