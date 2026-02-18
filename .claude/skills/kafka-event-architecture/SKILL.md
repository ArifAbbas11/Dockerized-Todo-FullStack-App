```yaml
---
name: kafka-event-architecture
description: Design and implement Kafka-based event-driven communication between services using topics, producers, and consumers.
---

# Kafka Event Architecture Skill

## Instructions

1. Use event-driven design
2. Producers publish only
3. Consumers process asynchronously
4. Never couple services directly

## Required Topics
- task-events
- reminders
- task-updates

## Responsibilities
- Define event schemas
- Configure producers
- Configure consumers
- Handle retries + idempotency

## Best Practices
- JSON events only
- Small payloads
- Version schemas
- At-least-once delivery safe

## Example
```python
producer.send("task-events", {"event_type": "created"})
