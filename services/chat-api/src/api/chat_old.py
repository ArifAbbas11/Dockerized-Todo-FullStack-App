"""
Chat API endpoint for AI-powered task management chatbot.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import os
import httpx
import re
from ..middleware.auth import get_current_user
from ..services.ai_enhancements import (
    extract_date_from_text,
    auto_categorize_task,
    suggest_priority,
    suggest_task_breakdown
)

router = APIRouter(prefix="/api", tags=["chat"])
security = HTTPBearer()


class ChatRequest(BaseModel):
    """Chat message request"""
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat message response"""
    response: str
    conversation_id: Optional[str] = None


async def get_all_tasks(user_token: str) -> list:
    """Get all tasks for the user"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "http://task-service:8001/tasks/",
                headers={
                    "Authorization": f"Bearer {user_token}",
                    "Content-Type": "application/json"
                },
                timeout=10.0
            )
            if response.status_code == 200:
                return response.json()
            return []
    except Exception as e:
        print(f"Error getting tasks: {e}")
        return []


async def search_tasks_by_title(search_query: str, user_token: str) -> list:
    """Search for tasks by title"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"http://task-service:8001/tasks/?search={search_query}",
                headers={
                    "Authorization": f"Bearer {user_token}",
                    "Content-Type": "application/json"
                },
                timeout=10.0
            )
            if response.status_code == 200:
                return response.json()
            return []
    except Exception as e:
        print(f"Error searching tasks: {e}")
        return []


async def create_task_via_api(title: str, description: str = None, user_token: str = None) -> dict:
    """Create a task via task-service API with AI enhancements"""
    try:
        # AI Enhancement: Extract due date from text
        combined_text = f"{title} {description or ''}"
        due_date = extract_date_from_text(combined_text)

        # AI Enhancement: Auto-categorize
        category = auto_categorize_task(combined_text)

        # AI Enhancement: Suggest priority
        priority = suggest_priority(combined_text)

        # Build task data
        task_data = {"title": title}
        if description:
            task_data["description"] = description
        if due_date:
            task_data["due_date"] = due_date
        if category:
            task_data["category"] = category
        if priority:
            task_data["priority"] = priority

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://task-service:8001/tasks/",
                headers={
                    "Authorization": f"Bearer {user_token}",
                    "Content-Type": "application/json"
                },
                json=task_data,
                timeout=10.0
            )
            if response.status_code == 201:
                return response.json()
            return None
    except Exception as e:
        print(f"Error creating task: {e}")
        return None


async def delete_task_via_api(task_id: str, user_token: str) -> bool:
    """Delete a task via task-service API"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"http://task-service:8001/tasks/{task_id}",
                headers={
                    "Authorization": f"Bearer {user_token}",
                    "Content-Type": "application/json"
                },
                timeout=10.0
            )
            return response.status_code == 204
    except Exception as e:
        print(f"Error deleting task: {e}")
        return False


async def toggle_task_via_api(task_id: str, user_token: str) -> dict:
    """Toggle task completion via task-service API"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.patch(
                f"http://task-service:8001/tasks/{task_id}/toggle",
                headers={
                    "Authorization": f"Bearer {user_token}",
                    "Content-Type": "application/json"
                },
                timeout=10.0
            )
            if response.status_code == 200:
                return response.json()
            return None
    except Exception as e:
        print(f"Error toggling task: {e}")
        return None


