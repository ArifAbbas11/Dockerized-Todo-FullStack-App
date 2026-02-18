# API Contract: Chat API Service

**Service**: chat-api
**Base URL**: `/api/v1/chat`
**Authentication**: JWT Bearer token required

## Endpoints

### POST /api/v1/chat

Send a message to the AI chatbot and receive a response.

**Request Body**:
```json
{
  "message": "string (required, max 5000 chars)",
  "context": {
    "current_tasks": ["string (UUID)"] (optional, max 10),
    "conversation_id": "string (UUID)" (optional)
  }
}
```

**Response**: 200 OK
```json
{
  "response": "string",
  "actions": [
    {
      "type": "string (create_task|update_task|delete_task|complete_task)",
      "task_id": "string (UUID) | null",
      "parameters": {
        "title": "string",
        "description": "string | null",
        "due_date": "string (ISO 8601) | null",
        "priority": "string | null"
      }
    }
  ],
  "conversation_id": "string (UUID)",
  "timestamp": "string (ISO 8601)"
}
```

**Error Responses**:
- 400 Bad Request: Invalid message format or length
- 401 Unauthorized: Missing or invalid JWT token
- 429 Too Many Requests: Rate limit exceeded
- 500 Internal Server Error: AI service unavailable

---

### GET /api/v1/chat/history

Retrieve chat conversation history for authenticated user.

**Query Parameters**:
- `conversation_id` (string UUID, optional): Filter by conversation
- `limit` (integer, optional): Max results, default: 50
- `offset` (integer, optional): Pagination offset, default: 0

**Response**: 200 OK
```json
{
  "conversations": [
    {
      "conversation_id": "string (UUID)",
      "messages": [
        {
          "id": "string (UUID)",
          "role": "string (user|assistant)",
          "content": "string",
          "timestamp": "string (ISO 8601)"
        }
      ],
      "created_at": "string (ISO 8601)",
      "updated_at": "string (ISO 8601)"
    }
  ],
  "total": "integer",
  "limit": "integer",
  "offset": "integer"
}
```

---

## Integration Notes

- Chat API calls task-service via Dapr service invocation for task operations
- Does NOT publish events directly (task-service publishes events)
- Uses GROQ API for AI inference
- Implements rate limiting (10 requests per minute per user)
- Conversation history stored in PostgreSQL via task-service database
