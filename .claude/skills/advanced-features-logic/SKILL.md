---
name: advanced-features-logic
description: Implement advanced Todo application features including recurring tasks, reminders, priorities, tags, search, filter, and sorting using clean domain-driven logic.
---

# Advanced Features Logic Skill

## Instructions

1. Implement business rules only (no infra logic)
2. Keep logic framework-agnostic and testable
3. Use services/use-cases pattern
4. Publish domain events instead of direct side effects

## Features to Implement
- Recurring tasks engine
- Due dates + reminders
- Priorities
- Tags
- Search
- Filter
- Sort

## Event Rules
- Never send notifications directly
- Always publish events:
  - task.created
  - task.updated
  - task.completed
  - reminder.scheduled

## Best Practices
- Pure functions where possible
- No Kafka/Dapr imports here
- Business layer only
- 100% unit-testable

## Example
```python
event_bus.publish("task.completed", task.dict())
