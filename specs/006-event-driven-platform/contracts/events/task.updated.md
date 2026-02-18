# Event Schema: task.updated

**Event Type**: `task.updated`
**Publisher**: task-service
**Consumers**: audit-service, websocket-service

## Schema

```json
{
  "event_id": "string (UUID)",
  "event_type": "task.updated",
  "user_id": "string (UUID)",
  "timestamp": "string (ISO 8601 datetime)",
  "payload": {
    "task_id": "string (UUID)",
    "changes": {
      "title": "string | null",
      "description": "string | null",
      "due_date": "string (ISO 8601 datetime) | null",
      "priority": "string (low|medium|high|urgent) | null",
      "category": "string | null",
      "tags": ["string"] | null
    }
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
  "event_id": "770f9622-g41d-63f6-c938-668877662222",
  "event_type": "task.updated",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "timestamp": "2026-02-12T16:20:00Z",
  "payload": {
    "task_id": "789e0123-e45b-67c8-d901-234567890abc",
    "changes": {
      "priority": "high",
      "due_date": "2026-02-14T18:00:00Z"
    }
  },
  "metadata": {
    "service": "task-service",
    "version": "1.0.0"
  }
}
```

## Consumer Actions

- **audit-service**: Log event to audit_logs table with changed fields
- **websocket-service**: Broadcast to connected clients for user_id
