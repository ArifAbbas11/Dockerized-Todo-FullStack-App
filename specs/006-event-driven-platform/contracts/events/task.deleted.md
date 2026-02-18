# Event Schema: task.deleted

**Event Type**: `task.deleted`
**Publisher**: task-service
**Consumers**: audit-service, websocket-service

## Schema

```json
{
  "event_id": "string (UUID)",
  "event_type": "task.deleted",
  "user_id": "string (UUID)",
  "timestamp": "string (ISO 8601 datetime)",
  "payload": {
    "task_id": "string (UUID)",
    "title": "string"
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
  "event_id": "880f9733-h52e-74g7-d049-779988773333",
  "event_type": "task.deleted",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "timestamp": "2026-02-12T17:00:00Z",
  "payload": {
    "task_id": "789e0123-e45b-67c8-d901-234567890abc",
    "title": "Buy groceries"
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
