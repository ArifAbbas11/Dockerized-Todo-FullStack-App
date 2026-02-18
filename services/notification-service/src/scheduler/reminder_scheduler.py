"""
Reminder Scheduler

Integrates with Dapr Jobs API to schedule reminder notifications.
"""

import httpx
import os
from datetime import datetime
from typing import Optional
from uuid import UUID

from ..models.reminder import Reminder


class ReminderScheduler:
    """Scheduler for reminder notifications using Dapr Jobs API"""

    def __init__(self):
        self.dapr_http_port = os.getenv("DAPR_HTTP_PORT", "3500")
        self.dapr_url = f"http://localhost:{self.dapr_http_port}"
        self.app_id = os.getenv("APP_ID", "notification-service")

    async def schedule_reminder(self, reminder: Reminder) -> bool:
        """
        Schedule a reminder using Dapr Jobs API.

        Args:
            reminder: Reminder object to schedule

        Returns:
            True if scheduled successfully

        Raises:
            Exception if scheduling fails
        """
        job_name = f"reminder-{reminder.id}"

        # Calculate schedule time
        schedule_time = reminder.reminder_time.isoformat()

        # Prepare job payload
        job_data = {
            "reminder_id": str(reminder.id),
            "user_id": str(reminder.user_id),
            "task_id": str(reminder.task_id),
            "reminder_time": schedule_time
        }

        # Dapr Jobs API payload
        payload = {
            "schedule": f"@once {schedule_time}",  # Run once at specific time
            "data": job_data,
            "dueTime": schedule_time
        }

        # Schedule job via Dapr
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.dapr_url}/v1.0-alpha1/jobs/{job_name}",
                    json=payload,
                    timeout=10.0
                )
                response.raise_for_status()
                return True
            except httpx.HTTPError as e:
                raise Exception(f"Failed to schedule reminder via Dapr: {str(e)}")

    async def cancel_reminder(self, reminder: Reminder) -> bool:
        """
        Cancel a scheduled reminder.

        Args:
            reminder: Reminder object to cancel

        Returns:
            True if cancelled successfully
        """
        job_name = f"reminder-{reminder.id}"

        async with httpx.AsyncClient() as client:
            try:
                response = await client.delete(
                    f"{self.dapr_url}/v1.0-alpha1/jobs/{job_name}",
                    timeout=10.0
                )
                response.raise_for_status()
                return True
            except httpx.HTTPError as e:
                # Job might not exist, which is fine
                return False

    async def get_reminder_status(self, reminder_id: UUID) -> Optional[dict]:
        """
        Get the status of a scheduled reminder.

        Args:
            reminder_id: Reminder ID

        Returns:
            Job status dict or None if not found
        """
        job_name = f"reminder-{reminder_id}"

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.dapr_url}/v1.0-alpha1/jobs/{job_name}",
                    timeout=10.0
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError:
                return None


# Global scheduler instance
_scheduler = ReminderScheduler()


# Convenience functions
async def schedule_reminder(reminder: Reminder) -> bool:
    """Schedule a reminder"""
    return await _scheduler.schedule_reminder(reminder)


async def cancel_reminder(reminder: Reminder) -> bool:
    """Cancel a reminder"""
    return await _scheduler.cancel_reminder(reminder)


async def get_reminder_status(reminder_id: UUID) -> Optional[dict]:
    """Get reminder status"""
    return await _scheduler.get_reminder_status(reminder_id)
