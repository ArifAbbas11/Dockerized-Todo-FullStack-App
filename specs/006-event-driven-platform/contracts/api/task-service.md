# API Contract: Task Service

**Service**: task-service
**Base URL**: `/api/v1/tasks`
**Authentication**: JWT Bearer token required

## Endpoints

### GET /api/v1/tasks

List tasks for authenticated user with filtering, sorting, and search.

**Query Parameters**:
- `search` (string, optional): Full-text search in title and description
- `priority` (string, optional): Filter by priority (low|medium|high|urgent)
- `category` (string, optional): Filter by category
- `tags` (string, optional): Comma-separated tags to filter by
- `is_completed` (boolean, optional): Filter by completion status
- `due_date_from` (ISO 8601 datetime, optional): Filter tasks due after this date
- `due_date_to` (ISO 8601 datetime, optional): Filter tasks due before this date
- `sort_by` (string, optional): Sort field (due_date|priority|created_at|title)
- `sort_order` (string, optional): Sort order (asc|desc), default: asc
- `limit` (integer, optional): Max results, default: 100
- `offset` (integer, optional): Pagination offset, default: 0

**Response**: 200 OK
```json
{
  "tasks": [
    {
      "id": "string (UUID)",
      "user_id": "string (UUID)",
      "title": "string",
      "description": "string | null",
      "is_completed": "boolean",
      "due_date": "string (ISO 8601) | null",
      "priority": "string | null",
      "category": "string | null",
      "tags": ["string"],
      "parent_task_id": "string (UUID) | null",
      "recurrence_rule_id": "string (UUID) | null",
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

### POST /api/v1/tasks

Create a new task.

**Request Body**:
```json
{
  "title": "string (required, max 500 chars)",
  "description": "string (optional, max 5000 chars)",
  "due_date": "string (ISO 8601, optional)",
  "priority": "string (optional: low|medium|high|urgent)",
  "category": "string (optional)",
  "tags": ["string"] (optional, max 10),
  "parent_task_id": "string (UUID, optional)"
}
```

**Response**: 201 Created
```json
{
  "id": "string (UUID)",
  "user_id": "string (UUID)",
  "title": "string",
  "description": "string | null",
  "is_completed": false,
  "due_date": "string (ISO 8601) | null",
  "priority": "string | null",
  "category": "string | null",
  "tags": ["string"],
  "parent_task_id": "string (UUID) | null",
  "recurrence_rule_id": null,
  "created_at": "string (ISO 8601)",
  "updated_at": "string (ISO 8601)"
}
```

**Events Published**: `task.created`

---

### PATCH /api/v1/tasks/{task_id}/complete

Mark task as completed.

**Response**: 200 OK
```json
{
  "id": "string (UUID)",
  "is_completed": true,
  "updated_at": "string (ISO 8601)"
}
```

**Events Published**: `task.completed`

---

### DELETE /api/v1/tasks/{task_id}

Delete a task.

**Response**: 204 No Content

**Events Published**: `task.deleted`
