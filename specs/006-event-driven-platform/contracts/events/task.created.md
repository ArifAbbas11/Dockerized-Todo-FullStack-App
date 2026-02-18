# Event Schema: task.created

**Event Type**: `task.created`
**Publisher**: task-service
**Consumers**: audit-service, websocket-service, notification-service

## Schema

```json
{
  "event_id": "string (UUID)",
  "event_type": "task.created",
  "user_id": "string (UUID)",
  "timestamp": "string (ISO 8601 datetime)",
  "payload": {
    "task_id": "string (UUID)",
    "title": "string (max 500 chars)",
    "description": "string (max 5000 chars) | null",
    "due_date": "string (ISO 8601 datetime) | null",
    "priority": "string (low|medium|high|urgent) | null",
    "category": "string | null",
    "tags": ["string"],
    "parent_task_id": "string (UUID) | null",
    "recurrence_rule_id": "string (UUID) | null"
  },
  "metadata": {
    "service": "task-service",
    "version": "string"
  }
}
```

## Example

```json
{
  "event_id": "550e8400-e29b-41d4-a716-446655440000",
  "event_type": "task.created",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "timestamp": "2026-02-12T10:30:00Z",
  "payload": {
    "task_id": "789e0123-e45b-67c8-d901-234567890abc",
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "due_date": "2026-02-15T18:00:00Z",
    "priority": "medium",
    "category": "shopping",
    "tags": ["shopping", "home"],
    "parent_task_id": null,
    "recurrence_rule_id": null
  },
  "metadata": {
    "service": "task-service",
    "version": "1.0.0"
  }
}
```

## Consumer Actions

- **audit-service**: Log event to audit_logs table
- **websocket-service**: Broadcast to connected clients for user_id
- **notification-service**: Check if reminder needed, schedule if due_date present
