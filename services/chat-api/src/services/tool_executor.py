"""
Tool Execution Handlers for MCP Tools
Executes tool calls and returns results
"""

from typing import Dict, Any, List, Optional
import httpx
from datetime import datetime, timedelta
from ..services.ai_enhancements import (
    extract_date_from_text,
    auto_categorize_task,
    suggest_priority,
    suggest_task_breakdown
)


async def execute_tool(
    tool_name: str,
    tool_args: Dict[str, Any],
    user_token: str
) -> Dict[str, Any]:
    """
    Execute a tool call and return the result

    Args:
        tool_name: Name of the tool to execute
        tool_args: Arguments for the tool
        user_token: JWT token for API authentication

    Returns:
        Dictionary with success status and result/error message
    """
    try:
        if tool_name == "create_task":
            return await handle_create_task(tool_args, user_token)
        elif tool_name == "list_tasks":
            return await handle_list_tasks(user_token)
        elif tool_name == "search_tasks":
            return await handle_search_tasks(tool_args, user_token)
        elif tool_name == "get_overdue_tasks":
            return await handle_get_overdue_tasks(user_token)
        elif tool_name == "get_upcoming_tasks":
            return await handle_get_upcoming_tasks(tool_args, user_token)
        elif tool_name == "complete_task":
            return await handle_complete_task(tool_args, user_token)
        elif tool_name == "complete_all_tasks":
            return await handle_complete_all_tasks(user_token)
        elif tool_name == "delete_task":
            return await handle_delete_task(tool_args, user_token)
        elif tool_name == "delete_all_tasks":
            return await handle_delete_all_tasks(user_token)
        elif tool_name == "update_task":
            return await handle_update_task(tool_args, user_token)
        elif tool_name == "suggest_subtasks":
            return await handle_suggest_subtasks(tool_args)
        elif tool_name == "show_insights":
            return await handle_show_insights(user_token)
        elif tool_name == "bulk_update_priority":
            return await handle_bulk_update_priority(tool_args, user_token)
        elif tool_name == "get_tasks_by_tag":
            return await handle_get_tasks_by_tag(tool_args, user_token)
        elif tool_name == "sort_tasks":
            return await handle_sort_tasks(tool_args, user_token)
        else:
            return {
                "success": False,
                "error": f"Unknown tool: {tool_name}"
            }
    except Exception as e:
        return {
            "success": False,
            "error": f"Error executing {tool_name}: {str(e)}"
        }


