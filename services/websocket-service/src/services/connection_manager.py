"""
WebSocket Connection Manager

Manages WebSocket connections for real-time updates.
"""

import logging
from typing import Dict, Set
from uuid import UUID
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Manages WebSocket connections for real-time updates.

    Features:
    - Per-user connection tracking
    - Multiple connections per user (multiple browser tabs)
    - Connection lifecycle management
    - Broadcast to specific users
    """

    def __init__(self):
        # Map of user_id -> set of WebSocket connections
        self._connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: UUID):
        """
        Accept and register a new WebSocket connection.

        Args:
            websocket: WebSocket connection
            user_id: User ID
        """
        await websocket.accept()

        user_id_str = str(user_id)
        if user_id_str not in self._connections:
            self._connections[user_id_str] = set()

        self._connections[user_id_str].add(websocket)

        logger.info(
            f"WebSocket connected for user {user_id}",
            extra={
                "user_id": user_id_str,
                "total_connections": len(self._connections[user_id_str])
            }
        )

    def disconnect(self, websocket: WebSocket, user_id: UUID):
        """
        Unregister a WebSocket connection.

        Args:
            websocket: WebSocket connection
            user_id: User ID
        """
        user_id_str = str(user_id)

        if user_id_str in self._connections:
            self._connections[user_id_str].discard(websocket)

            # Clean up empty sets
            if not self._connections[user_id_str]:
                del self._connections[user_id_str]

            logger.info(
                f"WebSocket disconnected for user {user_id}",
                extra={
                    "user_id": user_id_str,
                    "remaining_connections": len(self._connections.get(user_id_str, []))
                }
            )

    async def send_to_user(self, user_id: UUID, message: dict):
        """
        Send message to all connections for a specific user.

        Args:
            user_id: User ID
            message: Message to send (will be JSON serialized)
        """
        user_id_str = str(user_id)

        if user_id_str not in self._connections:
            logger.debug(f"No active connections for user {user_id}")
            return

        # Send to all connections for this user
        dead_connections = []

        for websocket in self._connections[user_id_str]:
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(
                    f"Error sending to WebSocket: {str(e)}",
                    extra={
                        "user_id": user_id_str,
                        "error": str(e)
                    }
                )
                dead_connections.append(websocket)

        # Clean up dead connections
        for websocket in dead_connections:
            self._connections[user_id_str].discard(websocket)

        if dead_connections:
            logger.warning(
                f"Removed {len(dead_connections)} dead connections for user {user_id}",
                extra={"user_id": user_id_str}
            )

    async def broadcast_to_all(self, message: dict):
        """
        Broadcast message to all connected users.

        Args:
            message: Message to send (will be JSON serialized)
        """
        total_sent = 0
        total_failed = 0

        for user_id_str, connections in self._connections.items():
            for websocket in connections:
                try:
                    await websocket.send_json(message)
                    total_sent += 1
                except Exception as e:
                    logger.error(
                        f"Error broadcasting to WebSocket: {str(e)}",
                        extra={
                            "user_id": user_id_str,
                            "error": str(e)
                        }
                    )
                    total_failed += 1

        logger.info(
            f"Broadcast complete: {total_sent} sent, {total_failed} failed",
            extra={
                "sent": total_sent,
                "failed": total_failed
            }
        )

    def get_connection_count(self, user_id: UUID = None) -> int:
        """
        Get number of active connections.

        Args:
            user_id: Optional user ID to get count for specific user

        Returns:
            Number of active connections
        """
        if user_id:
            user_id_str = str(user_id)
            return len(self._connections.get(user_id_str, []))
        else:
            return sum(len(conns) for conns in self._connections.values())


# Singleton instance
_manager = None


def get_connection_manager() -> ConnectionManager:
    """Get or create the connection manager singleton"""
    global _manager
    if _manager is None:
        _manager = ConnectionManager()
    return _manager
