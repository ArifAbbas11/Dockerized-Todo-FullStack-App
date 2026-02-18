# Event Schema: task.completed

**Event Type**: `task.completed`
**Publisher**: task-service
**Consumers**: audit-service, websocket-service, recurring-service

## Schema

```json
{
  "event_id": "string (UUID)",
  "event_type": "task.completed",
  "user_id": "string (UUID)",
  "timestamp": "string (ISO 8601 datetime)",
  "payload": {
    "task_id": "string (UUID)",
    "title": "string",
    "recurrence_rule_id": "string (UUID) | null",
    "completed_at": "string (ISO 8601 datetime)"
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
  "event_id": "660f9511-f30c-52e5-b827-557766551111",
  "event_type": "task.completed",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "timestamp": "2026-02-12T15:45:00Z",
  "payload": {
    "task_id": "789e0123-e45b-67c8-d901-234567890abc",
    "title": "Buy groceries",
    "recurrence_rule_id": "abc123de-f456-7890-abcd-ef1234567890",
    "completed_at": "2026-02-12T15:45:00Z"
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
- **recurring-service**: If recurrence_rule_id present, generate new task instance based on recurrence rule
