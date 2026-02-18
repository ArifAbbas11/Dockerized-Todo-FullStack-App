# Event Schema: reminder.sent

**Event Type**: `reminder.sent`
**Publisher**: notification-service
**Consumers**: audit-service, websocket-service

## Schema

```json
{
  "event_id": "string (UUID)",
  "event_type": "reminder.sent",
  "user_id": "string (UUID)",
  "timestamp": "string (ISO 8601 datetime)",
  "payload": {
    "reminder_id": "string (UUID)",
    "task_id": "string (UUID)",
    "task_title": "string",
    "reminder_type": "string (email|push|websocket)",
    "sent_at": "string (ISO 8601 datetime)"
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
  "event_id": "aa0f9955-j74g-96i9-f261-991100995555",
  "event_type": "reminder.sent",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "timestamp": "2026-02-15T09:00:00Z",
  "payload": {
    "reminder_id": "abc123de-f456-7890-abcd-ef1234567890",
    "task_id": "789e0123-e45b-67c8-d901-234567890abc",
    "task_title": "Buy groceries",
    "reminder_type": "websocket",
    "sent_at": "2026-02-15T09:00:00Z"
  },
  "metadata": {
    "service": "notification-service",
    "version": "1.0.0"
  }
}
```

## Consumer Actions

- **audit-service**: Log event to audit_logs table
- **websocket-service**: Broadcast reminder notification to connected clients for user_id
