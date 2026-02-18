"""
WebSocket Broadcaster Service

Broadcasts events to connected WebSocket clients.
"""

import logging
from typing import Dict, Any
from uuid import UUID

from .connection_manager import get_connection_manager

logger = logging.getLogger(__name__)


class BroadcasterService:
    """
    Broadcasts events to WebSocket clients.

    Transforms event data into WebSocket messages and
    sends them to appropriate users.
    """

    def __init__(self):
        self.connection_manager = get_connection_manager()

    async def broadcast_task_event(self, event_data: Dict[str, Any]):
        """
        Broadcast task event to relevant users.

        Args:
            event_data: Event data containing:
                - event_id
                - event_type
                - user_id
                - timestamp
                - payload
        """
        try:
            user_id = UUID(event_data["user_id"])
            event_type = event_data["event_type"]

            # Create WebSocket message
            message = {
                "type": "task_event",
                "event_type": event_type,
                "event_id": event_data["event_id"],
                "timestamp": event_data["timestamp"],
                "data": event_data["payload"]
            }

            # Send to user
            await self.connection_manager.send_to_user(user_id, message)

            logger.info(
                f"Broadcasted {event_type} to user {user_id}",
                extra={
                    "event_id": event_data["event_id"],
                    "event_type": event_type,
                    "user_id": str(user_id)
                }
            )

        except Exception as e:
            logger.error(
                f"Error broadcasting task event: {str(e)}",
                extra={
                    "event_id": event_data.get("event_id"),
                    "error": str(e)
                },
                exc_info=True
            )
            raise

    async def send_notification(self, user_id: UUID, notification: Dict[str, Any]):
        """
        Send notification to specific user.

        Args:
            user_id: User ID
            notification: Notification data
        """
        try:
            message = {
                "type": "notification",
                "data": notification
            }

            await self.connection_manager.send_to_user(user_id, message)

            logger.info(
                f"Sent notification to user {user_id}",
                extra={"user_id": str(user_id)}
            )

        except Exception as e:
            logger.error(
                f"Error sending notification: {str(e)}",
                extra={
                    "user_id": str(user_id),
                    "error": str(e)
                },
                exc_info=True
            )

    async def send_system_message(self, message: str):
        """
        Broadcast system message to all connected users.

        Args:
            message: System message
        """
        try:
            ws_message = {
                "type": "system",
                "message": message
            }

            await self.connection_manager.broadcast_to_all(ws_message)

            logger.info(f"Broadcasted system message: {message}")

        except Exception as e:
            logger.error(
                f"Error broadcasting system message: {str(e)}",
                exc_info=True
            )


# Singleton instance
_broadcaster = None


def get_broadcaster() -> BroadcasterService:
    """Get or create the broadcaster singleton"""
    global _broadcaster
    if _broadcaster is None:
        _broadcaster = BroadcasterService()
    return _broadcaster
