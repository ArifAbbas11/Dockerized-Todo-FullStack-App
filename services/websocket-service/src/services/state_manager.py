"""
Dapr State Store Manager for WebSocket Connections

Manages WebSocket connection state using Dapr state store API.
Enables distributed connection tracking across multiple service instances.
"""

import os
import logging
from typing import Dict, List, Set, Optional
from uuid import UUID
import requests
from datetime import datetime

logger = logging.getLogger(__name__)

# Dapr configuration
DAPR_HTTP_PORT = os.getenv("DAPR_HTTP_PORT", "3500")
DAPR_STATE_STORE = os.getenv("DAPR_STATE_STORE", "statestore-redis")


class DaprStateManager:
    """
    Manages WebSocket connection state using Dapr state store.

    Features:
    - Distributed connection tracking across pods
    - Per-user connection metadata storage
    - TTL-based automatic cleanup
    - Atomic operations for consistency

    State Structure:
    - Key: "ws-connections:{user_id}"
    - Value: {
        "user_id": str,
        "connections": [
            {
                "connection_id": str,
                "pod_name": str,
                "connected_at": str (ISO timestamp),
                "last_seen": str (ISO timestamp)
            }
        ]
    }
    """

    def __init__(self):
        self.dapr_url = f"http://localhost:{DAPR_HTTP_PORT}/v1.0/state/{DAPR_STATE_STORE}"
        self.pod_name = os.getenv("HOSTNAME", "unknown-pod")
        self.ttl_seconds = 3600  # 1 hour TTL for connection state

    def _get_state_key(self, user_id: UUID) -> str:
        """Generate state store key for user connections"""
        return f"ws-connections:{str(user_id)}"

    async def register_connection(self, user_id: UUID, connection_id: str) -> bool:
        """
        Register a new WebSocket connection in Dapr state store.

        Args:
            user_id: User ID
            connection_id: Unique connection identifier

        Returns:
            True if successful, False otherwise
        """
        try:
            key = self._get_state_key(user_id)

            # Get current state
            current_state = await self._get_state(key)

            # Initialize or update connections list
            if current_state is None:
                state_value = {
                    "user_id": str(user_id),
                    "connections": []
                }
            else:
                state_value = current_state

            # Add new connection
            now = datetime.utcnow().isoformat() + "Z"
            connection_info = {
                "connection_id": connection_id,
                "pod_name": self.pod_name,
                "connected_at": now,
                "last_seen": now
            }

            # Remove duplicate connection_id if exists
            state_value["connections"] = [
                c for c in state_value["connections"]
                if c["connection_id"] != connection_id
            ]

            state_value["connections"].append(connection_info)

            # Save to state store
            success = await self._save_state(key, state_value)

            if success:
                logger.info(
                    f"Registered WebSocket connection in state store",
                    extra={
                        "user_id": str(user_id),
                        "connection_id": connection_id,
                        "pod_name": self.pod_name,
                        "total_connections": len(state_value["connections"])
                    }
                )

            return success

        except Exception as e:
            logger.error(
                f"Error registering connection in state store: {str(e)}",
                extra={
                    "user_id": str(user_id),
                    "connection_id": connection_id,
                    "error": str(e)
                }
            )
            return False

    async def unregister_connection(self, user_id: UUID, connection_id: str) -> bool:
        """
        Unregister a WebSocket connection from Dapr state store.

        Args:
            user_id: User ID
            connection_id: Unique connection identifier

        Returns:
            True if successful, False otherwise
        """
        try:
            key = self._get_state_key(user_id)

            # Get current state
            current_state = await self._get_state(key)

            if current_state is None:
                logger.warning(f"No state found for user {user_id}")
                return True

            # Remove connection
            original_count = len(current_state["connections"])
            current_state["connections"] = [
                c for c in current_state["connections"]
                if c["connection_id"] != connection_id
            ]

            # Save updated state or delete if no connections remain
            if len(current_state["connections"]) == 0:
                success = await self._delete_state(key)
            else:
                success = await self._save_state(key, current_state)

            if success:
                logger.info(
                    f"Unregistered WebSocket connection from state store",
                    extra={
                        "user_id": str(user_id),
                        "connection_id": connection_id,
                        "pod_name": self.pod_name,
                        "removed": original_count - len(current_state["connections"])
                    }
                )

            return success

        except Exception as e:
            logger.error(
                f"Error unregistering connection from state store: {str(e)}",
                extra={
                    "user_id": str(user_id),
                    "connection_id": connection_id,
                    "error": str(e)
                }
            )
            return False

    async def get_user_connections(self, user_id: UUID) -> List[Dict]:
        """
        Get all active connections for a user.

        Args:
            user_id: User ID

        Returns:
            List of connection info dictionaries
        """
        try:
            key = self._get_state_key(user_id)
            state = await self._get_state(key)

            if state is None:
                return []

            return state.get("connections", [])

        except Exception as e:
            logger.error(
                f"Error getting user connections: {str(e)}",
                extra={
                    "user_id": str(user_id),
                    "error": str(e)
                }
            )
            return []

    async def update_last_seen(self, user_id: UUID, connection_id: str) -> bool:
        """
        Update last_seen timestamp for a connection (heartbeat).

        Args:
            user_id: User ID
            connection_id: Connection identifier

        Returns:
            True if successful, False otherwise
        """
        try:
            key = self._get_state_key(user_id)
            current_state = await self._get_state(key)

            if current_state is None:
                return False

            # Update last_seen for matching connection
            now = datetime.utcnow().isoformat() + "Z"
            updated = False

            for conn in current_state["connections"]:
                if conn["connection_id"] == connection_id:
                    conn["last_seen"] = now
                    updated = True
                    break

            if updated:
                return await self._save_state(key, current_state)

            return False

        except Exception as e:
            logger.error(
                f"Error updating last_seen: {str(e)}",
                extra={
                    "user_id": str(user_id),
                    "connection_id": connection_id,
                    "error": str(e)
                }
            )
            return False

    async def _get_state(self, key: str) -> Optional[Dict]:
        """
        Get state from Dapr state store.

        Args:
            key: State key

        Returns:
            State value or None if not found
        """
        try:
            url = f"{self.dapr_url}/{key}"
            response = requests.get(url, timeout=5)

            if response.status_code == 200:
                # Dapr returns empty string for non-existent keys
                if not response.text or response.text == '""':
                    return None
                return response.json()
            elif response.status_code == 204:
                # No content - key doesn't exist
                return None
            else:
                logger.error(
                    f"Error getting state: {response.status_code}",
                    extra={
                        "key": key,
                        "status_code": response.status_code,
                        "response": response.text
                    }
                )
                return None

        except requests.exceptions.RequestException as e:
            logger.error(
                f"Error calling Dapr state store: {str(e)}",
                extra={"key": key, "error": str(e)}
            )
            return None

    async def _save_state(self, key: str, value: Dict) -> bool:
        """
        Save state to Dapr state store.

        Args:
            key: State key
            value: State value

        Returns:
            True if successful, False otherwise
        """
        try:
            # Dapr state store API expects array of state objects
            state_data = [
                {
                    "key": key,
                    "value": value,
                    "metadata": {
                        "ttlInSeconds": str(self.ttl_seconds)
                    }
                }
            ]

            response = requests.post(
                self.dapr_url,
                json=state_data,
                headers={"Content-Type": "application/json"},
                timeout=5
            )

            if response.status_code in [200, 201, 204]:
                return True
            else:
                logger.error(
                    f"Error saving state: {response.status_code}",
                    extra={
                        "key": key,
                        "status_code": response.status_code,
                        "response": response.text
                    }
                )
                return False

        except requests.exceptions.RequestException as e:
            logger.error(
                f"Error calling Dapr state store: {str(e)}",
                extra={"key": key, "error": str(e)}
            )
            return False

    async def _delete_state(self, key: str) -> bool:
        """
        Delete state from Dapr state store.

        Args:
            key: State key

        Returns:
            True if successful, False otherwise
        """
        try:
            url = f"{self.dapr_url}/{key}"
            response = requests.delete(url, timeout=5)

            if response.status_code in [200, 204]:
                return True
            else:
                logger.error(
                    f"Error deleting state: {response.status_code}",
                    extra={
                        "key": key,
                        "status_code": response.status_code,
                        "response": response.text
                    }
                )
                return False

        except requests.exceptions.RequestException as e:
            logger.error(
                f"Error calling Dapr state store: {str(e)}",
                extra={"key": key, "error": str(e)}
            )
            return False


# Singleton instance
_state_manager = None


def get_state_manager() -> DaprStateManager:
    """Get or create the state manager singleton"""
    global _state_manager
    if _state_manager is None:
        _state_manager = DaprStateManager()
    return _state_manager
