```yaml
---
name: dapr-runtime-integration
description: Integrate Dapr sidecars to abstract infrastructure using Pub/Sub, State, Bindings, Service Invocation, and Secrets.
---

# Dapr Runtime Skill

## Instructions

1. Replace direct infra libraries with Dapr APIs
2. Use HTTP/gRPC calls to localhost:3500
3. Configure components via YAML only

## Building Blocks
- Pub/Sub (Kafka abstraction)
- State store
- Jobs API (scheduled reminders)
- Service invocation
- Secrets store

## Rules
- No direct Kafka/Postgres clients
- Infrastructure must be swappable
- Config lives in dapr-components/

## Example
```python
await httpx.post(
  "http://localhost:3500/v1.0/publish/kafka-pubsub/task-events",
  json=event
)
