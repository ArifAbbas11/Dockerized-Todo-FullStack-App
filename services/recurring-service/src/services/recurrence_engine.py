"""
Recurrence Engine Service

Implements recurrence logic for generating new task instances.
Supports daily, weekly, and monthly recurrence patterns.
"""

from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from ..models.recurrence_rule import RecurrenceRule, FrequencyEnum


class RecurrenceEngine:
    """Engine for calculating next recurrence dates"""

    @staticmethod
    def calculate_next_due_date(
        rule: RecurrenceRule,
        from_date: Optional[datetime] = None
    ) -> Optional[datetime]:
        """
        Calculate the next due date based on recurrence rule.

        Args:
            rule: Recurrence rule
            from_date: Calculate from this date (defaults to now)

        Returns:
            Next due date or None if recurrence has ended
        """
        if not from_date:
            from_date = datetime.utcnow()

        # Check if recurrence has ended
        if rule.end_date and from_date >= rule.end_date:
            return None

        next_date = None

        if rule.frequency == FrequencyEnum.DAILY.value:
            next_date = RecurrenceEngine._calculate_daily(from_date, rule.interval)

        elif rule.frequency == FrequencyEnum.WEEKLY.value:
            next_date = RecurrenceEngine._calculate_weekly(
                from_date,
                rule.interval,
                rule.days_of_week
            )

        elif rule.frequency == FrequencyEnum.MONTHLY.value:
            next_date = RecurrenceEngine._calculate_monthly(
                from_date,
                rule.interval,
                rule.day_of_month
            )

        # Ensure next date doesn't exceed end date
        if next_date and rule.end_date and next_date > rule.end_date:
            return None

        return next_date

    @staticmethod
    def _calculate_daily(from_date: datetime, interval: int) -> datetime:
        """Calculate next date for daily recurrence"""
        return from_date + timedelta(days=interval)

    @staticmethod
    def _calculate_weekly(
        from_date: datetime,
        interval: int,
        days_of_week: Optional[list[int]]
    ) -> datetime:
        """
        Calculate next date for weekly recurrence.

        Args:
            from_date: Starting date
            interval: Every N weeks
            days_of_week: List of weekdays (0=Monday, 6=Sunday)

        Returns:
            Next occurrence date
        """
        if not days_of_week:
            # Default to same day of week
            return from_date + timedelta(weeks=interval)

        # Sort days of week
        days_of_week = sorted(days_of_week)
        current_weekday = from_date.weekday()

        # Find next day in current week
        next_day_in_week = None
        for day in days_of_week:
            if day > current_weekday:
                next_day_in_week = day
                break

        if next_day_in_week is not None:
            # Next occurrence is in current week
            days_ahead = next_day_in_week - current_weekday
            return from_date + timedelta(days=days_ahead)
        else:
            # Next occurrence is in next interval
            # Go to first day of next interval
            days_to_next_week = 7 - current_weekday + days_of_week[0]
            weeks_to_add = interval - 1 if interval > 1 else 0
            return from_date + timedelta(days=days_to_next_week, weeks=weeks_to_add)

    @staticmethod
    def _calculate_monthly(
        from_date: datetime,
        interval: int,
        day_of_month: Optional[int]
    ) -> datetime:
        """
        Calculate next date for monthly recurrence.

        Args:
            from_date: Starting date
            interval: Every N months
            day_of_month: Day of month (1-31)

        Returns:
            Next occurrence date
        """
        if not day_of_month:
            # Default to same day of month
            day_of_month = from_date.day

        # Calculate next month
        current_month = from_date.month
        current_year = from_date.year

        # Add interval months
        target_month = current_month + interval
        target_year = current_year

        # Handle year overflow
        while target_month > 12:
            target_month -= 12
            target_year += 1

        # Handle day overflow (e.g., Feb 31 -> Feb 28/29)
        import calendar
        max_day = calendar.monthrange(target_year, target_month)[1]
        target_day = min(day_of_month, max_day)

        return datetime(
            target_year,
            target_month,
            target_day,
            from_date.hour,
            from_date.minute,
            from_date.second,
            from_date.microsecond
        )

    @staticmethod
    def should_generate_instance(rule: RecurrenceRule) -> bool:
        """
        Check if a new instance should be generated.

        Args:
            rule: Recurrence rule

        Returns:
            True if new instance should be generated
        """
        # Check if recurrence has ended
        if rule.end_date and datetime.utcnow() >= rule.end_date:
            return False

        # Check if enough time has passed since last generation
        if rule.last_generated_at:
            next_due = RecurrenceEngine.calculate_next_due_date(
                rule,
                rule.last_generated_at
            )
            if next_due and datetime.utcnow() >= next_due:
                return True
            return False

        # First instance
        return True


# Convenience functions
def calculate_next_due_date(
    rule: RecurrenceRule,
    from_date: Optional[datetime] = None
) -> Optional[datetime]:
    """Calculate next due date for recurrence rule"""
    return RecurrenceEngine.calculate_next_due_date(rule, from_date)


def should_generate_instance(rule: RecurrenceRule) -> bool:
    """Check if new instance should be generated"""
    return RecurrenceEngine.should_generate_instance(rule)
