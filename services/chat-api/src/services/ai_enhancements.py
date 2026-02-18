"""
AI Enhancement Services for Chat API
Provides natural language date parsing, auto-categorization, and priority suggestion
"""
import dateparser
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import re


# ============================================================================
# Category Keywords Mapping
# ============================================================================

CATEGORY_KEYWORDS = {
    'work': ['meeting', 'project', 'deadline', 'presentation', 'report', 'email', 'call', 'client', 'conference', 'review', 'proposal', 'contract'],
    'personal': ['birthday', 'anniversary', 'family', 'friend', 'hobby', 'read', 'learn', 'visit', 'celebrate'],
    'shopping': ['buy', 'purchase', 'shop', 'groceries', 'store', 'order', 'amazon', 'mall', 'market'],
    'health': ['doctor', 'dentist', 'gym', 'exercise', 'workout', 'medicine', 'appointment', 'checkup', 'fitness'],
    'finance': ['pay', 'bill', 'invoice', 'tax', 'bank', 'budget', 'expense', 'payment', 'transfer'],
    'home': ['clean', 'repair', 'maintenance', 'organize', 'laundry', 'dishes', 'vacuum', 'fix'],
    'education': ['study', 'homework', 'assignment', 'exam', 'course', 'class', 'lecture', 'research', 'paper']
}


# ============================================================================
# Natural Language Date Parsing
# ============================================================================

def parse_natural_language_date(text: str) -> Optional[str]:
    """
    Parse natural language date expressions into ISO format strings.

    Examples:
    - "tomorrow" -> tomorrow's date
    - "next Friday" -> next Friday's date
    - "in 3 days" -> 3 days from now

    Args:
        text: Natural language date string

    Returns:
        ISO format date string or None if parsing fails
    """
    try:
        parsed_date = dateparser.parse(
            text,
            settings={
                'PREFER_DATES_FROM': 'future',
                'RELATIVE_BASE': datetime.now(),
                'RETURN_AS_TIMEZONE_AWARE': False,
                'PREFER_DAY_OF_MONTH': 'first'
            }
        )

        if parsed_date and parsed_date >= datetime.now().replace(hour=0, minute=0, second=0, microsecond=0):
            return parsed_date.isoformat()

        return None
    except Exception:
        return None


def extract_date_from_text(text: str) -> Optional[str]:
    """
    Extract date information from text.

    Looks for patterns like:
    - "by Friday"
    - "due tomorrow"
    - "deadline next week"

    Args:
        text: Text to extract date from

    Returns:
        ISO format date string or None
    """
    date_patterns = [
        r'by\s+(.+?)(?:\s|$)',
        r'due\s+(.+?)(?:\s|$)',
        r'deadline\s+(.+?)(?:\s|$)',
        r'on\s+(.+?)(?:\s|$)',
        r'until\s+(.+?)(?:\s|$)',
        r'before\s+(.+?)(?:\s|$)'
    ]

    for pattern in date_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            date_str = match.group(1)[:30].strip()
            parsed_date = parse_natural_language_date(date_str)
            if parsed_date:
                return parsed_date

    # Try parsing entire text
    parsed_date = parse_natural_language_date(text)
    if parsed_date:
        return parsed_date

    return None


# ============================================================================
# Auto-Categorization
# ============================================================================

def auto_categorize_task(text: str) -> Optional[str]:
    """
    Automatically categorize a task based on keywords.

    Args:
        text: Task text (title + description)

    Returns:
        Category name or None
    """
    text_lower = text.lower()

    category_scores = {}
    for category, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for keyword in keywords if keyword in text_lower)
        if score > 0:
            category_scores[category] = score

    if category_scores:
        return max(category_scores, key=category_scores.get)

    return None


# ============================================================================
# Priority Suggestion
# ============================================================================

def suggest_priority(text: str) -> str:
    """
    Suggest task priority based on keywords.

    Args:
        text: Task text (title + description)

    Returns:
        Priority: urgent, high, medium, or low
    """
    text_lower = text.lower()

    urgent_keywords = ['urgent', 'asap', 'critical', 'emergency', 'immediately', 'now']
    if any(keyword in text_lower for keyword in urgent_keywords):
        return 'urgent'

    high_keywords = ['important', 'deadline', 'soon', 'priority', 'must', 'need to']
    if any(keyword in text_lower for keyword in high_keywords):
        return 'high'

    low_keywords = ['later', 'eventually', 'someday', 'maybe', 'consider', 'think about']
    if any(keyword in text_lower for keyword in low_keywords):
        return 'low'

    return 'medium'


# ============================================================================
# Task Breakdown Suggestions
# ============================================================================

TASK_BREAKDOWN_PATTERNS = {
    'wedding': [
        'Book venue',
        'Send invitations',
        'Choose catering menu',
        'Select photographer',
        'Plan decorations',
        'Arrange music/DJ'
    ],
    'move': [
        'Pack belongings',
        'Hire moving company',
        'Update address',
        'Transfer utilities',
        'Clean old place',
        'Unpack at new place'
    ],
    'vacation': [
        'Book flights',
        'Reserve accommodation',
        'Plan itinerary',
        'Pack luggage',
        'Arrange transportation'
    ],
    'project': [
        'Define requirements',
        'Create timeline',
        'Assign tasks',
        'Review progress',
        'Finalize deliverables'
    ],
    'event': [
        'Choose date and venue',
        'Create guest list',
        'Send invitations',
        'Plan activities',
        'Arrange catering'
    ]
}


def suggest_task_breakdown(text: str) -> List[str]:
    """
    Suggest subtasks for complex tasks.

    Args:
        text: Task text

    Returns:
        List of suggested subtask titles
    """
    text_lower = text.lower()

    for pattern, subtasks in TASK_BREAKDOWN_PATTERNS.items():
        if pattern in text_lower:
            return subtasks

    if 'plan' in text_lower:
        return [
            'Research and gather information',
            'Create detailed plan',
            'Identify resources needed',
            'Set timeline',
            'Execute plan'
        ]

    return []
