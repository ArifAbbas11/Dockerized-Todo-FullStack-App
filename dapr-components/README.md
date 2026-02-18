# Dapr Component Configuration Guide

This directory contains Dapr component configurations for local development and production environments.

## Components Overview

### Pub/Sub Components

#### Local Development: `pubsub-kafka.yaml`
- **Type**: `pubsub.kafka`
- **Backend**: Redpanda (Kafka-compatible)
- **Broker**: `redpanda:9092`
- **Authentication**: None
- **Use Case**: Local Minikube/Docker development

#### Production: `pubsub-kafka-prod.yaml`
- **Type**: `pubsub.kafka`
- **Backend**: Oracle Streaming Service (Kafka-compatible)
- **Broker**: `cell-1.streaming.us-ashburn-1.oci.oraclecloud.com:9092`
- **Authentication**: SASL_SSL with PLAIN mechanism
- **Use Case**: Production deployment on OKE

**Required Secrets for Production**:
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: oci-streaming-credentials
type: Opaque
stringData:
  username: "<tenancy-name>/<username>/<stream-pool-ocid>"
  password: "<auth-token>"
  ca-cert: |
    -----BEGIN CERTIFICATE-----
    <CA certificate content>
    -----END CERTIFICATE-----
```

### State Store Components

#### Local Development: `statestore-redis.yaml`
- **Type**: `state.redis`
- **Backend**: Redis in Kubernetes
- **Host**: `redis:6379`
- **Authentication**: None
- **Use Case**: Local Minikube/Docker development

#### Production: `statestore-redis-prod.yaml`
- **Type**: `state.redis`
- **Backend**: OCI Cache with Redis or managed Redis
- **Host**: From secret
- **Authentication**: Password with TLS
- **Use Case**: Production deployment on OKE

**Required Secrets for Production**:
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: redis-credentials
type: Opaque
stringData:
  host: "<redis-host>:6379"
  password: "<redis-password>"
```

### Secret Store Component

#### `secrets-kubernetes.yaml`
- **Type**: `secretstores.kubernetes`
- **Backend**: Kubernetes native secrets
- **Use Case**: Both local and production

## Component Scoping

Components are scoped to specific services to limit access:

### Pub/Sub Scopes
- `task-service` - Publishes events
- `audit-service` - Consumes all events
- `recurring-service` - Consumes task.completed
- `notification-service` - Consumes task.created
- `websocket-service` - Consumes all events

### State Store Scopes
- `websocket-service` - Stores connection state

## Deployment Instructions

### Local Development (Minikube)

1. Apply local components:
```bash
kubectl apply -f dapr-components/pubsub-kafka.yaml
kubectl apply -f dapr-components/statestore-redis.yaml
kubectl apply -f dapr-components/secrets-kubernetes.yaml
```

2. Verify components:
```bash
kubectl get components
```

### Production (OKE)

1. Create required secrets:
```bash
# Oracle Streaming credentials
kubectl create secret generic oci-streaming-credentials \
  --from-literal=username="<tenancy>/<user>/<stream-pool-ocid>" \
  --from-literal=password="<auth-token>" \
  --from-file=ca-cert=./oci-ca-cert.pem

# Redis credentials
kubectl create secret generic redis-credentials \
  --from-literal=host="<redis-host>:6379" \
  --from-literal=password="<redis-password>"
```

2. Apply production components:
```bash
kubectl apply -f dapr-components/pubsub-kafka-prod.yaml
kubectl apply -f dapr-components/statestore-redis-prod.yaml
kubectl apply -f dapr-components/secrets-kubernetes.yaml
```

3. Verify components:
```bash
kubectl get components
dapr components -k
```

## Infrastructure Portability

The key benefit of Dapr abstraction is **zero code changes** when swapping infrastructure:

### Swapping Kafka for RabbitMQ

1. Create new component file `pubsub-rabbitmq.yaml`:
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: pubsub-kafka  # Keep same name!
spec:
  type: pubsub.rabbitmq
  version: v1
  metadata:
  - name: host
    value: "amqp://rabbitmq:5672"
  - name: consumerID
    value: "todo-app"
