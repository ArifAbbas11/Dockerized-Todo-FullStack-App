"""
Auto Scheduler Service

Automatically schedules reminders for tasks based on due dates and priorities.
"""

import logging
import os
from typing import Dict, Any, List, Optional
from uuid import UUID, uuid4
from datetime import datetime, timedelta, timezone
from sqlmodel import Session

from ..models.reminder import Reminder, ReminderStatus
from .dapr_actor_reminder import get_reminder_actor

logger = logging.getLogger(__name__)


class AutoSchedulerService:
    """
    Automatically schedules reminders for tasks.

    Rules:
    - Urgent priority: 1 hour before, 1 day before
    - High priority: 1 day before
    - Medium priority: 1 day before
    - Low priority: No automatic reminders
    """

    def __init__(self, session: Session):
        self.session = session

    async def schedule_automatic_reminders(
        self,
        user_id: UUID,
        task_id: UUID,
        task_title: str,
        due_date: datetime,
        priority: Optional[str]
    ) -> List[Reminder]:
        """
        Schedule automatic reminders based on task priority.

        Args:
            user_id: User ID
            task_id: Task ID
            task_title: Task title
            due_date: Task due date
            priority: Task priority (low, medium, high, urgent)

        Returns:
            List of created reminders
        """
        try:
            reminders = []
            now = datetime.now(timezone.utc)

            # Make due_date timezone-aware if it isn't already
            if due_date.tzinfo is None:
                due_date = due_date.replace(tzinfo=timezone.utc)

            # Determine reminder times based on priority
            reminder_offsets = self._get_reminder_offsets(priority)

            for offset_hours in reminder_offsets:
                reminder_time = due_date - timedelta(hours=offset_hours)

                # Only schedule if reminder time is in the future
                if reminder_time > now:
                    reminder = await self._create_reminder(
                        user_id=user_id,
                        task_id=task_id,
                        task_title=task_title,
                        reminder_time=reminder_time,
                        offset_hours=offset_hours
                    )

                    if reminder:
                        reminders.append(reminder)

            return reminders

        except Exception as e:
            logger.error(
                f"Error scheduling automatic reminders: {str(e)}",
                extra={
                    "task_id": str(task_id),
                    "error": str(e)
                },
                exc_info=True
            )
            return []

    def _get_reminder_offsets(self, priority: Optional[str]) -> List[int]:
        """
        Get reminder offset hours based on priority.

        Args:
            priority: Task priority

        Returns:
            List of hours before due date to send reminders
        """
        if priority == "urgent":
            return [1, 24]  # 1 hour and 1 day before
        elif priority == "high":
            return [24]  # 1 day before
        elif priority == "medium":
            return [24]  # 1 day before
        else:
            return []  # No automatic reminders for low priority

    async def _create_reminder(
        self,
        user_id: UUID,
        task_id: UUID,
        task_title: str,
        reminder_time: datetime,
        offset_hours: int
    ) -> Optional[Reminder]:
        """
        Create a reminder and schedule it via Dapr Jobs API.

        Args:
            user_id: User ID
            task_id: Task ID
            task_title: Task title
            reminder_time: When to send the reminder
            offset_hours: Hours before due date

        Returns:
            Created reminder
        """
        try:
            # Create reminder in database
            reminder = Reminder(
                user_id=user_id,
                task_id=task_id,
                reminder_time=reminder_time,
                message=f"Reminder: '{task_title}' is due in {offset_hours} hour{'s' if offset_hours != 1 else ''}",
                status=ReminderStatus.PENDING
            )

            self.session.add(reminder)
            self.session.commit()
            self.session.refresh(reminder)

            # Schedule via Dapr Actor Reminders
            scheduled = await self._schedule_via_dapr_actor(reminder)

            if not scheduled:
                # Mark as failed if scheduling didn't work
                reminder.status = ReminderStatus.FAILED
                self.session.add(reminder)
                self.session.commit()
                return None

            logger.info(
                f"Created automatic reminder {reminder.id} for task {task_id}",
                extra={
                    "reminder_id": str(reminder.id),
                    "task_id": str(task_id),
                    "reminder_time": reminder_time.isoformat()
                }
            )

            return reminder

        except Exception as e:
            logger.error(
                f"Error creating reminder: {str(e)}",
                extra={
                    "task_id": str(task_id),
                    "error": str(e)
                },
                exc_info=True
            )
            self.session.rollback()
            return None

    async def _schedule_via_dapr_actor(self, reminder: Reminder) -> bool:
        """
        Schedule reminder via Dapr Actor Reminders.

        Args:
            reminder: Reminder to schedule

        Returns:
            True if successful
        """
        try:
            # Get reminder actor
            actor = get_reminder_actor(reminder.id)

            # Schedule the reminder
            success = await actor.schedule_reminder(
                reminder_id=reminder.id,
                reminder_time=reminder.reminder_time,
                user_id=reminder.user_id,
                task_id=reminder.task_id,
                message=reminder.message or ""
            )

            if success:
                logger.info(
                    f"Scheduled reminder {reminder.id} via Dapr Actor Reminders",
                    extra={"reminder_id": str(reminder.id)}
                )
                return True
            else:
                logger.error(
                    f"Failed to schedule reminder {reminder.id} via Dapr Actor Reminders",
                    extra={"reminder_id": str(reminder.id)}
                )
                return False

        except Exception as e:
            logger.error(
                f"Error scheduling reminder via Dapr Actor: {str(e)}",
                extra={
                    "reminder_id": str(reminder.id),
                    "error": str(e)
                },
                exc_info=True
            )
            return False
