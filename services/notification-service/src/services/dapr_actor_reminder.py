"""
Dapr Actor for Reminder Scheduling

Uses Dapr Actor Reminders to schedule reminder deliveries.
This is the recommended Dapr-native approach for scheduled tasks.
"""

import logging
from datetime import datetime, timezone, timedelta
from typing import Optional
from uuid import UUID
import requests
import os

logger = logging.getLogger(__name__)

# Dapr configuration
DAPR_HTTP_PORT = os.getenv("DAPR_HTTP_PORT", "3500")
NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL", "http://localhost:8004")


class ReminderActor:
    """
    Dapr Actor for scheduling reminder deliveries.

    Each reminder gets its own actor instance that uses Dapr's
    built-in reminder feature to schedule the delivery callback.
    """

    def __init__(self, actor_id: str):
        self.actor_id = actor_id
        self.actor_type = "ReminderActor"

    async def schedule_reminder(
        self,
        reminder_id: UUID,
        reminder_time: datetime,
        user_id: UUID,
        task_id: UUID,
        message: str
    ) -> bool:
        """
        Schedule a reminder using Dapr Actor Reminders.

        Args:
            reminder_id: ID of the reminder
            reminder_time: When to deliver the reminder
            user_id: User ID
            task_id: Task ID
            message: Reminder message

        Returns:
            True if scheduled successfully
        """
        try:
            # Calculate due time from now
            now = datetime.now(timezone.utc)

            # Make reminder_time timezone-aware if it isn't already
            if reminder_time.tzinfo is None:
                reminder_time = reminder_time.replace(tzinfo=timezone.utc)

            # Calculate delay
            delay = reminder_time - now

            if delay.total_seconds() <= 0:
                logger.warning(
                    f"Reminder {reminder_id} time is in the past, skipping",
                    extra={"reminder_id": str(reminder_id)}
                )
                return False

            # Convert to ISO 8601 duration format (e.g., "PT1H30M" for 1 hour 30 minutes)
            due_time = self._format_duration(delay)

            # Dapr Actor Reminder payload
            reminder_data = {
                "dueTime": due_time,
                "period": "",  # Empty means one-time reminder
                "data": {
                    "reminder_id": str(reminder_id),
                    "user_id": str(user_id),
                    "task_id": str(task_id),
                    "message": message
                }
            }

            # Register reminder with Dapr Actor
            url = f"http://localhost:{DAPR_HTTP_PORT}/v1.0/actors/{self.actor_type}/{self.actor_id}/reminders/reminder-{reminder_id}"

            response = requests.put(
                url,
                json=reminder_data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )

            if response.status_code in [200, 201, 204]:
                logger.info(
                    f"Scheduled reminder {reminder_id} via Dapr Actor Reminders",
                    extra={
                        "reminder_id": str(reminder_id),
                        "due_time": due_time,
                        "actor_id": self.actor_id
                    }
                )
                return True
            else:
                logger.error(
                    f"Failed to schedule reminder via Dapr Actor: {response.status_code} - {response.text}",
                    extra={
                        "reminder_id": str(reminder_id),
                        "status_code": response.status_code,
                        "response": response.text
                    }
                )
                return False

        except Exception as e:
            logger.error(
                f"Error scheduling reminder via Dapr Actor: {str(e)}",
                extra={
                    "reminder_id": str(reminder_id),
                    "error": str(e)
                },
                exc_info=True
            )
            return False

    def _format_duration(self, delta: timedelta) -> str:
        """
        Format timedelta as ISO 8601 duration string.

        Args:
            delta: Time delta

        Returns:
            ISO 8601 duration string (e.g., "PT1H30M")
        """
        total_seconds = int(delta.total_seconds())

        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60

        parts = []
        if hours > 0:
            parts.append(f"{hours}H")
        if minutes > 0:
            parts.append(f"{minutes}M")
        if seconds > 0 or not parts:
            parts.append(f"{seconds}S")

        return "PT" + "".join(parts)

    async def cancel_reminder(self, reminder_id: UUID) -> bool:
        """
        Cancel a scheduled reminder.

        Args:
            reminder_id: ID of the reminder to cancel

        Returns:
            True if cancelled successfully
        """
        try:
            url = f"http://localhost:{DAPR_HTTP_PORT}/v1.0/actors/{self.actor_type}/{self.actor_id}/reminders/reminder-{reminder_id}"

            response = requests.delete(url, timeout=10)

            if response.status_code in [200, 204]:
                logger.info(
                    f"Cancelled reminder {reminder_id}",
                    extra={"reminder_id": str(reminder_id)}
                )
                return True
            else:
                logger.warning(
                    f"Could not cancel reminder {reminder_id}: {response.status_code}",
                    extra={"reminder_id": str(reminder_id)}
                )
                return False

        except Exception as e:
            logger.warning(
                f"Error cancelling reminder {reminder_id}: {str(e)}",
                extra={"reminder_id": str(reminder_id)}
            )
            return False


def get_reminder_actor(reminder_id: UUID) -> ReminderActor:
    """
    Get or create a ReminderActor instance.

    Args:
        reminder_id: Reminder ID to use as actor ID

    Returns:
        ReminderActor instance
    """
    return ReminderActor(actor_id=str(reminder_id))
