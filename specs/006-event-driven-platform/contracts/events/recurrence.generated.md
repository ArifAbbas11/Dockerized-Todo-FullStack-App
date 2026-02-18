# Event Schema: recurrence.generated

**Event Type**: `recurrence.generated`
**Publisher**: recurring-service
**Consumers**: audit-service, websocket-service

## Schema

```json
{
  "event_id": "string (UUID)",
  "event_type": "recurrence.generated",
  "user_id": "string (UUID)",
  "timestamp": "string (ISO 8601 datetime)",
  "payload": {
    "new_task_id": "string (UUID)",
    "parent_task_id": "string (UUID)",
    "recurrence_rule_id": "string (UUID)",
    "title": "string",
    "due_date": "string (ISO 8601 datetime) | null",
    "next_occurrence": "string (ISO 8601 datetime)"
  },
  "metadata": {
    "service": "recurring-service",
    "version": "string"
  }
}
```

## Example

```json
{
  "event_id": "bb0f9a66-k85h-a7j0-g372-aa2211aa6666",
  "event_type": "recurrence.generated",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "timestamp": "2026-02-12T15:45:00Z",
  "payload": {
    "new_task_id": "def456gh-i789-0123-bcde-fg4567890123",
    "parent_task_id": "789e0123-e45b-67c8-d901-234567890abc",
    "recurrence_rule_id": "abc123de-f456-7890-abcd-ef1234567890",
    "title": "Buy groceries",
    "due_date": "2026-02-19T18:00:00Z",
    "next_occurrence": "2026-02-26T18:00:00Z"
  },
  "metadata": {
    "service": "recurring-service",
    "version": "1.0.0"
  }
}
```

## Consumer Actions

- **audit-service**: Log event to audit_logs table
- **websocket-service**: Broadcast new task creation to connected clients for user_id
