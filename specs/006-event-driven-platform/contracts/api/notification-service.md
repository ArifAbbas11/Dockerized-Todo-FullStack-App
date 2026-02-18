# API Contract: Notification Service

**Service**: notification-service
**Base URL**: `/api/v1/notifications`
**Authentication**: JWT Bearer token required

## Endpoints

### POST /api/v1/notifications/reminders

Create a reminder for a task.

**Request Body**:
```json
{
  "task_id": "string (UUID, required)",
  "remind_at": "string (ISO 8601 datetime, required)",
  "reminder_type": "string (required: email|push|websocket)"
}
```

**Response**: 201 Created
```json
{
  "id": "string (UUID)",
  "task_id": "string (UUID)",
  "user_id": "string (UUID)",
  "remind_at": "string (ISO 8601)",
  "reminder_type": "string",
  "is_sent": false,
  "created_at": "string (ISO 8601)"
}
```

**Events Published**: `reminder.scheduled`

---

### GET /api/v1/notifications/reminders

List reminders for authenticated user.

**Query Parameters**:
- `task_id` (string UUID, optional): Filter by task
- `is_sent` (boolean, optional): Filter by sent status
- `limit` (integer, optional): Max results, default: 100
- `offset` (integer, optional): Pagination offset, default: 0

**Response**: 200 OK
```json
{
  "reminders": [
    {
      "id": "string (UUID)",
      "task_id": "string (UUID)",
      "task_title": "string",
      "remind_at": "string (ISO 8601)",
      "reminder_type": "string",
      "is_sent": "boolean",
      "sent_at": "string (ISO 8601) | null"
    }
  ],
  "total": "integer",
  "limit": "integer",
  "offset": "integer"
}
```

---

### DELETE /api/v1/notifications/reminders/{reminder_id}

Delete a reminder (cancel scheduled notification).

**Response**: 204 No Content

---

## Event Consumption

- **Subscribes to**: `task.created` (topic: task-events)
- **Action**: If task has due_date, automatically schedule reminder 1 hour before due date

## Background Processing

- Uses Dapr Jobs API to schedule reminder delivery
- Checks for due reminders every minute
- Sends reminders via:
  - **websocket**: Broadcasts via websocket-service
  - **email**: (Future implementation)
  - **push**: (Future implementation)
- Publishes `reminder.sent` event after delivery