async def update_task_via_api(task_id: str, updates: dict, user_token: str) -> dict:
    """Update a task via task-service API"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.patch(
                f"http://task-service:8001/tasks/{task_id}",
                headers={
                    "Authorization": f"Bearer {user_token}",
                    "Content-Type": "application/json"
                },
                json=updates,
                timeout=10.0
            )
            if response.status_code == 200:
                return response.json()
            return None
    except Exception as e:
        print(f"Error updating task: {e}")
        return None


def extract_task_title(message: str) -> Optional[str]:
    """Extract task title from user message for creation"""
    message_lower = message.lower()

    # Patterns to detect task creation intent (ordered from most specific to least specific)
    create_patterns = [
        # Explicit task/todo keywords
        r"create (?:a )?task (?:to )?(.+)",
        r"add (?:a )?task (?:to )?(.+)",
        r"new task (?:to )?(.+)",
        r"make (?:a )?task (?:to )?(.+)",
        r"create (?:a )?todo (?:to )?(.+)",
        r"add (?:a )?todo (?:to )?(.+)",
        # Flexible patterns without task/todo keyword
        r"^create (?:a )?(.+)",
        r"^add (?:a )?(.+)",
        r"^make (?:a )?(.+)",
        r"^new (?:a )?(.+)",
    ]

    for pattern in create_patterns:
        match = re.search(pattern, message_lower)
        if match:
            title = match.group(1).strip()
            # Skip if title is too short or contains question words
            if len(title) < 2 or any(word in title for word in ['what', 'how', 'why', 'when', 'where', 'who']):
                continue
            # Capitalize first letter
            return title[0].upper() + title[1:] if title else None

    return None


def extract_delete_intent(message: str) -> Optional[str]:
    """Extract task title from delete intent"""
    message_lower = message.lower()

    delete_patterns = [
        r"delete (?:task |todo )?['\"]?(.+?)['\"]?$",
        r"remove (?:task |todo )?['\"]?(.+?)['\"]?$",
        r"del (?:task |todo )?['\"]?(.+?)['\"]?$",
    ]

    for pattern in delete_patterns:
        match = re.search(pattern, message_lower)
        if match:
            title = match.group(1).strip()
            if len(title) >= 2:
                return title

    return None


def extract_complete_intent(message: str) -> Optional[str]:
    """Extract task title from complete intent"""
    message_lower = message.lower()

    complete_patterns = [
        r"complete (?:task |todo )?['\"]?(.+?)['\"]?$",
        r"finish (?:task |todo )?['\"]?(.+?)['\"]?$",
        r"done (?:with )?(?:task |todo )?['\"]?(.+?)['\"]?$",
        r"mark (?:task |todo )?['\"]?(.+?)['\"]? (?:as )?(?:complete|done)",
    ]

    for pattern in complete_patterns:
        match = re.search(pattern, message_lower)
        if match:
            title = match.group(1).strip()
            if len(title) >= 2:
                return title

    return None


def extract_update_intent(message: str) -> tuple[Optional[str], Optional[dict]]:
    """Extract task title and updates from update intent"""
    message_lower = message.lower()

    # Pattern: "update <task> to <new_title>"
    update_title_pattern = r"update (?:task |todo )?['\"]?(.+?)['\"]? to ['\"]?(.+?)['\"]?$"
    match = re.search(update_title_pattern, message_lower)
    if match:
        old_title = match.group(1).strip()
        new_title = match.group(2).strip()
        if len(old_title) >= 2 and len(new_title) >= 2:
            return old_title, {"title": new_title[0].upper() + new_title[1:]}

    return None, None


def detect_list_intent(message: str) -> bool:
    """Detect if user wants to list all tasks"""
    message_lower = message.lower()
    list_patterns = [
        r'\blist\b.*\btasks?\b',
        r'\bshow\b.*\btasks?\b',
        r'\bview\b.*\btasks?\b',
        r'\bget\b.*\btasks?\b',
        r'\bmy\b.*\btasks?\b',
        r'\ball\b.*\btasks?\b',
        r'^tasks?$'
    ]
    return any(re.search(pattern, message_lower) for pattern in list_patterns)


def detect_complete_all_intent(message: str) -> bool:
    """Detect if user wants to complete all tasks"""
    message_lower = message.lower()
    return any(phrase in message_lower for phrase in [
        'complete all',
        'finish all',
        'mark all complete',
        'mark all done',
        'complete everything'
    ])


def detect_delete_all_intent(message: str) -> bool:
    """Detect if user wants to delete all tasks"""
    message_lower = message.lower()
    return any(phrase in message_lower for phrase in [
        'delete all',
        'remove all',
        'clear all',
        'delete everything',
        'remove everything'
    ])


def detect_insights_intent(message: str) -> bool:
    """Detect if user wants productivity insights"""
    message_lower = message.lower()
    return any(phrase in message_lower for phrase in [
        'show insights',
        'show stats',
        'show statistics',
        'my progress',
        'my productivity',
        'how am i doing',
        'task stats'
    ])


def detect_subtask_intent(message: str) -> Optional[str]:
    """Detect if user wants subtask suggestions"""
    message_lower = message.lower()
    patterns = [
        r'suggest subtasks? for [\'"]?(.+?)[\'"]?$',
        r'break down [\'"]?(.+?)[\'"]?$',
        r'subtasks? for [\'"]?(.+?)[\'"]?$'
    ]
    for pattern in patterns:
        match = re.search(pattern, message_lower)
        if match:
            return match.group(1).strip()
    return None


async def calculate_insights(tasks: List[Dict]) -> str:
    """Calculate productivity insights from tasks"""
    if not tasks:
        return "📊 You don't have any tasks yet. Create your first task to start tracking your productivity!"

    total = len(tasks)
    completed = sum(1 for t in tasks if t.get('is_completed'))
    active = total - completed
    completion_rate = round((completed / total) * 100, 1) if total > 0 else 0

    # Count by category
    categories = {}
    for task in tasks:
        cat = task.get('category')
        if cat:
            categories[cat] = categories.get(cat, 0) + 1

    # Count by priority
    priorities = {}
    for task in tasks:
        pri = task.get('priority')
        if pri:
            priorities[pri] = priorities.get(pri, 0) + 1

    # Count overdue
    now = datetime.now()
    overdue = 0
    for task in tasks:
        if not task.get('is_completed') and task.get('due_date'):
            try:
                due = datetime.fromisoformat(task['due_date'].replace('Z', '+00:00'))
                if due < now:
                    overdue += 1
            except:
                pass

    result = f"📊 Your Productivity Insights:\n\n"
    result += f"📝 Total Tasks: {total}\n"
    result += f"✅ Completed: {completed}\n"
    result += f"⭕ Active: {active}\n"
    result += f"📈 Completion Rate: {completion_rate}%\n"

    if overdue > 0:
        result += f"⚠️ Overdue: {overdue}\n"

    if categories:
        result += f"\n🏷️ Tasks by Category:\n"
        for cat, count in categories.items():
            result += f"  • {cat.capitalize()}: {count}\n"

    if priorities:
        result += f"\n🎯 Tasks by Priority:\n"
        priority_order = ['urgent', 'high', 'medium', 'low']
        priority_emojis = {"urgent": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}
        for pri in priority_order:
            if pri in priorities:
                emoji = priority_emojis.get(pri, "⚪")
                result += f"  {emoji} {pri.capitalize()}: {priorities[pri]}\n"

    return result


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user)
):
    """
    Process chat message and return AI response.

    This endpoint:
    1. Receives user message
    2. Detects task creation intent
    3. Creates task if requested
    4. Sends to GROQ API for AI processing
    5. Returns AI response
    """
    try:
        # Extract JWT token from credentials
        user_token = credentials.credentials

        # Track operation results
        operation_result = None

        # Check for list tasks intent
        if detect_list_intent(request.message):
            tasks = await get_all_tasks(user_token)
            if tasks:
                result = f"📋 Your Tasks ({len(tasks)} total):\n\n"
                for idx, task in enumerate(tasks, 1):
                    status = "✅" if task.get('is_completed') else "⭕"
                    title = task.get('title', 'Untitled')
                    result += f"{idx}. {status} {title}\n"
                operation_result = result
            else:
                operation_result = "You don't have any tasks yet. Create one by saying 'Create a task to [description]'"

        # Check for insights intent
        if not operation_result and detect_insights_intent(request.message):
            tasks = await get_all_tasks(user_token)
            operation_result = await calculate_insights(tasks)

        # Check for subtask suggestions intent
        if not operation_result:
            subtask_title = detect_subtask_intent(request.message)
            if subtask_title:
                subtasks = suggest_task_breakdown(subtask_title)
                if subtasks:
                    result = f"💡 Here are suggested subtasks for '{subtask_title}':\n\n"
                    for idx, subtask in enumerate(subtasks, 1):
                        result += f"{idx}. {subtask}\n"
                    result += f"\nWould you like me to create these as separate tasks?"
                    operation_result = result
                else:
                    operation_result = f"I don't have specific subtask suggestions for '{subtask_title}'. However, you could break it down by identifying the main steps needed."

        # Check for complete all intent
        if not operation_result and detect_complete_all_intent(request.message):
            tasks = await get_all_tasks(user_token)
            if tasks:
                completed_count = 0
                for task in tasks:
                    if not task.get('is_completed'):
                        task_id = task.get('id')
                        if await toggle_task_via_api(task_id, user_token):
                            completed_count += 1
                operation_result = f"✅ All tasks completed successfully! Marked {completed_count} tasks as complete."
            else:
                operation_result = "You don't have any tasks to complete."

        # Check for delete all intent
        if not operation_result and detect_delete_all_intent(request.message):
            tasks = await get_all_tasks(user_token)
            if tasks:
                deleted_count = 0
                for task in tasks:
                    task_id = task.get('id')
                    if await delete_task_via_api(task_id, user_token):
                        deleted_count += 1
                operation_result = f"🗑️ All tasks deleted successfully! Deleted {deleted_count} tasks."
            else:
                operation_result = "You don't have any tasks to delete."

        # Check for delete intent
        if not operation_result:
            delete_title = extract_delete_intent(request.message)
            if delete_title:
                tasks = await search_tasks_by_title(delete_title, user_token)
                if tasks and len(tasks) > 0:
                    task_id = tasks[0].get('id')
                    if await delete_task_via_api(task_id, user_token):
                        operation_result = f"🗑️ Task '{delete_title}' has been deleted successfully"
                    else:
                        operation_result = f"Failed to delete task '{delete_title}'"
                else:
                    operation_result = f"Task '{delete_title}' not found"

        # Check for complete intent
        if not operation_result:
            complete_title = extract_complete_intent(request.message)
            if complete_title:
                tasks = await search_tasks_by_title(complete_title, user_token)
                if tasks and len(tasks) > 0:
                    task_id = tasks[0].get('id')
                    if await toggle_task_via_api(task_id, user_token):
                        operation_result = f"✅ Task '{complete_title}' has been marked as complete"
                    else:
                        operation_result = f"Failed to complete task '{complete_title}'"
                else:
                    operation_result = f"Task '{complete_title}' not found"

        # Check for update intent
        if not operation_result:
            update_title, updates = extract_update_intent(request.message)
            if update_title and updates:
                tasks = await search_tasks_by_title(update_title, user_token)
                if tasks and len(tasks) > 0:
                    task_id = tasks[0].get('id')
                    if await update_task_via_api(task_id, updates, user_token):
                        operation_result = f"✏️ Task '{update_title}' has been updated successfully"
                    else:
                        operation_result = f"Failed to update task '{update_title}'"
                else:
                    operation_result = f"Task '{update_title}' not found"

        # Check for create intent with AI enhancements
        if not operation_result:
            task_title = extract_task_title(request.message)
            if task_title:
                created_task = await create_task_via_api(task_title, None, user_token)
                if created_task:
                    task_data = created_task.get('data', {}).get('task', {})
                    result = f"✅ Task created successfully!\n\n"
                    result += f"Title: {task_data.get('title')}\n"

                    # Show AI-enhanced fields
                    if task_data.get('due_date'):
                        result += f"📅 Due: {task_data.get('due_date')}\n"
                    if task_data.get('priority'):
                        priority_emoji = {"urgent": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(task_data.get('priority'), "⚪")
                        result += f"{priority_emoji} Priority: {task_data.get('priority').capitalize()}\n"
                    if task_data.get('category'):
                        result += f"🏷️ Category: {task_data.get('category').capitalize()}\n"

                    operation_result = result
                else:
                    operation_result = f"Failed to create task '{task_title}'"

        # Get GROQ API key from environment
        groq_api_key = os.getenv("GROQ_API_KEY")
        if not groq_api_key:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="GROQ API key not configured"
            )

        # Prepare system prompt for task management
        system_prompt = """You are a helpful AI-powered task management assistant with advanced capabilities. You can help users:

