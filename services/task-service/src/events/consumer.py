"""
Base Event Consumer

Provides common functionality for all event consumers:
- Dapr subscription endpoint handling
- Event validation
- Idempotency checking
- Error handling and logging
"""

import logging
from typing import Dict, Any, Optional, Callable
from datetime import datetime, timedelta
from uuid import UUID
from fastapi import APIRouter, Request, HTTPException
from sqlmodel import Session, select
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class EventIdempotencyRecord(BaseModel):
    """Record of processed event IDs for idempotency"""
    event_id: str
    event_type: str
    processed_at: datetime
    consumer_name: str


class BaseEventConsumer:
    """
    Base class for event consumers.

    Implements:
    - Dapr subscription endpoint
    - Event validation
    - Idempotency checking (in-memory for now, should use Redis in production)
    - Error handling
    """

    def __init__(self, consumer_name: str, pubsub_name: str = "pubsub-kafka"):
        self.consumer_name = consumer_name
        self.pubsub_name = pubsub_name
        self.router = APIRouter()

        # In-memory idempotency store (use Redis in production)
        self._processed_events: Dict[str, EventIdempotencyRecord] = {}
        self._cleanup_interval = timedelta(hours=24)

        # Event handlers registry
        self._handlers: Dict[str, Callable] = {}

        # Setup routes
        self._setup_routes()

    def _setup_routes(self):
        """Setup Dapr subscription routes"""

        @self.router.get("/dapr/subscribe")
        async def subscribe():
            """
            Dapr subscription endpoint.
            Returns list of topics this consumer subscribes to.
            """
            subscriptions = []
            for event_type in self._handlers.keys():
                subscriptions.append({
                    "pubsubname": self.pubsub_name,
                    "topic": event_type,
                    "route": f"/events/{event_type}"
                })

            logger.info(
                f"Dapr subscription request for {self.consumer_name}",
                extra={"subscriptions": subscriptions}
            )
            return subscriptions

        @self.router.post("/events/{event_type}")
        async def handle_event(event_type: str, request: Request):
            """
            Handle incoming events from Dapr.

            Dapr sends events in CloudEvents format:
            {
                "id": "event-id",
                "source": "task-service",
                "type": "task.created",
                "datacontenttype": "application/json",
                "data": { ... event payload ... }
            }
            """
            try:
                # Parse CloudEvents format
                cloud_event = await request.json()

                # Extract event data
                event_data = cloud_event.get("data", {})
                event_id = event_data.get("event_id")

                if not event_id:
                    logger.error(f"Event missing event_id: {cloud_event}")
                    return {"status": "error", "message": "Missing event_id"}

                # Check idempotency
                if self._is_processed(event_id):
                    logger.info(
                        f"Duplicate event {event_id} ignored",
                        extra={"event_id": event_id, "event_type": event_type}
                    )
                    return {"status": "success", "message": "Already processed"}

                # Get handler for this event type
                handler = self._handlers.get(event_type)
                if not handler:
                    logger.warning(f"No handler for event type: {event_type}")
                    return {"status": "error", "message": f"No handler for {event_type}"}

                # Process event
                await handler(event_data)

                # Mark as processed
                self._mark_processed(event_id, event_type)

                logger.info(
                    f"Successfully processed event {event_id}",
                    extra={
                        "event_id": event_id,
                        "event_type": event_type,
                        "consumer": self.consumer_name
                    }
                )

                return {"status": "success"}

            except Exception as e:
                logger.error(
                    f"Error processing event: {str(e)}",
                    extra={
                        "event_type": event_type,
                        "error": str(e),
                        "consumer": self.consumer_name
                    },
                    exc_info=True
                )
                # Return success to avoid Dapr retries for unrecoverable errors
                # For recoverable errors, raise HTTPException with 5xx status
                return {"status": "error", "message": str(e)}

    def register_handler(self, event_type: str, handler: Callable):
        """
        Register a handler function for an event type.

        Args:
            event_type: Event type (e.g., "task.created")
            handler: Async function that takes event_data dict
        """
        self._handlers[event_type] = handler
        logger.info(f"Registered handler for {event_type} in {self.consumer_name}")

    def _is_processed(self, event_id: str) -> bool:
        """
        Check if event has already been processed.

        In production, this should use a persistent store (Redis or database).
        For now, uses in-memory store with periodic cleanup.
        """
        # Cleanup old records periodically
        self._cleanup_old_records()

        return event_id in self._processed_events

    def _mark_processed(self, event_id: str, event_type: str):
        """
        Mark event as processed.

        In production, this should persist to Redis or database.
        For now, stores in memory.
        """
        self._processed_events[event_id] = EventIdempotencyRecord(
            event_id=event_id,
            event_type=event_type,
            processed_at=datetime.utcnow(),
            consumer_name=self.consumer_name
        )

    def _cleanup_old_records(self):
        """Remove old idempotency records"""
        cutoff = datetime.utcnow() - self._cleanup_interval

        to_remove = [
            event_id
            for event_id, record in self._processed_events.items()
            if record.processed_at < cutoff
        ]

        for event_id in to_remove:
            del self._processed_events[event_id]

        if to_remove:
            logger.debug(f"Cleaned up {len(to_remove)} old idempotency records")

    def get_router(self) -> APIRouter:
        """Get the FastAPI router for this consumer"""
        return self.router
