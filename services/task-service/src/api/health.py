from fastapi import APIRouter, Response, status
from sqlalchemy import text
import logging
import os

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/health")
async def health_check():
    """
    Health check endpoint for Kubernetes probes.
    Checks database connectivity and returns appropriate status.
    """
    checks = {
        "service": "task-service",
        "status": "healthy",
        "checks": {}
    }

    all_healthy = True

    # Check database connectivity
    try:
        from ..database import engine
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        checks["checks"]["database"] = "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        checks["checks"]["database"] = f"unhealthy: {str(e)}"
        all_healthy = False

    # Check Kafka/Dapr connectivity (optional - don't fail health check)
    try:
        import requests
        dapr_port = os.getenv("DAPR_HTTP_PORT", "3500")
        response = requests.get(
            f"http://localhost:{dapr_port}/v1.0/healthz",
            timeout=2
        )
        if response.status_code == 200:
            checks["checks"]["dapr"] = "healthy"
        else:
            checks["checks"]["dapr"] = f"unhealthy: status {response.status_code}"
            # Don't fail overall health check for Dapr issues
    except Exception as e:
        logger.warning(f"Dapr health check failed: {e}")
        checks["checks"]["dapr"] = f"unavailable: {str(e)}"
        # Don't fail overall health check for Dapr issues

    # Set overall status
    if not all_healthy:
        checks["status"] = "unhealthy"
        return Response(
            content=str(checks),
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            media_type="application/json"
        )

    return checks

@router.get("/health/liveness")
async def liveness_check():
    """
    Liveness probe - checks if service is alive.
    Returns 200 if process is running, 503 otherwise.
    """
    return {"status": "alive", "service": "task-service"}

@router.get("/health/readiness")
async def readiness_check():
    """
    Readiness probe - checks if service is ready to accept traffic.
    Verifies database connectivity.
    """
    try:
        from ..database import engine
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ready", "service": "task-service"}
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return Response(
            content=f'{{"status": "not ready", "error": "{str(e)}"}}',
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            media_type="application/json"
        )