async def handle_create_task(args: Dict[str, Any], user_token: str) -> Dict[str, Any]:
    """Handle create_task tool"""
    title = args.get("title")
    description = args.get("description")
    due_date_text = args.get("due_date_text")
    priority = args.get("priority")
    category = args.get("category")
    tags = args.get("tags")

    # AI Enhancement: Extract due date
    combined_text = f"{title} {description or ''} {due_date_text or ''}"
    due_date = extract_date_from_text(combined_text)

    # AI Enhancement: Auto-categorize if not provided
    if not category:
        category = auto_categorize_task(combined_text)

    # AI Enhancement: Suggest priority if not provided
    if not priority:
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
    if tags:
        task_data["tags"] = [tag.strip() for tag in tags.split(",")]

    try:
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
                task = response.json().get('data', {}).get('task', {})
                result = f"✅ Task created successfully!\n\n"
                result += f"Title: {task.get('title')}\n"
                if task.get('description'):
                    result += f"Description: {task.get('description')}\n"
                if task.get('due_date'):
                    result += f"📅 Due: {task.get('due_date')}\n"
                if task.get('priority'):
                    emoji = {"urgent": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(task.get('priority'), "⚪")
                    result += f"{emoji} Priority: {task.get('priority').capitalize()}\n"
                if task.get('category'):
                    result += f"🏷️ Category: {task.get('category').capitalize()}\n"
                if task.get('tags'):
                    result += f"🏷️ Tags: {', '.join(task.get('tags'))}\n"
                return {"success": True, "result": result}
            return {"success": False, "error": "Failed to create task"}
    except Exception as e:
        return {"success": False, "error": f"Error creating task: {str(e)}"}


async def handle_list_tasks(user_token: str) -> Dict[str, Any]:
    """Handle list_tasks tool"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "http://task-service:8001/tasks/",
                headers={"Authorization": f"Bearer {user_token}"},
                timeout=10.0
            )
            if response.status_code == 200:
                tasks = response.json()
                if not tasks:
                    return {"success": True, "result": "You don't have any tasks yet. Create one by saying 'Create a task to [description]'"}

                result = f"📋 Your Tasks ({len(tasks)} total):\n\n"
                for idx, task in enumerate(tasks, 1):
                    status = "✅" if task.get('is_completed') else "⭕"
                    title = task.get('title', 'Untitled')
                    priority = task.get('priority')
                    category = task.get('category')

                    result += f"{idx}. {status} {title}"
                    if priority:
                        emoji = {"urgent": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(priority, "")
                        result += f" {emoji}"
                    if category:
                        result += f" [{category}]"
                    result += "\n"

                return {"success": True, "result": result}
            return {"success": False, "error": "Failed to fetch tasks"}
    except Exception as e:
        return {"success": False, "error": f"Error fetching tasks: {str(e)}"}


async def handle_search_tasks(args: Dict[str, Any], user_token: str) -> Dict[str, Any]:
    """Handle search_tasks tool"""
    search_term = args.get("search_term")
    priority = args.get("priority")
    category = args.get("category")
    is_completed = args.get("is_completed")

    # Build query parameters
    params = {}
    if search_term:
        params["search"] = search_term
    if priority:
        params["priority"] = priority
    if category:
        params["category"] = category
    if is_completed is not None:
        params["is_completed"] = is_completed

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "http://task-service:8001/tasks/",
                headers={"Authorization": f"Bearer {user_token}"},
                params=params,
                timeout=10.0
            )
            if response.status_code == 200:
                tasks = response.json()
                if not tasks:
                    return {"success": True, "result": "No tasks found matching your criteria."}

                result = f"🔍 Found {len(tasks)} task(s):\n\n"
                for idx, task in enumerate(tasks, 1):
                    status = "✅" if task.get('is_completed') else "⭕"
                    result += f"{idx}. {status} {task.get('title')}\n"

                return {"success": True, "result": result}
            return {"success": False, "error": "Failed to search tasks"}
    except Exception as e:
        return {"success": False, "error": f"Error searching tasks: {str(e)}"}


async def handle_get_overdue_tasks(user_token: str) -> Dict[str, Any]:
    """Handle get_overdue_tasks tool"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "http://task-service:8001/tasks/overdue",
                headers={"Authorization": f"Bearer {user_token}"},
                timeout=10.0
            )
            if response.status_code == 200:
                tasks = response.json()
                if not tasks:
                    return {"success": True, "result": "🎉 You have no overdue tasks!"}

                result = f"⚠️ You have {len(tasks)} overdue task(s):\n\n"
                for idx, task in enumerate(tasks, 1):
                    result += f"{idx}. {task.get('title')}"
                    if task.get('due_date'):
                        result += f" (Due: {task.get('due_date')})"
                    result += "\n"

                return {"success": True, "result": result}
            return {"success": False, "error": "Failed to fetch overdue tasks"}
    except Exception as e:
        return {"success": False, "error": f"Error fetching overdue tasks: {str(e)}"}


async def handle_get_upcoming_tasks(args: Dict[str, Any], user_token: str) -> Dict[str, Any]:
    """Handle get_upcoming_tasks tool"""
    days = args.get("days", 7)

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"http://task-service:8001/tasks/upcoming?days={days}",
                headers={"Authorization": f"Bearer {user_token}"},
                timeout=10.0
            )
            if response.status_code == 200:
                tasks = response.json()
                if not tasks:
                    return {"success": True, "result": f"You have no tasks due in the next {days} days."}

                result = f"📅 You have {len(tasks)} task(s) due in the next {days} days:\n\n"
                for idx, task in enumerate(tasks, 1):
                    result += f"{idx}. {task.get('title')}"
                    if task.get('due_date'):
                        result += f" (Due: {task.get('due_date')})"
                    result += "\n"

                return {"success": True, "result": result}
            return {"success": False, "error": "Failed to fetch upcoming tasks"}
    except Exception as e:
        return {"success": False, "error": f"Error fetching upcoming tasks: {str(e)}"}


