"""Prometheus metrics endpoint"""
from fastapi import APIRouter, Response
from prometheus_client import Counter, Gauge, generate_latest, CONTENT_TYPE_LATEST
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Business metrics - these are incremented by application code
tasks_created_total = Counter(
    'tasks_created_total',
    'Total number of tasks created',
    ['user_id']
)

tasks_completed_total = Counter(
    'tasks_completed_total',
    'Total number of tasks completed',
    ['user_id']
)

tasks_deleted_total = Counter(
    'tasks_deleted_total',
    'Total number of tasks deleted',
    ['user_id']
)

events_published_total = Counter(
    'events_published_total',
    'Total number of events published',
    ['event_type']
)

events_consumed_total = Counter(
    'events_consumed_total',
    'Total number of events consumed',
    ['event_type', 'consumer']
)

database_connection_pool_size = Gauge(
    'database_connection_pool_size',
    'Current database connection pool size'
)

database_connection_pool_available = Gauge(
    'database_connection_pool_available',
    'Available database connections in pool'
)

@router.get("/metrics")
async def metrics():
    """Expose Prometheus metrics"""
    try:
        metrics_output = generate_latest()
        return Response(content=metrics_output, media_type=CONTENT_TYPE_LATEST)
    except Exception as e:
        logger.error(f"Failed to generate metrics: {e}", exc_info=True)
        return Response(content=b"", media_type=CONTENT_TYPE_LATEST, status_code=500)
