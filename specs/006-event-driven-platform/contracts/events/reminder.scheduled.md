# Event Schema: reminder.scheduled

**Event Type**: `reminder.scheduled`
**Publisher**: notification-service
**Consumers**: audit-service

## Schema

```json
{
  "event_id": "string (UUID)",
  "event_type": "reminder.scheduled",
  "user_id": "string (UUID)",
  "timestamp": "string (ISO 8601 datetime)",
  "payload": {
    "reminder_id": "string (UUID)",
    "task_id": "string (UUID)",
    "task_title": "string",
    "scheduled_for": "string (ISO 8601 datetime)",
    "reminder_type": "string (email|push|websocket)"
  },
  "metadata": {
    "service": "notification-service",
    "version": "string"
  }
}
```

## Example

```json
{
  "event_id": "990f9844-i63f-85h8-e150-880099884444",
  "event_type": "reminder.scheduled",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "timestamp": "2026-02-12T10:30:00Z",
  "payload": {
    "reminder_id": "abc123de-f456-7890-abcd-ef1234567890",
    "task_id": "789e0123-e45b-67c8-d901-234567890abc",
    "task_title": "Buy groceries",
    "scheduled_for": "2026-02-15T09:00:00Z",
    "reminder_type": "websocket"
  },
  "metadata": {
    "service": "notification-service",
    "version": "1.0.0"
  }
}
```

## Consumer Actions

- **audit-service**: Log event to audit_logs table