async def handle_complete_task(args: Dict[str, Any], user_token: str) -> Dict[str, Any]:
    """Handle complete_task tool"""
    task_identifier = args.get("task_identifier", "").strip()

    # Search for task
    try:
        async with httpx.AsyncClient() as client:
            # Try to find task by title
            response = await client.get(
                f"http://task-service:8001/tasks/?search={task_identifier}",
                headers={"Authorization": f"Bearer {user_token}"},
                timeout=10.0
            )
            if response.status_code == 200:
                tasks = response.json()
                if not tasks:
                    return {"success": False, "error": f"Task '{task_identifier}' not found"}

                # Toggle first matching task
                task_id = tasks[0].get('id')
                toggle_response = await client.patch(
                    f"http://task-service:8001/tasks/{task_id}/toggle",
                    headers={"Authorization": f"Bearer {user_token}"},
                    timeout=10.0
                )
                if toggle_response.status_code == 200:
                    task = toggle_response.json().get('data', {}).get('task', {})
                    status = "completed" if task.get('is_completed') else "marked as incomplete"
                    return {"success": True, "result": f"✅ Task {status}!\n\n{task.get('title')}"}

            return {"success": False, "error": "Failed to complete task"}
    except Exception as e:
        return {"success": False, "error": f"Error completing task: {str(e)}"}


async def handle_complete_all_tasks(user_token: str) -> Dict[str, Any]:
    """Handle complete_all_tasks tool"""
    try:
        async with httpx.AsyncClient() as client:
            # Get all tasks
            response = await client.get(
                "http://task-service:8001/tasks/",
                headers={"Authorization": f"Bearer {user_token}"},
                timeout=10.0
            )
            if response.status_code == 200:
                tasks = response.json()
                if not tasks:
                    return {"success": False, "error": "You don't have any tasks to complete"}

                # Complete all incomplete tasks
                completed_count = 0
                for task in tasks:
                    if not task.get('is_completed'):
                        task_id = task.get('id')
                        await client.patch(
                            f"http://task-service:8001/tasks/{task_id}/toggle",
                            headers={"Authorization": f"Bearer {user_token}"},
                            timeout=10.0
                        )
                        completed_count += 1

                return {"success": True, "result": f"✅ All tasks completed successfully! Marked {completed_count} tasks as complete."}
            return {"success": False, "error": "Failed to complete all tasks"}
    except Exception as e:
        return {"success": False, "error": f"Error completing all tasks: {str(e)}"}


async def handle_delete_task(args: Dict[str, Any], user_token: str) -> Dict[str, Any]:
    """Handle delete_task tool"""
    task_identifier = args.get("task_identifier", "").strip()

    try:
        async with httpx.AsyncClient() as client:
            # Search for task
            response = await client.get(
                f"http://task-service:8001/tasks/?search={task_identifier}",
                headers={"Authorization": f"Bearer {user_token}"},
                timeout=10.0
            )
            if response.status_code == 200:
                tasks = response.json()
                if not tasks:
                    return {"success": False, "error": f"Task '{task_identifier}' not found"}

                # Delete first matching task
                task_id = tasks[0].get('id')
                task_title = tasks[0].get('title')
                delete_response = await client.delete(
                    f"http://task-service:8001/tasks/{task_id}",
                    headers={"Authorization": f"Bearer {user_token}"},
                    timeout=10.0
                )
                if delete_response.status_code == 204:
                    return {"success": True, "result": f"🗑️ Task deleted successfully!\n\n{task_title}"}

            return {"success": False, "error": "Failed to delete task"}
    except Exception as e:
        return {"success": False, "error": f"Error deleting task: {str(e)}"}


