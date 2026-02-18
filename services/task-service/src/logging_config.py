import logging
import json
import sys
from datetime import datetime
from typing import Any, Dict
from pythonjsonlogger import jsonlogger

class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter for structured logging"""

    def add_fields(self, log_record: Dict[str, Any], record: logging.LogRecord, message_dict: Dict[str, Any]) -> None:
        super().add_fields(log_record, record, message_dict)

        # Add timestamp in ISO format
        log_record['timestamp'] = datetime.utcnow().isoformat()

        # Add log level
        log_record['level'] = record.levelname

        # Add service name (can be set via environment variable)
        import os
        log_record['service'] = os.getenv('SERVICE_NAME', 'unknown')

        # Add correlation_id if available (for distributed tracing)
        if hasattr(record, 'correlation_id'):
            log_record['correlation_id'] = record.correlation_id

        # Add trace_id if available (for distributed tracing)
        if hasattr(record, 'trace_id'):
            log_record['trace_id'] = record.trace_id

def setup_logging(service_name: str = None, log_level: str = "INFO") -> logging.Logger:
    """Setup structured JSON logging"""

    # Set service name
    if service_name:
        import os
        os.environ['SERVICE_NAME'] = service_name

    # Create logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper()))

    # Remove existing handlers
    logger.handlers = []

    # Create console handler with JSON formatter
    handler = logging.StreamHandler(sys.stdout)
    formatter = CustomJsonFormatter(
        '%(timestamp)s %(level)s %(service)s %(name)s %(message)s'
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    return logger
