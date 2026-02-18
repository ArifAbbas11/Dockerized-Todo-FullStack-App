"""
Reminder API Endpoints

Handles CRUD operations for reminders.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, and_
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from ..database import get_session
from ..models.reminder import (
    Reminder,
    ReminderCreate,
    ReminderUpdate,
    ReminderResponse
)
from ..scheduler.reminder_scheduler import schedule_reminder, cancel_reminder
from ..middleware.auth import get_current_user

router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.post("/", response_model=ReminderResponse, status_code=201)
async def create_reminder(
    reminder_data: ReminderCreate,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """
    Create a new reminder for a task.

    The reminder will be scheduled using Dapr Jobs API.
    """
    user_id = UUID(current_user["user_id"])

    # Validate reminder time is in future
    try:
        reminder_data.validate_future_time()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Create reminder
    reminder = Reminder(
        user_id=user_id,
        task_id=reminder_data.task_id,
        reminder_time=reminder_data.reminder_time
    )

    session.add(reminder)
    session.commit()
    session.refresh(reminder)

    # Schedule reminder using Dapr Jobs API
    try:
        await schedule_reminder(reminder)
    except Exception as e:
        # If scheduling fails, delete the reminder and raise error
        session.delete(reminder)
        session.commit()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to schedule reminder: {str(e)}"
        )

    return reminder


@router.get("/", response_model=List[ReminderResponse])
async def get_reminders(
    task_id: Optional[UUID] = Query(None, description="Filter by task ID"),
    pending_only: bool = Query(False, description="Get only pending reminders"),
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """Get reminders for the current user"""
    user_id = UUID(current_user["user_id"])

    conditions = [Reminder.user_id == user_id]

    if task_id:
        conditions.append(Reminder.task_id == task_id)

    if pending_only:
        conditions.append(Reminder.notification_sent == False)

    statement = select(Reminder).where(and_(*conditions))
    reminders = session.exec(statement).all()

    return list(reminders)


@router.get("/{reminder_id}", response_model=ReminderResponse)
async def get_reminder(
    reminder_id: UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """Get a specific reminder by ID"""
    user_id = UUID(current_user["user_id"])

    reminder = session.get(Reminder, reminder_id)
    if not reminder or reminder.user_id != user_id:
        raise HTTPException(status_code=404, detail="Reminder not found")

    return reminder


@router.patch("/{reminder_id}", response_model=ReminderResponse)
async def update_reminder(
    reminder_id: UUID,
    reminder_data: ReminderUpdate,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """Update a reminder"""
    user_id = UUID(current_user["user_id"])

    reminder = session.get(Reminder, reminder_id)
    if not reminder or reminder.user_id != user_id:
        raise HTTPException(status_code=404, detail="Reminder not found")

    # If already sent, cannot update
    if reminder.notification_sent:
        raise HTTPException(
            status_code=400,
            detail="Cannot update a reminder that has already been sent"
        )

    # Update fields
    update_data = reminder_data.model_dump(exclude_unset=True)

    # If reminder_time is being updated, reschedule
    if "reminder_time" in update_data:
        # Cancel old schedule
        try:
            await cancel_reminder(reminder)
        except Exception:
            pass  # Ignore cancellation errors

        # Update reminder
        for key, value in update_data.items():
            setattr(reminder, key, value)

        reminder.updated_at = datetime.utcnow()

        session.add(reminder)
        session.commit()
        session.refresh(reminder)

        # Reschedule with new time
        try:
            await schedule_reminder(reminder)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to reschedule reminder: {str(e)}"
            )
    else:
        # Simple update without rescheduling
        for key, value in update_data.items():
            setattr(reminder, key, value)

        reminder.updated_at = datetime.utcnow()

        session.add(reminder)
        session.commit()
        session.refresh(reminder)

    return reminder


@router.delete("/{reminder_id}", status_code=204)
async def delete_reminder(
    reminder_id: UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """Delete a reminder"""
    user_id = UUID(current_user["user_id"])

    reminder = session.get(Reminder, reminder_id)
    if not reminder or reminder.user_id != user_id:
        raise HTTPException(status_code=404, detail="Reminder not found")

    # Cancel scheduled job
    try:
        await cancel_reminder(reminder)
    except Exception:
        pass  # Ignore cancellation errors

    session.delete(reminder)
    session.commit()

    return None


@router.post("/{reminder_id}/mark-sent", response_model=ReminderResponse)
async def mark_reminder_sent(
    reminder_id: UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """
    Mark a reminder as sent.

    This endpoint is called by the reminder scheduler when a reminder is delivered.
    """
    user_id = UUID(current_user["user_id"])

    reminder = session.get(Reminder, reminder_id)
    if not reminder or reminder.user_id != user_id:
        raise HTTPException(status_code=404, detail="Reminder not found")

    reminder.notification_sent = True
    reminder.sent_at = datetime.utcnow()
    reminder.updated_at = datetime.utcnow()

    session.add(reminder)
    session.commit()
    session.refresh(reminder)

    return reminder
