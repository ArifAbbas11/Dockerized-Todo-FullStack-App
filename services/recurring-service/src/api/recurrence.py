"""
Recurrence Rule API Endpoints

Handles CRUD operations for recurrence rules.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from uuid import UUID
from datetime import datetime

from ..database import get_session
from ..models.recurrence_rule import (
    RecurrenceRule,
    RecurrenceRuleCreate,
    RecurrenceRuleUpdate,
    RecurrenceRuleResponse
)
from ..services.recurrence_engine import calculate_next_due_date
from ..middleware.auth import get_current_user

router = APIRouter(prefix="/recurrence-rules", tags=["recurrence"])


@router.post("/", response_model=RecurrenceRuleResponse, status_code=201)
async def create_recurrence_rule(
    rule_data: RecurrenceRuleCreate,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """
    Create a new recurrence rule for a task.

    Supports:
    - Daily recurrence (every N days)
    - Weekly recurrence (specific days of week)
    - Monthly recurrence (specific day of month)
    """
    user_id = UUID(current_user["user_id"])

    # Validate input
    rule_data.validate_days_of_week()

    # Check if task already has a recurrence rule
    existing = session.exec(
        select(RecurrenceRule).where(RecurrenceRule.task_id == rule_data.task_id)
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Task already has a recurrence rule. Update or delete the existing rule first."
        )

    # Create recurrence rule
    rule = RecurrenceRule(
        user_id=user_id,
        task_id=rule_data.task_id,
        frequency=rule_data.frequency.value,
        interval=rule_data.interval,
        days_of_week=rule_data.days_of_week,
        day_of_month=rule_data.day_of_month,
        end_date=rule_data.end_date
    )

    session.add(rule)
    session.commit()
    session.refresh(rule)

    return rule


@router.get("/", response_model=List[RecurrenceRuleResponse])
async def get_recurrence_rules(
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """Get all recurrence rules for the current user"""
    user_id = UUID(current_user["user_id"])

    statement = select(RecurrenceRule).where(RecurrenceRule.user_id == user_id)
    rules = session.exec(statement).all()

    return list(rules)


@router.get("/{rule_id}", response_model=RecurrenceRuleResponse)
async def get_recurrence_rule(
    rule_id: UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """Get a specific recurrence rule by ID"""
    user_id = UUID(current_user["user_id"])

    rule = session.get(RecurrenceRule, rule_id)
    if not rule or rule.user_id != user_id:
        raise HTTPException(status_code=404, detail="Recurrence rule not found")

    return rule


@router.get("/task/{task_id}", response_model=RecurrenceRuleResponse)
async def get_recurrence_rule_by_task(
    task_id: UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """Get recurrence rule for a specific task"""
    user_id = UUID(current_user["user_id"])

    rule = session.exec(
        select(RecurrenceRule).where(
            RecurrenceRule.task_id == task_id,
            RecurrenceRule.user_id == user_id
        )
    ).first()

    if not rule:
        raise HTTPException(status_code=404, detail="Recurrence rule not found for this task")

    return rule


@router.patch("/{rule_id}", response_model=RecurrenceRuleResponse)
async def update_recurrence_rule(
    rule_id: UUID,
    rule_data: RecurrenceRuleUpdate,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """Update a recurrence rule"""
    user_id = UUID(current_user["user_id"])

    rule = session.get(RecurrenceRule, rule_id)
    if not rule or rule.user_id != user_id:
        raise HTTPException(status_code=404, detail="Recurrence rule not found")

    # Update fields
    update_data = rule_data.model_dump(exclude_unset=True)

    # Convert frequency enum to string
    if "frequency" in update_data and update_data["frequency"]:
        update_data["frequency"] = update_data["frequency"].value

    for key, value in update_data.items():
        setattr(rule, key, value)

    rule.updated_at = datetime.utcnow()

    session.add(rule)
    session.commit()
    session.refresh(rule)

    return rule


@router.delete("/{rule_id}", status_code=204)
async def delete_recurrence_rule(
    rule_id: UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """Delete a recurrence rule"""
    user_id = UUID(current_user["user_id"])

    rule = session.get(RecurrenceRule, rule_id)
    if not rule or rule.user_id != user_id:
        raise HTTPException(status_code=404, detail="Recurrence rule not found")

    session.delete(rule)
    session.commit()

    return None


@router.post("/{rule_id}/preview-next")
async def preview_next_occurrence(
    rule_id: UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user)
):
    """
    Preview the next occurrence date for a recurrence rule.

    Useful for testing and showing users when the next task will be created.
    """
    user_id = UUID(current_user["user_id"])

    rule = session.get(RecurrenceRule, rule_id)
    if not rule or rule.user_id != user_id:
        raise HTTPException(status_code=404, detail="Recurrence rule not found")

    next_date = calculate_next_due_date(rule)

    if not next_date:
        return {
            "rule_id": str(rule_id),
            "next_occurrence": None,
            "message": "Recurrence has ended or no next occurrence"
        }

    return {
        "rule_id": str(rule_id),
        "next_occurrence": next_date.isoformat(),
        "timestamp": next_date.timestamp()
    }
