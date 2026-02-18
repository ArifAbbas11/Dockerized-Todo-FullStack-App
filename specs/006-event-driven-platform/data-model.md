# Data Model: Cloud-Native Event-Driven Todo Chatbot Platform

**Feature**: 006-event-driven-platform
**Date**: 2026-02-12
**Purpose**: Define entity schemas and relationships for Phase V microservices architecture

## Overview

This document defines the data model for the event-driven todo chatbot platform. Entities are organized by service ownership, with clear boundaries to support microservices architecture and loose coupling.

## Entity Ownership by Service

| Entity | Owning Service | Purpose |
|--------|---------------|---------|
| User | chat-api | User accounts and authentication |
| Task | task-service | Todo items with advanced features |
| RecurrenceRule | recurring-service | Recurring task definitions |
| Reminder | notification-service | Scheduled reminders |
| Conversation | chat-api | Chatbot conversation history |
| Message | chat-api | Individual chat messages |
| AuditLog | audit-service | Event audit trail |
| Event | (all services) | Domain events (not persisted, streamed via Kafka) |

## Core Entities

### User

**Owning Service**: chat-api
**Storage**: Neon PostgreSQL (users table)

**Attributes**:
```python
class User:
    id: UUID                    # Primary key
    email: str                  # Unique, indexed
    hashed_password: str        # Bcrypt hash
    created_at: datetime        # UTC timestamp
    updated_at: datetime        # UTC timestamp
```

**Validation Rules**:
- Email must be valid format and unique
- Password must be hashed with bcrypt (never store plaintext)
- Timestamps in UTC

**Relationships**:
- One user has many tasks (via user_id foreign key in Task)
- One user has many conversations (via user_id foreign key in Conversation)