```

2. Apply new component:
```bash
kubectl apply -f pubsub-rabbitmq.yaml
```

3. Restart pods to pick up new component:
```bash
kubectl rollout restart deployment -l app=task-service
```

**No application code changes required!**

### Swapping Redis for PostgreSQL State Store

1. Create new component file `statestore-postgres.yaml`:
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: statestore-redis  # Keep same name!
spec:
  type: state.postgresql
  version: v1
  metadata:
  - name: connectionString
    value: "host=postgres port=5432 user=postgres password=postgres dbname=dapr"
```

2. Apply and restart:
```bash
kubectl apply -f statestore-postgres.yaml
kubectl rollout restart deployment websocket-service
```

**No application code changes required!**

## Testing Infrastructure Swapping

### Test 1: Verify Pub/Sub Works
```bash
# Check Dapr sidecar logs
kubectl logs -l app=task-service -c daprd

# Create a task and verify event is published
curl -X POST http://task-service:8001/users/{user_id}/tasks \
  -H "Authorization: Bearer <token>" \
  -d '{"title": "Test task"}'

# Check audit service received event
kubectl logs -l app=audit-service | grep "task.created"
```

### Test 2: Verify State Store Works
```bash
# Connect WebSocket and check state
kubectl logs -l app=websocket-service -c daprd | grep "state"

# Verify connection is stored in Redis/state store
kubectl exec -it redis-0 -- redis-cli KEYS "todo-app:ws-connections:*"
```

### Test 3: Swap Components
```bash
# Apply different component (e.g., RabbitMQ instead of Kafka)
kubectl apply -f pubsub-rabbitmq.yaml

# Restart services
kubectl rollout restart deployment task-service audit-service

# Verify events still flow correctly
# (Same test as Test 1)
```

## Troubleshooting

### Component Not Loading
```bash
# Check Dapr sidecar logs
kubectl logs <pod-name> -c daprd

# Check component status
dapr components -k
```

### Authentication Errors (Production)
```bash
# Verify secrets exist
kubectl get secret oci-streaming-credentials
kubectl get secret redis-credentials

# Check secret values
kubectl get secret oci-streaming-credentials -o yaml
```

### Connection Errors
```bash
# Test connectivity from pod
kubectl exec -it <pod-name> -- curl -v telnet://redpanda:9092
kubectl exec -it <pod-name> -- curl -v telnet://redis:6379
```

## Component Configuration Reference

### Kafka Pub/Sub Metadata
- `brokers`: Comma-separated list of Kafka brokers
- `consumerGroup`: Consumer group ID
- `authType`: Authentication type (none, password, certificate)
- `saslUsername`: SASL username (for password auth)
- `saslPassword`: SASL password (for password auth)
- `enableIdempotence`: Enable idempotent producer
- `maxRetries`: Maximum retry attempts

### Redis State Store Metadata
- `redisHost`: Redis host and port
- `redisPassword`: Redis password
- `enableTLS`: Enable TLS encryption
- `actorStateStore`: Enable actor state store
- `keyPrefix`: Key prefix for all keys
- `ttlInSeconds`: Default TTL for keys
- `maxRetries`: Maximum retry attempts

## Best Practices

1. **Use Scopes**: Limit component access to only services that need it
2. **Use Secrets**: Never hardcode credentials in component YAML
3. **Enable Retries**: Configure retry logic for resilience
4. **Enable Metrics**: Set `dapr.io/enable-metrics: "true"` for observability
5. **Test Locally First**: Validate components in Minikube before production
6. **Version Components**: Keep component configs in version control
7. **Document Changes**: Update this README when adding new components

## Additional Resources

- [Dapr Pub/Sub Documentation](https://docs.dapr.io/developing-applications/building-blocks/pubsub/)
- [Dapr State Management Documentation](https://docs.dapr.io/developing-applications/building-blocks/state-management/)
- [Dapr Component Specs](https://docs.dapr.io/reference/components-reference/)
- [Oracle Streaming Service with Dapr](https://docs.oracle.com/en-us/iaas/Content/Streaming/home.htm)
