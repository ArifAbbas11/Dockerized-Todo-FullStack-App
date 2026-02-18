# API Contract: Recurring Service

**Service**: recurring-service
**Base URL**: `/api/v1/recurrence`
**Authentication**: JWT Bearer token required

## Endpoints

### POST /api/v1/recurrence/rules

Create a recurrence rule for a task.

**Request Body**:
```json
{
  "task_id": "string (UUID, required)",
  "frequency": "string (required: daily|weekly|monthly|yearly)",
  "interval": "integer (required, min: 1, max: 365)",
  "days_of_week": ["string"] (optional: mon|tue|wed|thu|fri|sat|sun),
  "day_of_month": "integer (optional, 1-31)",
  "end_date": "string (ISO 8601, optional)",
  "max_occurrences": "integer (optional, min: 1)"
}
```

**Response**: 201 Created
```json
{
  "id": "string (UUID)",
  "task_id": "string (UUID)",
  "user_id": "string (UUID)",
  "frequency": "string",
  "interval": "integer",
  "days_of_week": ["string"] | null,
  "day_of_month": "integer | null",
  "end_date": "string (ISO 8601) | null",
  "max_occurrences": "integer | null",
  "occurrences_count": 0,
  "next_occurrence": "string (ISO 8601)",
  "is_active": true,
  "created_at": "string (ISO 8601)",
  "updated_at": "string (ISO 8601)"
}
```

---

### GET /api/v1/recurrence/rules

List recurrence rules for authenticated user.

**Query Parameters**:
- `task_id` (string UUID, optional): Filter by task
- `is_active` (boolean, optional): Filter by active status
- `limit` (integer, optional): Max results, default: 100
- `offset` (integer, optional): Pagination offset, default: 0

**Response**: 200 OK
```json
{
  "rules": [
    {
      "id": "string (UUID)",
      "task_id": "string (UUID)",
      "frequency": "string",
      "interval": "integer",
      "next_occurrence": "string (ISO 8601)",
      "is_active": "boolean"
    }
  ],
  "total": "integer",
  "limit": "integer",
  "offset": "integer"
}
```

---

### DELETE /api/v1/recurrence/rules/{rule_id}

Delete a recurrence rule (stops future task generation).

**Response**: 204 No Content

---

## Event Consumption

- **Subscribes to**: `task.completed` (topic: task-events)
- **Action**: When task with recurrence_rule_id is completed, generate new task instance based on rule
- **Publishes**: `recurrence.generated` event after creating new task instance

## Business Logic

- Calculates next occurrence based on frequency and interval
- Respects end_date and max_occurrences limits
- Deactivates rule when limits reached
- Uses Dapr Jobs API for scheduled task generation checks
