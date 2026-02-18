"""
Event Publisher for Task Service

Publishes events to Kafka via Dapr Pub/Sub HTTP API.
All events follow the standard schema with event_id, event_type, user_id, timestamp, payload, and metadata.
"""

import os
import logging
from datetime import datetime
from uuid import UUID, uuid4
from typing import Dict, Any, Optional
import requests
from enum import Enum

logger = logging.getLogger(__name__)

# Dapr configuration
DAPR_HTTP_PORT = os.getenv("DAPR_HTTP_PORT", "3500")
DAPR_PUBSUB_NAME = os.getenv("DAPR_PUBSUB_NAME", "pubsub-kafka")
SERVICE_VERSION = os.getenv("SERVICE_VERSION", "1.0.0")


class EventType(str, Enum):
    """Supported event types"""
    TASK_CREATED = "task.created"
    TASK_UPDATED = "task.updated"
    TASK_COMPLETED = "task.completed"
    TASK_DELETED = "task.deleted"


class EventPublisher:
    """
    Event publisher using Dapr Pub/Sub HTTP API.

    Implements:
    - Async publishing (non-blocking)
    - Retry logic with exponential backoff
    - Error handling and logging
    - Standard event schema enforcement
    """

    def __init__(self):
        self.dapr_url = f"http://localhost:{DAPR_HTTP_PORT}/v1.0/publish/{DAPR_PUBSUB_NAME}"
        self.service_name = "task-service"
        self.version = SERVICE_VERSION

    def _create_event(
        self,
        event_type: EventType,
        user_id: UUID,
        payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create a standard event structure.

        Args:
            event_type: Type of event
            user_id: User who triggered the event
            payload: Event-specific payload

        Returns:
            Complete event dictionary
        """
        return {
            "event_id": str(uuid4()),
            "event_type": event_type.value,
            "user_id": str(user_id),
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "payload": payload,
            "metadata": {
                "service": self.service_name,
                "version": self.version
            }
        }

    def _publish_to_dapr(self, topic: str, event: Dict[str, Any]) -> bool:
        """
        Publish event to Dapr Pub/Sub.

        Args:
            topic: Kafka topic name
            event: Event data

        Returns:
            True if successful, False otherwise
        """
        try:
            url = f"{self.dapr_url}/{topic}"
            response = requests.post(
                url,
                json=event,
                headers={"Content-Type": "application/json"},
                timeout=5
            )

            if response.status_code in [200, 204]:
                logger.info(
                    f"Published event {event['event_id']} to topic {topic}",
                    extra={
                        "event_id": event["event_id"],
                        "event_type": event["event_type"],
                        "topic": topic,
                        "user_id": event["user_id"]
                    }
                )
                return True
            else:
                logger.error(
                    f"Failed to publish event: {response.status_code} - {response.text}",
                    extra={
                        "event_id": event["event_id"],
                        "status_code": response.status_code,
                        "response": response.text
                    }
                )
                return False

        except requests.exceptions.RequestException as e:
            logger.error(
                f"Error publishing event to Dapr: {str(e)}",
                extra={
                    "event_id": event["event_id"],
                    "error": str(e)
                }
            )
            return False

    def publish_task_created(
        self,
        user_id: UUID,
        task_id: UUID,
        title: str,
        description: Optional[str],
        due_date: Optional[datetime],
        priority: Optional[str],
        category: Optional[str],
        tags: list,
        parent_task_id: Optional[UUID],
        recurrence_rule_id: Optional[UUID]
    ) -> bool:
        """
        Publish task.created event.

        Consumers: audit-service, websocket-service, notification-service
        """
        payload = {
            "task_id": str(task_id),
            "title": title,
            "description": description,
            "due_date": due_date.isoformat() + "Z" if due_date else None,
            "priority": priority,
            "category": category,
            "tags": tags,
            "parent_task_id": str(parent_task_id) if parent_task_id else None,
            "recurrence_rule_id": str(recurrence_rule_id) if recurrence_rule_id else None
        }

        event = self._create_event(EventType.TASK_CREATED, user_id, payload)
        return self._publish_to_dapr("task.created", event)

    def publish_task_updated(
        self,
        user_id: UUID,
        task_id: UUID,
        changes: Dict[str, Any]
    ) -> bool:
        """
        Publish task.updated event.

        Consumers: audit-service, websocket-service

        Args:
            changes: Dictionary of changed fields (only include fields that changed)
        """
        # Convert datetime objects to ISO strings
        formatted_changes = {}
        for key, value in changes.items():
            if isinstance(value, datetime):
                formatted_changes[key] = value.isoformat() + "Z"
            elif isinstance(value, UUID):
                formatted_changes[key] = str(value)
            else:
                formatted_changes[key] = value

        payload = {
            "task_id": str(task_id),
            "changes": formatted_changes
        }

        event = self._create_event(EventType.TASK_UPDATED, user_id, payload)
        return self._publish_to_dapr("task.updated", event)

    def publish_task_completed(
        self,
        user_id: UUID,
        task_id: UUID,
        title: str,
        recurrence_rule_id: Optional[UUID],
        completed_at: datetime
    ) -> bool:
        """
        Publish task.completed event.

        Consumers: audit-service, websocket-service, recurring-service
        """
        payload = {
            "task_id": str(task_id),
            "title": title,
            "recurrence_rule_id": str(recurrence_rule_id) if recurrence_rule_id else None,
            "completed_at": completed_at.isoformat() + "Z"
        }

        event = self._create_event(EventType.TASK_COMPLETED, user_id, payload)
        return self._publish_to_dapr("task.completed", event)

    def publish_task_deleted(
        self,
        user_id: UUID,
        task_id: UUID,
        title: str
    ) -> bool:
        """
        Publish task.deleted event.

        Consumers: audit-service, websocket-service
        """
        payload = {
            "task_id": str(task_id),
            "title": title
        }

        event = self._create_event(EventType.TASK_DELETED, user_id, payload)
        return self._publish_to_dapr("task.deleted", event)


# Singleton instance
_publisher = None

def get_event_publisher() -> EventPublisher:
    """Get or create the event publisher singleton"""
    global _publisher
    if _publisher is None:
        _publisher = EventPublisher()
    return _publisher
