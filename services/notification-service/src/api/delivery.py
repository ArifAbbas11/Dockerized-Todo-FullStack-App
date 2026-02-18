"""
Reminder Delivery API Endpoint

Handles reminder delivery callbacks from Dapr Jobs API.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import Dict, Any
from uuid import UUID
import logging
import httpx

from ..database import get_session
from ..models.reminder import Reminder
from ..services.email_service import get_email_service
from ..services.user_service_client import get_user_service_client

router = APIRouter(prefix="/delivery", tags=["delivery"])
logger = logging.getLogger(__name__)


@router.post("/reminder/{reminder_id}")
async def deliver_reminder(
    reminder_id: UUID,
    session: Session = Depends(get_session)
):
    """
    Deliver a reminder notification.

    This endpoint is called by Dapr Jobs API when a reminder is due.
    It sends an email notification to the user.

    Args:
        reminder_id: ID of the reminder to deliver
    """
    try:
        # Get reminder from database
        reminder = session.get(Reminder, reminder_id)
        if not reminder:
            logger.error(f"Reminder {reminder_id} not found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reminder not found"
            )

        # Check if already sent
        if reminder.notification_sent:
            logger.info(f"Reminder {reminder_id} already sent, skipping")
            return {
                "status": "skipped",
                "message": "Reminder already sent",
                "reminder_id": str(reminder_id)
            }

        # Get user email using user service client with database fallback
        user_service_client = get_user_service_client()
        user_email = await user_service_client.get_user_email_with_fallback(
            reminder.user_id,
            session
        )

        if not user_email:
            logger.error(f"User email not found for user {reminder.user_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User email not found"
            )

        # Get task details (we'll need to fetch from task service)
        # For now, use the message from the reminder or a default title
        task_title = reminder.message or f"Task {reminder.task_id}"

        # Send email notification
        email_service = get_email_service()
        success = email_service.send_reminder_email(
            to_email=user_email,
            task_title=task_title,
            task_id=str(reminder.task_id),
            reminder_time=reminder.reminder_time,
            message=reminder.message
        )

        if success:
            # Mark reminder as sent
            reminder.notification_sent = True
            from datetime import datetime
            reminder.sent_at = datetime.utcnow()
            reminder.updated_at = datetime.utcnow()

            session.add(reminder)
            session.commit()
            session.refresh(reminder)

            logger.info(
                f"Reminder {reminder_id} delivered successfully to {user_email}",
                extra={
                    "reminder_id": str(reminder_id),
                    "user_id": str(reminder.user_id),
                    "task_id": str(reminder.task_id)
                }
            )

            # Send browser notification via WebSocket
            try:
                async with httpx.AsyncClient(timeout=5.0) as client:
                    websocket_response = await client.post(
                        "http://localhost:8002/api/notify",
                        json={
                            "userId": str(reminder.user_id),
                            "type": "reminder",
                            "title": "Task Reminder",
                            "message": task_title,
                            "data": {
                                "taskId": str(reminder.task_id),
                                "reminderId": str(reminder_id),
                                "reminderTime": reminder.reminder_time.isoformat()
                            }
                        }
                    )
                    if websocket_response.status_code == 200:
                        logger.info(f"Browser notification sent for reminder {reminder_id}")
                    else:
                        logger.warning(f"Failed to send browser notification: {websocket_response.status_code}")
            except Exception as ws_error:
                logger.warning(f"Could not send browser notification: {str(ws_error)}")

            return {
                "status": "success",
                "message": "Reminder delivered successfully",
                "reminder_id": str(reminder_id),
                "sent_to": user_email
            }
        else:
            logger.error(f"Failed to send email for reminder {reminder_id}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to send email notification"
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"Error delivering reminder {reminder_id}: {str(e)}",
            extra={"reminder_id": str(reminder_id), "error": str(e)},
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error delivering reminder: {str(e)}"
        )
