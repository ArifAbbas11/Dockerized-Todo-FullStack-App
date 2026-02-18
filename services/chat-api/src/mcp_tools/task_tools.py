"""
MCP Tool Definitions for Chat API
Defines the interface between the LLM and task operations using function calling
"""

from typing import List, Dict, Any

# MCP Tool Definitions for Groq Function Calling
TASK_TOOLS: List[Dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "create_task",
            "description": "Create a new task with AI-enhanced features. Automatically extracts due dates from natural language, suggests priority, and categorizes tasks.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The title or description of the task to create"
                    },
                    "description": {
                        "type": "string",
                        "description": "Optional detailed description of the task"
                    },
                    "due_date_text": {
                        "type": "string",
                        "description": "Natural language due date (e.g., 'tomorrow', 'next Friday', 'in 3 days', 'by Monday')"
                    },
                    "priority": {
                        "type": "string",
                        "description": "Priority level: low, medium, high, urgent. If not provided, AI will suggest based on keywords.",
                        "enum": ["low", "medium", "high", "urgent"]
                    },
                    "category": {
                        "type": "string",
                        "description": "Category: work, personal, shopping, health, finance, home, education. If not provided, AI will auto-categorize.",
                        "enum": ["work", "personal", "shopping", "health", "finance", "home", "education"]
                    },
                    "tags": {
                        "type": "string",
                        "description": "Comma-separated tags for the task (e.g., 'urgent, client, deadline')"
                    }
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "List all tasks for the user with their status, priority, and category.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_tasks",
            "description": "Search and filter tasks by various criteria like priority, category, status, or search term.",
            "parameters": {
                "type": "object",
                "properties": {
                    "search_term": {
                        "type": "string",
                        "description": "Search term to find in task titles or descriptions"
                    },
                    "priority": {
                        "type": "string",
                        "description": "Filter by priority level",
                        "enum": ["low", "medium", "high", "urgent"]
                    },
                    "category": {
                        "type": "string",
                        "description": "Filter by category",
                        "enum": ["work", "personal", "shopping", "health", "finance", "home", "education"]
                    },
                    "is_completed": {
                        "type": "boolean",
                        "description": "Filter by completion status (true for completed, false for active)"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_overdue_tasks",
            "description": "Get all tasks that are past their due date and not completed.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_upcoming_tasks",
            "description": "Get tasks due in the next 7 days.",
            "parameters": {
                "type": "object",
                "properties": {
                    "days": {
                        "type": "integer",
                        "description": "Number of days to look ahead (default: 7)",
                        "default": 7
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Mark a single task as complete or toggle its completion status. The task_identifier can be a task number or title.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_identifier": {
                        "type": "string",
                        "description": "Either the task number (e.g., '1', '2') or the task title/partial title to search for"
                    }
                },
                "required": ["task_identifier"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "complete_all_tasks",
            "description": "Mark ALL tasks as complete. Use ONLY when user explicitly wants to complete all tasks.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Delete a single task permanently. The task_identifier can be a task number or title.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_identifier": {
                        "type": "string",
                        "description": "Either the task number (e.g., '1', '2') or the task title/partial title to search for"
                    }
                },
                "required": ["task_identifier"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_all_tasks",
            "description": "Delete ALL tasks permanently. Use ONLY when user explicitly wants to delete all tasks.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_task",
            "description": "Update a task's title, description, priority, category, or tags. The task_identifier can be a task number or title.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_identifier": {
                        "type": "string",
                        "description": "Either the task number (e.g., '1', '2') or the task title/partial title to search for"
                    },
                    "new_title": {
                        "type": "string",
                        "description": "New title for the task"
                    },
                    "new_description": {
                        "type": "string",
                        "description": "New description for the task"
                    },
                    "new_priority": {
                        "type": "string",
                        "description": "New priority level",
                        "enum": ["low", "medium", "high", "urgent"]
                    },
                    "new_category": {
                        "type": "string",
                        "description": "New category",
                        "enum": ["work", "personal", "shopping", "health", "finance", "home", "education"]
                    },
                    "new_tags": {
                        "type": "string",
                        "description": "New comma-separated tags"
                    }
                },
                "required": ["task_identifier"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "suggest_subtasks",
            "description": "Suggest subtasks for a complex task. Use when user wants to break down a large task into smaller steps.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_title": {
                        "type": "string",
                        "description": "The main task title to break down into subtasks"
                    },
                    "task_description": {
                        "type": "string",
                        "description": "Optional task description for additional context"
                    }
                },
                "required": ["task_title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "show_insights",
            "description": "Show productivity insights and statistics including completion rate, category breakdown, priority distribution, and overdue tasks.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "bulk_update_priority",
            "description": "Update priority for multiple tasks matching a criteria (e.g., all work tasks, all overdue tasks).",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Category to filter tasks",
                        "enum": ["work", "personal", "shopping", "health", "finance", "home", "education"]
                    },
                    "new_priority": {
                        "type": "string",
                        "description": "New priority to set for matching tasks",
                        "enum": ["low", "medium", "high", "urgent"]
                    },
                    "only_incomplete": {
                        "type": "boolean",
                        "description": "Only update incomplete tasks (default: true)",
                        "default": True
                    }
                },
                "required": ["new_priority"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_tasks_by_tag",
            "description": "Get all tasks that have a specific tag.",
            "parameters": {
                "type": "object",
                "properties": {
                    "tag": {
                        "type": "string",
                        "description": "The tag to search for"
                    }
                },
                "required": ["tag"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "sort_tasks",
            "description": "Sort and display tasks by a specific criteria.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sort_by": {
                        "type": "string",
                        "description": "Field to sort by",
                        "enum": ["priority", "due_date", "created_at", "title", "category"]
                    },
                    "order": {
                        "type": "string",
                        "description": "Sort order",
                        "enum": ["asc", "desc"],
                        "default": "asc"
                    }
                },
                "required": ["sort_by"]
            }
        }
    }
]