**State Transitions**: None (users don't have state transitions)

---

### Task

**Owning Service**: task-service
**Storage**: Neon PostgreSQL (tasks table)

**Attributes**:
```python
class Task:
    id: UUID                    # Primary key
    user_id: UUID               # Foreign key to User (indexed)
    title: str                  # Max 500 chars, required
    description: str | None     # Max 5000 chars, optional
    is_completed: bool          # Default false
    due_date: datetime | None   # UTC timestamp, optional, indexed
    priority: str | None        # Enum: low, medium, high, urgent (indexed)
    category: str | None        # User-defined category (indexed)
    tags: list[str]             # JSON array, max 10 tags
    parent_task_id: UUID | None # Self-referential foreign key (subtasks)
    recurrence_rule_id: UUID | None  # Foreign key to RecurrenceRule
    created_at: datetime        # UTC timestamp
    updated_at: datetime        # UTC timestamp
```

**Validation Rules**:
- Title required, max 500 characters
- Description optional, max 5000 characters
- Priority must be one of: low, medium, high, urgent (if provided)
- Tags array max 10 items
- Due date must be in future (if provided)
- Parent task must exist and belong to same user (if provided)

**Relationships**:
- Many tasks belong to one user (via user_id)
- One task may have many subtasks (via parent_task_id)
- One task may have one recurrence rule (via recurrence_rule_id)
- One task may have many reminders (via task_id in Reminder)

**State Transitions**:
```
[Created] --complete--> [Completed]
[Completed] --uncomplete--> [Created]
[Created] --delete--> [Deleted]
[Completed] --delete--> [Deleted]
```

**Indexes**:
- user_id (for filtering by user)
- due_date (for sorting and filtering)
- priority (for filtering)
- category (for filtering)
- is_completed (for filtering)

---

### RecurrenceRule

**Owning Service**: recurring-service
**Storage**: Neon PostgreSQL (recurrence_rules table)

**Attributes**:
```python
class RecurrenceRule:
    id: UUID                    # Primary key
    user_id: UUID               # Foreign key to User (indexed)
    task_id: UUID               # Foreign key to Task (unique)
    frequency: str              # Enum: daily, weekly, monthly
    interval: int               # Every N days/weeks/months (default 1)
    days_of_week: list[int] | None  # For weekly: [0-6] (0=Monday)
    day_of_month: int | None    # For monthly: 1-31
    end_date: datetime | None   # UTC timestamp, optional
    last_generated_at: datetime | None  # Last time instance was created
    created_at: datetime        # UTC timestamp
    updated_at: datetime        # UTC timestamp
```

**Validation Rules**:
- Frequency must be one of: daily, weekly, monthly
- Interval must be positive integer
- Days of week must be 0-6 (if provided)
- Day of month must be 1-31 (if provided)
- End date must be in future (if provided)

**Relationships**:
- Many recurrence rules belong to one user (via user_id)
- One recurrence rule belongs to one task (via task_id, unique constraint)

**State Transitions**: None (rules are static until updated or deleted)

**Business Logic**:
- When task with recurrence rule is completed, generate new task instance
- New instance inherits: title, description, priority, category, tags, recurrence_rule_id
- New instance gets new due_date based on recurrence rule
- Update last_generated_at timestamp

---

### Reminder

**Owning Service**: notification-service
**Storage**: Neon PostgreSQL (reminders table)

**Attributes**:
```python
class Reminder:
    id: UUID                    # Primary key
    user_id: UUID               # Foreign key to User (indexed)
    task_id: UUID               # Foreign key to Task (indexed)
    reminder_time: datetime     # UTC timestamp when to send reminder
    notification_sent: bool     # Default false
    sent_at: datetime | None    # UTC timestamp when sent
    created_at: datetime        # UTC timestamp
    updated_at: datetime        # UTC timestamp
```

**Validation Rules**:
- Reminder time must be in future (when created)
- Task must exist and belong to same user

**Relationships**:
- Many reminders belong to one user (via user_id)
- Many reminders belong to one task (via task_id)

**State Transitions**:
```
[Pending] --send--> [Sent]
[Pending] --cancel--> [Cancelled]
```

**Business Logic**:
- Dapr Jobs API schedules reminder delivery
- When reminder_time arrives, send notification and set notification_sent=true
- If task is deleted, cancel associated reminders

---

### Conversation

**Owning Service**: chat-api
**Storage**: Neon PostgreSQL (conversations table)

**Attributes**:
```python
class Conversation:
    id: UUID                    # Primary key
    user_id: UUID               # Foreign key to User (indexed)
    title: str | None           # Optional conversation title
    created_at: datetime        # UTC timestamp
    updated_at: datetime        # UTC timestamp
```

**Validation Rules**:
- User must exist

**Relationships**:
- Many conversations belong to one user (via user_id)
- One conversation has many messages (via conversation_id in Message)

**State Transitions**: None

---

### Message

**Owning Service**: chat-api
**Storage**: Neon PostgreSQL (messages table)

**Attributes**:
```python
class Message:
    id: UUID                    # Primary key
    conversation_id: UUID       # Foreign key to Conversation (indexed)
    role: str                   # Enum: user, assistant, system
    content: str                # Message text
    tool_calls: JSON | None     # MCP tool calls (if assistant message)
    created_at: datetime        # UTC timestamp
```

**Validation Rules**:
- Role must be one of: user, assistant, system
- Content required
- Conversation must exist

**Relationships**:
- Many messages belong to one conversation (via conversation_id)

**State Transitions**: None (messages are immutable)

---

### AuditLog

**Owning Service**: audit-service
**Storage**: Neon PostgreSQL (audit_logs table)

**Attributes**:
```python
class AuditLog:
    id: UUID                    # Primary key
    event_id: str               # Event ID from Kafka event
    event_type: str             # Event type (task.created, task.updated, etc.)
    user_id: UUID               # User who triggered event (indexed)
    entity_type: str            # Entity type (task, user, etc.)
    entity_id: UUID             # Entity ID
    payload: JSON               # Full event payload
    timestamp: datetime         # UTC timestamp (from event)
    created_at: datetime        # UTC timestamp (when logged)
```

**Validation Rules**:
- Event ID must be unique
- Event type required
- Timestamp required

**Relationships**: None (audit logs are independent)

**State Transitions**: None (audit logs are immutable)

**Indexes**:
- event_id (unique)
- user_id (for filtering by user)
- event_type (for filtering by event type)
- timestamp (for sorting)

---

## Event Schema (Not Persisted)

**Purpose**: Events are streamed through Kafka, not persisted in database (except in audit logs)

**Base Event Structure**:
```python
class Event:
    event_id: str               # UUID, unique identifier
    event_type: str             # Event type (task.created, task.updated, etc.)
    user_id: UUID               # User who triggered event
    timestamp: datetime         # UTC timestamp
    payload: dict               # Event-specific data
    metadata: dict              # Additional context (service, version, etc.)
```

**Event Types**:
- `task.created`: New task created
- `task.updated`: Task updated
- `task.completed`: Task marked as completed
- `task.uncompleted`: Task marked as not completed
- `task.deleted`: Task deleted
- `reminder.scheduled`: Reminder scheduled
- `reminder.sent`: Reminder notification sent
- `recurrence.generated`: New recurring task instance generated

**Event Payload Examples**:

```json
// task.created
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
    "tags": ["shopping", "home"]
  },
  "metadata": {
    "service": "task-service",
    "version": "1.0.0"
  }
}
```

---

## Database Schema Summary

### Tables by Service

**chat-api**:
- users
- conversations
- messages

**task-service**:
- tasks

**recurring-service**:
- recurrence_rules

**notification-service**:
- reminders

**audit-service**:
- audit_logs

### Foreign Key Relationships

```
User (chat-api)
  ├─> Task (task-service) [user_id]
  ├─> Conversation (chat-api) [user_id]
  ├─> RecurrenceRule (recurring-service) [user_id]
  └─> Reminder (notification-service) [user_id]

Task (task-service)
  ├─> Task (task-service) [parent_task_id] (self-referential)
  ├─> RecurrenceRule (recurring-service) [recurrence_rule_id]
  └─> Reminder (notification-service) [task_id]

Conversation (chat-api)
  └─> Message (chat-api) [conversation_id]
```

**Note**: Foreign keys across services are logical only (not enforced by database). Services maintain referential integrity through event-driven patterns and eventual consistency.

---

## Migration Strategy

### Phase A: Service Foundation
- Keep existing database schema (users, tasks, conversations, messages)
- Add new columns to tasks table: priority, category, tags, parent_task_id, recurrence_rule_id

### Phase B: Event-Driven Architecture
- No schema changes (events not persisted)

### Phase C: Dapr Integration
- No schema changes

### Phase D: Local Kubernetes Deployment
- Create recurrence_rules table
- Create reminders table
- Create audit_logs table

### Phase E-H: Cloud, CI/CD, Observability, Hardening
- No schema changes

### Migration Scripts
- Use Alembic for database migrations
- Migrations run automatically on service startup
- Each service manages its own tables
- Backward-compatible migrations only (additive changes)

---

## Data Consistency Patterns

### Strong Consistency (Within Service)
- Task CRUD operations within task-service
- User authentication within chat-api
- Conversation history within chat-api

### Eventual Consistency (Across Services)
- Recurring task generation (recurring-service consumes task.completed events)
- Reminder scheduling (notification-service consumes task.created/updated events)
- Audit logging (audit-service consumes all events)
- Real-time updates (websocket-service consumes all task events)

### Idempotency
- All event consumers use event_id to detect duplicates
- Database operations use upsert patterns where appropriate
- Retry logic with exponential backoff

---

## Next Steps

1. Generate contracts/ with event schemas and API contracts
2. Generate quickstart.md with deployment guide
3. Run `/sp.tasks` to break down into implementation tasks