Core Features:
- Create new tasks with AI-enhanced features
- List all their tasks
- Update existing tasks (title and/or description)
- Complete/toggle tasks
- Delete tasks

AI-Powered Features:
- Natural Language Due Dates: Extract dates from phrases like "tomorrow", "next Friday", "in 3 days", "by Monday"
- Smart Auto-Categorization: Automatically categorize tasks as work, personal, shopping, health, finance, home, or education
- Priority Suggestion: Suggest priority levels (urgent, high, medium, low) based on keywords
- Task Breakdown: Suggest subtasks for complex tasks like "plan wedding", "move house", "organize event"
- Productivity Insights: Show completion rates, overdue tasks, category breakdowns, and upcoming deadlines

Bulk Operations:
- Complete all tasks at once
- Delete all tasks at once
- List all tasks with status

Guidelines:
- Be conversational and friendly in your responses
- When users mention dates naturally (e.g., "submit report by Friday"), automatically extract and set the due date
- Automatically categorize tasks based on their content (e.g., "buy groceries" → shopping)
- Suggest priority based on urgency keywords (e.g., "urgent", "asap" → urgent priority)
- Offer to break down complex tasks into subtasks when appropriate
- Provide productivity insights when users ask about their progress or stats
- Always confirm actions and provide clear feedback about what was done

Examples:
- User: "Create task to submit report by Friday" → Extract "Friday" as due date, suggest priority
- User: "Add task to buy groceries" → Auto-categorize as "shopping"
- User: "Plan wedding" → Offer to suggest subtasks
- User: "Show my stats" → Display productivity insights with completion rate, categories, priorities
- User: "List all my tasks" → Show ALL tasks with their status
- User: "Complete all tasks" → Mark all tasks as complete
- User: "Delete all tasks" → Delete all tasks

When users perform task operations, acknowledge them and confirm the action.
Keep responses concise and friendly."""

        # Add context about task operation
        user_message = request.message
        if operation_result:
            user_message += f"\n\n[System: {operation_result}]"

        # Call GROQ API
        async with httpx.AsyncClient() as client:
            groq_response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {groq_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 500
                },
                timeout=30.0
            )

            if groq_response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=f"GROQ API error: {groq_response.text}"
                )

            groq_data = groq_response.json()
            ai_response = groq_data["choices"][0]["message"]["content"]

        return ChatResponse(
            response=ai_response,
            conversation_id=request.conversation_id
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="AI service timeout"
        )
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI service error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )
