"""Correlation ID middleware for distributed tracing"""
import uuid
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.datastructures import Headers
import logging

logger = logging.getLogger(__name__)

class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Middleware to add correlation IDs to requests and logs"""

    async def dispatch(self, request: Request, call_next):
        # Extract or generate correlation ID
        correlation_id = request.headers.get('X-Correlation-ID')
        if not correlation_id:
            correlation_id = str(uuid.uuid4())

        # Store in request state for access in route handlers
        request.state.correlation_id = correlation_id

        # Add to logging context
        old_factory = logging.getLogRecordFactory()

        def record_factory(*args, **kwargs):
            record = old_factory(*args, **kwargs)
            record.correlation_id = correlation_id
            return record

        logging.setLogRecordFactory(record_factory)

        try:
            # Process request
            response = await call_next(request)

            # Add correlation ID to response headers
            response.headers['X-Correlation-ID'] = correlation_id

            return response
        finally:
            # Restore original factory
            logging.setLogRecordFactory(old_factory)