async def handle_delete_all_tasks(user_token: str) -> Dict[str, Any]:
    """Handle delete_all_tasks tool"""
    try:
        async with httpx.AsyncClient() as client:
            # Get all tasks
            response = await client.get(
                "http://task-service:8001/tasks/",
                headers={"Authorization": f"Bearer {user_token}"},
                timeout=10.0
            )
            if response.status_code == 200:
                tasks = response.json()
                if not tasks:
                    return {"success": False, "error": "You don't have any tasks to delete"}

                # Delete all tasks
                deleted_count = 0
                for task in tasks:
                    task_id = task.get('id')
                    await client.delete(
                        f"http://task-service:8001/tasks/{task_id}",
                        headers={"Authorization": f"Bearer {user_token}"},
                        timeout=10.0
                    )
                    deleted_count += 1

                return {"success": True, "result": f"🗑️ All tasks deleted successfully! Deleted {deleted_count} tasks."}
            return {"success": False, "error": "Failed to delete all tasks"}
    except Exception as e:
        return {"success": False, "error": f"Error deleting all tasks: {str(e)}"}


async def handle_update_task(args: Dict[str, Any], user_token: str) -> Dict[str, Any]:
    """Handle update_task tool"""
    task_identifier = args.get("task_identifier", "").strip()
    new_title = args.get("new_title")
    new_description = args.get("new_description")
    new_priority = args.get("new_priority")
    new_category = args.get("new_category")
    new_tags = args.get("new_tags")

    # Build update data
    update_data = {}
    if new_title:
        update_data["title"] = new_title
    if new_description:
        update_data["description"] = new_description
    if new_priority:
        update_data["priority"] = new_priority
    if new_category:
        update_data["category"] = new_category
    if new_tags:
        update_data["tags"] = [tag.strip() for tag in new_tags.split(",")]

    if not update_data:
        return {"success": False, "error": "Please provide at least one field to update"}

    try:
        async with httpx.AsyncClient() as client:
            # Search for task
            response = await client.get(
                f"http://task-service:8001/tasks/?search={task_identifier}",
                headers={"Authorization": f"Bearer {user_token}"},
                timeout=10.0
            )
            if response.status_code == 200:
                tasks = response.json()
                if not tasks:
                    return {"success": False, "error": f"Task '{task_identifier}' not found"}

                # Update first matching task
                task_id = tasks[0].get('id')
                update_response = await client.patch(
                    f"http://task-service:8001/tasks/{task_id}",
                    headers={"Authorization": f"Bearer {user_token}", "Content-Type": "application/json"},
                    json=update_data,
                    timeout=10.0
                )
                if update_response.status_code == 200:
                    task = update_response.json().get('data', {}).get('task', {})
                    result = f"✏️ Task updated successfully!\n\n"
                    result += f"Title: {task.get('title')}\n"
                    if task.get('description'):
                        result += f"Description: {task.get('description')}\n"
                    if task.get('priority'):
                        result += f"Priority: {task.get('priority').capitalize()}\n"
                    if task.get('category'):
                        result += f"Category: {task.get('category').capitalize()}\n"
                    return {"success": True, "result": result}

            return {"success": False, "error": "Failed to update task"}
    except Exception as e:
        return {"success": False, "error": f"Error updating task: {str(e)}"}


async def handle_suggest_subtasks(args: Dict[str, Any]) -> Dict[str, Any]:
    """Handle suggest_subtasks tool"""
    task_title = args.get("task_title")
    task_description = args.get("task_description", "")

    combined_text = f"{task_title} {task_description}"
    subtasks = suggest_task_breakdown(combined_text)

    if not subtasks:
        return {
            "success": True,
            "result": f"I don't have specific subtask suggestions for '{task_title}'. However, you could break it down by:\n\n1. Identifying the main steps needed\n2. Setting deadlines for each step\n3. Prioritizing the most important parts"
        }

    result = f"💡 Here are suggested subtasks for '{task_title}':\n\n"
    for idx, subtask in enumerate(subtasks, 1):
        result += f"{idx}. {subtask}\n"
    result += f"\nWould you like me to create these as separate tasks?"

    return {"success": True, "result": result}


