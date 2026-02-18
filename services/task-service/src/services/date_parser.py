"""
Natural Language Date Parser Service

Parses natural language date expressions into datetime objects.
Supports common expressions like "tomorrow", "next Friday", "in 3 days", etc.
"""

from datetime import datetime, timedelta
from typing import Optional
import re

class DateParser:
    """Parse natural language date expressions"""

    WEEKDAYS = {
        'monday': 0, 'mon': 0,
        'tuesday': 1, 'tue': 1, 'tues': 1,
        'wednesday': 2, 'wed': 2,
        'thursday': 3, 'thu': 3, 'thur': 3, 'thurs': 3,
        'friday': 4, 'fri': 4,
        'saturday': 5, 'sat': 5,
        'sunday': 6, 'sun': 6
    }

    @staticmethod
    def parse(text: str) -> Optional[datetime]:
        """
        Parse natural language date expression into datetime.

        Args:
            text: Natural language date expression

        Returns:
            datetime object or None if parsing fails

        Examples:
            - "today" -> today at current time
            - "tomorrow" -> tomorrow at current time
            - "next friday" -> next Friday at current time
            - "in 3 days" -> 3 days from now
            - "in 2 weeks" -> 2 weeks from now
        """
        if not text:
            return None

        text = text.lower().strip()
        now = datetime.utcnow()

        # Today
        if text == 'today':
            return now

        # Tomorrow
        if text == 'tomorrow':
            return now + timedelta(days=1)

        # Yesterday (for completeness, though not useful for due dates)
        if text == 'yesterday':
            return now - timedelta(days=1)

        # Next week
        if text == 'next week':
            return now + timedelta(weeks=1)

        # Next month (approximate)
        if text == 'next month':
            return now + timedelta(days=30)

        # Next [weekday]
        if text.startswith('next '):
            weekday_name = text[5:].strip()
            if weekday_name in DateParser.WEEKDAYS:
                target_weekday = DateParser.WEEKDAYS[weekday_name]
                current_weekday = now.weekday()
                days_ahead = target_weekday - current_weekday
                if days_ahead <= 0:  # Target day already happened this week
                    days_ahead += 7
                return now + timedelta(days=days_ahead)

        # In X days/weeks/months
        in_pattern = r'in (\d+) (day|days|week|weeks|month|months)'
        match = re.match(in_pattern, text)
        if match:
            amount = int(match.group(1))
            unit = match.group(2)

            if unit in ['day', 'days']:
                return now + timedelta(days=amount)
            elif unit in ['week', 'weeks']:
                return now + timedelta(weeks=amount)
            elif unit in ['month', 'months']:
                return now + timedelta(days=amount * 30)  # Approximate

        # X days/weeks/months from now
        from_now_pattern = r'(\d+) (day|days|week|weeks|month|months) from now'
        match = re.match(from_now_pattern, text)
        if match:
            amount = int(match.group(1))
            unit = match.group(2)

            if unit in ['day', 'days']:
                return now + timedelta(days=amount)
            elif unit in ['week', 'weeks']:
                return now + timedelta(weeks=amount)
            elif unit in ['month', 'months']:
                return now + timedelta(days=amount * 30)  # Approximate

        # This [weekday]
        if text.startswith('this '):
            weekday_name = text[5:].strip()
            if weekday_name in DateParser.WEEKDAYS:
                target_weekday = DateParser.WEEKDAYS[weekday_name]
                current_weekday = now.weekday()
                days_ahead = target_weekday - current_weekday
                if days_ahead < 0:  # Already passed this week, go to next week
                    days_ahead += 7
                return now + timedelta(days=days_ahead)

        # End of week
        if text in ['end of week', 'end of the week', 'this weekend']:
            current_weekday = now.weekday()
            days_to_sunday = 6 - current_weekday
            return now + timedelta(days=days_to_sunday)

        # End of month (approximate)
        if text in ['end of month', 'end of the month']:
            return now + timedelta(days=30)

        # Could not parse
        return None

    @staticmethod
    def parse_with_time(text: str, time_str: Optional[str] = None) -> Optional[datetime]:
        """
        Parse date expression and optionally add time.

        Args:
            text: Natural language date expression
            time_str: Optional time string in format "HH:MM" or "HH:MM:SS"

        Returns:
            datetime object with time applied, or None if parsing fails
        """
        date = DateParser.parse(text)
        if not date:
            return None

        if time_str:
            try:
                time_parts = time_str.split(':')
                hour = int(time_parts[0])
                minute = int(time_parts[1]) if len(time_parts) > 1 else 0
                second = int(time_parts[2]) if len(time_parts) > 2 else 0

                date = date.replace(hour=hour, minute=minute, second=second, microsecond=0)
            except (ValueError, IndexError):
                pass  # Keep original time if parsing fails

        return date


# Convenience function for direct use
def parse_date(text: str) -> Optional[datetime]:
    """Parse natural language date expression"""
    return DateParser.parse(text)


def parse_date_with_time(text: str, time_str: Optional[str] = None) -> Optional[datetime]:
    """Parse date expression with optional time"""
    return DateParser.parse_with_time(text, time_str)
