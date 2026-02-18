"""
Chat API endpoint with Groq Function Calling
Uses MCP tools for AI-powered task management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
import os
import json
from groq import Groq
from ..middleware.auth import get_current_user
from ..mcp_tools.task_tools import TASK_TOOLS
from ..services.tool_executor import execute_tool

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


def get_groq_client():
    """Get or create Groq client"""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not configured")
    return Groq(api_key=api_key)


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: dict = Depends(get_current_user)
):
    """
    Process chat message using Groq function calling with MCP tools.

    This endpoint:
    1. Receives user message
    2. Sends to Groq API with available tools
    3. Executes any tool calls requested by the LLM
    4. Returns AI response with tool results
    """
    try:
        # Extract JWT token
        user_token = credentials.credentials

        # Get Groq client
        try:
            client = get_groq_client()
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e)
            )

        # Build messages for Groq API
        messages = [
            {
                "role": "system",
                "content": """You are a helpful AI-powered task management assistant with advanced capabilities. You can help users:

Core Features:
- Create new tasks with AI-enhanced features (natural language dates, auto-categorization, priority suggestion)
- List all tasks with status, priority, and category
- Search and filter tasks by various criteria
- Update existing tasks (title, description, priority, category, tags)
- Complete/toggle tasks (single or all)
- Delete tasks (single or all)

AI-Powered Features:
- Natural Language Due Dates: Extract dates from phrases like "tomorrow", "next Friday", "in 3 days", "by Monday"
- Smart Auto-Categorization: Automatically categorize tasks as work, personal, shopping, health, finance, home, or education
- Priority Suggestion: Suggest priority levels (urgent, high, medium, low) based on keywords
- Task Breakdown: Suggest subtasks for complex tasks like "plan wedding", "move house", "organize event"
- Productivity Insights: Show completion rates, overdue tasks, category breakdowns, and priority distribution

Advanced Operations:
- Get overdue tasks
- Get upcoming tasks (next 7 days)
- Bulk update priority for multiple tasks
- Get tasks by tag
- Sort tasks by priority, due date, created date, title, or category

Guidelines:
- Be conversational and friendly in your responses
- When users mention dates naturally (e.g., "submit report by Friday"), automatically extract and set the due date
- Automatically categorize tasks based on their content (e.g., "buy groceries" → shopping)
- Suggest priority based on urgency keywords (e.g., "urgent", "asap" → urgent priority)
- Offer to break down complex tasks into subtasks when appropriate
- Provide productivity insights when users ask about their progress or stats
- Always confirm actions and provide clear feedback about what was done
- Use the appropriate tool for each request - don't try to do things manually

Examples:
- User: "Create task to submit report by Friday" → Use create_task with due_date_text="Friday"
- User: "Show my tasks" → Use list_tasks
- User: "What tasks are overdue?" → Use get_overdue_tasks
- User: "Show my stats" → Use show_insights
- User: "Complete buy groceries" → Use complete_task with task_identifier="buy groceries"
- User: "Delete all tasks" → Use delete_all_tasks
- User: "Update task 1 priority to urgent" → Use update_task with new_priority="urgent"
- User: "Show me work tasks" → Use search_tasks with category="work"
- User: "Sort tasks by priority" → Use sort_tasks with sort_by="priority"

Keep responses concise and friendly."""
            },
            {
                "role": "user",
                "content": request.message
            }
        ]

        # Call Groq API with tools
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            tools=TASK_TOOLS,
            tool_choice="auto",
            temperature=0.7,
            max_tokens=1024
        )

        assistant_message = response.choices[0].message

        # Check if the model wants to call tools
        if assistant_message.tool_calls:
            # Execute each tool call
            for tool_call in assistant_message.tool_calls:
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)

                # Execute the tool
                tool_result = await execute_tool(tool_name, tool_args, user_token)

                # Add tool result to messages for final response
                messages.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [{
                        "id": tool_call.id,
                        "type": "function",
                        "function": {
                            "name": tool_name,
                            "arguments": tool_call.function.arguments
                        }
                    }]
                })

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(tool_result)
                })

            # Get final response from model after tool execution
            final_response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                temperature=0.7,
                max_tokens=1024
            )

            response_text = final_response.choices[0].message.content
        else:
            # No tool calls, just return the response
            response_text = assistant_message.content

        return ChatResponse(
            response=response_text,
            conversation_id=request.conversation_id
        )

    except ValueError as e:
        # Configuration error (e.g., missing GROQ_API_KEY)
        print(f"Configuration error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
    except Exception as e:
        # Log the full error for debugging
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in chat endpoint: {str(e)}")
        print(f"Full traceback: {error_details}")

        # Return a user-friendly error message
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"I encountered an error processing your request. Please try rephrasing your message or try again later."
        )