async def handle_show_insights(user_token: str) -> Dict[str, Any]:
    """Handle show_insights tool"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "http://task-service:8001/tasks/",
                headers={"Authorization": f"Bearer {user_token}"},
                timeout=10.0
            )
            if response.status_code == 200:
                tasks = response.json()

                if not tasks:
                    return {"success": True, "result": "📊 You don't have any tasks yet. Create your first task to start tracking your productivity!"}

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

                return {"success": True, "result": result}
            return {"success": False, "error": "Failed to fetch insights"}
    except Exception as e:
        return {"success": False, "error": f"Error fetching insights: {str(e)}"}


async def handle_bulk_update_priority(args: Dict[str, Any], user_token: str) -> Dict[str, Any]:
    """Handle bulk_update_priority tool"""
    category = args.get("category")
    new_priority = args.get("new_priority")
    only_incomplete = args.get("only_incomplete", True)

    try:
        async with httpx.AsyncClient() as client:
            # Get tasks matching criteria
            params = {}
            if category:
                params["category"] = category
            if only_incomplete:
                params["is_completed"] = False

            response = await client.get(
                "http://task-service:8001/tasks/",
                headers={"Authorization": f"Bearer {user_token}"},
                params=params,
                timeout=10.0
            )
            if response.status_code == 200:
                tasks = response.json()
                if not tasks:
                    return {"success": True, "result": "No tasks found matching your criteria."}

                # Update priority for all matching tasks
                updated_count = 0
                for task in tasks:
                    task_id = task.get('id')
                    await client.patch(
                        f"http://task-service:8001/tasks/{task_id}",
                        headers={"Authorization": f"Bearer {user_token}", "Content-Type": "application/json"},
                        json={"priority": new_priority},
                        timeout=10.0
                    )
                    updated_count += 1

                return {"success": True, "result": f"✅ Updated priority to {new_priority} for {updated_count} task(s)."}
            return {"success": False, "error": "Failed to bulk update priority"}
    except Exception as e:
        return {"success": False, "error": f"Error bulk updating priority: {str(e)}"}


async def handle_get_tasks_by_tag(args: Dict[str, Any], user_token: str) -> Dict[str, Any]:
    """Handle get_tasks_by_tag tool"""
    tag = args.get("tag")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"http://task-service:8001/tasks/?tag={tag}",
                headers={"Authorization": f"Bearer {user_token}"},
                timeout=10.0
            )
            if response.status_code == 200:
                tasks = response.json()
                if not tasks:
                    return {"success": True, "result": f"No tasks found with tag '{tag}'."}

                result = f"🏷️ Tasks with tag '{tag}' ({len(tasks)} total):\n\n"
                for idx, task in enumerate(tasks, 1):
                    status = "✅" if task.get('is_completed') else "⭕"
                    result += f"{idx}. {status} {task.get('title')}\n"

                return {"success": True, "result": result}
            return {"success": False, "error": "Failed to fetch tasks by tag"}
    except Exception as e:
        return {"success": False, "error": f"Error fetching tasks by tag: {str(e)}"}


async def handle_sort_tasks(args: Dict[str, Any], user_token: str) -> Dict[str, Any]:
    """Handle sort_tasks tool"""
    sort_by = args.get("sort_by")
    order = args.get("order", "asc")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"http://task-service:8001/tasks/?sort_by={sort_by}&order={order}",
                headers={"Authorization": f"Bearer {user_token}"},
                timeout=10.0
            )
            if response.status_code == 200:
                tasks = response.json()
                if not tasks:
                    return {"success": True, "result": "You don't have any tasks yet."}

                result = f"📋 Tasks sorted by {sort_by} ({order}):\n\n"
                for idx, task in enumerate(tasks, 1):
                    status = "✅" if task.get('is_completed') else "⭕"
                    result += f"{idx}. {status} {task.get('title')}"
                    if sort_by == "priority" and task.get('priority'):
                        emoji = {"urgent": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(task.get('priority'), "")
                        result += f" {emoji}"
                    elif sort_by == "due_date" and task.get('due_date'):
                        result += f" (Due: {task.get('due_date')})"
                    result += "\n"

                return {"success": True, "result": result}
            return {"success": False, "error": "Failed to sort tasks"}
    except Exception as e:
        return {"success": False, "error": f"Error sorting tasks: {str(e)}"}
